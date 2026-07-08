"""
Page 5：全量数据查询与导出
- 数据集选择
- 多维过滤
- 交互式表格
- CSV/Excel 导出
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import pandas as pd
import numpy as np
import io

from data_loader import (
    load_city_carbon_sink,
    load_district_carbon_sink,
    load_sink_scenarios,
    load_emission_scenarios,
    load_carbon_storage,
    load_carbon_storage_total,
    load_gdp_timeseries,
    load_population_timeseries,
    load_energy_by_city,
    load_economic_zone_summary,
)

st.set_page_config(page_title="数据查询 - 四川碳库", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@300;400;500;700&display=swap');
html,body,[class*="css"]{font-family:'Noto Sans SC','Microsoft YaHei',sans-serif!important;}
.page-title{font-size:1.5rem;font-weight:700;color:#e8f4f0;border-left:4px solid #2ECC71;padding-left:12px;margin-bottom:1.2rem;}
.section-header{font-size:1rem;font-weight:600;color:#b8d4e8;border-bottom:1px solid #2ECC7133;padding-bottom:6px;margin:1rem 0 0.6rem 0;}
.info-box{background:#1a2e3d;border-left:3px solid #2ECC71;border-radius:6px;padding:0.8rem 1rem;font-size:0.88rem;color:#c8dce8;line-height:1.7;}
.stat-num{color:#2ECC71;font-weight:700;font-size:1.1rem;}
footer{visibility:hidden;}
/* 表格样式 */
div[data-testid="stDataFrame"] {background: #1a2530 !important; border-radius: 8px;}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="page-title">🔍 全量数据查询与导出</div>', unsafe_allow_html=True)

# ── 数据集定义 ────────────────────────────────────────────
DATASETS = {
    "市州碳汇量汇总（21市州）": "city_sink",
    "区县碳汇量（185区县）": "district_sink",
    "碳汇量情景预测（2020–2060）": "sink_scenario",
    "碳排放量情景预测（2011–2060）": "emit_scenario",
    "碳储量结构（地表类型）": "storage",
    "碳储量总量（情景汇总）": "storage_total",
    "GDP 时间序列（2008–2024）": "gdp",
    "人口时间序列（2008–2024）": "population",
    "煤炭消费量（2009–2022）": "energy_coal",
    "石油消费量（2009–2022）": "energy_oil",
    "天然气消费量（2009–2022）": "energy_gas",
    "电力消费量（2009–2022）": "energy_elec",
    "总能源消费量（2009–2022）": "energy_total",
    "经济区综合分析": "zone_summary",
}

@st.cache_data
def get_dataset(key: str) -> pd.DataFrame:
    if key == "city_sink":
        return load_city_carbon_sink()
    elif key == "district_sink":
        return load_district_carbon_sink()
    elif key == "sink_scenario":
        df = load_sink_scenarios()
        for col in ["生态保护情景", "自然发展情景", "城镇发展情景"]:
            df[col] = df[col] * 100
        df = df.rename(columns={c: c + "（万吨CO₂）" for c in ["生态保护情景", "自然发展情景", "城镇发展情景"]})
        return df
    elif key == "emit_scenario":
        return load_emission_scenarios()
    elif key == "storage":
        return load_carbon_storage()
    elif key == "storage_total":
        return load_carbon_storage_total()
    elif key == "gdp":
        return load_gdp_timeseries()
    elif key == "population":
        return load_population_timeseries()
    elif key == "zone_summary":
        return load_economic_zone_summary()
    elif key in ["energy_coal", "energy_oil", "energy_gas", "energy_elec", "energy_total"]:
        energy_map = {"energy_coal": "煤炭", "energy_oil": "石油", "energy_gas": "天然气",
                      "energy_elec": "电力", "energy_total": "总能源"}
        ed = load_energy_by_city()
        return ed.get(energy_map[key], pd.DataFrame())
    return pd.DataFrame()


# ── 选择数据集 ─────────────────────────────────────────────
col_sel, col_info = st.columns([3, 2])
with col_sel:
    sel_name = st.selectbox("选择数据集", list(DATASETS.keys()), key="ds_sel")
    ds_key = DATASETS[sel_name]
    df = get_dataset(ds_key)

with col_info:
    if not df.empty:
        st.markdown(
            f'<div class="info-box">'
            f'📋 已选数据集：<b>{sel_name}</b><br/>'
            f'行数：<span class="stat-num">{len(df):,}</span> 行 &nbsp;|&nbsp; '
            f'列数：<span class="stat-num">{len(df.columns)}</span> 列'
            f'</div>',
            unsafe_allow_html=True,
        )

# ── 过滤面板 ───────────────────────────────────────────────
st.markdown('<div class="section-header">🔧 筛选条件</div>', unsafe_allow_html=True)
filtered_df = df.copy()

if not df.empty:
    col_filters = st.columns(4)
    filter_idx = 0

    # 通用：文本列过滤
    text_cols = [c for c in df.columns if df[c].dtype == object]
    for col_name in text_cols[:3]:
        with col_filters[filter_idx % 4]:
            unique_vals = sorted(df[col_name].dropna().unique().tolist())
            if len(unique_vals) <= 50:
                sel = st.multiselect(f"{col_name}", unique_vals, key=f"filter_{col_name}")
                if sel:
                    filtered_df = filtered_df[filtered_df[col_name].isin(sel)]
        filter_idx += 1

    # 通用：数值列范围过滤
    num_cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c]) and c not in ["年份"]]
    if num_cols:
        main_num = num_cols[0]
        with col_filters[filter_idx % 4]:
            mn, mx = float(df[main_num].min()), float(df[main_num].max())
            if mn < mx:
                rng = st.slider(
                    f"{main_num} 范围",
                    mn, mx, (mn, mx),
                    key=f"slider_{main_num}",
                    format="%.1f",
                )
                filtered_df = filtered_df[filtered_df[main_num].between(*rng)]
        filter_idx += 1

    # 年份过滤
    if "年份" in df.columns:
        years = sorted(df["年份"].dropna().unique().tolist())
        if len(years) > 1:
            with col_filters[filter_idx % 4]:
                yr_range = st.slider(
                    "年份范围",
                    int(min(years)), int(max(years)),
                    (int(min(years)), int(max(years))),
                    key="yr_filter",
                )
                filtered_df = filtered_df[filtered_df["年份"].between(*yr_range)]

# ── 统计摘要 ──────────────────────────────────────────────
if not filtered_df.empty:
    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("筛选结果行数", f"{len(filtered_df):,}")
    with c2:
        num_cols2 = [c for c in filtered_df.columns if pd.api.types.is_numeric_dtype(filtered_df[c])]
        if num_cols2:
            col_sel2 = st.selectbox("汇总列", num_cols2, key="agg_col")
    with c3:
        if num_cols2:
            st.metric(
                f"{col_sel2} 合计",
                f"{filtered_df[col_sel2].sum():,.2f}",
            )

# ── 数据表格 ──────────────────────────────────────────────
st.markdown('<div class="section-header">📄 数据明细</div>', unsafe_allow_html=True)

if not filtered_df.empty:
    # 格式化数值列
    display_df = filtered_df.copy()
    for c in display_df.select_dtypes(include=[np.number]).columns:
        if display_df[c].abs().max() > 1000:
            display_df[c] = display_df[c].map(lambda v: f"{v:,.2f}" if pd.notna(v) else "")
        else:
            display_df[c] = display_df[c].map(lambda v: f"{v:.4f}" if pd.notna(v) else "")

    st.dataframe(
        display_df,
        use_container_width=True,
        height=450,
        hide_index=False,
    )
else:
    st.info("无满足条件的数据")

# ── 导出 ─────────────────────────────────────────────────
st.divider()
st.markdown('<div class="section-header">💾 数据导出</div>', unsafe_allow_html=True)
col_dl1, col_dl2, col_dl3 = st.columns([2, 2, 4])

with col_dl1:
    if not filtered_df.empty:
        csv_bytes = filtered_df.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
        st.download_button(
            label="⬇ 下载 CSV",
            data=csv_bytes,
            file_name=f"{sel_name.split('（')[0]}.csv",
            mime="text/csv",
        )

with col_dl2:
    if not filtered_df.empty:
        buf = io.BytesIO()
        with pd.ExcelWriter(buf, engine="openpyxl") as writer:
            filtered_df.to_excel(writer, index=False, sheet_name="数据")
        buf.seek(0)
        st.download_button(
            label="⬇ 下载 Excel",
            data=buf.read(),
            file_name=f"{sel_name.split('（')[0]}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

with col_dl3:
    st.markdown(
        '<div class="info-box" style="margin-top:0;">导出当前筛选结果。CSV 格式使用 UTF-8 BOM 编码，可在 Excel 中直接打开中文无乱码。</div>',
        unsafe_allow_html=True,
    )

# ── 各数据集统计卡 ─────────────────────────────────────────
st.divider()
st.markdown('<div class="section-header">📊 数据资产一览</div>', unsafe_allow_html=True)

stats = [
    ("市州级碳汇", "21 个市州", "2024 年实测"),
    ("区县级碳汇", "185 个区县", "GIS 栅格结果"),
    ("碳汇情景", "3 情景 × 41 年", "2020–2060"),
    ("碳排放情景", "3 情景 × 50 年", "2011–2060"),
    ("碳储量结构", "3情景 × 6地类 × 5节点", "PLUS 模型"),
    ("GDP 数据", "21 城市 × 17 年", "2008–2024"),
    ("人口数据", "21 城市 × 17 年", "2008–2024"),
    ("能源消费", "4 类 × 21 城 × 14 年", "2009–2022"),
]
cols = st.columns(4)
for i, (title, val, note) in enumerate(stats):
    with cols[i % 4]:
        st.markdown(
            f"""
<div style="background:#1a2e3d;border:1px solid #2ECC7133;border-radius:10px;
padding:0.8rem 1rem;margin-bottom:0.8rem;text-align:center;">
<div style="color:#2ECC71;font-size:1rem;font-weight:700;">{title}</div>
<div style="color:#e8f4f0;font-size:0.9rem;margin:4px 0;">{val}</div>
<div style="color:#5a7a8a;font-size:0.78rem;">{note}</div>
</div>
""", unsafe_allow_html=True
        )
