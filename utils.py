# -*- coding: utf-8 -*-
"""
地图绘制工具 - 支持分级设色地图、CLI 命令行、多种数据格式
"""
import argparse
import json
import sys
from pathlib import Path
from typing import List, Tuple, Optional, Union

import requests
import geopandas as gpd
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from matplotlib.colors import ListedColormap
import matplotlib.patches as mpatches


# 内置配色方案
PRESET_COLORS = {
    "greens": [(0.8, 1, 0.8, 1), (0.6, 1, 0.6, 1), (0.4, 1, 0.4, 1), (0, 1, 0, 1)],
    "blues": [(0.8, 0.9, 1, 1), (0.6, 0.8, 1, 1), (0.4, 0.7, 1, 1), (0, 0.5, 1, 1)],
    "reds": [(1, 0.9, 0.9, 1), (1, 0.7, 0.7, 1), (1, 0.5, 0.5, 1), (1, 0.2, 0.2, 1)],
    "grays": [(0.5, 0.5, 0.5, 0.25), (0.5, 0.5, 0.5, 0.5), (0.5, 0.5, 0.5, 0.75), (0.5, 0.5, 0.5, 1)],
    "warm": [(255/255, 245/255, 157/255, 1), (255/255, 202/255, 40/255, 1), (255/255, 152/255, 0/255, 1), (255/255, 87/255, 34/255, 1)],
    "cool": [(224/255, 247/255, 250/255, 1), (128/255, 222/255, 234/255, 1), (38/255, 198/255, 218/255, 1), (0/255, 151/255, 167/255, 1)],
    "viridis": [(68/255, 1/255, 84/255, 1), (59/255, 82/255, 139/255, 1), (33/255, 145/255, 140/255, 1), (94/255, 201/255, 98/255, 1)],
}


def load_data(file_path: str, sheet_name: Optional[str] = None) -> pd.DataFrame:
    """加载数据文件，支持 xlsx, csv, json 格式"""
    path = Path(file_path)
    suffix = path.suffix.lower()

    if suffix == ".xlsx":
        return pd.read_excel(file_path, sheet_name=sheet_name) if sheet_name else pd.read_excel(file_path)
    elif suffix == ".csv":
        return pd.read_csv(file_path, encoding="utf-8-sig")
    elif suffix == ".json":
        return pd.read_json(file_path)
    else:
        raise ValueError(f"不支持的文件格式: {suffix}，请使用 .xlsx, .csv 或 .json")


def auto_thresholds(data: pd.Series, bins: int = 4, method: str = "quantile") -> List[float]:
    """自动生成分级阈值

    Args:
        data: 数据列
        bins: 分级数量
        method: 分级方法 - "quantile" (分位数), "equal" (等距), "natural" (自然断裂)
    """
    if method == "quantile":
        quantiles = np.linspace(0, 100, bins + 1)
        thresholds = [data.quantile(q / 100) for q in quantiles]
    elif method == "equal":
        min_val, max_val = data.min(), data.max()
        thresholds = np.linspace(min_val, max_val, bins + 1).tolist()
    elif method == "natural":
        # 简化的自然断裂：使用 k-means 聚类思想
        from scipy.stats import gaussian_kde
        try:
            kde = gaussian_kde(data.dropna())
            x = np.linspace(data.min(), data.max(), 1000)
            density = kde(x)
            # 找密度峰值之间的谷值
            peaks = []
            for i in range(1, len(density) - 1):
                if density[i] < density[i-1] and density[i] < density[i+1]:
                    peaks.append(i)
            if len(peaks) >= bins - 1:
                thresholds = [data.min()] + [x[p] for p in peaks[:bins-1]] + [data.max()]
            else:
                thresholds = np.linspace(data.min(), data.max(), bins + 1).tolist()
        except:
            thresholds = np.linspace(data.min(), data.max(), bins + 1).tolist()
    else:
        raise ValueError(f"不支持的分级方法: {method}")

    # 确保阈值单调递增
    thresholds = sorted(set(thresholds))
    if len(thresholds) < bins + 1:
        thresholds = np.linspace(data.min(), data.max(), bins + 1).tolist()

    return thresholds


