"""
四川省碳库数据加载与清洗模块
统一读取所有 Excel 数据并缓存
"""

import os
import pandas as pd
import numpy as np
import streamlit as st

# 数据目录：优先使用同仓库内的 data/ 目录（用于云端部署），
# 若不存在则回退到本地 ../数据集/ 目录（用于本地开发）
_base = os.path.dirname(os.path.abspath(__file__))
_repo_data = os.path.join(_base, "data")
_local_data = os.path.join(_base, "..", "数据集")
DATA_DIR = _repo_data if os.path.isdir(_repo_data) else _local_data


def _path(filename: str) -> str:
    return os.path.join(DATA_DIR, filename)


@st.cache_data(ttl=3600)
def load_city_carbon_sink() -> pd.DataFrame:
    """市州碳汇量汇总 — 21 个市州"""
    df = pd.read_excel(_path("四川省各市州碳汇量汇总.xlsx"), sheet_name="市州碳汇汇总")
    df = df[["市州", "总碳汇量", "总碳汇量.1"]].copy()
    df.columns = ["市州", "总碳汇量_tC", "总碳汇量_万吨CO2"]
    df = df.dropna(subset=["市州"])
    # 规范化市州名称（与 GeoJSON 对应）
    name_map = {
        "甘孜藏族自治州": "甘孜州",
        "凉山彝族自治州": "凉山州",
        "阿坝藏族羌族自治州": "阿坝州",
    }
    df["市州"] = df["市州"].replace(name_map)
    df["总碳汇量_万吨CO2"] = pd.to_numeric(df["总碳汇量_万吨CO2"], errors="coerce")
    df = df.sort_values("总碳汇量_万吨CO2", ascending=False).reset_index(drop=True)
    return df


@st.cache_data(ttl=3600)
def load_district_carbon_sink() -> pd.DataFrame:
    """区县级碳汇量 — 185 个区县"""
    df = pd.read_excel(_path("各行政区碳汇量_栅格计算结果.xlsx"))
    df.columns = ["行政区", "碳汇量_tC"]
    df = df.dropna(subset=["行政区"])
    # 去掉汇总行
    df = df[df["行政区"].astype(str).str.strip() != "合计"]
    df["碳汇量_tC"] = pd.to_numeric(df["碳汇量_tC"], errors="coerce")
    df["碳汇量_万吨CO2"] = df["碳汇量_tC"] / 1e4
    df = df.sort_values("碳汇量_tC", ascending=False).reset_index(drop=True)
    return df


