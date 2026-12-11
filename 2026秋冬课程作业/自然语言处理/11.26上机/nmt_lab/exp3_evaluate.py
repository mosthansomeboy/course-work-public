# -*- coding: utf-8 -*-
"""实验三：在测试集上生成译文，用 sacrebleu 计算语料级 BLEU，并做错误类型统计。

运行: python exp3_evaluate.py --run_name baseline
输出: outputs/<run_name>/ 下的 test_hyps.txt、test_refs.txt、bleu_result.json、samples.tsv
"""
import argparse
import json
import random
from pathlib import Path

import torch
from sacrebleu.metrics import BLEU

from exp1_preprocess import PAD_ID, ParallelDataset, Vocab, build_loader, read_pairs
from exp2_train import TransformerNMT, greedy_decode, ids_to_tokens


def build_model(run_dir: Path, zh_vocab: Vocab, en_vocab: Vocab, device: torch.device) -> TransformerNMT:
    """按训练时保存的配置重建模型并加载最优权重。"""
    with open(run_dir / "config.json", encoding="utf-8") as file:
        config = json.load(file)
    model = TransformerNMT(
        src_vocab_size=config["src_vocab_size"],
        tgt_vocab_size=config["tgt_vocab_size"],
        d_model=config["d_model"],
        nhead=config["nhead"],
        num_encoder_layers=config["num_encoder_layers"],
        num_decoder_layers=config["num_decoder_layers"],
        dim_feedforward=config["dim_feedforward"],
        dropout=config["dropout"],
        use_posenc=not config["no_posenc"],
    ).to(device)
    checkpoint = torch.load(run_dir / "model_best.pt", map_location=device, weights_only=False)
    model.load_state_dict(checkpoint["model"])
    model.eval()
    print(f"loaded {run_dir / 'model_best.pt'} (epoch {checkpoint['epoch']})")
    return model


def has_repetition(tokens: list[str], run_length: int = 3) -> bool:
    """判断是否出现连续重复（同一个词连着出现 >= run_length 次）。"""
    run = 1
    for prev, cur in zip(tokens, tokens[1:]):
        run = run + 1 if cur == prev else 1
        if run >= run_length:
            return True
    return False


def length_bucket(n_tokens: int) -> str:
    """按参考译文长度（词数）分桶，用于观察 BLEU 随句长的变化。"""
    if n_tokens <= 4:
        return "1-4"
    if n_tokens <= 7:
        return "5-7"
    if n_tokens <= 10:
        return "8-10"
    return "11+"


