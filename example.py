# -*- coding: utf-8 -*-
"""
地图绘制示例 - 展示各种用法
"""
from utils import draw

# 示例 1: 使用默认配置（绿色配色，4级分位数分级）
# draw(column="碳储量（万t)")

# 示例 2: 使用内置配色方案
# draw(column="碳储量（万t)", color_scheme="blues", bins=5)

# 示例 3: 使用等距分级方法
# draw(column="碳储量（万t)", method="equal", bins=6, color_scheme="reds")

# 示例 4: 自定义阈值和标签
# draw(
#     column="碳补偿资金 Mi（万元）",
#     thresholds=[-100000, -50000, 0, 50000, 250000],
#     labels=["重度支付", "轻度支付", "轻度获补", "重度获补"],
#     title="碳补偿资金分布",
#     color_scheme="warm",
# )

# 示例 5: 高亮特定地区
# draw(
#     column="碳储量（万t)",
#     highlight=["西安市", "延安市", "榆林市"],
#     color_scheme="viridis",
#     bins=5,
# )

# 示例 6: 使用本地 GeoJSON 文件
# draw(
#     column="碳储量（万t)",
#     geojson="test_geo.json",
#     output="shaanxi_carbon.png",
#     color_scheme="greens",
# )

# 示例 7: 自定义颜色和阈值（兼容旧API）
draw(
    column="碳补偿资金 Mi（万元）",
    colors=[(238/255, 245/255, 175/255, 1), (232/255, 165/255, 209/255, 1)],
    thresholds=[-100000, 0, 250000],
    labels=["支付区", "获补区"],
    title="碳补偿分布",
    geojson="test_geo.json",  # 使用本地测试数据
)

# 示例 8: 隐藏地区名称标签
# draw(
#     column="碳储量（万t)",
#     show_labels=False,
#     color_scheme="cool",
# )

# 示例 9: 调整图形尺寸和分辨率
# draw(
#     column="碳储量（万t)",
#     figsize=(12, 12),
#     dpi=300,
#     output="high_res_map.png",
# )

print("✓ 示例运行完成！取消注释其他示例以查看更多用法。")