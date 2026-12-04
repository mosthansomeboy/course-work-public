# -*- coding: utf-8 -*-
"""实验二：基于 Transformer 的中译英模型训练与贪心解码推理。

模型 = 词嵌入 × sqrt(d_model) + 正弦位置编码 + nn.Transformer（编码器-解码器）+ 线性输出层。
训练 = 交叉熵（忽略 PAD，label smoothing）+ Adam（线性预热 + 逆平方根衰减）+ 梯度裁剪。

运行示例:
    python exp2_train.py --run_name baseline
    python exp2_train.py --run_name no_posenc --no_posenc
输出: outputs/<run_name>/ 下的 loss_log.csv、config.json、model_best.pt、train_samples.txt
"""
import argparse
import csv
import json
import math
import random
import time
from pathlib import Path

import torch
import torch.nn as nn
from sacrebleu.metrics import BLEU

from exp1_preprocess import (
    BOS_ID,
    EOS_ID,
    PAD_ID,
    ParallelDataset,
    Vocab,
    build_loader,
    read_pairs,
)


def set_seed(seed: int) -> None:
    """固定随机种子，保证结果可复现。"""
    random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


class PositionalEncoding(nn.Module):
    """正弦位置编码：PE(pos, 2i) = sin(pos / 10000^(2i/d))，PE(pos, 2i+1) = cos(...)。"""

    def __init__(self, d_model: int, max_len: int = 256) -> None:
        super().__init__()
        position = torch.arange(max_len, dtype=torch.float).unsqueeze(1)
        div_term = torch.exp(torch.arange(0, d_model, 2, dtype=torch.float) * (-math.log(10000.0) / d_model))
        pe = torch.zeros(max_len, d_model)
        pe[:, 0::2] = torch.sin(position * div_term)
        pe[:, 1::2] = torch.cos(position * div_term)
        self.register_buffer("pe", pe.unsqueeze(0))  # (1, max_len, d_model)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """把位置编码加到嵌入上，x: (batch, seq_len, d_model)。"""
        return x + self.pe[:, : x.size(1)].to(x.dtype)


class TransformerNMT(nn.Module):
    """编码器-解码器翻译模型，backbone 使用 nn.Transformer（Pre-Norm）。"""

    def __init__(
        self,
        src_vocab_size: int,
        tgt_vocab_size: int,
        d_model: int = 256,
        nhead: int = 8,
        num_encoder_layers: int = 3,
        num_decoder_layers: int = 3,
        dim_feedforward: int = 1024,
        dropout: float = 0.1,
        use_posenc: bool = True,
    ) -> None:
        super().__init__()
        self.d_model = d_model
        self.use_posenc = use_posenc
        self.src_embed = nn.Embedding(src_vocab_size, d_model, padding_idx=PAD_ID)
        self.tgt_embed = nn.Embedding(tgt_vocab_size, d_model, padding_idx=PAD_ID)
        self.pos_enc = PositionalEncoding(d_model) if use_posenc else nn.Identity()
        self.transformer = nn.Transformer(
            d_model=d_model,
            nhead=nhead,
            num_encoder_layers=num_encoder_layers,
            num_decoder_layers=num_decoder_layers,
            dim_feedforward=dim_feedforward,
            dropout=dropout,
            batch_first=True,
            norm_first=True,  # Pre-Norm：训练更稳定，小数据上不容易发散
        )
        self.generator = nn.Linear(d_model, tgt_vocab_size)
        for param in self.transformer.parameters():
            if param.dim() > 1:
                nn.init.xavier_uniform_(param)
        nn.init.xavier_uniform_(self.generator.weight)

    def _embed(self, embedding: nn.Embedding, ids: torch.Tensor) -> torch.Tensor:
        """词嵌入 × sqrt(d_model)，再叠加位置编码。"""
        return self.pos_enc(embedding(ids) * math.sqrt(self.d_model))

    def encode(self, src: torch.Tensor) -> torch.Tensor:
        """编码器前向，返回 memory (batch, src_len, d_model)。"""
        return self.transformer.encoder(self._embed(self.src_embed, src), src_key_padding_mask=src.eq(PAD_ID))

    def decode(
        self,
        memory: torch.Tensor,
        tgt_in: torch.Tensor,
        memory_key_padding_mask: torch.Tensor,
    ) -> torch.Tensor:
        """解码器前向：因果掩码防止看到未来词，memory_key_padding_mask 忽略源端 PAD。"""
        causal_mask = nn.Transformer.generate_square_subsequent_mask(tgt_in.size(1), device=tgt_in.device)
        return self.transformer.decoder(
            self._embed(self.tgt_embed, tgt_in),
            memory,
            tgt_mask=causal_mask,
            tgt_key_padding_mask=tgt_in.eq(PAD_ID),
            memory_key_padding_mask=memory_key_padding_mask,
        )

    def forward(self, src: torch.Tensor, tgt_in: torch.Tensor) -> torch.Tensor:
        """训练/teacher forcing 前向，返回每个位置的词表 logits。"""
        memory = self.encode(src)
        return self.generator(self.decode(memory, tgt_in, src.eq(PAD_ID)))


