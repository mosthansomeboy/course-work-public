import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score
import matplotlib.pyplot as plt

# 1.载入数据
data = np.array([
    [0.294,1.093,5.63,113.6,4510,1036,12.2],
    [0.315,0.971,0.39,95.1,2773,683,0.85],
    [0.123,0.316,5.28,148.5,6934,611,6.49],
    [0.179,0.527,0.39,111,4458,632,0.92],
    [0.081,0.212,72.04,217.8,12240,791,80.3],
    [0.082,0.211,43.78,179.6,8973,636,48.1],
    [0.075,0.181,65.15,194.7,1068,634,80.1],
    [0.293,0.666,5.35,94.9,3679,771,7.8],
    [0.167,0.414,2.9,94.8,4231,574,1.17]
])
# 标准化（Kmeans必须标准化消除量纲）
scaler = StandardScaler()
X_scaled = scaler.fit_transform(data)

# (1)肘部法则：簇内平方和SSE
sse = []
k_range = range(2,7)
for k in k_range:
    km = KMeans(n_clusters=k, random_state=0)
    km.fit(X_scaled)
    sse.append(km.inertia_)

# (2)轮廓系数
sil_score = []
for k in k_range:
    km = KMeans(n_clusters=k, random_state=0)
    pred = km.fit_predict(X_scaled)
    score = silhouette_score(X_scaled, pred)
    sil_score.append(score)

# 绘图
fig,(ax1,ax2)=plt.subplots(1,2,figsize=(12,5))
# 左图：肘部
ax1.plot(k_range, sse, 'o-')
ax1.set_xlabel('K值')
ax1.set_ylabel('SSE(簇内离差平方和)')
ax1.set_title('肘部法则确定最优K')
# 右图：轮廓系数
ax2.plot(k_range, sil_score, 'o-',c='red')
ax2.set_xlabel('K值')
ax2.set_ylabel('轮廓系数')
ax2.set_title('轮廓系数确定最优K')
plt.show()

# 输出各k对应指标
for idx,k in enumerate(k_range):
    print(f'K={k}, SSE={sse[idx]:.2f}, 轮廓系数={sil_score[idx]:.3f}')