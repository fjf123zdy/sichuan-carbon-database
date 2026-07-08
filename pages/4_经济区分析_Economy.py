"""
Page 4：经济区与能源分析
- 5 大经济区雷达图
- 能源消费时间序列（按城市/经济区筛选）
- GDP vs 碳汇散点图（年份可调）
- 城市人口 GDP 综合对比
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
    load_economic_zone_summary,
    load_energy_by_city,
    load_energy_long,
    load_gdp_timeseries,
    load_population_timeseries,
    load_city_carbon_sink,
    ECONOMIC_ZONE_COLORS,
)

st.set_page_config(page_title="经济区分析 - 四川碳库", layout="wide")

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

st.markdown('<div class="page-title">🏙️ 经济区与能源碳汇关联分析</div>', unsafe_allow_html=True)

# ── 数据加载 ─────────────────────────────────────────────
zone_df = load_economic_zone_summary()
energy_dict = load_energy_by_city()
energy_long = load_energy_long()
gdp_df = load_gdp_timeseries()
pop_df = load_population_timeseries()
sink_df = load_city_carbon_sink()

ZONES = ["成都平原经济区", "川南经济区", "川东北经济区", "攀西经济区", "川西北生态区"]
CITY_ZONE = {
    "成都市": "成都平原经济区", "德阳市": "成都平原经济区", "绵阳市": "成都平原经济区",
    "遂宁市": "成都平原经济区", "乐山市": "成都平原经济区", "眉山市": "成都平原经济区",
    "雅安市": "成都平原经济区", "资阳市": "成都平原经济区",
    "自贡市": "川南经济区", "泸州市": "川南经济区", "内江市": "川南经济区", "宜宾市": "川南经济区",
    "南充市": "川东北经济区", "广安市": "川东北经济区", "达州市": "川东北经济区",
    "巴中市": "川东北经济区", "广元市": "川东北经济区",
    "攀枝花市": "攀西经济区", "凉山州": "攀西经济区",
    "甘孜州": "川西北生态区", "阿坝州": "川西北生态区",
}

# ── KPI ─────────────────────────────────────────────────
c1, c2, c3, c4, c5 = st.columns(5)
zone_names = ["成都平原经济区", "川南经济区", "川东北经济区", "攀西经济区", "川西北生态区"]
short_names = ["成都平原", "川南", "川东北", "攀西", "川西北"]
for i, (col, zn, sn) in enumerate(zip([c1, c2, c3, c4, c5], zone_names, short_names)):
    row = zone_df[zone_df["经济区"] == zn]
    if not row.empty:
        gdp_val = row["GDP总和(亿元)"].values[0]
        pct = row["占全省总比例(%)"].values[0]
        with col:
            st.metric(sn, f"{gdp_val:,.0f} 亿", f"占 {pct:.1f}%")

st.markdown("")

# ── 雷达图 + 能源消费 ──────────────────────────────────────
col_radar, col_energy = st.columns([4, 5])

with col_radar:
    st.markdown('<div class="section-header">🎯 五大经济区多维度对比</div>', unsafe_allow_html=True)

    # 准备雷达数据
    gdp_2022 = gdp_df[gdp_df["年份"] == 2022].copy()
    gdp_2022["经济区"] = gdp_2022["城市"].map(CITY_ZONE)
    zone_gdp = gdp_2022.groupby("经济区")["GDP(亿元)"].sum().to_dict()

    pop_2022 = pop_df[pop_df["年份"] == 2022].copy()
    pop_2022["经济区"] = pop_2022["城市"].map(CITY_ZONE)
    zone_pop = pop_2022.groupby("经济区")["常住人口(万人)"].sum().to_dict()

    energy_2022 = energy_dict.get("总能源", pd.DataFrame())
    if not energy_2022.empty:
        e2022 = energy_2022[energy_2022["年份"] == 2022].copy()
        e2022["经济区"] = e2022["城市"].map(CITY_ZONE)
        zone_energy = e2022.groupby("经济区")["消费量_万吨标煤"].sum().to_dict()
    else:
        zone_energy = {}

    # 碳汇量（按经济区）
    sink_df2 = sink_df.copy()
    sink_df2["经济区"] = sink_df2["市州"].map(CITY_ZONE)
    zone_sink = sink_df2.groupby("经济区")["总碳汇量_万吨CO2"].sum().to_dict()

    dims = ["GDP总量\n(亿元)", "人口规模\n(万人)", "能源消费\n(万吨标煤)", "碳汇量\n(万吨CO₂)"]

    fig_radar = go.Figure()
    for zone in ZONES:
        gdp_v = zone_gdp.get(zone, 0)
        pop_v = zone_pop.get(zone, 0)
        eng_v = zone_energy.get(zone, 0)
        snk_v = zone_sink.get(zone, 0)
        raw = [gdp_v, pop_v, eng_v, snk_v]
        # 归一化（各维度最大值）
        all_max = [max(zone_gdp.values()) or 1, max(zone_pop.values()) or 1,
                   max(zone_energy.values()) if zone_energy else 1,
                   max(zone_sink.values()) or 1]
        norm = [v / m * 100 for v, m in zip(raw, all_max)]
        fig_radar.add_trace(go.Scatterpolar(
            r=norm + [norm[0]],
            theta=dims + [dims[0]],
            fill="toself",
            name=zone,
            line=dict(color=ECONOMIC_ZONE_COLORS.get(zone, "#aaa"), width=2),
            fillcolor=ECONOMIC_ZONE_COLORS.get(zone, "#aaa").replace(")", ",0.15)").replace("rgb", "rgba") if "rgb" in ECONOMIC_ZONE_COLORS.get(zone, "") else ECONOMIC_ZONE_COLORS.get(zone, "#aaa") + "26",
            opacity=0.85,
            hovertemplate=(
                f"<b>{zone}</b><br>"
                f"GDP：{gdp_v:,.0f} 亿元<br>"
                f"人口：{pop_v:,.0f} 万人<br>"
                f"能源：{eng_v:,.0f} 万吨标煤<br>"
                f"碳汇：{snk_v:,.0f} 万吨 CO₂<extra></extra>"
            ),
        ))
    fig_radar.update_layout(
        polar=dict(
            bgcolor="rgba(0,0,0,0)",
            radialaxis=dict(visible=True, color="#5a7a8a", showticklabels=False),
            angularaxis=dict(color="#c0d0e0", tickfont=dict(size=10)),
        ),
        height=420,
        margin=dict(l=20, r=20, t=30, b=20),
        paper_bgcolor="rgba(0,0,0,0)",
        legend=dict(font=dict(color="#c0d0e0", size=10), bgcolor="rgba(0,0,0,0)", x=0.5, y=-0.12, orientation="h", xanchor="center"),
        font=dict(family="Noto Sans SC, Microsoft YaHei", color="#c0d0e0"),
        showlegend=True,
    )
    st.plotly_chart(fig_radar, use_container_width=True)

with col_energy:
    st.markdown('<div class="section-header">⚡ 能源消费时间序列（2009–2022）</div>', unsafe_allow_html=True)

    view_mode = st.radio("分组方式", ["按经济区", "按城市"], horizontal=True, key="energy_mode")

    ENERGY_COLORS = {
        "煤炭": "#c0392b",
        "石油": "#e67e22",
        "天然气": "#3498db",
        "电力": "#f1c40f",
    }

    if view_mode == "按经济区":
        sel_zone = st.selectbox("选择经济区", ZONES, key="energy_zone")
        # 找该经济区的城市
        cities_in_zone = [c for c, z in CITY_ZONE.items() if z == sel_zone]

        fig_en = go.Figure()
        for en_type in ["煤炭", "石油", "天然气", "电力"]:
            en_df = energy_dict.get(en_type, pd.DataFrame())
            if en_df.empty:
                continue
            zone_en = en_df[en_df["城市"].isin(cities_in_zone)].groupby("年份")["消费量_万吨标煤"].sum().reset_index()
            zone_en = zone_en.sort_values("年份")
            fig_en.add_trace(go.Scatter(
                x=zone_en["年份"], y=zone_en["消费量_万吨标煤"],
                name=en_type, mode="lines",
                line=dict(color=ENERGY_COLORS[en_type], width=2.5),
                hovertemplate=f"<b>{en_type}</b><br>年份：%{{x}}<br>消费量：%{{y:,.0f}} 万吨标煤<extra></extra>",
            ))
    else:
        all_cities = sorted(CITY_ZONE.keys())
        sel_city = st.selectbox("选择城市", all_cities, key="energy_city")
        fig_en = go.Figure()
        for en_type in ["煤炭", "石油", "天然气", "电力"]:
            en_df = energy_dict.get(en_type, pd.DataFrame())
            if en_df.empty:
                continue
            city_en = en_df[en_df["城市"] == sel_city].sort_values("年份")
            fig_en.add_trace(go.Scatter(
                x=city_en["年份"], y=city_en["消费量_万吨标煤"],
                name=en_type, mode="lines+markers",
                line=dict(color=ENERGY_COLORS[en_type], width=2.5),
                marker=dict(size=6),
                hovertemplate=f"<b>{en_type}</b><br>年份：%{{x}}<br>消费量：%{{y:,.0f}} 万吨标煤<extra></extra>",
            ))

    fig_en.update_layout(
        height=420,
        margin=dict(l=10, r=10, t=10, b=40),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(font=dict(color="#c0d0e0"), bgcolor="rgba(0,0,0,0)", orientation="h", y=-0.15),
        xaxis=dict(showgrid=True, gridcolor="#2a3a4a", color="#8090a0", title="年份", dtick=2),
        yaxis=dict(showgrid=True, gridcolor="#2a3a4a", color="#8090a0", title="万吨标煤"),
        font=dict(family="Noto Sans SC, Microsoft YaHei", color="#c0d0e0"),
        hovermode="x unified",
    )
    st.plotly_chart(fig_en, use_container_width=True)

# ── GDP × 碳汇散点图 ─────────────────────────────────────
st.divider()
col_scatter, col_coal = st.columns([5, 4])

with col_scatter:
    st.markdown('<div class="section-header">💹 GDP vs 碳汇量关系（21 市州）</div>', unsafe_allow_html=True)

    avail_years = sorted(gdp_df["年份"].dropna().unique().tolist())
    sel_yr = st.select_slider("选择年份", options=[int(y) for y in avail_years], value=2022, key="scatter_yr")

    gdp_yr = gdp_df[gdp_df["年份"] == sel_yr].copy()
    pop_yr = pop_df[pop_df["年份"] == sel_yr].copy()
    # 合并
    merged = gdp_yr.merge(pop_yr[["城市", "常住人口(万人)"]], on="城市", how="left")
    # 加碳汇
    sink_map = sink_df.set_index("市州")["总碳汇量_万吨CO2"].to_dict()
    merged["碳汇量_万吨CO2"] = merged["城市"].map(sink_map)
    merged = merged.dropna(subset=["GDP(亿元)", "碳汇量_万吨CO2"])
    merged["经济区"] = merged["经济区"].fillna("其他")

    fig_scatter = px.scatter(
        merged,
        x="GDP(亿元)",
        y="碳汇量_万吨CO2",
        size="常住人口(万人)",
        color="经济区",
        color_discrete_map=ECONOMIC_ZONE_COLORS,
        hover_name="城市",
        hover_data={"常住人口(万人)": ":.0f", "GDP(亿元)": ":,.0f", "碳汇量_万吨CO2": ":,.0f"},
        labels={"GDP(亿元)": "GDP（亿元）", "碳汇量_万吨CO2": "碳汇量（万吨 CO₂）"},
        size_max=55,
        log_x=True,
    )
    fig_scatter.update_traces(
        marker=dict(opacity=0.8, line=dict(width=1, color="rgba(255,255,255,0.3)")),
        hovertemplate="<b>%{hovertext}</b><br>GDP：%{x:,.0f} 亿元<br>碳汇：%{y:,.0f} 万吨<extra></extra>",
    )
    fig_scatter.update_layout(
        height=380,
        margin=dict(l=10, r=10, t=10, b=40),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(font=dict(color="#c0d0e0", size=10), bgcolor="rgba(0,0,0,0)"),
        xaxis=dict(showgrid=True, gridcolor="#2a3a4a", color="#8090a0", title="GDP（亿元，对数坐标）"),
        yaxis=dict(showgrid=True, gridcolor="#2a3a4a", color="#8090a0", title="碳汇量（万吨 CO₂）"),
        font=dict(family="Noto Sans SC, Microsoft YaHei", color="#c0d0e0"),
    )
    st.plotly_chart(fig_scatter, use_container_width=True)

with col_coal:
    st.markdown('<div class="section-header">🏭 煤炭消费总量排名（2022年）</div>', unsafe_allow_html=True)

    coal_df = energy_dict.get("煤炭", pd.DataFrame())
    if not coal_df.empty:
        coal_2022 = coal_df[coal_df["年份"] == 2022].sort_values("消费量_万吨标煤", ascending=True)
        coal_2022 = coal_2022.head(15)
        coal_2022["经济区"] = coal_2022["城市"].map(CITY_ZONE).fillna("其他")

        fig_coal = go.Figure(go.Bar(
            x=coal_2022["消费量_万吨标煤"],
            y=coal_2022["城市"],
            orientation="h",
            marker_color=[ECONOMIC_ZONE_COLORS.get(z, "#aaa") for z in coal_2022["经济区"]],
            text=coal_2022["消费量_万吨标煤"].apply(lambda v: f"{v:,.0f}"),
            textposition="outside",
            textfont=dict(size=9),
            hovertemplate="<b>%{y}</b><br>煤炭消费：%{x:,.0f} 万吨标煤<extra></extra>",
        ))
        fig_coal.update_layout(
            height=380,
            margin=dict(l=10, r=60, t=10, b=30),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(showgrid=True, gridcolor="#2a3a4a", color="#8090a0", title="万吨标煤"),
            yaxis=dict(color="#c0d0e0", tickfont=dict(size=10)),
            font=dict(family="Noto Sans SC, Microsoft YaHei", color="#c0d0e0"),
        )
        st.plotly_chart(fig_coal, use_container_width=True)

# ── 川西北生态区专项 ─────────────────────────────────────
st.divider()
st.markdown('<div class="section-header">🏔️ 川西北生态区专项（阿坝州 + 甘孜州）</div>', unsafe_allow_html=True)

eco_cities = ["甘孜州", "阿坝州"]
eco_sink = sum(sink_df[sink_df["市州"].isin(eco_cities)]["总碳汇量_万吨CO2"].values)
eco_gdp = zone_df[zone_df["经济区"] == "川西北生态区"]["GDP总和(亿元)"].values
province_total_sink = sink_df["总碳汇量_万吨CO2"].sum()

col_e1, col_e2, col_e3, col_e4 = st.columns(4)
with col_e1:
    st.metric("川西北碳汇量", f"{eco_sink:,.0f} 万吨", f"占全省 {eco_sink/province_total_sink*100:.1f}%")
with col_e2:
    if len(eco_gdp) > 0:
        st.metric("川西北 GDP", f"{eco_gdp[0]:,.0f} 亿元", "仅占全省 1.8%")
with col_e3:
    ratio = eco_sink / (eco_gdp[0] if len(eco_gdp) > 0 and eco_gdp[0] > 0 else 1)
    st.metric("碳汇/GDP 比率", f"{ratio:.1f}", "万吨/亿元，远高于平均")
with col_e4:
    st.metric("森林覆盖特征", "高碳汇", "低排放、强生态功能")

st.markdown(
    '<div class="info-box">川西北生态区（甘孜州 + 阿坝州）GDP 仅占全省 <b>1.8%</b>，但碳汇量占全省约 '
    f'<b>{eco_sink/province_total_sink*100:.0f}%</b>，体现出"生态高价值、经济低强度"的典型特征，'
    '是全省碳中和战略的核心生态屏障。</div>',
    unsafe_allow_html=True,
)
