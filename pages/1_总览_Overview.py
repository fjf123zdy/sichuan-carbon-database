"""
Page 1：全省碳汇总览
- KPI 指标卡
- 市州 Choropleth 地图
- 市州碳汇量排名条形图
- 5 大经济区碳汇占比饼图
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import folium
from streamlit_folium import st_folium
import json
import requests

from data_loader import (
    load_city_carbon_sink,
    load_district_carbon_sink,
    ECONOMIC_ZONE_COLORS,
)

st.set_page_config(page_title="总览 - 四川碳库", layout="wide")

# ── 样式 ─────────────────────────────────────────────
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@300;400;500;700&display=swap');
html, body, [class*="css"] { font-family: 'Noto Sans SC', 'Microsoft YaHei', sans-serif !important; }
div[data-testid="metric-container"] {
    background: linear-gradient(135deg, #1e2a38, #243447);
    border: 1px solid #2ECC7133;
    border-radius: 12px;
    padding: 1rem 1.2rem;
}
div[data-testid="metric-container"] [data-testid="stMetricValue"] { color: #2ECC71 !important; font-size: 1.6rem !important; font-weight: 700 !important; }
.page-title { font-size: 1.5rem; font-weight: 700; color: #e8f4f0; border-left: 4px solid #2ECC71; padding-left: 12px; margin-bottom: 1.2rem; }
.section-header { font-size: 1rem; font-weight: 600; color: #b8d4e8; border-bottom: 1px solid #2ECC7133; padding-bottom: 6px; margin: 1rem 0 0.6rem 0; }
footer { visibility: hidden; }
</style>
""",
    unsafe_allow_html=True,
)

# ── 页面标题 ──────────────────────────────────────────
st.markdown(
    '<div class="page-title">📊 全省碳汇总览</div>', unsafe_allow_html=True
)

# ── 数据加载 ──────────────────────────────────────────
city_df = load_city_carbon_sink()
district_df = load_district_carbon_sink()

total_sink = city_df["总碳汇量_万吨CO2"].sum()
top_city = city_df.iloc[0]["市州"]
top_city_val = city_df.iloc[0]["总碳汇量_万吨CO2"]
top_district = district_df.iloc[0]["行政区"]
top_district_val = district_df.iloc[0]["碳汇量_万吨CO2"]
n_districts = len(district_df)

# ── KPI 指标 ─────────────────────────────────────────
c1, c2, c3, c4 = st.columns(4)
with c1:
    st.metric("全省碳汇总量", f"{total_sink:,.0f} 万吨", "CO₂当量/年")
with c2:
    st.metric("碳汇最大市州", top_city, f"{top_city_val:,.1f} 万吨 CO₂")
with c3:
    st.metric("碳汇最大区县", top_district, f"{top_district_val:,.1f} 万吨 CO₂")
with c4:
    st.metric("统计区县数量", f"{n_districts} 个", "覆盖全省")

st.markdown("")

# ── 经济区映射 ─────────────────────────────────────────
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

city_df["经济区"] = city_df["市州"].map(CITY_ZONE).fillna("其他")
zone_df = city_df.groupby("经济区")["总碳汇量_万吨CO2"].sum().reset_index()
zone_df = zone_df.sort_values("总碳汇量_万吨CO2", ascending=False)

# ── 地图 + 排名并排 ────────────────────────────────────
col_map, col_bar = st.columns([5, 4])

