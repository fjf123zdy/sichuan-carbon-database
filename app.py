"""
四川省碳库数据可视化仪表盘 — 主入口
"""

import streamlit as st

st.set_page_config(
    page_title="四川省碳库数据可视化平台",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── 全局样式注入 ──────────────────────────────────────────────
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@300;400;500;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Noto Sans SC', 'Microsoft YaHei', sans-serif !important;
}

/* 侧边栏标题 */
section[data-testid="stSidebar"] .stMarkdown h2 {
    color: #2ECC71;
    font-size: 1.1rem;
    margin-bottom: 0.5rem;
}

/* 指标卡片 */
div[data-testid="metric-container"] {
    background: linear-gradient(135deg, #1e2a38 0%, #243447 100%);
    border: 1px solid #2ECC7133;
    border-radius: 12px;
    padding: 1rem 1.2rem;
    box-shadow: 0 4px 15px rgba(0,0,0,0.3);
}
div[data-testid="metric-container"] label {
    color: #a0b4c8 !important;
    font-size: 0.82rem !important;
}
div[data-testid="metric-container"] [data-testid="stMetricValue"] {
    color: #2ECC71 !important;
    font-size: 1.7rem !important;
    font-weight: 700 !important;
}
div[data-testid="metric-container"] [data-testid="stMetricDelta"] {
    font-size: 0.8rem !important;
}

/* 主区域背景 */
.main .block-container {
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}

/* 页面标题 */
.page-title {
    font-size: 1.6rem;
    font-weight: 700;
    color: #e8f4f0;
    border-left: 4px solid #2ECC71;
    padding-left: 12px;
    margin-bottom: 1.5rem;
    line-height: 1.3;
}
.page-subtitle {
    font-size: 0.9rem;
    color: #7f9ab0;
    margin-top: 0.2rem;
}

/* 分区小标题 */
.section-header {
    font-size: 1rem;
    font-weight: 600;
    color: #b8d4e8;
    border-bottom: 1px solid #2ECC7133;
    padding-bottom: 6px;
    margin: 1.2rem 0 0.8rem 0;
}

/* 信息框 */
.info-box {
    background: #1a2e3d;
    border-left: 3px solid #2ECC71;
    border-radius: 6px;
    padding: 0.8rem 1rem;
    margin: 0.5rem 0;
    font-size: 0.88rem;
    color: #c8dce8;
    line-height: 1.6;
}

/* 隐藏 Streamlit 默认页脚 */
footer { visibility: hidden; }
</style>
""",
    unsafe_allow_html=True,
)

# ── 侧边栏 ─────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🌿 四川省碳库")
    st.markdown("**数据可视化平台**")
    st.divider()
    st.markdown(
        """
**数据来源**  
• PLUS 模型情景模拟  
• GIS 栅格计算结果  
• 四川省统计年鉴  

**时间范围**  
• 历史数据：2008–2024  
• 情景预测：2020–2060  

**空间范围**  
• 21 个市州  
• 185 个区县  
""",
        unsafe_allow_html=True,
    )
    st.divider()
    st.caption("© 2025 四川碳汇研究团队")

# ── 首页内容 ───────────────────────────────────────────────────
st.markdown(
    """
<div class="page-title">
    🌿 四川省碳库数据可视化平台
    <div class="page-subtitle">Sichuan Carbon Stock Visualization Platform</div>
</div>
""",
    unsafe_allow_html=True,
)

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("全省碳汇总量", "7,157 万吨", "CO₂当量/年")
with col2:
    st.metric("碳汇最大市州", "甘孜州", "1,661.5 万吨")
with col3:
    st.metric("碳汇最大区县", "木里县", "312 万吨")
with col4:
    st.metric("情景预测至", "2060 年", "3 种发展情景")

st.divider()

col_a, col_b = st.columns([3, 2])
with col_a:
    st.markdown(
        """
<div class="section-header">平台功能模块</div>
<div class="info-box">
📊 <strong>总览</strong>：全省碳汇空间分布地图、市州排名、经济区占比<br/>
📈 <strong>情景预测</strong>：2020–2060 碳汇量与碳排放量情景对比、净碳平衡分析<br/>
🌳 <strong>碳储量结构</strong>：6 类地表碳储量构成、情景间变化对比<br/>
🏙️ <strong>经济区分析</strong>：5 大经济区能源消费、GDP 与碳汇关系<br/>
🔍 <strong>数据查询</strong>：全量数据检索、筛选与 CSV 导出
</div>
""",
        unsafe_allow_html=True,
    )
with col_b:
    st.markdown(
        """
<div class="section-header">研究背景</div>
<div class="info-box">
四川省是全国重要的生态功能区，碳汇资源丰富。
本平台基于 PLUS 土地利用模型和 InVEST 碳模块计算结果，
系统展示全省 21 个市州、185 个区县的碳库现状与
三种发展情景（生态保护、自然发展、城镇发展）下的碳中和路径。
</div>
""",
        unsafe_allow_html=True,
    )

st.markdown("---")
st.markdown(
    "<p style='text-align:center;color:#5a7a8a;font-size:0.82rem;'>"
    "请从左侧导航栏选择功能模块 →"
    "</p>",
    unsafe_allow_html=True,
)
