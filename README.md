<div align="center">

# 🗺️ excel2map

**Choropleth map generator from GeoJSON + Excel/CSV data**  
**基于 GeoJSON 与 Excel/CSV 数据的分级设色地图绘制工具**

![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=flat-square&logo=python&logoColor=white)
![GeoPandas](https://img.shields.io/badge/GeoPandas-0.14+-139C5A?style=flat-square)
![Matplotlib](https://img.shields.io/badge/Matplotlib-3.8+-11557c?style=flat-square)

</div>

---

## 📖 Overview · 简介

**English** — A powerful tool for drawing custom choropleth maps. Select a region on [DataV.GeoAtlas](https://datav.aliyun.com/portal/school/atlas/area_selector), pass its GeoJSON API URL or a local file, and visualize your data with automatic or custom classification, multiple color schemes, and CLI support.

**中文** — 功能强大的分级设色地图绘制工具。在 [DataV.GeoAtlas](https://datav.aliyun.com/portal/school/atlas/area_selector) 选择地图区域，传入 GeoJSON API URL 或本地文件，支持自动/自定义分级、多种配色方案、CLI 命令行操作。

## 🖼️ Gallery · 效果展示

下图由本工具的 `draw()` 直接生成（陕西省 10 个地级市真实边界，数据取自 `1.xlsx`），一次展示四种典型用法：

![功能示例](docs/gallery.png)

| 面板 | 展示的功能 | 对应参数 |
|------|-----------|---------|
| ① | 分位数分级 + 绿色系 | `thresholds=[0,100,150,220,400]`, `color_scheme="greens"` |
| ② | 等距分级 + 蓝色系 | `thresholds=[0,100,200,300,400]`, `color_scheme="blues"` |
| ③ | 自定义阈值与图例标签 | `thresholds=[-100000,0,250000]`, `labels=["支付区","获补区"]`, `color_scheme="warm"` |
| ④ | 区域高亮 + viridis | `highlight=["西安市","延安市","榆林市"]`, `color_scheme="viridis"` |

## ✨ Features · 功能特性

- 🎨 **多种内置配色方案** — greens, blues, reds, grays, warm, cool, viridis
- 📊 **智能自动分级** — 分位数(quantile)、等距(equal)、自然断裂(natural)
- 💻 **CLI 命令行支持** — 无需编写代码，直接命令行生成地图
- 📁 **多格式数据支持** — Excel (.xlsx)、CSV、JSON
- 🗺️ **灵活的地理数据源** — 在线 API URL 或本地 GeoJSON 文件
- 🎯 **区域高亮** — 突出显示特定省份/城市
- 🏷️ **自定义标签** — 自定义图例标签与分级阈值
- 📐 **可调渲染参数** — 图形尺寸、分辨率等

## 🚀 Quick Start · 快速开始

### Installation · 安装

```bash
# 克隆仓库
git clone <repository-url>
cd excel2map

# 安装依赖
pip install -r requirements.txt

# 或使用虚拟环境（推荐）
python -m venv venv
source venv/bin/activate  # Linux / macOS
venv\Scripts\activate     # Windows
pip install -r requirements.txt
```

### Basic Usage · 基础用法

```python
from utils import draw

draw(
    column="碳补偿资金 Mi（万元）",
    colors=[(238/255, 245/255, 175/255, 1), (232/255, 165/255, 209/255, 1)],
    thresholds=[-100000, 0, 250000],
    labels=["支付区", "获补区"],
    title="碳补偿分布",
)
```

## 📚 Usage Guide · 使用指南

### 1. Python API

#### 基础示例

```python
from utils import draw

# 使用默认配置（绿色配色，4 级分位数分级）
draw(column="碳储量（万t)")

# 指定内置配色与分级数量
draw(column="碳储量（万t)", color_scheme="blues", bins=5)

# 使用等距分级
draw(column="碳储量（万t)", method="equal", bins=6, color_scheme="reds")
```

#### 进阶示例

```python
# 自定义阈值与图例标签
draw(
    column="碳补偿资金 Mi（万元）",
    thresholds=[-100000, -50000, 0, 50000, 250000],
    labels=["重度支付", "轻度支付", "轻度获补", "重度获补"],
    title="碳补偿资金分布",
    color_scheme="warm",
)

# 高亮特定地区
draw(
    column="碳储量（万t)",
    highlight=["西安市", "延安市", "榆林市"],
    color_scheme="viridis",
    bins=5,
)

# 使用本地 GeoJSON 文件
draw(
    column="碳储量（万t)",
    geojson="shaanxi.json",
    output="shaanxi_carbon.png",
    color_scheme="greens",
)

# 隐藏地区名称、调整尺寸与分辨率
draw(
    column="碳储量（万t)",
    show_labels=False,
    figsize=(12, 12),
    dpi=300,
    output="high_res_map.png",
)
```

### 2. CLI 命令行

```bash
# 查看帮助
python utils.py --help

# 基础用法
python utils.py --column "碳储量（万t)" --file data.xlsx

# 指定配色与分级数量
python utils.py --column "碳储量（万t)" --color blues --bins 5

# 等距分级
python utils.py --column "碳储量（万t)" --method equal --bins 6

# 自定义阈值与标签
python utils.py --column "碳补偿资金 Mi（万元）" \
    --thresholds -100000 0 250000 \
    --labels "支付区" "获补区" \
    --title "碳补偿分布"

# 使用本地 GeoJSON
python utils.py --column "GDP" --file gdp.csv \
    --geojson shaanxi.json --output gdp_map.png

# 高亮地区
python utils.py --column "碳储量（万t)" --highlight "西安市" "延安市" "榆林市"

# 隐藏地区名称
python utils.py --column "碳储量（万t)" --no-labels

# 调整尺寸与分辨率
python utils.py --column "碳储量（万t)" --figsize 12 12 --dpi 300 --output high_res.png
```

## 📖 Parameter Reference · 参数说明

### Python API 参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `column` | str | **必填** | 要展示的数据列名 |
| `file` | str | `"1.xlsx"` | 数据文件路径（xlsx/csv/json） |
| `url` | str | DataV API | GeoJSON API URL（默认陕西省） |
| `geojson` | str | `None` | 本地 GeoJSON 文件路径（与 url 二选一） |
| `output` | str | `None` | 输出图片路径（默认用 column 命名） |
| `title` | str | `None` | 地图标题（默认使用 column） |
| `color_scheme` | str | `"greens"` | 内置配色方案名称 |
| `colors` | list | `None` | 自定义颜色列表 `[(r,g,b,a), ...]` |
| `bins` | int | `4` | 自动分级数量 |
| `method` | str | `"quantile"` | 自动分级方法：quantile / equal / natural |
| `thresholds` | list | `None` | 自定义分级阈值列表 |
| `labels` | list | `None` | 自定义图例标签列表 |
| `show_labels` | bool | `True` | 是否在地图上显示地区名称 |
| `highlight` | list | `None` | 需要高亮显示的地区名称列表 |
| `figsize` | tuple | `(10, 10)` | 图形尺寸（宽, 高） |
| `dpi` | int | `150` | 输出图片分辨率 |

### CLI 参数

| 参数 | 短格式 | 说明 |
|------|--------|------|
| `--column` | `-c` | 数据列名（必填） |
| `--file` | `-f` | 数据文件路径 |
| `--url` | | GeoJSON API URL |
| `--geojson` | | 本地 GeoJSON 文件路径 |
| `--output` | `-o` | 输出图片路径 |
| `--title` | | 地图标题 |
| `--color` | | 配色方案 |
| `--bins` | | 分级数量 |
| `--method` | | 分级方法（quantile/equal/natural） |
| `--thresholds` | | 自定义阈值（空格分隔） |
| `--labels` | | 自定义图例标签（空格分隔） |
| `--no-labels` | | 不显示地区名称 |
| `--highlight` | | 高亮地区名称（空格分隔） |
| `--figsize` | | 图形尺寸（宽 高，空格分隔） |
| `--dpi` | | 输出分辨率 |

## 🎨 Color Schemes · 配色方案

| 方案 | 描述 | 预览 |
|------|------|------|
| `greens` | 绿色渐变 | 🟢🟢🟢🟢 |
| `blues` | 蓝色渐变 | 🔵🔵🔵🔵 |
| `reds` | 红色渐变 | 🔴🔴🔴🔴 |
| `grays` | 灰色渐变 | ⚫⚫⚫⚫ |
| `warm` | 暖色调（黄→橙→红） | 🟡🟠🔴 |
| `cool` | 冷色调（浅蓝→深蓝） | 🔵🔵🔵 |
| `viridis` | Viridis（紫→蓝→绿→黄） | 🟣🔵🟢🟡 |

## 📊 Classification Methods · 分级方法

| 方法 | 说明 | 适用场景 |
|------|------|----------|
| `quantile` | 分位数分级（默认） | 数据分布不均，希望各级数量相近 |
| `equal` | 等距分级 | 数据分布均匀，希望阈值间隔相等 |
| `natural` | 自然断裂（核密度估计） | 数据存在明显聚类 |

## 🗺️ Getting GeoJSON Data · 获取地理数据

### 方法 1：DataV.GeoAtlas（推荐）

1. 访问 [DataV.GeoAtlas](https://datav.aliyun.com/portal/school/atlas/area_selector)
2. 搜索并选择区域（如“陕西省”）
3. 勾选“包含子区域”
4. 复制 GeoJSON API 地址
5. 作为 `url` 参数传入

**示例 URL：**

```text
https://geo.datav.aliyun.com/areas_v3/bound/geojson?code=610000_full
```

### 方法 2：本地 GeoJSON 文件

从 DataV 或 GitHub 下载 GeoJSON 后，把文件路径传给 `geojson` 参数：

```python
draw(column="GDP", geojson="shaanxi.json", file="gdp.csv")
```

### 常用区域代码

| 区域 | 代码 |
|------|------|
| 全国 | `100000_full` |
| 陕西省 | `610000_full` |
| 广东省 | `440000_full` |
| 浙江省 | `330000_full` |
| 江苏省 | `320000_full` |

## 📝 Data Format · 数据格式

数据文件必须包含 `name` 列（地区名称）与至少一个数值列。

| name | 碳储量（万t) | 碳补偿资金 Mi（万元） |
|------|-------------|---------------------|
| 西安市 | 150.5 | 50000 |
| 铜川市 | 80.2 | -30000 |
| 宝鸡市 | 120.8 | 20000 |

注意事项：

- `name` 列必须与 GeoJSON 中的地区名称完全一致
- 数值列中的空值（NaN）会被自动过滤
- 支持中文列名

## 🔧 Troubleshooting · 常见问题

### 中文显示为方块

系统缺少中文字体，安装后即可正常渲染：

```bash
# Ubuntu / Debian
sudo apt install fonts-wqy-zenhei

# CentOS / RHEL
sudo yum install wqy-zenhei-fonts

# macOS
brew install --cask font-wenquanyi-zen-hei
```

### 地图空白或颜色异常

- 检查 `name` 列与 GeoJSON 地区名称是否一致
- 检查数据是否落在阈值范围内
- 可改用 `method="quantile"` 自动分级

### 无法访问 DataV API

- 下载 GeoJSON 到本地，改用 `geojson` 参数
- 检查网络连接与代理设置

## 📄 License · 许可证

MIT License

## 🤝 Contributing · 贡献

欢迎提交 Issue 和 Pull Request。