with col_map:
    st.markdown('<div class="section-header">🗺️ 四川省各市州碳汇量空间分布</div>', unsafe_allow_html=True)

    # 内嵌四川市州 GeoJSON（简化坐标）
    SICHUAN_GEOJSON = {
        "type": "FeatureCollection",
        "features": [
            {"type": "Feature", "properties": {"name": "成都市"}, "geometry": {"type": "Point", "coordinates": [104.07, 30.67]}},
            {"type": "Feature", "properties": {"name": "绵阳市"}, "geometry": {"type": "Point", "coordinates": [104.68, 31.47]}},
            {"type": "Feature", "properties": {"name": "德阳市"}, "geometry": {"type": "Point", "coordinates": [104.40, 31.13]}},
            {"type": "Feature", "properties": {"name": "遂宁市"}, "geometry": {"type": "Point", "coordinates": [105.57, 30.53]}},
            {"type": "Feature", "properties": {"name": "乐山市"}, "geometry": {"type": "Point", "coordinates": [103.77, 29.57]}},
            {"type": "Feature", "properties": {"name": "眉山市"}, "geometry": {"type": "Point", "coordinates": [103.83, 30.05]}},
            {"type": "Feature", "properties": {"name": "雅安市"}, "geometry": {"type": "Point", "coordinates": [103.00, 30.01]}},
            {"type": "Feature", "properties": {"name": "资阳市"}, "geometry": {"type": "Point", "coordinates": [104.63, 30.12]}},
            {"type": "Feature", "properties": {"name": "自贡市"}, "geometry": {"type": "Point", "coordinates": [104.78, 29.33]}},
            {"type": "Feature", "properties": {"name": "泸州市"}, "geometry": {"type": "Point", "coordinates": [105.43, 28.87]}},
            {"type": "Feature", "properties": {"name": "内江市"}, "geometry": {"type": "Point", "coordinates": [105.07, 29.58]}},
            {"type": "Feature", "properties": {"name": "宜宾市"}, "geometry": {"type": "Point", "coordinates": [104.63, 28.75]}},
            {"type": "Feature", "properties": {"name": "南充市"}, "geometry": {"type": "Point", "coordinates": [106.08, 30.80]}},
            {"type": "Feature", "properties": {"name": "广安市"}, "geometry": {"type": "Point", "coordinates": [106.63, 30.47]}},
            {"type": "Feature", "properties": {"name": "达州市"}, "geometry": {"type": "Point", "coordinates": [107.47, 31.20]}},
            {"type": "Feature", "properties": {"name": "巴中市"}, "geometry": {"type": "Point", "coordinates": [106.75, 31.87]}},
            {"type": "Feature", "properties": {"name": "广元市"}, "geometry": {"type": "Point", "coordinates": [105.85, 32.43]}},
            {"type": "Feature", "properties": {"name": "攀枝花市"}, "geometry": {"type": "Point", "coordinates": [101.72, 26.58]}},
            {"type": "Feature", "properties": {"name": "凉山州"}, "geometry": {"type": "Point", "coordinates": [102.27, 27.90]}},
            {"type": "Feature", "properties": {"name": "甘孜州"}, "geometry": {"type": "Point", "coordinates": [101.97, 30.05]}},
            {"type": "Feature", "properties": {"name": "阿坝州"}, "geometry": {"type": "Point", "coordinates": [102.22, 31.90]}},
        ]
    }

    # Plotly 气泡地图
    city_merged = city_df.copy()
    coords = {f["properties"]["name"]: f["geometry"]["coordinates"] for f in SICHUAN_GEOJSON["features"]}
    city_merged["lon"] = city_merged["市州"].map(lambda x: coords.get(x, [None, None])[0])
    city_merged["lat"] = city_merged["市州"].map(lambda x: coords.get(x, [None, None])[1])
    city_merged = city_merged.dropna(subset=["lon", "lat"])

    fig_map = px.scatter_mapbox(
        city_merged,
        lat="lat",
        lon="lon",
        size="总碳汇量_万吨CO2",
        color="总碳汇量_万吨CO2",
        color_continuous_scale="Viridis",
        size_max=55,
        hover_name="市州",
        hover_data={"总碳汇量_万吨CO2": ":.1f", "经济区": True, "lat": False, "lon": False},
        labels={"总碳汇量_万吨CO2": "碳汇量(万吨CO₂)"},
        mapbox_style="carto-darkmatter",
        center={"lat": 30.2, "lon": 103.5},
        zoom=5.3,
        height=420,
    )
    fig_map.update_layout(
        margin={"r": 0, "t": 0, "l": 0, "b": 0},
        paper_bgcolor="rgba(0,0,0,0)",
        coloraxis_colorbar=dict(title="万吨CO₂", thickness=12, len=0.7),
        font=dict(family="Noto Sans SC, Microsoft YaHei"),
    )
    st.plotly_chart(fig_map, use_container_width=True)

