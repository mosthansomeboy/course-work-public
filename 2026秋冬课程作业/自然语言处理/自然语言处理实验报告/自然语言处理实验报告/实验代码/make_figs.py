# -*- coding: utf-8 -*-
"""
生成实验关键结果可视化图（可选，供报告配图 + 弹出可视化窗口）
前置：先运行 build_corpus.py 生成 corpus_raw.txt
运行后：
  - 在本目录生成 fig1_wordvec_pca.png / fig2_tfidf.png / fig3_cosine.png（与报告配图完全一致）
  - 最后弹出可视化窗口展示三张图（关闭窗口后脚本结束）
"""
import os, math
import matplotlib
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np
import jieba
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))

# 中文字体
for f in font_manager.fontManager.ttflist:
    if "simhei" in f.name.lower() or "SimHei" in f.name or "microsoft yahei" in f.name.lower() or "Microsoft YaHei" in f.name:
        plt.rcParams["font.sans-serif"] = [f.name]
        break
plt.rcParams["axes.unicode_minus"] = False

# ============ 图1数据：语料分词 + Skip-gram 训练 ============
from gensim.models import Word2Vec
STOPWORDS = set("""的 了 和 与 及 在 是 让 有 把 被 为 对 从 以 通过 ， 。 、 ！ ？ ； ： “ ” （ ） 一 二 三 个 种 主要 成为 重要 其""".split())

def tokenize(text):
    return [w for w in jieba.lcut(text) if w.strip() and w not in STOPWORDS]

with open(os.path.join(HERE, "corpus_raw.txt"), "r", encoding="utf-8") as f:
    raw = [l.strip() for l in f if l.strip()]
tok = [tokenize(d) for d in raw]

skip = Word2Vec(sentences=tok, vector_size=100, window=5, min_count=1, sg=1, epochs=50, seed=42)

words1 = ["计算机", "人工智能", "机器学习", "神经网络", "自然语言", "深度学习", "算法",
          "网络安全", "防火墙", "大数据", "云计算", "搜索引擎", "足球", "篮球",
          "运动员", "比赛", "音乐", "电影", "教育", "经济"]
words1 = [w for w in words1 if w in skip.wv.key_to_index]
vecs1 = np.array([skip.wv[w] for w in words1])
from numpy.linalg import svd
X1 = vecs1 - vecs1.mean(axis=0)
U1, S1, Vt1 = svd(X1)
proj1 = X1 @ Vt1[:2, :].T

# ============ 图2/图3数据：5 篇文档的 TF-IDF 与余弦相似度 ============
docs = [
    "足球和篮球是世界上最受欢迎的球类运动，运动员在赛场上激烈竞争，教练制定战术，观众通过电视转播观看比赛。",
    "篮球比赛非常激烈，运动员们奔跑在球场上，教练布置战术，观众在球场边欢呼，体育比赛充满激情。",
    "电影结合画面、音乐与故事带给观众艺术享受，导演负责统筹拍摄，演员塑造角色，编剧撰写剧本。",
    "计算机科学是研究计算机的学科，编程需要掌握算法与数据结构，人工智能让计算机理解人类语言。",
    "市场通过供求关系配置资源，企业生产商品满足需求，银行提供储蓄和贷款服务，经济持续发展。",
]
doc_names = ["体育新闻A", "体育新闻B", "电影评论", "计算机科技", "经济市场"]
STOP2 = set("""的 了 和 与 及 在 是 让 有 把 被 为 对 从 以 通过 ， 。 、 ！ ？ ； ： “ ” （ ） 一 二 三 个 种 主要 成为 重要 其""".split())
def tok2(text):
    return [w for w in jieba.lcut(text) if w.strip() and len(w) > 1 and w not in STOP2]

td = [tok2(d) for d in docs]
N = len(td)
vocab = sorted(set(w for d in td for w in d))
def df(w): return sum(1 for d in td if w in d)
def tfidf_manual(w, doc):
    c = Counter(doc)
    return (c[w] / len(doc)) * (math.log(N / (1 + df(w))) + 1)
def cosvec(doc):
    total = len(doc); c = Counter(doc); v = {}
    for w in set(doc):
        v[w] = (c[w]/total) * (math.log(N/(1+df(w)))+1)
    return v
vs = [cosvec(d) for d in td]
def cos(a, b):
    dot = sum(a.get(w,0)*b.get(w,0) for w in set(a)|set(b))
    na = math.sqrt(sum(x*x for x in a.values())); nb = math.sqrt(sum(x*x for x in b.values()))
    return 0.0 if na==0 or nb==0 else dot/(na*nb)
sim = [[cos(vs[i], vs[j]) for j in range(5)] for i in range(5)]

