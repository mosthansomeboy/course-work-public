# 中文序列标注任务实战 —— 代码说明

《自然语言处理》11.5 上机实验代码。三个实验共用一套语料解析与评价工具，按顺序运行即可复现报告中的全部指标。

## 1. 环境要求

Python 3.10 及以上，依赖如下（建议用独立虚拟环境）：

```bash
pip install numpy==2.2.6 scikit-learn==1.7.2 sklearn-crfsuite==0.5.0 jieba==0.42.1 matplotlib==3.10.9
```

`sklearn-crfsuite 0.5.0` 会自动安装 `python-crfsuite 0.9.12`（CRF 的 C 扩展）。生成报告另需 `python-docx`：

```bash
pip install python-docx==1.2.0
```

## 2. 运行顺序

```bash
python exp1_preprocess.py      # 语料解析 + 统计 + 划分，约 30 秒
python exp2_cws_pos.py         # 分词 / 消融 / jieba 对比 / 词性标注，约 7 分钟
python exp3_ner.py             # 字级 BIO CRF 命名实体识别，约 6 分钟
python make_figures.py         # 生成报告用图（依赖 exp2/exp3 的结果）
python build_report.py         # 生成 Word 实验报告
```

`exp1` 必须先跑，它会写出 `data/train.jsonl` 与 `data/test.jsonl`，后面两个实验直接读取。

## 3. 语料位置

程序默认读取 `../data/pfr_raw/199801/199801.txt`（人民日报标注语料，UTF-8）。如需换月份，改 `exp1_preprocess.py` 里的 `CORPUS_PATH` 即可；换语料后所有统计与指标都会随之变化。

## 4. 目录与文件

| 文件 | 作用 |
|---|---|
| `pfr_utils.py` | 语料解析（含复合专名括号处理）、BMES/BIO 标签转换、标签解码、分词与 NER 评价、CRF 模型路径处理 |
| `exp1_preprocess.py` | 实验一：解析清洗、规模/词表/词性/实体统计、8:2 划分、一致性检查 |
| `exp2_cws_pos.py` | 实验二：字级 CRF 分词、特征消融、jieba 对比、词级 CRF 词性标注、错误抽样 |
| `exp3_ner.py` | 实验三：字级 BIO CRF 实体识别、实体级评价、错误分类与案例抽取 |
| `make_figures.py` | 报告图 1（流程）、图 2（指标对比）、图 3（错误分布） |
| `build_report.py` | 读取三个 JSON 结果，生成 `实验报告_中文序列标注任务实战.docx` |

输出全部写到 `../output/`：`exp1_stats.json`、`exp1_summary.txt`、`exp2_metrics.json`、`exp2_errors.txt`、`exp3_metrics.json`、`exp3_errors.txt` 以及三张图。

## 5. 两个已知的坑

1. **模型路径必须是纯 ASCII**。python-crfsuite 的 C 层用 `fopen` 打开模型路径，含中文时训练看似成功、模型文件却是 0 字节，预测时报 `ValueError: Invalid model file`。`pfr_utils.ascii_model_dir()` 会依次尝试 `%PUBLIC%\pfr_crf_models`、`C:\pfr_crf_models` 和 ASCII 临时目录，训练结束后自动删除模型文件。工程目录含中文时这是必踩的坑。
2. **CRF 训练较慢**。分词模型在 89 万词次训练集上约 200 秒，NER 约 300 秒，属正常范围；调小 `max_iterations` 可以更快但指标会下降。

## 6. 指标口径

- 分词：按句做序列对齐后统计完全相同的词，精确率 = 匹配词数/预测词数，召回率 = 匹配词数/金标准词数。
- 词性：逐词准确率，另给各词性 P/R/F1。
- NER：实体级匹配，起止位置与类别同时对才算正确；同句重复实体按多重集配对，不用集合去重（否则会低估正确数）。
