# -*- coding: utf-8 -*-
"""
实验一：Word2Vec 词向量训练（CBOW 与 Skip-gram）
前置：先运行 build_corpus.py 生成 corpus_raw.txt
运行后在本目录生成 corpus_tokenized.txt 与 exp1_result.json
"""
import os, json
import jieba
from gensim.models import Word2Vec

HERE = os.path.dirname(os.path.abspath(__file__))
corpus_path = os.path.join(HERE, "corpus_raw.txt")

STOPWORDS = set("""的 了 和 与 及 在 是 让 有 把 被 为 对 从 以 通过 让 把 及 ， 。 、 ！ ？ ； ： “ ” （ ） 一 二 三 个 种 主要 成为 重要 其""".split())

# 1. 读取语料并分词（过滤标点与停用词）
with open(corpus_path, "r", encoding="utf-8") as f:
    raw_docs = [line.strip() for line in f if line.strip()]

tokenized = []
for doc in raw_docs:
    tokens = [w for w in jieba.lcut(doc) if w.strip() and w not in STOPWORDS]
    tokenized.append(tokens)

with open(os.path.join(HERE, "corpus_tokenized.txt"), "w", encoding="utf-8") as f:
    for toks in tokenized:
        f.write(" ".join(toks) + "\n")

# 2. 训练 CBOW 与 Skip-gram
cbow = Word2Vec(sentences=tokenized, vector_size=100, window=5,
                min_count=1, sg=0, epochs=50, seed=42)
skip = Word2Vec(sentences=tokenized, vector_size=100, window=5,
                min_count=1, sg=1, epochs=50, seed=42)

result = {"vocab_size": len(cbow.wv.key_to_index)}
result["tokenized_sample"] = [" ".join(t) for t in tokenized[:3]]

probe_words = ["计算机", "人工智能", "网络", "体育", "电影", "教育"]
result["vec_dim"] = cbow.wv["计算机"].shape[0]

similar = {}
for w in probe_words:
    if w in cbow.wv.key_to_index:
        similar[w] = {"cbow": [x[0] for x in cbow.wv.most_similar(w, topn=5)],
                      "skipgram": [x[0] for x in skip.wv.most_similar(w, topn=5)]}
    else:
        similar[w] = "词不在词表"
result["similar"] = similar

def safe_sim(model, a, b):
    if a in model.wv.key_to_index and b in model.wv.key_to_index:
        return float(model.wv.similarity(a, b))
    return None

sim_cbow = safe_sim(cbow, "计算机", "人工智能")
sim_skip = safe_sim(skip, "计算机", "人工智能")
sim_unrel_cbow = safe_sim(cbow, "计算机", "体育")
sim_food_cbow = safe_sim(cbow, "计算机", "电影")
result["cbow_sim_computer_ai"] = sim_cbow
result["skip_sim_computer_ai"] = sim_skip
result["cbow_sim_computer_sports"] = sim_unrel_cbow
result["cbow_sim_computer_movie"] = sim_food_cbow

with open(os.path.join(HERE, "exp1_result.json"), "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print("=== 实验一 Word2Vec（过滤停用词后） ===")
print("词典大小:", result["vocab_size"])
print("词向量维度:", result["vec_dim"])
print("分词样例:", result["tokenized_sample"])
print("\nCBOW 相似词:")
for w, v in similar.items():
    if isinstance(v, dict):
        print(f"  {w}: {v['cbow']}")
print("\nSkip-gram 相似词:")
for w, v in similar.items():
    if isinstance(v, dict):
        print(f"  {w}: {v['skipgram']}")
print("\n'计算机'与'人工智能'相似度 CBOW=%s Skip-gram=%s" % (sim_cbow, sim_skip))
print("'计算机'与'体育'相似度 CBOW=%s" % sim_unrel_cbow)
print("'计算机'与'电影'相似度 CBOW=%s" % sim_food_cbow)