@torch.no_grad()
def greedy_decode(
    model: TransformerNMT,
    loader: torch.utils.data.DataLoader,
    device: torch.device,
    max_len: int = 60,
    amp_dtype: torch.dtype | None = None,
) -> list[list[int]]:
    """批量贪心解码：每步取概率最大的词，直到 EOS 或达到最大长度。"""
    model.eval()
    results: list[list[int]] = []
    for src, _, _ in loader:
        src = src.to(device)
        memory = model.encode(src)
        src_pad = src.eq(PAD_ID)
        batch_size = src.size(0)
        ys = torch.full((batch_size, 1), BOS_ID, dtype=torch.long, device=device)
        finished = torch.zeros(batch_size, dtype=torch.bool, device=device)
        for _ in range(max_len):
            with torch.autocast(device.type, dtype=amp_dtype, enabled=amp_dtype is not None):
                logits = model.generator(model.decode(memory, ys, src_pad)[:, -1])
            next_word = logits.argmax(dim=-1)
            next_word = torch.where(finished, torch.full_like(next_word, EOS_ID), next_word)
            ys = torch.cat([ys, next_word.unsqueeze(1)], dim=1)
            finished |= next_word.eq(EOS_ID)
            if finished.all():
                break
        results.extend(seq[1:].tolist() for seq in ys)  # 去掉开头的 BOS
    return results


def ids_to_tokens(ids: list[int], vocab: Vocab) -> list[str]:
    """把解码出的 id 序列转成 token 列表（截到第一个 EOS，去掉特殊符号）。"""
    if EOS_ID in ids:
        ids = ids[: ids.index(EOS_ID)]
    return [vocab.itos[idx] for idx in ids if idx not in (PAD_ID, BOS_ID)]


@torch.no_grad()
def evaluate_loss(model: TransformerNMT, loader: torch.utils.data.DataLoader, criterion: nn.Module, device: torch.device) -> tuple[float, float]:
    """在验证集上计算平均每 token 交叉熵与困惑度。"""
    model.eval()
    total_loss, total_tokens = 0.0, 0
    for src, tgt_in, tgt_out in loader:
        src, tgt_in, tgt_out = src.to(device), tgt_in.to(device), tgt_out.to(device)
        logits = model(src, tgt_in)
        n_tokens = tgt_out.ne(PAD_ID).sum().item()
        total_loss += criterion(logits.reshape(-1, logits.size(-1)), tgt_out.reshape(-1)).item() * n_tokens
        total_tokens += n_tokens
    mean_loss = total_loss / total_tokens
    return mean_loss, math.exp(mean_loss)


def evaluate_bleu(model: TransformerNMT, loader: torch.utils.data.DataLoader, refs: list[str], tgt_vocab: Vocab, device: torch.device, amp_dtype) -> object:
    """在验证集上贪心解码并用 sacrebleu 计算 BLEU。"""
    hyps = [" ".join(ids_to_tokens(ids, tgt_vocab)) for ids in greedy_decode(model, loader, device, amp_dtype=amp_dtype)]
    # 参考与译文都是空格分词后的 token 串，口径一致，force=True 关闭 sacrebleu 的“未 detokenize”提示
    return BLEU(tokenize="13a", lowercase=True, force=True).corpus_score(hyps, [refs])