# ============ 绘制函数 ============
def make_fig1():
    fig, ax = plt.subplots(figsize=(7.5, 6))
    ax.scatter(proj1[:, 0], proj1[:, 1], s=40, color="#4472C4")
    for i, w in enumerate(words1):
        ax.annotate(w, (proj1[i, 0], proj1[i, 1]), fontsize=9, xytext=(4, 4), textcoords="offset points")
    ax.set_title("Skip-gram 词向量 PCA 降维可视化")
    ax.set_xlabel("主成分1")
    ax.set_ylabel("主成分2")
    ax.grid(alpha=0.3)
    plt.tight_layout()
    return fig

def make_fig2():
    fig, axes = plt.subplots(2, 3, figsize=(11, 7))
    for i in range(5):
        ax = axes.flatten()[i]
        scores = {w: tfidf_manual(w, td[i]) for w in vocab}
        top = sorted(scores.items(), key=lambda x: -x[1])[:5]
        labels = [x[0] for x in top][::-1]
        vals = [x[1] for x in top][::-1]
        ax.barh(labels, vals, color="#4472C4")
        ax.set_title(doc_names[i])
        ax.set_xlabel("TF-IDF 值")
    axes.flatten()[5].axis("off")
    fig.suptitle("各文档 TF-IDF 权重最高的 5 个词（手写实现）")
    plt.tight_layout()
    return fig

def make_fig3():
    fig, ax = plt.subplots(figsize=(6.5, 5.5))
    im = ax.imshow(np.array(sim), cmap="YlGnBu", vmin=0, vmax=1)
    ax.set_xticks(range(5)); ax.set_yticks(range(5))
    ax.set_xticklabels(doc_names, rotation=45, ha="right")
    ax.set_yticklabels(doc_names)
    for i in range(5):
        for j in range(5):
            ax.text(j, i, f"{sim[i][j]:.2f}", ha="center", va="center", color="black", fontsize=9)
    ax.set_title("文本余弦相似度矩阵")
    fig.colorbar(im, ax=ax)
    plt.tight_layout()
    return fig

# ============ 保存独立图片（与报告一致） ============
f1 = make_fig1(); f1.savefig(os.path.join(HERE, "fig1_wordvec_pca.png"), dpi=150); plt.close(f1)
print("fig1_wordvec_pca.png 已保存")
f2 = make_fig2(); f2.savefig(os.path.join(HERE, "fig2_tfidf.png"), dpi=150); plt.close(f2)
print("fig2_tfidf.png 已保存")
f3 = make_fig3(); f3.savefig(os.path.join(HERE, "fig3_cosine.png"), dpi=150); plt.close(f3)
print("fig3_cosine.png 已保存")

# ============ 弹出组合可视化窗口 ============
print("\n正在弹出可视化窗口…（关闭窗口后脚本结束）")
fig_all, axes_all = plt.subplots(1, 3, figsize=(18, 6))
# 重新绘制三个子图
def draw_fig1_on(ax):
    ax.scatter(proj1[:, 0], proj1[:, 1], s=25, color="#4472C4")
    for i, w in enumerate(words1):
        ax.annotate(w, (proj1[i, 0], proj1[i, 1]), fontsize=8, xytext=(3, 3), textcoords="offset points")
    ax.set_title("图1  Skip-gram 词向量 PCA 降维可视化")
    ax.set_xlabel("主成分1"); ax.set_ylabel("主成分2"); ax.grid(alpha=0.3)

def draw_fig2_on(ax):
    # 组合窗口里简化为 5 个文档的 Top1 主题词对比
    tops = []
    for i in range(5):
        scores = {w: tfidf_manual(w, td[i]) for w in vocab}
        w, v = max(scores.items(), key=lambda x: x[1])
        tops.append((doc_names[i], w, v))
    names = [t[0] for t in tops]; ws = [t[1] for t in tops]; vals = [t[2] for t in tops]
    ax.bar(range(5), vals, color="#4472C4")
    ax.set_xticks(range(5))
    ax.set_xticklabels([f"{n}\n({w})" for n, w in zip(names, ws)], fontsize=8)
    ax.set_title("图2  各文档 TF-IDF 最高主题词")
    ax.set_ylabel("TF-IDF 值")

def draw_fig3_on(ax):
    im = ax.imshow(np.array(sim), cmap="YlGnBu", vmin=0, vmax=1)
    ax.set_xticks(range(5)); ax.set_yticks(range(5))
    ax.set_xticklabels(doc_names, rotation=45, ha="right", fontsize=8)
    ax.set_yticklabels(doc_names, fontsize=8)
    for i in range(5):
        for j in range(5):
            ax.text(j, i, f"{sim[i][j]:.2f}", ha="center", va="center", color="black", fontsize=8)
    ax.set_title("图3  文本余弦相似度矩阵")
    fig_all.colorbar(im, ax=ax)

draw_fig1_on(axes_all[0])
draw_fig2_on(axes_all[1])
draw_fig3_on(axes_all[2])
fig_all.suptitle("《文本向量化与词向量训练》实验关键结果总览")
plt.tight_layout(rect=[0, 0, 1, 0.95])
plt.show()
print("可视化窗口已关闭，脚本结束")