def main() -> None:
    """评估入口。"""
    base_dir = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="实验三：BLEU 评估与错误分析")
    parser.add_argument("--data_dir", type=Path, default=base_dir / "data")
    parser.add_argument("--prep_dir", type=Path, default=base_dir / "outputs" / "preprocess")
    parser.add_argument("--run_name", type=str, default="baseline")
    parser.add_argument("--batch_size", type=int, default=256)
    parser.add_argument("--shuffle_src", action="store_true", help="对照：随机打乱每句源文 token 顺序后再翻译")
    args = parser.parse_args()

    run_dir = base_dir / "outputs" / args.run_name
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    amp_dtype = torch.bfloat16 if device.type == "cuda" else None

    zh_vocab = Vocab.load(args.prep_dir / "zh_vocab.json")
    en_vocab = Vocab.load(args.prep_dir / "en_vocab.json")
    test_pairs = read_pairs(args.data_dir / "test.txt")
    if args.shuffle_src:
        rng = random.Random(0)  # 固定种子，保证不同模型面对同一组打乱后的输入
        test_pairs = [(rng.sample(zh, len(zh)), en) for zh, en in test_pairs]
        run_dir = run_dir / "shuffle_src"
    model = build_model(base_dir / "outputs" / args.run_name, zh_vocab, en_vocab, device)
    run_dir.mkdir(parents=True, exist_ok=True)

    # 1. 贪心解码生成测试集译文
    loader = build_loader(ParallelDataset(test_pairs, zh_vocab, en_vocab), args.batch_size, shuffle=False)
    hyp_tokens = [ids_to_tokens(ids, en_vocab) for ids in greedy_decode(model, loader, device, amp_dtype=amp_dtype)]
    hyps = [" ".join(tokens) for tokens in hyp_tokens]
    refs = [" ".join(en) for _, en in test_pairs]
    with open(run_dir / "test_hyps.txt", "w", encoding="utf-8") as file:
        file.write("\n".join(hyps) + "\n")
    with open(run_dir / "test_refs.txt", "w", encoding="utf-8") as file:
        file.write("\n".join(refs) + "\n")

    # 2. 语料级 BLEU（13a 分词，与训练时统一的小写口径一致）
    bleu = BLEU(tokenize="13a", lowercase=True, force=True).corpus_score(hyps, [refs])
    result = {
        "run_name": args.run_name,
        "shuffle_src": args.shuffle_src,
        "bleu": round(bleu.score, 2),
        "precisions": [round(p, 2) for p in bleu.precisions],
        "brevity_penalty": round(bleu.bp, 4),
        "length_ratio": round(bleu.ratio, 4),
        "signature": str(bleu.format(signature=True)).split("BLEU")[-1].strip(),
        "n_sentences": len(hyps),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))

    # 3. 逐句 BLEU 与错误类型统计
    # 逐句 BLEU 开启 effective_order：译文不足 4 个词时只用已有的 n 阶，否则短句会因缺 4-gram 一律记 0 分
    sentence_bleu = BLEU(tokenize="13a", lowercase=True, force=True, effective_order=True)
    rows, buckets = [], {}
    n_exact = n_with_unk = n_repeat = n_short = n_zero = 0
    for (zh, ref_tokens), hyp_tokens_ in zip(test_pairs, hyp_tokens):
        hyp_text, ref_text = " ".join(hyp_tokens_), " ".join(ref_tokens)
        score = sentence_bleu.sentence_score(hyp_text, [ref_text]).score
        exact = hyp_tokens_ == ref_tokens
        unk = "<unk>" in hyp_tokens_
        repeat = has_repetition(hyp_tokens_)
        short = len(hyp_tokens_) < 0.5 * len(ref_tokens)
        n_exact += exact
        n_with_unk += unk
        n_repeat += repeat
        n_short += short
        n_zero += score == 0.0
        bucket = length_bucket(len(ref_tokens))
        buckets.setdefault(bucket, []).append(score)
        rows.append((zh, ref_tokens, hyp_tokens_, score, exact, unk, repeat, short))

    result["error_analysis"] = {
        "exact_match": n_exact,
        "zero_bleu": n_zero,
        "hyps_with_unk": n_with_unk,
        "hyps_with_repetition": n_repeat,
        "hyps_too_short(<0.5*ref)": n_short,
    }
    result["bleu_by_ref_length"] = {
        bucket: {"n": len(scores), "mean_sentence_bleu": round(sum(scores) / len(scores), 2)}
        for bucket, scores in sorted(buckets.items())
    }
    print(json.dumps({"error_analysis": result["error_analysis"], "bleu_by_ref_length": result["bleu_by_ref_length"]}, ensure_ascii=False, indent=2))
    with open(run_dir / "bleu_result.json", "w", encoding="utf-8") as file:
        json.dump(result, file, ensure_ascii=False, indent=2)

    # 4. 导出逐句明细，便于在报告里挑选典型样例
    with open(run_dir / "samples.tsv", "w", encoding="utf-8") as file:
        file.write("sentence_bleu\t源文\t参考\t译文\texact\tunk\trepeat\tshort\n")
        for zh, ref_tokens, hyp_tokens_, score, exact, unk, repeat, short in rows:
            file.write(f"{score:.2f}\t{' '.join(zh)}\t{' '.join(ref_tokens)}\t{' '.join(hyp_tokens_)}\t{exact}\t{unk}\t{repeat}\t{short}\n")


if __name__ == "__main__":
    main()
