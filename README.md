# 四川省碳库数据可视化平台

基于 PLUS-InVEST 模型的四川省碳汇、碳排放、碳储量可视化仪表盘。

## 功能模块

| 页面 | 内容 |
|------|------|
| 📊 总览 | 全省 21 市州碳汇量空间分布、排名、经济区占比 |
| 📈 情景预测 | 2020–2060 碳汇/碳排放三情景对比、净碳平衡分析 |
| 🌳 碳储量结构 | 6 类地表碳储量构成与情景变化 |
| 🏙️ 经济区分析 | 5 大经济区多维对比、能源消费、GDP-碳汇关系 |
| 🔍 数据查询 | 全量数据检索、筛选与 CSV/Excel 导出 |

## 快速启动

### 1. 克隆仓库

```bash
git clone https://github.com/fjf123zdy/sichuan-carbon-database.git
cd sichuan-carbon-database
```

### 2. 准备数据文件

将以下数据文件放入 `../数据集/` 目录（相对于本项目）：

- `四川省各市州碳汇量汇总.xlsx`
- `各行政区碳汇量_栅格计算结果.xlsx`
- `PLUS_INVEST碳汇量数据.xlsx`
- `碳排放量_情景预测结果.xlsx`
- `碳储量_PLUS计算结果.xlsx`
- `论文数据_新版.xlsx`

### 3. 创建虚拟环境并安装依赖

```bash
python3 -m venv venv
source venv/bin/activate        # macOS / Linux
# venv\Scripts\activate         # Windows

pip install -r requirements.txt
```

### 4. 启动仪表盘

```bash
streamlit run app.py
```

浏览器访问 http://localhost:8501

## 数据说明

| 数据集 | 时间范围 | 空间范围 |
|--------|----------|----------|
| 碳汇量（现状） | 2024 年 | 21 市州、185 区县 |
| 碳汇量（情景预测） | 2020–2060 | 省级，3 情景 |
| 碳排放量（情景预测） | 2011–2060 | 省级，3 情景 |
| 碳储量（PLUS 结果） | 2020–2060 | 省级，3情景 × 6地类 |
| GDP / 人口 | 2008–2024 | 21 市州 |
| 能源消费 | 2009–2022 | 21 市州，4 类能源 |

## 技术栈

- **框架**：[Streamlit](https://streamlit.io/)
- **图表**：[Plotly](https://plotly.com/python/)
- **地图**：[Folium](https://python-visualization.github.io/folium/)
- **数据**：pandas + openpyxl

## 引用

如使用本平台数据或代码，请引用相关研究论文（待补充）。