def lr_at_step(step: int, peak_lr: float, warmup_steps: int) -> float:
    """学习率调度：线性预热到 peak_lr，之后按 warmup_steps/step 的平方根衰减。"""
    if step < warmup_steps:
        return peak_lr * step / warmup_steps
    return peak_lr * math.sqrt(warmup_steps / step)


def count_parameters(model: nn.Module) -> int:
    """可训练参数量。"""
    return sum(param.numel() for param in model.parameters() if param.requires_grad)


def main() -> None:
    """训练入口。"""
    base_dir = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="实验二：Transformer 翻译模型训练")
    parser.add_argument("--data_dir", type=Path, default=base_dir / "data")
    parser.add_argument("--prep_dir", type=Path, default=base_dir / "outputs" / "preprocess")
    parser.add_argument("--run_name", type=str, default="baseline")
    parser.add_argument("--epochs", type=int, default=30)
    parser.add_argument("--batch_size", type=int, default=128)
    parser.add_argument("--d_model", type=int, default=256)
    parser.add_argument("--nhead", type=int, default=8)
    parser.add_argument("--num_encoder_layers", type=int, default=3)
    parser.add_argument("--num_decoder_layers", type=int, default=3)
    parser.add_argument("--dim_feedforward", type=int, default=1024)
    parser.add_argument("--dropout", type=float, default=0.1)
    parser.add_argument("--peak_lr", type=float, default=5e-4)
    parser.add_argument("--warmup_steps", type=int, default=400)
    parser.add_argument("--label_smoothing", type=float, default=0.1)
    parser.add_argument("--clip_grad", type=float, default=1.0)
    parser.add_argument("--no_posenc", action="store_true", help="消融：去掉位置编码")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    set_seed(args.seed)
    out_dir = base_dir / "outputs" / args.run_name
    out_dir.mkdir(parents=True, exist_ok=True)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    amp_dtype = torch.bfloat16 if device.type == "cuda" else None

    # 1. 数据与词表（词表来自实验一）
    zh_vocab = Vocab.load(args.prep_dir / "zh_vocab.json")
    en_vocab = Vocab.load(args.prep_dir / "en_vocab.json")
    train_pairs = read_pairs(args.data_dir / "train.txt")
    dev_pairs = read_pairs(args.data_dir / "dev.txt")
    train_loader = build_loader(ParallelDataset(train_pairs, zh_vocab, en_vocab), args.batch_size, shuffle=True)
    dev_loader = build_loader(ParallelDataset(dev_pairs, zh_vocab, en_vocab), batch_size=256, shuffle=False)
    dev_refs = [" ".join(en) for _, en in dev_pairs]

    # 2. 模型、损失、优化器
    model = TransformerNMT(
        src_vocab_size=len(zh_vocab),
        tgt_vocab_size=len(en_vocab),
        d_model=args.d_model,
        nhead=args.nhead,
        num_encoder_layers=args.num_encoder_layers,
        num_decoder_layers=args.num_decoder_layers,
        dim_feedforward=args.dim_feedforward,
        dropout=args.dropout,
        use_posenc=not args.no_posenc,
    ).to(device)
    criterion = nn.CrossEntropyLoss(ignore_index=PAD_ID, label_smoothing=args.label_smoothing)
    optimizer = torch.optim.Adam(model.parameters(), lr=args.peak_lr, betas=(0.9, 0.98), eps=1e-9)
    print(f"device={device}, params={count_parameters(model):,}, train batches/epoch={len(train_loader)}")

    config = {key: str(value) if isinstance(value, Path) else value for key, value in vars(args).items()}
    config.update(
        {
            "src_vocab_size": len(zh_vocab),
            "tgt_vocab_size": len(en_vocab),
            "params": count_parameters(model),
            "torch_version": torch.__version__,
            "device_name": torch.cuda.get_device_name(0) if device.type == "cuda" else "cpu",
        }
    )
    with open(out_dir / "config.json", "w", encoding="utf-8") as file:
        json.dump(config, file, ensure_ascii=False, indent=2)

    # 3. 训练循环
    sample_indices = [0, 1, 2, 3, 4]
    step, best_bleu, best_epoch = 0, -1.0, 0
    log_rows: list[dict] = []
    train_start = time.time()
    with open(out_dir / "loss_log.csv", "w", encoding="utf-8", newline="") as log_file, open(
        out_dir / "train_samples.txt", "w", encoding="utf-8"
    ) as sample_file:
        writer = csv.DictWriter(log_file, fieldnames=["epoch", "train_loss", "dev_loss", "dev_ppl", "dev_bleu", "lr", "time_s"])
        writer.writeheader()
        for epoch in range(1, args.epochs + 1):
            model.train()
            epoch_start = time.time()
            total_loss, total_tokens = 0.0, 0
            for src, tgt_in, tgt_out in train_loader:
                for group in optimizer.param_groups:
                    group["lr"] = lr_at_step(step + 1, args.peak_lr, args.warmup_steps)
                src, tgt_in, tgt_out = src.to(device), tgt_in.to(device), tgt_out.to(device)
                with torch.autocast(device.type, dtype=amp_dtype, enabled=amp_dtype is not None):
                    logits = model(src, tgt_in)
                    loss = criterion(logits.reshape(-1, logits.size(-1)), tgt_out.reshape(-1))
                optimizer.zero_grad(set_to_none=True)
                loss.backward()
                torch.nn.utils.clip_grad_norm_(model.parameters(), args.clip_grad)
                optimizer.step()
                step += 1
                n_tokens = tgt_out.ne(PAD_ID).sum().item()
                total_loss += loss.item() * n_tokens
                total_tokens += n_tokens

            train_loss = total_loss / total_tokens
            dev_loss, dev_ppl = evaluate_loss(model, dev_loader, criterion, device)
            dev_bleu = evaluate_bleu(model, dev_loader, dev_refs, en_vocab, device, amp_dtype).score
            elapsed = time.time() - epoch_start
            row = {
                "epoch": epoch,
                "train_loss": f"{train_loss:.4f}",
                "dev_loss": f"{dev_loss:.4f}",
                "dev_ppl": f"{dev_ppl:.2f}",
                "dev_bleu": f"{dev_bleu:.2f}",
                "lr": f"{optimizer.param_groups[0]['lr']:.2e}",
                "time_s": f"{elapsed:.1f}",
            }
            writer.writerow(row)
            log_rows.append(row)
            print(f"epoch {epoch:02d}/{args.epochs} | train_loss {train_loss:.4f} | dev_loss {dev_loss:.4f} | "
                  f"dev_ppl {dev_ppl:.2f} | dev_bleu {dev_bleu:.2f} | lr {row['lr']} | {elapsed:.1f}s", flush=True)

            if dev_bleu > best_bleu:
                best_bleu, best_epoch = dev_bleu, epoch
                torch.save({"model": model.state_dict(), "config": config, "epoch": epoch}, out_dir / "model_best.pt")

            if epoch == 1 or epoch % 5 == 0 or epoch == args.epochs:
                sample_file.write(f"===== epoch {epoch} (dev_bleu {dev_bleu:.2f}) =====\n")
                hyps = greedy_decode(model, build_loader(ParallelDataset([dev_pairs[i] for i in sample_indices], zh_vocab, en_vocab), batch_size=8, shuffle=False), device, amp_dtype=amp_dtype)
                for index, hyp in zip(sample_indices, hyps):
                    sample_file.write(f"源文: {' '.join(dev_pairs[index][0])}\n参考: {' '.join(dev_pairs[index][1])}\n译文: {' '.join(ids_to_tokens(hyp, en_vocab))}\n\n")
                sample_file.flush()

    summary = {
        "run_name": args.run_name,
        "best_epoch": best_epoch,
        "best_dev_bleu": round(best_bleu, 2),
        "final_epoch": args.epochs,
        "total_time_s": round(time.time() - train_start, 1),
    }
    with open(out_dir / "summary.json", "w", encoding="utf-8") as file:
        json.dump(summary, file, ensure_ascii=False, indent=2)
    print(f"best dev BLEU {best_bleu:.2f} @ epoch {best_epoch}, total {summary['total_time_s']}s")


if __name__ == "__main__":
    main()
