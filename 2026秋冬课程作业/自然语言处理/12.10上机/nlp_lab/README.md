# 实验：预训练模型微调与下游任务

对应《自然语言处理》实验指导书中的两个实验：

| 实验 | 任务 | 模型 / 方法 | 脚本 |
| --- | --- | --- | --- |
| 实验一 | 中文电影评论情感分类（2 分类） | bert-base-chinese 微调；TF-IDF + 逻辑回归基线 | `exp1_bert_sentiment.py`、`exp1_baseline_tfidf.py` |
| 实验二 | 中文长文本摘要 | uer/t5-base-chinese 零样本推理 + 小规模微调 | `exp2_summarization.py` |

## 目录

```
nlp_lab/
├─ prepare_data.py          # 下载并切分数据（ChnSentiCorp、LCSTS 子集）
├─ exp1_bert_sentiment.py   # BERT 微调 + 测试集评估 + 训练曲线
├─ exp1_baseline_tfidf.py   # TF-IDF + LR 基线
├─ exp2_summarization.py    # 零样本摘要 / 微调 / ROUGE / 束宽扫描
├─ requirements.txt
├─ data/                    # 生成的 CSV / JSONL
├─ models/                  # 预训练权重与微调后的 checkpoint
└─ outputs/                 # 指标 JSON、训练曲线、预测样例
```

## 运行顺序

```powershell
python -m pip install -r requirements.txt
python prepare_data.py
python exp1_bert_sentiment.py      # GPU 约 1~2 分钟/epoch
python exp1_baseline_tfidf.py
python exp2_summarization.py
```

国内网络无法直连 huggingface.co，脚本默认设置 `HF_ENDPOINT=https://hf-mirror.com`；
若已有本地权重，把模型目录放到 `models/` 下并修改脚本顶部的 `MODEL_NAME` 为对应路径即可离线运行。

## 关键实现说明

- **学习率**：BERT 微调用 2e-5，带 10% 线性 warmup + 线性衰减，梯度裁剪 1.0；这是避免破坏预训练表示的标准做法。
- **序列长度**：统一 128 token（截断 + padding），覆盖 ChnSentiCorp 绝大多数评论长度。
- **指标**：准确率、macro-F1、weighted-F1、混淆矩阵，每个 epoch 记录验证集指标并按验证 F1 保存最优 checkpoint。
- **中文 ROUGE**：`rouge_score` 默认按空格切词，中文会退化成「整句一个 token」，必须换成 jieba 词级 tokenizer，否则 ROUGE 虚高。
- **摘要前缀**：中文 T5 用 `摘要：` 作为任务前缀（`summarize:` 是英文 T5 的写法，与中文子词语料不匹配）。
- **束搜索**：`num_beams` 越大通常 ROUGE 越高但解码开销线性增加，脚本对 1/3/5 与 32/64 两种生成长度做了扫描。
