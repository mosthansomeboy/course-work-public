# -*- coding: utf-8 -*-
"""
实验三：基于 TF-IDF + 余弦相似度的文本相似度计算
运行后在本目录生成 exp3_result.json
"""
import os, json, math
import jieba
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))

docs = [
    "足球和篮球是世界上最受欢迎的球类运动，运动员在赛场上激烈竞争，教练制定战术，观众通过电视转播观看比赛。",
    "篮球比赛非常激烈，运动员们奔跑在球场上，教练布置战术，观众在球场边欢呼，体育比赛充满激情。",
    "电影结合画面、音乐与故事带给观众艺术享受，导演负责统筹拍摄，演员塑造角色，编剧撰写剧本。",
    "计算机科学是研究计算机的学科，编程需要掌握算法与数据结构，人工智能让计算机理解人类语言。",
    "市场通过供求关系配置资源，企业生产商品满足需求，银行提供储蓄和贷款服务，经济持续发展。",
]
doc_names = ["体育新闻A", "体育新闻B", "电影评论", "计算机科技", "经济市场"]

STOPWORDS = set("""的 了 和 与 及 在 是 让 有 把 被 为 对 从 以 ， 。 、 ！ ？ ； ： “ ” （ ） 一 二 三 个 种 主要 成为 重要 其 通过""".split())

def tokenize(text):
    return [w for w in jieba.lcut(text) if w.strip() and len(w) > 1 and w not in STOPWORDS]

tok_docs = [tokenize(d) for d in docs]
vocab = sorted(set(w for d in tok_docs for w in d))
N = len(tok_docs)

def df(word):
    return sum(1 for d in tok_docs if word in d)

def tfidf_vec(doc):
    total = len(doc)
    c = Counter(doc)
    v = {}
    for w in set(doc):
        idf_w = math.log(N / (1 + df(w))) + 1
        v[w] = (c[w] / total) * idf_w
    return v

vecs = [tfidf_vec(d) for d in tok_docs]

def cosine(a, b):
    dot = sum(a.get(w, 0) * b.get(w, 0) for w in set(a) | set(b))
    na = math.sqrt(sum(x * x for x in a.values()))
    nb = math.sqrt(sum(x * x for x in b.values()))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)

sim_matrix = [[cosine(vecs[i], vecs[j]) for j in range(N)] for i in range(N)]

result = {
    "doc_names": doc_names,
    "sim_matrix": [[round(x, 4) for x in row] for row in sim_matrix],
    "sim_doc0_doc1": round(sim_matrix[0][1], 4),
    "sim_doc0_doc3": round(sim_matrix[0][3], 4),
}

with open(os.path.join(HERE, "exp3_result.json"), "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print("=== 实验三 余弦相似度 ===")
print("文档: ", doc_names)
print("\n余弦相似度矩阵:")
print("            " + "  ".join(f"{n[:4]}" for n in doc_names))
for i in range(N):
    print(f"{doc_names[i][:4]:<10}" + "  ".join(f"{v:.3f}" for v in sim_matrix[i]))
print("\n文档0(体育新闻A) 与 文档1(体育新闻B) 相似度 = %.4f" % sim_matrix[0][1])
print("文档0(体育新闻A) 与 文档3(计算机科技) 相似度 = %.4f" % sim_matrix[0][3])
