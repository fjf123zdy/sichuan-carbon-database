"""
Page 2：碳汇量与碳排放量情景预测（2020–2060）
- 碳汇量时间序列（3 情景）
- 碳排放量时间序列（3 情景）
- 净碳平衡图（碳汇 - 碳排放）
- 阶段增长率热力表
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
    load_sink_scenarios,
    load_emission_scenarios,
    load_sink_growth_rates,
    SCENARIO_COLORS_SINK,
    SCENARIO_COLORS_EMISSION,
)

st.set_page_config(page_title="情景预测 - 四川碳库", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@300;400;500;700&display=swap');
html,body,[class*="css"]{font-family:'Noto Sans SC','Microsoft YaHei',sans-serif!important;}
.page-title{font-size:1.5rem;font-weight:700;color:#e8f4f0;border-left:4px solid #2ECC71;padding-left:12px;margin-bottom:1.2rem;}
.section-header{font-size:1rem;font-weight:600;color:#b8d4e8;border-bottom:1px solid #2ECC7133;padding-bottom:6px;margin:1rem 0 0.6rem 0;}
.info-box{background:#1a2e3d;border-left:3px solid #2ECC71;border-radius:6px;padding:0.8rem 1rem;font-size:0.88rem;color:#c8dce8;line-height:1.7;}
.highlight{color:#2ECC71;font-weight:600;}
footer{visibility:hidden;}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="page-title">📈 碳汇量与碳排放量情景预测（2020–2060）</div>', unsafe_allow_html=True)

# ── 数据加载 ────────────────────────────────────────────
sink_df = load_sink_scenarios()
emit_df = load_emission_scenarios()
growth_df = load_sink_growth_rates()

# 碳汇单位转换：Mt CO₂ → 万吨 CO₂（1 Mt = 100 万吨）
sink_cols = ["生态保护情景", "自然发展情景", "城镇发展情景"]
for col in sink_cols:
    sink_df[col] = sink_df[col] * 100  # Mt → 万吨

# ── 情景选择器 ─────────────────────────────────────────
st.markdown('<div class="section-header">⚙️ 显示设置</div>', unsafe_allow_html=True)
col_opt1, col_opt2, col_opt3 = st.columns(3)
with col_opt1:
    show_sink = st.multiselect(
        "碳汇量情景",
        sink_cols,
        default=sink_cols,
        key="sink_sel",
    )
with col_opt2:
    emit_cols_all = ["基准情景", "低碳情景", "强化低碳情景"]
    show_emit = st.multiselect(
        "碳排放情景",
        emit_cols_all,
        default=emit_cols_all,
        key="emit_sel",
    )
with col_opt3:
    year_range = st.slider("年份范围", 2011, 2060, (2015, 2060), key="yr_range")

# 过滤年份
sink_filtered = sink_df[sink_df["年份"].between(*year_range)]
emit_filtered = emit_df[emit_df["年份"].between(*year_range)]

# ── 碳汇 / 碳排放 双图 ────────────────────────────────
col_sink, col_emit = st.columns(2)

with col_sink:
    st.markdown('<div class="section-header">🌿 碳汇量预测（PLUS-InVEST 模型）</div>', unsafe_allow_html=True)
    fig_sink = go.Figure()
    for sc in show_sink:
        color = SCENARIO_COLORS_SINK[sc]
        fig_sink.add_trace(go.Scatter(
            x=sink_filtered["年份"],
            y=sink_filtered[sc],
            name=sc,
            mode="lines",
            line=dict(color=color, width=2.5),
            hovertemplate=f"<b>{sc}</b><br>年份：%{{x}}<br>碳汇量：%{{y:,.0f}} 万吨 CO₂<extra></extra>",
        ))
    # 填充差异区域
    if "生态保护情景" in show_sink and "城镇发展情景" in show_sink:
        fig_sink.add_trace(go.Scatter(
            x=sink_filtered["年份"].tolist() + sink_filtered["年份"].tolist()[::-1],
            y=sink_filtered["生态保护情景"].tolist() + sink_filtered["城镇发展情景"].tolist()[::-1],
            fill="toself",
            fillcolor="rgba(46,204,113,0.07)",
            line=dict(color="rgba(0,0,0,0)"),
            showlegend=False,
            hoverinfo="skip",
        ))

    fig_sink.update_layout(
        height=360,
        margin=dict(l=10, r=10, t=10, b=40),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(font=dict(color="#c0d0e0"), bgcolor="rgba(0,0,0,0)", x=0.01, y=0.99),
        xaxis=dict(showgrid=True, gridcolor="#2a3a4a", color="#8090a0", title="年份"),
        yaxis=dict(showgrid=True, gridcolor="#2a3a4a", color="#8090a0", title="万吨 CO₂"),
        font=dict(family="Noto Sans SC, Microsoft YaHei", color="#c0d0e0"),
        hovermode="x unified",
    )
    st.plotly_chart(fig_sink, use_container_width=True)

with col_emit:
    st.markdown('<div class="section-header">🏭 碳排放量预测（STIRPAT 模型）</div>', unsafe_allow_html=True)
    fig_emit = go.Figure()
    for sc in show_emit:
        color = SCENARIO_COLORS_EMISSION[sc]
        style = "solid" if sc == "基准情景" else ("dash" if sc == "低碳情景" else "dot")
        fig_emit.add_trace(go.Scatter(
            x=emit_filtered["年份"],
            y=emit_filtered[sc],
            name=sc,
            mode="lines",
            line=dict(color=color, width=2.5, dash=style),
            hovertemplate=f"<b>{sc}</b><br>年份：%{{x}}<br>碳排放：%{{y:,.0f}} 万吨 CO₂<extra></extra>",
        ))
    # 历史/预测分界线
    fig_emit.add_vline(x=2022, line_dash="dash", line_color="#5a7a8a",
                       annotation_text="历史↔预测", annotation_position="top right",
                       annotation_font_color="#7a9ab0")

    fig_emit.update_layout(
        height=360,
        margin=dict(l=10, r=10, t=10, b=40),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(font=dict(color="#c0d0e0"), bgcolor="rgba(0,0,0,0)", x=0.01, y=0.99),
        xaxis=dict(showgrid=True, gridcolor="#2a3a4a", color="#8090a0", title="年份"),
        yaxis=dict(showgrid=True, gridcolor="#2a3a4a", color="#8090a0", title="万吨 CO₂"),
        font=dict(family="Noto Sans SC, Microsoft YaHei", color="#c0d0e0"),
        hovermode="x unified",
    )
    st.plotly_chart(fig_emit, use_container_width=True)

# ── 净碳平衡图 ────────────────────────────────────────
st.divider()
st.markdown('<div class="section-header">⚖️ 净碳平衡分析（碳汇 - 碳排放）</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="info-box">净碳平衡 = 碳汇量 − 碳排放量。数值 <span class="highlight">&gt; 0</span> 表示碳中和，'
    '数值 &lt; 0 表示仍存在净排放。下图展示三种碳汇情景与三种排放情景的组合结果。</div>',
    unsafe_allow_html=True,
)

# 合并碳汇与碳排放（以 2020-2060 为公共年份）
common_years = sorted(set(sink_df["年份"]) & set(emit_df["年份"]))
sink_c = sink_df[sink_df["年份"].isin(common_years)].set_index("年份")
emit_c = emit_df[emit_df["年份"].isin(common_years)].set_index("年份")

# 选一种碳汇情景 × 一种排放情景
col_pick_s, col_pick_e = st.columns(2)
with col_pick_s:
    sink_choice = st.selectbox("碳汇情景", sink_cols, index=0, key="balance_sink")
with col_pick_e:
    emit_choice = st.selectbox("碳排放情景", emit_cols_all, index=2, key="balance_emit")

balance = (sink_c[sink_choice] - emit_c[emit_choice]).reset_index()
balance.columns = ["年份", "净碳平衡"]
balance = balance[balance["年份"].between(*year_range)]

neutral_year = balance[balance["净碳平衡"] >= 0]["年份"].min()

fig_bal = go.Figure()
# 负值（红色）
neg = balance.copy()
neg.loc[neg["净碳平衡"] > 0, "净碳平衡"] = 0
fig_bal.add_trace(go.Scatter(
    x=neg["年份"], y=neg["净碳平衡"],
    fill="tozeroy", fillcolor="rgba(231,76,60,0.25)",
    line=dict(color="rgba(231,76,60,0.8)", width=1.5),
    name="净碳排放（亏）", hoverinfo="skip",
))
# 正值（绿色）
pos = balance.copy()
pos.loc[pos["净碳平衡"] < 0, "净碳平衡"] = 0
fig_bal.add_trace(go.Scatter(
    x=pos["年份"], y=pos["净碳平衡"],
    fill="tozeroy", fillcolor="rgba(46,204,113,0.25)",
    line=dict(color="rgba(46,204,113,0.8)", width=1.5),
    name="净碳汇（盈）", hoverinfo="skip",
))
# 总线
fig_bal.add_trace(go.Scatter(
    x=balance["年份"], y=balance["净碳平衡"],
    mode="lines", line=dict(color="#FFD700", width=2),
    name="净碳平衡",
    hovertemplate="年份：%{x}<br>净碳平衡：%{y:,.0f} 万吨 CO₂<extra></extra>",
))
# 零线
fig_bal.add_hline(y=0, line_dash="dash", line_color="#aaa", line_width=1)
# 碳中和时间节点
if not pd.isna(neutral_year):
    fig_bal.add_vline(
        x=neutral_year, line_dash="dot", line_color="#2ECC71", line_width=2,
        annotation_text=f"碳中和 {int(neutral_year)} 年",
        annotation_position="top left",
        annotation_font_color="#2ECC71",
        annotation_font_size=13,
    )

fig_bal.update_layout(
    height=360,
    margin=dict(l=10, r=10, t=20, b=40),
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    legend=dict(font=dict(color="#c0d0e0"), bgcolor="rgba(0,0,0,0)"),
    xaxis=dict(showgrid=True, gridcolor="#2a3a4a", color="#8090a0", title="年份"),
    yaxis=dict(showgrid=True, gridcolor="#2a3a4a", color="#8090a0", title="万吨 CO₂"),
    font=dict(family="Noto Sans SC, Microsoft YaHei", color="#c0d0e0"),
    hovermode="x unified",
)
st.plotly_chart(fig_bal, use_container_width=True)

if not pd.isna(neutral_year):
    st.markdown(
        f'<div class="info-box">在 <span class="highlight">{sink_choice}</span> +'
        f' <span class="highlight">{emit_choice}</span> 组合下，'
        f'四川省预计于 <span class="highlight">{int(neutral_year)} 年</span> 实现碳中和。</div>',
        unsafe_allow_html=True,
    )
else:
    st.markdown(
        '<div class="info-box" style="border-left-color:#E74C3C;">在当前情景组合下，2060 年前未能实现碳中和，需进一步加大减排力度。</div>',
        unsafe_allow_html=True,
    )

# ── 阶段增长率热力图 ────────────────────────────────────
st.divider()
col_gr, col_metrics = st.columns([5, 4])
with col_gr:
    st.markdown('<div class="section-header">📊 碳汇量阶段性年均增长率</div>', unsafe_allow_html=True)
    try:
        gr = growth_df.copy()
        gr.columns = ["阶段", "生态保护情景", "自然发展情景", "城镇发展情景"]
        # 转为数值
        for c in ["生态保护情景", "自然发展情景", "城镇发展情景"]:
            gr[c] = gr[c].astype(str).str.replace("%", "").astype(float)
        fig_heat = go.Figure(go.Heatmap(
            z=gr[["生态保护情景", "自然发展情景", "城镇发展情景"]].values.tolist(),
            x=["生态保护情景", "自然发展情景", "城镇发展情景"],
            y=gr["阶段"].tolist(),
            colorscale="Greens",
            text=[[f"{v:.1f}%" for v in row] for row in gr[["生态保护情景", "自然发展情景", "城镇发展情景"]].values],
            texttemplate="%{text}",
            textfont=dict(size=14, color="white"),
            hovertemplate="%{y}<br>%{x}：%{z:.1f}%<extra></extra>",
            showscale=False,
        ))
        fig_heat.update_layout(
            height=220,
            margin=dict(l=10, r=10, t=10, b=30),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(color="#c0d0e0"),
            yaxis=dict(color="#c0d0e0"),
            font=dict(family="Noto Sans SC, Microsoft YaHei", color="#c0d0e0"),
        )
        st.plotly_chart(fig_heat, use_container_width=True)
    except Exception as e:
        st.warning(f"增长率数据格式异常：{e}")

with col_metrics:
    st.markdown('<div class="section-header">📋 2060 年情景预测值</div>', unsafe_allow_html=True)
    sink_2060 = sink_df[sink_df["年份"] == 2060].iloc[0] if 2060 in sink_df["年份"].values else None
    emit_2060 = emit_df[emit_df["年份"] == 2060].iloc[0] if 2060 in emit_df["年份"].values else None
    if sink_2060 is not None:
        c1, c2, c3 = st.columns(3)
        with c1:
            st.metric("生态保护", f"{sink_2060['生态保护情景']:,.0f}", "万吨 CO₂/年")
        with c2:
            st.metric("自然发展", f"{sink_2060['自然发展情景']:,.0f}", "万吨 CO₂/年")
        with c3:
            st.metric("城镇发展", f"{sink_2060['城镇发展情景']:,.0f}", "万吨 CO₂/年")
    st.markdown("<br>", unsafe_allow_html=True)
    if emit_2060 is not None:
        c1, c2, c3 = st.columns(3)
        with c1:
            st.metric("基准排放", f"{emit_2060['基准情景']:,.0f}", "万吨 CO₂")
        with c2:
            st.metric("低碳排放", f"{emit_2060['低碳情景']:,.0f}", "万吨 CO₂")
        with c3:
            st.metric("强化减排", f"{emit_2060['强化低碳情景']:,.0f}", "万吨 CO₂")
