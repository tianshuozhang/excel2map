# -*- coding: utf-8 -*-
import requests
import geopandas as gpd
import matplotlib.pyplot as plt
import pandas as pd
import matplotlib.colors as mcolors
from matplotlib.colors import ListedColormap
import matplotlib.patches as mpatches
def draw(column,thresholds = [0,100, 200, 300,400],colors = [(0.8, 1, 0.8, 1), (0.6, 1, 0.6, 1), (0.4, 1, 0.4, 1), (0, 1, 0, 1)],
         file="1.xlsx",ouput=None,labels=None,title=None,
         url = 'https://geo.datav.aliyun.com/areas_v3/bound/geojson?code=610000_full'): 
    if title is None:
        title =column
    if ouput is None:
        ouput = column
    
    # 获取GeoJSON数据
    
    response = requests.get(url)
    data = response.json()
    plt.rcParams['font.sans-serif'] = ['SimHei']  # 设置字体为黑体，该字体支持中文
    plt.rcParams['axes.unicode_minus'] = False    # 正确显示负号
    # 使用GeoJSON数据创建GeoDataFrame
    gdf = gpd.GeoDataFrame.from_features(data, crs='EPSG:4326')

    dataframe = pd.read_excel(file)

    # 合并地理数据框和DataFrame
    gdf_merged = gdf.merge(dataframe, how='left', left_on='name', right_on='name')

    # 根据'碳储量（万t)'排序
    gdf_sorted = gdf_merged.sort_values(by=column, ascending=False)

    # 根据阈值和颜色生成离散的颜色映射
    
    cmap = ListedColormap(colors)

    # 使用pd.cut将'碳储量（万t)'分为四个级别，并为每个级别赋予颜色
    gdf_sorted["class"] = pd.cut(gdf_sorted[column], bins= thresholds , labels=range(len(colors)))

    # 创建图形和轴对象
    fig, ax = plt.subplots(1, 1, figsize=(10, 10))
    legend_handles = []
    
    for t in range(len(thresholds) - 1):
        if labels is None:
            label = "{:.0f}-{:.0f}".format(thresholds[t], thresholds[t+1])  # 根据需要格式化阈值
        else:
            label = labels[t]
        legend_handles.append(mpatches.Patch(color=colors[t], label=label))

    # 绘制地图
    gdf_sorted.plot(ax=ax, column="class", cmap=cmap, legend=False, categorical=True)
    # 绘制图层
    ax.legend(handles=legend_handles, bbox_to_anchor=(1, 1), loc='upper left', title=title)

    # 设置图例标题
    ax.axis('off')  # 这行代码会关闭图像的轴

    for idx, row in gdf_sorted.iterrows():
        ax.text(
                s=row['name'] ,  # 这里将城市名称和碳储量类别作为文本
                x=row.geometry.centroid.x, 
                y=row.geometry.centroid.y,
                horizontalalignment='center',
                fontsize='small', 
                color='black'
            )
    # 注意，这里假设legend=True能够生成图例，某些情况下您可能需要额外处理或者自行添加自定义图例
    fig.subplots_adjust(left=0, bottom=0, right=1, top=1)
    # 显示图形
    plt.tight_layout()
    plt.savefig(ouput,bbox_inches='tight', pad_inches=0)
    plt.show()
    