@st.cache_data(ttl=3600)
def load_sink_scenarios() -> pd.DataFrame:
    """碳汇量情景预测 2020-2060，单位 Mt CO₂当量"""
    df = pd.read_excel(
        _path("PLUS_INVEST碳汇量数据.xlsx"), sheet_name="碳汇量数据(Mt CO₂当量)"
    )
    df = df[["年份", "生态保护情景", "自然发展情景", "城镇发展情景"]].copy()
    df = df.dropna(subset=["年份"])
    df["年份"] = df["年份"].astype(int)
    for col in ["生态保护情景", "自然发展情景", "城镇发展情景"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


@st.cache_data(ttl=3600)
def load_sink_growth_rates() -> pd.DataFrame:
    """碳汇阶段性增长率"""
    df = pd.read_excel(_path("PLUS_INVEST碳汇量数据.xlsx"), sheet_name="阶段性增长率")
    return df


@st.cache_data(ttl=3600)
def load_emission_scenarios() -> pd.DataFrame:
    """碳排放情景预测 2011-2060，单位 万吨CO₂"""
    df = pd.read_excel(
        _path("碳排放量_情景预测结果.xlsx"),
        sheet_name="基于省级数据的CO2排放量情景预测",
    )
    df = df.iloc[:, :4].copy()
    df.columns = ["年份", "基准情景", "低碳情景", "强化低碳情景"]
    df = df.dropna(subset=["年份"])
    df["年份"] = df["年份"].astype(int)
    for col in ["基准情景", "低碳情景", "强化低碳情景"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    # 只保留有效年份行
    df = df[df["年份"].between(2011, 2060)]
    return df


@st.cache_data(ttl=3600)
def load_carbon_storage() -> pd.DataFrame:
    """碳储量 PLUS 结果 — 3情景 × 6地类 × 5时间节点，单位 亿吨CO₂"""
    df = pd.read_excel(_path("碳储量_PLUS计算结果.xlsx"))
    # 转为长格式
    years = ["2020年", "2035年", "2040年", "2050年", "2060年"]
    df_long = df.melt(
        id_vars=["情景", "地类"],
        value_vars=years,
        var_name="年份",
        value_name="碳储量_亿吨CO2",
    )
    df_long["年份"] = df_long["年份"].str.replace("年", "").astype(int)
    df_long = df_long[df_long["地类"] != "总计"]
    return df_long


@st.cache_data(ttl=3600)
def load_carbon_storage_total() -> pd.DataFrame:
    """碳储量总计行"""
    df = pd.read_excel(_path("碳储量_PLUS计算结果.xlsx"))
    years = ["2020年", "2035年", "2040年", "2050年", "2060年"]
    total = df[df["地类"] == "总计"].copy()
    total_long = total.melt(
        id_vars=["情景"],
        value_vars=years,
        var_name="年份",
        value_name="碳储量_亿吨CO2",
    )
    total_long["年份"] = total_long["年份"].str.replace("年", "").astype(int)
    return total_long


@st.cache_data(ttl=3600)
def load_energy_by_city() -> dict:
    """
    各市州四类能源消费量，2009-2022，单位 万吨标煤
    Returns dict: {'煤炭': df, '石油': df, '天然气': df, '电力': df, '总能源': df}
    """
    sheets = {
        "煤炭": "煤炭消费量分配汇总",
        "石油": "石油消费量分配汇总",
        "天然气": "天然气消费量分配汇总",
        "电力": "电力消费量分配汇总",
        "总能源": "能源消费量分配汇总",
    }
    result = {}
    for name, sheet in sheets.items():
        df = pd.read_excel(_path("论文数据_新版.xlsx"), sheet_name=sheet)
        years = [c for c in df.columns if isinstance(c, int)]
        df = df[["城市"] + years].copy()
        # 转长格式
        df_long = df.melt(id_vars=["城市"], var_name="年份", value_name="消费量_万吨标煤")
        df_long["年份"] = df_long["年份"].astype(int)
        df_long["能源类型"] = name
        result[name] = df_long
    return result


@st.cache_data(ttl=3600)
def load_energy_long() -> pd.DataFrame:
    """所有能源合并为一个长格式 DataFrame"""
    energy_dict = load_energy_by_city()
    frames = []
    for name, df in energy_dict.items():
        if name != "总能源":
            frames.append(df)
    return pd.concat(frames, ignore_index=True)


@st.cache_data(ttl=3600)
def load_gdp_timeseries() -> pd.DataFrame:
    """GDP 时间序列 2008-2024，按城市"""
    df = pd.read_excel(_path("论文数据_新版.xlsx"), sheet_name="完整GDP占比时间序列")
    df = df[["年份", "城市", "经济区", "GDP(亿元)"]].copy()
    df["年份"] = pd.to_numeric(df["年份"], errors="coerce").astype("Int64")
    df = df.dropna(subset=["年份", "城市"])
    return df


@st.cache_data(ttl=3600)
def load_population_timeseries() -> pd.DataFrame:
    """人口时间序列 2008-2024，按城市"""
    df = pd.read_excel(_path("论文数据_新版.xlsx"), sheet_name="人口占比时间序列")
    df = df[["年份", "城市", "经济区", "常住人口(万人)"]].copy()
    df["年份"] = pd.to_numeric(df["年份"], errors="coerce").astype("Int64")
    df = df.dropna(subset=["年份", "城市"])
    return df


@st.cache_data(ttl=3600)
def load_economic_zone_summary() -> pd.DataFrame:
    """5 大经济区综合分析"""
    df = pd.read_excel(_path("论文数据_新版.xlsx"), sheet_name="经济区综合分析")
    return df


@st.cache_data(ttl=3600)
def load_city_zone_map() -> dict:
    """城市 -> 经济区 映射"""
    df = load_gdp_timeseries()
    city_zone = df.drop_duplicates("城市").set_index("城市")["经济区"].to_dict()
    return city_zone


ECONOMIC_ZONE_COLORS = {
    "成都平原经济区": "#3498DB",
    "川南经济区": "#E74C3C",
    "川东北经济区": "#F39C12",
    "攀西经济区": "#9B59B6",
    "川西北生态区": "#2ECC71",
}

SCENARIO_COLORS_SINK = {
    "生态保护情景": "#2ECC71",
    "自然发展情景": "#3498DB",
    "城镇发展情景": "#E74C3C",
}

SCENARIO_COLORS_EMISSION = {
    "基准情景": "#E74C3C",
    "低碳情景": "#F39C12",
    "强化低碳情景": "#2ECC71",
}

LAND_TYPE_COLORS = {
    "林地": "#1a7a1a",
    "草地": "#7dbf3b",
    "耕地": "#d4a843",
    "建设用地": "#c0392b",
    "水域": "#2980b9",
    "其它": "#95a5a6",
}
