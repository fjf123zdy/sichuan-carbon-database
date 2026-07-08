"""
Page 3：碳储量结构分析
- 情景选择器
- 时间轴滑块
- 6 类地表碳储量堆积柱状图
- 情景间变化对比
- 总量折线趋势
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np

from data_loader import (
    load_carbon_storage,
    load_carbon_storage_total,
    LAND_TYPE_COLORS,
)

st.set_page_config(page_title="碳储量结构 - 四川碳库", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@300;400;500;700&display=swap');
html,body,[class*="css"]{font-family:'Noto Sans SC','Microsoft YaHei',sans-serif!important;}
.page-title{font-size:1.5rem;font-weight:700;color:#e8f4f0;border-left:4px solid #2ECC71;padding-left:12px;margin-bottom:1.2rem;}
.section-header{font-size:1rem;font-weight:600;color:#b8d4e8;border-bottom:1px solid #2ECC7133;padding-bottom:6px;margin:1rem 0 0.6rem 0;}
.info-box{background:#1a2e3d;border-left:3px solid #2ECC71;border-radius:6px;padding:0.8rem 1rem;font-size:0.88rem;color:#c8dce8;line-height:1.7;}
.highlight{color:#2ECC71;font-weight:600;}
div[data-testid="metric-container"]{background:linear-gradient(135deg,#1e2a38,#243447);border:1px solid #2ECC7133;border-radius:12px;padding:.8rem 1rem;}
div[data-testid="metric-container"] [data-testid="stMetricValue"]{color:#2ECC71!important;font-size:1.4rem!important;font-weight:700!important;}
footer{visibility:hidden;}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="page-title">🌳 碳储量结构分析（2020–2060）</div>', unsafe_allow_html=True)

# ── 数据 ─────────────────────────────────────────────
storage_df = load_carbon_storage()
total_df = load_carbon_storage_total()

SCENARIOS = ["自然发展情景", "城镇发展情景", "生态保护情景"]
YEARS = [2020, 2035, 2040, 2050, 2060]
LAND_TYPES = ["林地", "草地", "耕地", "建设用地", "水域", "其它"]

# ── 控制面板 ─────────────────────────────────────────
col_ctrl1, col_ctrl2 = st.columns(2)
with col_ctrl1:
    sel_year = st.select_slider(
        "选择年份",
        options=YEARS,
        value=2060,
        key="storage_year",
    )
with col_ctrl2:
    sel_scenarios = st.multiselect(
        "显示情景",
        SCENARIOS,
        default=SCENARIOS,
        key="storage_sc",
    )

# ── KPI ─────────────────────────────────────────────
st.markdown("")
base_year = 2020
total_2020 = total_df[(total_df["年份"] == base_year) & (total_df["情景"] == "自然发展情景")]["碳储量_亿吨CO2"].values
total_year = {sc: total_df[(total_df["年份"] == sel_year) & (total_df["情景"] == sc)]["碳储量_亿吨CO2"].values for sc in SCENARIOS}

if len(total_2020) > 0:
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("2020 年基准总量", f"{total_2020[0]:,.1f} 亿吨", "CO₂当量")
    for i, sc_name in enumerate(["生态保护情景", "自然发展情景", "城镇发展情景"]):
        col = [c2, c3, c4][i]
        with col:
            v = total_year.get(sc_name, [None])[0]
            base = total_2020[0]
            delta = v - base if v is not None else None
            st.metric(
                f"{sc_name}（{sel_year}年）",
                f"{v:,.1f} 亿吨" if v else "—",
                f"{delta:+.1f} 亿吨" if delta else None,
            )

st.markdown("")

# ── 堆积柱状图 ─────────────────────────────────────────
col_stack, col_change = st.columns([5, 4])

with col_stack:
    st.markdown(f'<div class="section-header">📊 {sel_year} 年各情景地表碳储量构成（亿吨 CO₂）</div>', unsafe_allow_html=True)
    year_data = storage_df[(storage_df["年份"] == sel_year) & (storage_df["情景"].isin(sel_scenarios))]

    fig_stack = go.Figure()
    for lt in LAND_TYPES:
        lt_data = year_data[year_data["地类"] == lt]
        if lt_data.empty:
            continue
        fig_stack.add_trace(go.Bar(
            name=lt,
            x=lt_data["情景"],
            y=lt_data["碳储量_亿吨CO2"],
            marker_color=LAND_TYPE_COLORS.get(lt, "#aaa"),
            hovertemplate=f"<b>{lt}</b><br>情景：%{{x}}<br>碳储量：%{{y:,.2f}} 亿吨 CO₂<extra></extra>",
            text=lt_data["碳储量_亿吨CO2"].apply(lambda v: f"{v:.0f}"),
            textposition="inside",
            insidetextanchor="middle",
            textfont=dict(size=10, color="white"),
        ))
    fig_stack.update_layout(
        barmode="stack",
        height=400,
        margin=dict(l=10, r=10, t=10, b=40),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(font=dict(color="#c0d0e0"), bgcolor="rgba(0,0,0,0)", orientation="h", y=-0.15),
        xaxis=dict(color="#c0d0e0"),
        yaxis=dict(showgrid=True, gridcolor="#2a3a4a", color="#8090a0", title="亿吨 CO₂"),
        font=dict(family="Noto Sans SC, Microsoft YaHei", color="#c0d0e0"),
    )
    st.plotly_chart(fig_stack, use_container_width=True)

with col_change:
    st.markdown(f'<div class="section-header">📉 较 2020 年变化量（亿吨 CO₂）</div>', unsafe_allow_html=True)
    base_data = storage_df[(storage_df["年份"] == base_year)]
    year_data_all = storage_df[(storage_df["年份"] == sel_year)]

    rows = []
    for sc in sel_scenarios:
        for lt in LAND_TYPES:
            base_v = base_data[(base_data["情景"] == sc) & (base_data["地类"] == lt)]["碳储量_亿吨CO2"].values
            curr_v = year_data_all[(year_data_all["情景"] == sc) & (year_data_all["地类"] == lt)]["碳储量_亿吨CO2"].values
            if len(base_v) > 0 and len(curr_v) > 0:
                rows.append({"情景": sc, "地类": lt, "变化量": curr_v[0] - base_v[0]})
    change_df = pd.DataFrame(rows)

    if not change_df.empty:
        fig_chg = go.Figure()
        for sc in sel_scenarios:
            sc_data = change_df[change_df["情景"] == sc]
            fig_chg.add_trace(go.Bar(
                name=sc,
                x=sc_data["地类"],
                y=sc_data["变化量"],
                text=sc_data["变化量"].apply(lambda v: f"{v:+.1f}"),
                textposition="outside",
                textfont=dict(size=9),
                hovertemplate=f"<b>{sc}</b><br>地类：%{{x}}<br>变化：%{{y:+.2f}} 亿吨<extra></extra>",
            ))
        fig_chg.add_hline(y=0, line_color="#5a7a8a", line_width=1)
        fig_chg.update_layout(
            barmode="group",
            height=400,
            margin=dict(l=10, r=10, t=10, b=60),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            legend=dict(font=dict(color="#c0d0e0"), bgcolor="rgba(0,0,0,0)"),
            xaxis=dict(color="#c0d0e0"),
            yaxis=dict(showgrid=True, gridcolor="#2a3a4a", color="#8090a0", title="变化量（亿吨 CO₂）"),
            font=dict(family="Noto Sans SC, Microsoft YaHei", color="#c0d0e0"),
        )
        st.plotly_chart(fig_chg, use_container_width=True)

# ── 总量趋势线 ─────────────────────────────────────────
st.divider()
col_trend, col_detail = st.columns([5, 4])

with col_trend:
    st.markdown('<div class="section-header">📈 碳储量总量趋势（各情景）</div>', unsafe_allow_html=True)
    SC_COLORS = {"生态保护情景": "#2ECC71", "自然发展情景": "#3498DB", "城镇发展情景": "#E74C3C"}

    fig_line = go.Figure()
    for sc in SCENARIOS:
        sc_total = total_df[total_df["情景"] == sc].sort_values("年份")
        fig_line.add_trace(go.Scatter(
            x=sc_total["年份"],
            y=sc_total["碳储量_亿吨CO2"],
            name=sc,
            mode="lines+markers",
            line=dict(color=SC_COLORS[sc], width=2.5),
            marker=dict(size=8),
            hovertemplate=f"<b>{sc}</b><br>年份：%{{x}}<br>碳储量：%{{y:,.1f}} 亿吨 CO₂<extra></extra>",
        ))
    fig_line.update_layout(
        height=320,
        margin=dict(l=10, r=10, t=10, b=40),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(font=dict(color="#c0d0e0"), bgcolor="rgba(0,0,0,0)"),
        xaxis=dict(showgrid=True, gridcolor="#2a3a4a", color="#8090a0", title="年份"),
        yaxis=dict(showgrid=True, gridcolor="#2a3a4a", color="#8090a0", title="亿吨 CO₂"),
        font=dict(family="Noto Sans SC, Microsoft YaHei", color="#c0d0e0"),
        hovermode="x unified",
    )
    st.plotly_chart(fig_line, use_container_width=True)

with col_detail:
    st.markdown('<div class="section-header">🌿 2060 年情景差异</div>', unsafe_allow_html=True)
    t2060 = total_df[total_df["年份"] == 2060].set_index("情景")["碳储量_亿吨CO2"]
    if "生态保护情景" in t2060.index and "城镇发展情景" in t2060.index:
        diff = t2060["生态保护情景"] - t2060["城镇发展情景"]
        diff_pct = diff / t2060["城镇发展情景"] * 100
        st.markdown(
            f"""
