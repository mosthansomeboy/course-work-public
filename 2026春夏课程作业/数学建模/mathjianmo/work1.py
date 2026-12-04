import numpy as np
from sklearn.cluster import KMeans
import matplotlib.pyplot as plt

# 构造数据集
X = np.array([[1, 3], [1.5, 3.2], [1.3, 2.8], [3, 1]])
# K均值聚类，k=2
kmeans = KMeans(n_clusters=2, random_state=0)
label = kmeans.fit_predict(X)
centers = kmeans.cluster_centers_

# 输出结果
print("各样本聚类标签：", label)
print("聚类中心：\n", centers)

# 绘图
plt.scatter(X[:,0], X[:,1], c=label, cmap='coolwarm', s=80)
plt.scatter(centers[:,0], centers[:,1], c='black', marker='X', s=200, label='Cluster Center')
plt.xlabel('x1')
plt.ylabel('x2')
plt.legend()
plt.show()