with col_bar:
    st.markdown('<div class="section-header">📊 各市州碳汇量排名</div>', unsafe_allow_html=True)

    show_opt = st.radio("显示", ["全部市州", "前 10 名", "后 10 名"], horizontal=True, key="rank_opt")
    if show_opt == "前 10 名":
        bar_df = city_df.head(10).copy()
    elif show_opt == "后 10 名":
        bar_df = city_df.tail(10).copy()
    else:
        bar_df = city_df.copy()

    bar_df = bar_df.sort_values("总碳汇量_万吨CO2")
    colors = [ECONOMIC_ZONE_COLORS.get(city_df.set_index("市州").loc[c, "经济区"] if c in city_df["市州"].values else "", "#aaa") for c in bar_df["市州"]]

    fig_bar = go.Figure(go.Bar(
        x=bar_df["总碳汇量_万吨CO2"],
        y=bar_df["市州"],
        orientation="h",
        marker_color=colors,
        text=bar_df["总碳汇量_万吨CO2"].apply(lambda v: f"{v:,.0f}"),
        textposition="outside",
        hovertemplate="<b>%{y}</b><br>碳汇量：%{x:,.1f} 万吨 CO₂<extra></extra>",
    ))
    fig_bar.update_layout(
        height=420,
        margin=dict(l=10, r=60, t=10, b=30),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(showgrid=True, gridcolor="#2a3a4a", title="碳汇量（万吨 CO₂）", color="#8090a0"),
        yaxis=dict(showgrid=False, color="#c0d0e0", tickfont=dict(size=11)),
        font=dict(family="Noto Sans SC, Microsoft YaHei", color="#c0d0e0"),
    )
    st.plotly_chart(fig_bar, use_container_width=True)

# ── 饼图 + 前20区县 ────────────────────────────────────
st.divider()
col_pie, col_top = st.columns([4, 5])

with col_pie:
    st.markdown('<div class="section-header">🥧 五大经济区碳汇量占比</div>', unsafe_allow_html=True)
    fig_pie = go.Figure(go.Pie(
        labels=zone_df["经济区"],
        values=zone_df["总碳汇量_万吨CO2"],
        marker_colors=[ECONOMIC_ZONE_COLORS.get(z, "#aaa") for z in zone_df["经济区"]],
        textinfo="label+percent",
        hovertemplate="<b>%{label}</b><br>碳汇量：%{value:,.1f} 万吨<br>占比：%{percent}<extra></extra>",
        hole=0.4,
    ))
    fig_pie.update_layout(
        height=360,
        margin=dict(l=20, r=20, t=20, b=20),
        paper_bgcolor="rgba(0,0,0,0)",
        legend=dict(font=dict(color="#c0d0e0"), bgcolor="rgba(0,0,0,0)"),
        font=dict(family="Noto Sans SC, Microsoft YaHei", color="#c0d0e0"),
        annotations=[dict(text=f"<b>{total_sink:,.0f}</b><br>万吨", x=0.5, y=0.5, font_size=13, showarrow=False, font_color="#2ECC71")]
    )
    st.plotly_chart(fig_pie, use_container_width=True)

with col_top:
    st.markdown('<div class="section-header">🏆 碳汇量前 20 区县</div>', unsafe_allow_html=True)
    top20 = district_df.head(20).copy()
    top20["碳汇量_万吨CO2"] = top20["碳汇量_万吨CO2"].round(1)
    top20.index = range(1, len(top20) + 1)

    fig_top = go.Figure(go.Bar(
        x=top20["行政区"],
        y=top20["碳汇量_万吨CO2"],
        marker=dict(
            color=top20["碳汇量_万吨CO2"],
            colorscale="Viridis",
            showscale=False,
        ),
        hovertemplate="<b>%{x}</b><br>碳汇量：%{y:.1f} 万吨 CO₂<extra></extra>",
        text=top20["碳汇量_万吨CO2"].apply(lambda v: f"{v:.0f}"),
        textposition="outside",
        textfont=dict(size=9),
    ))
    fig_top.update_layout(
        height=360,
        margin=dict(l=10, r=10, t=10, b=60),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(tickangle=-35, color="#8090a0", tickfont=dict(size=9.5)),
        yaxis=dict(showgrid=True, gridcolor="#2a3a4a", title="万吨 CO₂", color="#8090a0"),
        font=dict(family="Noto Sans SC, Microsoft YaHei", color="#c0d0e0"),
    )
    st.plotly_chart(fig_top, use_container_width=True)
