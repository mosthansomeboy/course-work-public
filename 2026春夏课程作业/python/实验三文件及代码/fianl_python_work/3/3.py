import pandas as pd

# 读取订单数据
df_order = pd.read_csv("order.csv")

# (1) 统计价格大于10美元的商品数量
count_gt10 = (df_order["item_price/美元"] > 10).sum()
print(f"1. 价格大于10美元的商品数量：{count_gt10}")

# (2) 按商品价格排序（降序）
df_sorted = df_order.sort_values("item_price/美元", ascending=False)
print("\n2. 按价格降序排序后的数据：")
print(df_sorted)

# (3) 最贵商品的 quantity
max_price = df_order["item_price/美元"].max()
most_expensive = df_order[df_order["item_price/美元"] == max_price]
qty = most_expensive["quantity"].values[0]
print(f"\n3. 最贵商品的数量：{qty}")