def draw(
    column: str,
    thresholds: Optional[List[float]] = None,
    colors: Optional[List[Tuple[float, float, float, float]]] = None,
    file: str = "1.xlsx",
    output: Optional[str] = None,
    labels: Optional[List[str]] = None,
    title: Optional[str] = None,
    url: str = "https://geo.datav.aliyun.com/areas_v3/bound/geojson?code=610000_full",
    geojson: Optional[str] = None,
    color_scheme: str = "greens",
    bins: int = 4,
    method: str = "quantile",
    show_labels: bool = True,
    figsize: Tuple[int, int] = (10, 10),
    dpi: int = 150,
    highlight: Optional[List[str]] = None,
):
    """绘制分级设色地图

    Args:
        column: Excel/CSV/JSON 中要展示的列名
        thresholds: 自定义分级阈值列表（可选，若不提供则自动生成分级）
        colors: 自定义颜色列表 [(r,g,b,a), ...]（可选，若不提供则使用 color_scheme）
        file: 数据文件路径，支持 xlsx/csv/json
        output: 输出图片路径（默认使用 column 作为文件名）
        labels: 图例标签列表（可选）
        title: 地图标题（默认使用 column）
        url: GeoJSON API URL（默认陕西省）
        geojson: 本地 GeoJSON 文件路径（与 url 二选一）
        color_scheme: 内置配色方案名称 ("greens", "blues", "reds", "grays", "warm", "cool", "viridis")
        bins: 自动分级的数量（默认 4）
        method: 自动分级方法 - "quantile" (分位数), "equal" (等距), "natural" (自然断裂)
        show_labels: 是否在地图上显示地区名称（默认 True）
        figsize: 图形尺寸 (宽, 高)
        dpi: 输出图片分辨率（默认 150）
        highlight: 需要高亮显示的省份/城市名称列表（可选）
    """
    if title is None:
        title = column
    if output is None:
        output = f"{column}.png"

    # 加载地理数据
    if geojson:
        with open(geojson, "r", encoding="utf-8") as f:
            data = json.load(f)
    else:
        response = requests.get(url)
        data = response.json()

    # 设置中文字体 - 按优先级尝试多种字体
    font_candidates = ["SimHei", "Microsoft YaHei", "WenQuanYi Zen Hei", "Noto Sans CJK SC",
                       "Source Han Sans SC", "Arial Unicode MS", "DejaVu Sans"]
    available_fonts = plt.rcParams["font.sans-serif"]
    selected_font = None
    for font in font_candidates:
        if font in available_fonts:
            selected_font = font
            break
    if selected_font:
        plt.rcParams["font.sans-serif"] = [selected_font] + [f for f in font_candidates if f != selected_font]
    else:
        # 如果找不到中文字体，使用默认字体并显示警告
        print("⚠ 警告: 未找到中文字体，地图标签可能显示为方块。")
        print("  建议安装中文字体: sudo apt install fonts-wqy-zenhei 或 fonts-noto-cjk")
        plt.rcParams["font.sans-serif"] = font_candidates
    plt.rcParams["axes.unicode_minus"] = False

    # 创建 GeoDataFrame
    gdf = gpd.GeoDataFrame.from_features(data, crs="EPSG:4326")

    # 加载数据
    dataframe = load_data(file)

    # 合并数据
    gdf_merged = gdf.merge(dataframe, how="left", left_on="name", right_on="name")

    # 排序
    gdf_sorted = gdf_merged.sort_values(by=column, ascending=False)

    # 生成阈值
    if thresholds is None:
        thresholds = auto_thresholds(gdf_sorted[column], bins=bins, method=method)

    # 生成颜色
    if colors is None:
        if color_scheme in PRESET_COLORS:
            colors = PRESET_COLORS[color_scheme][:len(thresholds) - 1]
        else:
            raise ValueError(f"不支持的配色方案: {color_scheme}，可选: {list(PRESET_COLORS.keys())}")

    # 确保颜色数量匹配
    if len(colors) < len(thresholds) - 1:
        colors = colors * ((len(thresholds) - 1) // len(colors) + 1)
    colors = colors[:len(thresholds) - 1]

    # 创建颜色映射
    cmap = ListedColormap(colors)

    # 分级
    gdf_sorted["class"] = pd.cut(gdf_sorted[column], bins=thresholds, labels=range(len(colors)))

    # 创建图形
    fig, ax = plt.subplots(1, 1, figsize=figsize)

    # 生成图例
    legend_handles = []
    for t in range(len(thresholds) - 1):
        if labels is None:
            label = f"{thresholds[t]:.0f} - {thresholds[t+1]:.0f}"
        else:
            label = labels[t]
        legend_handles.append(mpatches.Patch(color=colors[t], label=label))

    # 绘制地图
    gdf_sorted.plot(ax=ax, column="class", cmap=cmap, legend=False, categorical=True)

    # 高亮显示
    if highlight:
        highlight_gdf = gdf_sorted[gdf_sorted["name"].isin(highlight)]
        if not highlight_gdf.empty:
            highlight_gdf.plot(ax=ax, edgecolor="red", facecolor="none", linewidth=2)

    # 添加图例
    ax.legend(handles=legend_handles, bbox_to_anchor=(1, 1), loc="upper left", title=title, fontsize=10)

    # 关闭坐标轴
    ax.axis("off")

    # 添加地区名称标签
    if show_labels:
        for idx, row in gdf_sorted.iterrows():
            ax.text(
                s=row["name"],
                x=row.geometry.centroid.x,
                y=row.geometry.centroid.y,
                horizontalalignment="center",
                fontsize="small",
                color="black",
                weight="bold" if highlight and row["name"] in highlight else "normal",
            )

    # 调整布局
    fig.subplots_adjust(left=0, bottom=0, right=1, top=1)
    plt.tight_layout()

    # 保存和显示
    plt.savefig(output, bbox_inches="tight", pad_inches=0, dpi=dpi)
    plt.show()

    print(f"✓ 地图已保存到: {output}")


def main():
    """CLI 命令行入口"""
    parser = argparse.ArgumentParser(
        description="分级设色地图绘制工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 使用默认配置绘制陕西省碳补偿分布图
  python example.py

  # 使用 CLI 绘制自定义地图
  python utils.py --column "碳储量（万t)" --file data.xlsx --bins 5 --color blues --method equal

  # 使用本地 GeoJSON 文件
  python utils.py --column "GDP" --file gdp.csv --geojson shaanxi.json --output gdp_map.png
        """,
    )

    parser.add_argument("--column", "-c", required=True, help="数据列名")
    parser.add_argument("--file", "-f", default="1.xlsx", help="数据文件路径 (xlsx/csv/json)")
    parser.add_argument("--url", default=None, help="GeoJSON API URL")
    parser.add_argument("--geojson", default=None, help="本地 GeoJSON 文件路径")
    parser.add_argument("--output", "-o", default=None, help="输出图片路径")
    parser.add_argument("--title", default=None, help="地图标题")
    parser.add_argument("--color", default="greens", help=f"配色方案: {list(PRESET_COLORS.keys())}")
    parser.add_argument("--bins", type=int, default=4, help="分级数量 (默认 4)")
    parser.add_argument("--method", default="quantile", choices=["quantile", "equal", "natural"], help="分级方法 (默认 quantile)")
    parser.add_argument("--thresholds", nargs="+", type=float, help="自定义阈值 (空格分隔)")
    parser.add_argument("--labels", nargs="+", help="自定义图例标签 (空格分隔)")
    parser.add_argument("--no-labels", action="store_true", help="不显示地区名称")
    parser.add_argument("--highlight", nargs="+", help="高亮显示的地区名称")
    parser.add_argument("--figsize", nargs=2, type=int, default=[10, 10], help="图形尺寸 (宽 高)")
    parser.add_argument("--dpi", type=int, default=150, help="输出分辨率 (默认 150)")

    args = parser.parse_args()

    # 调用 draw 函数
    draw(
        column=args.column,
        file=args.file,
        url=args.url if args.url else "https://geo.datav.aliyun.com/areas_v3/bound/geojson?code=610000_full",
        geojson=args.geojson,
        output=args.output,
        title=args.title,
        color_scheme=args.color,
        bins=args.bins,
        method=args.method,
        thresholds=args.thresholds,
        labels=args.labels,
        show_labels=not args.no_labels,
        highlight=args.highlight,
        figsize=tuple(args.figsize),
        dpi=args.dpi,
    )


if __name__ == "__main__":
    main()