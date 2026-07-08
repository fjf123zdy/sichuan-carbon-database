# 四川省碳库数据可视化平台

基于 PLUS-InVEST 模型的四川省碳汇、碳排放、碳储量可视化仪表盘。

## ⚡ 在线访问

> 部署于 **Streamlit Community Cloud**（免费公开访问）

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://share.streamlit.io)

## 功能模块

| 页面 | 内容 |
|------|------|
| 📊 总览 | 全省 21 市州碳汇量空间分布、排名、经济区占比 |
| 📈 情景预测 | 2020–2060 碳汇/碳排放三情景对比、净碳平衡分析 |
| 🌳 碳储量结构 | 6 类地表碳储量构成与情景变化 |
| 🏙️ 经济区分析 | 5 大经济区多维对比、能源消费、GDP-碳汇关系 |
| 🔍 数据查询 | 全量数据检索、筛选与 CSV/Excel 导出 |

## 本地运行

```bash
# 克隆仓库
git clone https://github.com/fjf123zdy/sichuan-carbon-database.git
cd sichuan-carbon-database

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate   # macOS/Linux
# venv\Scripts\activate    # Windows

# 安装依赖
pip install -r requirements.txt

# 启动（数据已内置于 data/ 目录）
streamlit run app.py
```

浏览器访问 **http://localhost:8501**

## 数据说明

数据文件位于 `data/` 目录，已随仓库一同发布：

| 文件 | 说明 |
|------|------|
| `四川省各市州碳汇量汇总.xlsx` | 21 市州碳汇量（GIS 栅格汇总） |
| `各行政区碳汇量_栅格计算结果.xlsx` | 185 区县碳汇量 |
| `PLUS_INVEST碳汇量数据.xlsx` | 碳汇量情景预测 2020–2060 |
| `碳排放量_情景预测结果.xlsx` | 碳排放情景预测 2011–2060 |
| `碳储量_PLUS计算结果.xlsx` | 6 类地表碳储量 3 情景 |
| `论文数据_新版.xlsx` | GDP/人口/能源消费时间序列 |

## 技术栈

- **框架**：[Streamlit](https://streamlit.io/)
- **图表**：[Plotly](https://plotly.com/python/)
- **地图**：[Folium](https://python-visualization.github.io/folium/)
- **数据**：pandas + openpyxl

## 引用

如使用本平台数据或代码，请引用相关研究论文（待补充）。
