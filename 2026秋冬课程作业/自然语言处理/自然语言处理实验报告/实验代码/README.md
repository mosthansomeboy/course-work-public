# 实验代码运行说明（PyCharm）

本目录包含《文本向量化与词向量训练》实验的 5 个脚本，全部可直接运行，输出与实验报告中的结果一致。

## 文件说明

| 文件 | 作用 | 运行顺序 |
|---|---|---|
| `build_corpus.py` | 生成语料 `corpus_raw.txt`（19 篇中文短文） | 第 1 步 |
| `exp1_word2vec.py` | 实验一：Word2Vec 词向量训练（CBOW + Skip-gram） | 第 2 步 |
| `exp2_tfidf.py` | 实验二：TF-IDF 手写实现 vs scikit-learn | 第 3 步 |
| `exp3_cosine.py` | 实验三：TF-IDF 向量 + 余弦相似度 | 第 4 步 |
| `make_figs.py` | 生成报告配图（图1 PCA、图2 TF-IDF、图3 相似度热力图） | 可选 |

运行后会在本目录生成：
- `corpus_tokenized.txt`、`exp1_result.json`、`exp2_result.json`、`exp3_result.json`
- 可选：`fig1_wordvec_pca.png`、`fig2_tfidf.png`、`fig3_cosine.png`

## PyCharm 操作步骤

1. **打开项目**：PyCharm → File → Open → 选择本目录 `实验代码`（或整个 `自然语言处理实验报告` 文件夹）。
2. **配置解释器**：File → Settings → Project → Python Interpreter → 点齿轮 → Add → 选择 **Existing**，路径填：
   ```
   D:\anaconda\envs\py310\python.exe
   ```
   （该环境已装好 numpy / jieba / gensim / scikit-learn / matplotlib，无需再安装。）
   - 如果 PyCharm 找不到该路径，可直接点 Add Interpreter → 浏览选择上面这个 python.exe。
3. **运行**：按顺序打开各脚本，点击编辑器右上角的绿色 ▶ 运行按钮（Run），或右键 → Run。
   - `exp1_word2vec.py` 依赖 `corpus_raw.txt`，务必先运行 `build_corpus.py`；若直接运行报「找不到文件」，先跑第 1 步。
4. **截图**：运行结果打印在 PyCharm 下方的 Run 窗口中，直接截取窗口即可；生成的图片文件可在项目文件树中双击打开后截图。

## 输出对照（应与实验报告一致）

- 实验一：词典大小 331、词向量维度 100；CBOW 与 Skip-gram 的相似词列表；
  「计算机」与「人工智能」相似度 CBOW≈0.4621、Skip-gram≈0.9966。
- 实验二：文档数 N=5、词表 73；两种实现各文档 TF-IDF Top5 词及 IDF 示例值。
- 实验三：5×5 余弦相似度矩阵；体育新闻A-B≈0.2162，体育A-计算机科技≈0.0000。

## 常见说明

- jieba 首次运行时控制台会有 `Building prefix dict ...` 提示，属正常现象。
- 「体育」一词因分词/停用词原因不在词表中，查询相似度显示 None 属预期（报告已注明）。
- 若你想换用自己的真实语料：编辑 `build_corpus.py` 中 `docs` 列表，重新运行即可，后续脚本结果会自动更新。
