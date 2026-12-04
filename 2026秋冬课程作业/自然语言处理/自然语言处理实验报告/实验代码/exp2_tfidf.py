# -*- coding: utf-8 -*-
"""
实验二：TF-IDF 模型实现（手写 vs scikit-learn）
运行后在本目录生成 exp2_result.json
"""
import os, json, math
import jieba
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))

# 文档集：文档0、1为语义相近的体育类，文档2为文化类，文档3为计算机类，文档4为经济类
docs = [
    "足球和篮球是世界上最受欢迎的球类运动，运动员在赛场上激烈竞争，教练制定战术，观众通过电视转播观看比赛。",
    "篮球比赛非常激烈，运动员们奔跑在球场上，教练布置战术，观众在球场边欢呼，体育比赛充满激情。",
    "电影结合画面、音乐与故事带给观众艺术享受，导演负责统筹拍摄，演员塑造角色，编剧撰写剧本。",
    "计算机科学是研究计算机的学科，编程需要掌握算法与数据结构，人工智能让计算机理解人类语言。",
    "市场通过供求关系配置资源，企业生产商品满足需求，银行提供储蓄和贷款服务，经济持续发展。",
]

STOPWORDS = set("""的 了 和 与 及 在 是 让 有 把 被 为 对 从 以 ， 。 、 ！ ？ ； ： “ ” （ ） 一 二 三 个 种 主要 成为 重要 其 通过""".split())

def tokenize(text):
    return [w for w in jieba.lcut(text) if w.strip() and len(w) > 1 and w not in STOPWORDS]

tok_docs = [tokenize(d) for d in docs]
vocab = sorted(set(w for d in tok_docs for w in d))
N = len(tok_docs)

# ---------- 手写实现 ----------
def df(word):
    return sum(1 for d in tok_docs if word in d)

def tf(word, doc):
    c = Counter(doc)
    return c[word] / len(doc)

def idf(word):
    # 指导书公式：IDF = ln(N / (1 + df)) + 1
    return math.log(N / (1 + df(word))) + 1

def tfidf_manual(word, doc):
    return tf(word, doc) * idf(word)

# 生成手写 TF-IDF 矩阵（词→文档）
manual_matrix = {}
for w in vocab:
    manual_matrix[w] = {i: tfidf_manual(w, tok_docs[i]) for i in range(N) if tfidf_manual(w, tok_docs[i]) > 0}

# 打印每篇文档中 TF-IDF 最高的词
manual_top = {}
for i in range(N):
    scores = {w: tfidf_manual(w, tok_docs[i]) for w in vocab}
    top = sorted(scores.items(), key=lambda x: -x[1])[:5]
    manual_top[i] = [(w, round(v, 4)) for w, v in top]

# ---------- scikit-learn 实现 ----------
from sklearn.feature_extraction.text import TfidfVectorizer
vec = TfidfVectorizer(tokenizer=lambda t: [w for w in jieba.lcut(t) if w.strip() and len(w) > 1 and w not in STOPWORDS],
                      token_pattern=None)
sk_matrix = vec.fit_transform(docs).toarray()
sk_features = vec.get_feature_names_out()

# sklearn 每篇文档最高的词
sk_top = {}
for i in range(N):
    row = sk_matrix[i]
    idx = row.argsort()[::-1][:5]
    sk_top[i] = [(sk_features[j], round(row[j], 4)) for j in idx]

result = {
    "N_docs": N,
    "vocab_size": len(vocab),
    "manual_top": manual_top,
    "sklearn_top": sk_top,
    "sklearn_matrix_shape": list(sk_matrix.shape),
}
# 手写与 sklearn 对同一词/文档的比较
probe = []
for w in ["体育", "足球", "篮球", "经济", "算法"]:
    if w in vocab:
        entry = {"word": w}
        entry["manual_idf"] = round(idf(w), 4)
        entry["sklearn_idf_approx_note"] = "sklearn使用smooth_idf且L2归一化，见下方解释"
        probe.append(entry)
result["idf_probe"] = probe

with open(os.path.join(HERE, "exp2_result.json"), "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print("=== 实验二 TF-IDF ===")
print("文档数 N =", N, " 词表大小 =", len(vocab))
print("\n手写实现 各文档 TF-IDF 最高的词:")
for i in range(N):
    print(f"  文档{i}: {manual_top[i]}")
print("\nscikit-learn 各文档 TF-IDF 最高的词:")
for i in range(N):
    print(f"  文档{i}: {sk_top[i]}")
print("\n手写 IDF 示例:")
for p in probe:
    print(f"  {p['word']}: IDF={p['manual_idf']}")