<div class="info-box">
到 <span class="highlight">2060 年</span>：<br/>
• 生态保护情景碳储量：<span class="highlight">{t2060.get('生态保护情景', 0):,.1f} 亿吨</span><br/>
• 自然发展情景碳储量：<span class="highlight">{t2060.get('自然发展情景', 0):,.1f} 亿吨</span><br/>
• 城镇发展情景碳储量：<span class="highlight">{t2060.get('城镇发展情景', 0):,.1f} 亿吨</span><br/><br/>
生态保护情景较城镇发展情景 <span class="highlight">多储 {diff:,.1f} 亿吨</span> CO₂（高 {diff_pct:.1f}%），
说明生态保护政策具有显著的碳增汇效益。
</div>
""", unsafe_allow_html=True
        )

    st.markdown("")
    # 地表类型占比（2020 年基准）
    base_2020 = storage_df[(storage_df["年份"] == 2020) & (storage_df["情景"] == "自然发展情景")]
    if not base_2020.empty:
        fig_donut = go.Figure(go.Pie(
            labels=base_2020["地类"],
            values=base_2020["碳储量_亿吨CO2"],
            marker_colors=[LAND_TYPE_COLORS.get(lt, "#aaa") for lt in base_2020["地类"]],
            textinfo="label+percent",
            hovertemplate="<b>%{label}</b><br>%{value:.1f} 亿吨<br>%{percent}<extra></extra>",
            hole=0.45,
        ))
        fig_donut.update_layout(
            title=dict(text="2020 年地表碳储量构成", x=0.5, font=dict(color="#b8d4e8", size=12)),
            height=280,
            margin=dict(l=5, r=5, t=40, b=5),
            paper_bgcolor="rgba(0,0,0,0)",
            legend=dict(font=dict(color="#c0d0e0", size=10), bgcolor="rgba(0,0,0,0)"),
            font=dict(family="Noto Sans SC, Microsoft YaHei", color="#c0d0e0"),
        )
        st.plotly_chart(fig_donut, use_container_width=True)
