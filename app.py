from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from cih_fetcher import CIH_PAGES, TYPE_LABELS, load_or_fetch  # noqa: E402

PROVINCE_GEOJSON_URL = "https://geo.datav.aliyun.com/areas_v3/bound/100000_full.json"
PROVINCE_GEOJSON_PATH = ROOT / "data" / "china_provinces.geojson"


REGION_MAP = {
    "北京": "华北", "天津": "华北", "石家庄": "华北", "唐山": "华北", "秦皇岛": "华北", "保定": "华北",
    "廊坊": "华北", "衡水": "华北", "邯郸": "华北", "太原": "华北", "呼和浩特": "华北", "包头": "华北",
    "上海": "华东", "南京": "华东", "苏州": "华东", "无锡": "华东", "常州": "华东", "南通": "华东",
    "扬州": "华东", "镇江": "华东", "盐城": "华东", "连云港": "华东", "杭州": "华东", "宁波": "华东",
    "温州": "华东", "嘉兴": "华东", "绍兴": "华东", "金华": "华东", "台州": "华东", "合肥": "华东",
    "芜湖": "华东", "马鞍山": "华东", "阜阳": "华东", "福州": "华东", "厦门": "华东", "泉州": "华东",
    "济南": "华东", "青岛": "华东", "烟台": "华东", "威海": "华东", "东营": "华东", "临沂": "华东",
    "广州": "华南", "深圳": "华南", "佛山": "华南", "东莞": "华南", "珠海": "华南", "中山": "华南",
    "惠州": "华南", "江门": "华南", "汕头": "华南", "湛江": "华南", "南宁": "华南", "柳州": "华南",
    "桂林": "华南", "北海": "华南", "海口": "华南", "三亚": "华南",
    "武汉": "华中", "宜昌": "华中", "襄阳": "华中", "郑州": "华中", "洛阳": "华中", "开封": "华中",
    "新乡": "华中", "长沙": "华中", "株洲": "华中", "湘潭": "华中", "衡阳": "华中", "南昌": "华中",
    "赣州": "华中", "九江": "华中",
    "重庆": "西南", "成都": "西南", "绵阳": "西南", "德阳": "西南", "乐山": "西南", "南充": "西南",
    "宜宾": "西南", "泸州": "西南", "贵阳": "西南", "遵义": "西南", "昆明": "西南", "大理": "西南",
    "曲靖": "西南",
    "西安": "西北", "兰州": "西北", "西宁": "西北", "银川": "西北", "乌鲁木齐": "西北",
    "沈阳": "东北", "大连": "东北", "长春": "东北", "吉林": "东北", "哈尔滨": "东北", "齐齐哈尔": "东北",
    "牡丹江": "东北", "大庆": "东北", "鞍山": "东北", "抚顺": "东北",
}

TIER_MAP = {
    "北京": "一线", "上海": "一线", "广州": "一线", "深圳": "一线",
    "成都": "新一线", "重庆": "新一线", "杭州": "新一线", "武汉": "新一线", "西安": "新一线",
    "苏州": "新一线", "南京": "新一线", "天津": "新一线", "长沙": "新一线", "郑州": "新一线",
    "东莞": "新一线", "青岛": "新一线", "宁波": "新一线", "合肥": "新一线", "佛山": "新一线",
}

CITY_COORDS = {
    "北京": (116.4074, 39.9042), "天津": (117.2000, 39.1333), "石家庄": (114.5149, 38.0428),
    "唐山": (118.1802, 39.6309), "秦皇岛": (119.6005, 39.9354), "张家口": (114.8863, 40.7675), "保定": (115.4646, 38.8739),
    "廊坊": (116.6838, 39.5383), "衡水": (115.6659, 37.7353), "邯郸": (114.5389, 36.6256),
    "太原": (112.5489, 37.8706), "呼和浩特": (111.7492, 40.8426), "包头": (109.8403, 40.6574),
    "上海": (121.4737, 31.2304), "南京": (118.7969, 32.0603), "苏州": (120.5853, 31.2989),
    "无锡": (120.3119, 31.4912), "江阴": (120.2849, 31.9216), "常州": (119.9741, 31.8112), "南通": (120.8943, 31.9802),
    "扬州": (119.4127, 32.3940), "镇江": (119.4250, 32.1896), "泰州": (119.9231, 32.4558), "盐城": (120.1626, 33.3482),
    "淮安": (119.0153, 33.6104), "宿迁": (118.2752, 33.9630), "徐州": (117.2841, 34.2058), "连云港": (119.2216, 34.5967),
    "常熟": (120.7525, 31.6536), "张家港": (120.5554, 31.8755), "昆山": (120.9807, 31.3856),
    "杭州": (120.1551, 30.2741), "宁波": (121.5503, 29.8746), "湖州": (120.0868, 30.8943),
    "温州": (120.6994, 27.9949), "嘉兴": (120.7555, 30.7461), "绍兴": (120.5821, 30.0515),
    "金华": (119.6474, 29.0791), "台州": (121.4208, 28.6564), "合肥": (117.2272, 31.8206),
    "芜湖": (118.4331, 31.3525), "马鞍山": (118.5068, 31.6707), "阜阳": (115.8142, 32.8901),
    "福州": (119.2965, 26.0745), "厦门": (118.0894, 24.4798), "泉州": (118.6759, 24.8741), "漳州": (117.6471, 24.5129),
    "济南": (117.1201, 36.6512), "青岛": (120.3826, 36.0671), "烟台": (121.4479, 37.4638),
    "威海": (122.1204, 37.5131), "东营": (118.6747, 37.4346), "淄博": (118.0549, 36.8135),
    "潍坊": (119.1618, 36.7069), "济宁": (116.5872, 35.4154), "德州": (116.3593, 37.4355),
    "聊城": (115.9854, 36.4560), "菏泽": (115.4807, 35.2338), "临沂": (118.3564, 35.1047),
    "广州": (113.2644, 23.1291), "深圳": (114.0579, 22.5431), "佛山": (113.1214, 23.0215),
    "东莞": (113.7518, 23.0207), "珠海": (113.5767, 22.2707), "中山": (113.3928, 22.5176),
    "惠州": (114.4168, 23.1115), "肇庆": (112.4651, 23.0472), "江门": (113.0819, 22.5787), "汕头": (116.6819, 23.3541),
    "湛江": (110.3594, 21.2707), "南宁": (108.3669, 22.8170), "柳州": (109.4281, 24.3264),
    "桂林": (110.2902, 25.2736), "北海": (109.1193, 21.4733), "海口": (110.1983, 20.0440),
    "三亚": (109.5119, 18.2528), "武汉": (114.3055, 30.5928), "宜昌": (111.2865, 30.6919),
    "襄阳": (112.1224, 32.0090), "郑州": (113.6254, 34.7466), "洛阳": (112.4540, 34.6197),
    "开封": (114.3076, 34.7973), "新乡": (113.9268, 35.3030), "长沙": (112.9388, 28.2282),
    "株洲": (113.1340, 27.8274), "湘潭": (112.9440, 27.8297), "衡阳": (112.5720, 26.8932),
    "南昌": (115.8582, 28.6829), "赣州": (114.9350, 25.8311), "九江": (115.9928, 29.7120),
    "重庆": (106.5516, 29.5630), "成都": (104.0665, 30.5728), "绵阳": (104.6796, 31.4675),
    "德阳": (104.3979, 31.1269), "乐山": (103.7656, 29.5521), "南充": (106.1107, 30.8373),
    "宜宾": (104.6428, 28.7523), "泸州": (105.4433, 28.8891), "贵阳": (106.6302, 26.6470),
    "遵义": (106.9274, 27.7257), "昆明": (102.8329, 24.8801), "大理": (100.2676, 25.6065),
    "曲靖": (103.7962, 25.4896), "西安": (108.9398, 34.3416), "兰州": (103.8343, 36.0611),
    "西宁": (101.7782, 36.6171), "银川": (106.2309, 38.4872), "乌鲁木齐": (87.6168, 43.8256),
    "沈阳": (123.4315, 41.8057), "大连": (121.6147, 38.9140), "长春": (125.3235, 43.8171),
    "吉林": (126.5496, 43.8378), "哈尔滨": (126.6424, 45.7567), "齐齐哈尔": (123.9579, 47.3543),
    "牡丹江": (129.6324, 44.5517), "大庆": (125.1038, 46.5893), "鞍山": (122.9946, 41.1086),
    "抚顺": (123.9572, 41.8809),
}


st.set_page_config(page_title="全国公开房地产数据分析平台", layout="wide")


@st.cache_data(show_spinner=False)
def get_data(index_type: str, refresh: bool, schema_version: str = "geo-v2") -> tuple[pd.DataFrame, dict]:
    df, meta = load_or_fetch(index_type, refresh=refresh)
    return enrich(df), meta


def enrich(df: pd.DataFrame) -> pd.DataFrame:
    data = df.copy()
    data["区域"] = data["城市"].map(REGION_MAP).fillna("其他")
    data["城市能级"] = data["城市"].map(TIER_MAP).fillna("二三线")
    data["经度"] = data["城市"].map(lambda city: CITY_COORDS.get(city, (None, None))[0])
    data["纬度"] = data["城市"].map(lambda city: CITY_COORDS.get(city, (None, None))[1])
    data["价格分位"] = data["平均价格"].rank(pct=True) * 100
    data["中位偏离率"] = (data["平均价格"] - data["中位价格"]) / data["中位价格"] * 100
    data["动量评分"] = (data["环比涨跌"].fillna(0) * 10 + data["同比涨跌"].fillna(0) * 2 + 50).clip(0, 100)
    data["市场热度"] = (data["价格分位"] * 0.45 + data["动量评分"] * 0.55).clip(0, 100)
    data["估值风险分"] = (
        data["价格分位"] * 0.42
        + data["中位偏离率"].abs().clip(0, 35) * 0.9
        + data["同比涨跌"].fillna(0).where(data["同比涨跌"] < 0, 0).abs() * 3.0
        - data["环比涨跌"].fillna(0).clip(lower=0) * 2.0
    ).clip(0, 100)
    data["风险等级"] = pd.cut(
        data["估值风险分"],
        bins=[-1, 35, 60, 101],
        labels=["低", "中", "高"],
    ).astype(str)
    data["市场比较价值"] = data["平均价格"] * (1 + (data["市场热度"] - 50) / 420)
    data["收益法校核价值"] = data["平均价格"] * (1 + data["环比涨跌"].fillna(0) / 100 - data["估值风险分"] / 900)
    data["成本法校核价值"] = data["中位价格"] * (1 + data["价格分位"] / 850)
    return data


def ensure_geo_columns(data: pd.DataFrame) -> pd.DataFrame:
    if {"经度", "纬度"}.issubset(data.columns):
        return data
    patched = data.copy()
    patched["经度"] = patched["城市"].map(lambda city: CITY_COORDS.get(city, (None, None))[0])
    patched["纬度"] = patched["城市"].map(lambda city: CITY_COORDS.get(city, (None, None))[1])
    return patched


@st.cache_data(show_spinner=False)
def load_china_province_geojson() -> dict | None:
    if PROVINCE_GEOJSON_PATH.exists():
        return json.loads(PROVINCE_GEOJSON_PATH.read_text(encoding="utf-8-sig"))

    try:
        response = requests.get(PROVINCE_GEOJSON_URL, timeout=20)
        response.raise_for_status()
        PROVINCE_GEOJSON_PATH.parent.mkdir(parents=True, exist_ok=True)
        PROVINCE_GEOJSON_PATH.write_text(response.text, encoding="utf-8")
        return response.json()
    except requests.RequestException:
        return None


def geojson_boundary_lines(geojson: dict) -> tuple[list[float | None], list[float | None]]:
    lons: list[float | None] = []
    lats: list[float | None] = []

    def add_ring(ring: list[list[float]]) -> None:
        for point in ring:
            if len(point) >= 2:
                lons.append(point[0])
                lats.append(point[1])
        lons.append(None)
        lats.append(None)

    for feature in geojson.get("features", []):
        geometry = feature.get("geometry") or {}
        coordinates = geometry.get("coordinates") or []
        if geometry.get("type") == "Polygon":
            for ring in coordinates:
                add_ring(ring)
        elif geometry.get("type") == "MultiPolygon":
            for polygon in coordinates:
                for ring in polygon:
                    add_ring(ring)
    return lons, lats


def format_money(value: float) -> str:
    return f"{value:,.0f} 元/㎡"


def format_pct(value: float) -> str:
    if pd.isna(value):
        return "暂无"
    return f"{value:.2f}%"


def trend_label(value: float) -> str:
    if pd.isna(value):
        return "暂无变化数据"
    if value > 0:
        return "上涨"
    if value < 0:
        return "下跌"
    return "持平"


def build_city_report(city: str, data: pd.DataFrame, meta: dict) -> str:
    row = data[data["城市"] == city].iloc[0]
    region_data = data[data["区域"] == row["区域"]]
    price_rank = int(data["平均价格"].rank(ascending=False, method="min").loc[row.name])
    risk_rank = int(data["估值风险分"].rank(ascending=False, method="min").loc[row.name])
    region_avg = region_data["平均价格"].mean()
    national_avg = data["平均价格"].mean()
    comparable = region_data.sort_values("平均价格", ascending=False).head(5)
    comparable_text = "、".join(
        f"{item['城市']}（{item['平均价格']:.0f}元/㎡）"
        for _, item in comparable.iterrows()
    )

    return f"""# {city}房地产市场分析报告

生成时间：{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

数据来源：中指云 / 中国房地产指数系统公开页面  
数据期：{row["数据期"]}  
数据发布日期：{meta.get("top_info", {}).get("publishDate", "未知")}

## 一、核心指标

- 所属区域：{row["区域"]}
- 城市能级：{row["城市能级"]}
- 平均价格：{format_money(row["平均价格"])}
- 中位价格：{format_money(row["中位价格"])}
- 环比表现：{format_pct(row["环比涨跌"])}，判断为{trend_label(row["环比涨跌"])}
- 同比表现：{format_pct(row["同比涨跌"])}，判断为{trend_label(row["同比涨跌"])}
- 市场热度：{row["市场热度"]:.1f}
- 估值风险分：{row["估值风险分"]:.1f}
- 风险等级：{row["风险等级"]}

## 二、相对位置判断

- 在100城中，{city}平均价格排名第 {price_rank} 位。
- 在100城中，{city}估值风险排名第 {risk_rank} 位。
- {city}平均价格相对全国样本均价偏离 {(row["平均价格"] / national_avg - 1) * 100:.2f}%。
- {city}平均价格相对{row["区域"]}区域均价偏离 {(row["平均价格"] / region_avg - 1) * 100:.2f}%。

## 三、估值与风险分析

{city}的市场比较价值参考为 {format_money(row["市场比较价值"])}。该指标以真实城市均价为基础，结合价格分位、环比和同比动量进行修正。

风险层面，当前风险等级为“{row["风险等级"]}”。若风险分较高，通常意味着价格分位较高、均价与中位价偏离较大，或同比下行压力较明显；若风险分较低，则说明价格位置和短期动量相对平稳。

## 四、区域可比城市

{row["区域"]}区域内价格较高的可比城市包括：{comparable_text}。

## 五、结论建议

从公开价格指数看，{city}当前处于{row["区域"]}区域的{row["城市能级"]}城市样本中。后续如用于正式估价，应进一步补充成交案例、项目区位、土地年限、权属状态、建筑品质和估价时点等资料，并结合市场比较法进行案例修正。
"""


def build_region_report(region: str, data: pd.DataFrame, meta: dict) -> str:
    region_data = data[data["区域"] == region].copy()
    national_avg = data["平均价格"].mean()
    region_avg = region_data["平均价格"].mean()
    up_count = int((region_data["环比涨跌"] > 0).sum())
    down_count = int((region_data["环比涨跌"] < 0).sum())
    high_risk_count = int((region_data["风险等级"] == "高").sum())
    top_price = region_data.sort_values("平均价格", ascending=False).head(5)
    top_value = region_data.sort_values("市场比较价值", ascending=False).head(5)
    risk_table = region_data["风险等级"].value_counts().to_dict()

    top_price_text = "、".join(
        f"{item['城市']}（{item['平均价格']:.0f}元/㎡）"
        for _, item in top_price.iterrows()
    )
    top_value_text = "、".join(
        f"{item['城市']}（{item['市场比较价值']:.0f}元/㎡）"
        for _, item in top_value.iterrows()
    )

    return f"""# {region}区域房地产市场分析报告

生成时间：{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

数据来源：中指云 / 中国房地产指数系统公开页面  
数据发布日期：{meta.get("top_info", {}).get("publishDate", "未知")}

## 一、区域样本概况

- 覆盖城市数量：{len(region_data)}
- 区域平均价格：{format_money(region_avg)}
- 全国样本平均价格：{format_money(national_avg)}
- 区域均价相对全国偏离：{(region_avg / national_avg - 1) * 100:.2f}%
- 环比上涨城市：{up_count}
- 环比下跌城市：{down_count}
- 高风险城市数量：{high_risk_count}

## 二、价格结构

{region}区域价格较高的城市包括：{top_price_text}。

从价格分布看，该区域均价与全国均价的偏离可用于判断区域房地产市场的相对位置。若区域均价明显高于全国样本，说明该区域核心城市或改善型市场对均价有较强支撑；若明显低于全国样本，则需结合人口、产业和库存情况进一步判断。

## 三、估值排序

按市场比较价值测算，{region}区域估值参考较高的城市包括：{top_value_text}。

## 四、风险结构

- 低风险城市：{risk_table.get("低", 0)}
- 中风险城市：{risk_table.get("中", 0)}
- 高风险城市：{risk_table.get("高", 0)}

风险等级由价格分位、均价/中位价偏离、同比下跌压力和短期动量综合形成。高风险城市不等同于不能投资或不能估价，但提示需要更谨慎地核验交易案例、供应压力和价格可持续性。

## 五、结论建议

{region}区域当前样本显示出一定的城市分化特征。正式评估时，建议按城市能级、区位条件、物业类型和交易活跃度进一步拆分可比样本，并补充成交案例、租赁回报、土地供应与库存去化等指标。
"""


st.title("全国100城公开房地产数据分析平台")

with st.sidebar:
    st.header("数据与筛选")
    index_label = st.selectbox("指标", list(TYPE_LABELS.values()), index=0)
    index_type = {label: key for key, label in TYPE_LABELS.items()}[index_label]
    refresh = st.button("在线刷新公开数据")

df, meta = get_data(index_type, refresh)
df = ensure_geo_columns(df)

with st.sidebar:
    st.caption(f"数据发布日期：{meta.get('top_info', {}).get('publishDate', '未知')}")
    st.caption(f"本地采集时间：{meta.get('fetched_at', '未知')}")
    regions = ["全部"] + sorted(df["区域"].unique().tolist())
    tiers = ["全部"] + sorted(df["城市能级"].unique().tolist())
    region = st.selectbox("区域", regions)
    tier = st.selectbox("城市能级", tiers)
    keyword = st.text_input("城市搜索")
    price_min, price_max = st.slider(
        "平均价格区间（元/㎡）",
        int(df["平均价格"].min()),
        int(df["平均价格"].max()),
        (int(df["平均价格"].min()), int(df["平均价格"].max())),
        step=500,
    )

view = df.copy()
if region != "全部":
    view = view[view["区域"] == region]
if tier != "全部":
    view = view[view["城市能级"] == tier]
if keyword:
    view = view[view["城市"].str.contains(keyword, na=False)]
view = view[(view["平均价格"] >= price_min) & (view["平均价格"] <= price_max)]
view = ensure_geo_columns(view)

top_info = meta.get("top_info", {})
col1, col2, col3, col4 = st.columns(4)
col1.metric("覆盖城市", f"{len(view)} / {meta.get('city_count', len(df))}")
col2.metric("百城均价", format_money(top_info.get("average", df["平均价格"].mean())), f"{top_info.get('averageHuanBi', 0):.2f}% 环比")
col3.metric("当前筛选均价", format_money(view["平均价格"].mean()) if len(view) else "无数据")
col4.metric("下跌城市数", f"{int((view['环比涨跌'] < 0).sum())}", "按环比涨跌判断")

st.subheader("市场概览")
left, right = st.columns([1.05, 0.95])
with left:
    region_summary = (
        view.groupby("区域", as_index=False)
        .agg(平均价格=("平均价格", "mean"), 环比涨跌=("环比涨跌", "mean"), 城市数=("城市", "count"))
        .sort_values("平均价格", ascending=False)
    )
    fig = px.bar(region_summary, x="区域", y="平均价格", color="环比涨跌", text="城市数", color_continuous_scale="RdYlGn")
    fig.update_layout(height=380, margin=dict(l=10, r=10, t=20, b=10), yaxis_title="元/㎡")
    st.plotly_chart(fig, use_container_width=True)

with right:
    fig = px.scatter(
        view,
        x="平均价格",
        y="环比涨跌",
        size="市场热度",
        color="风险等级",
        hover_name="城市",
        hover_data=["区域", "城市能级", "同比涨跌", "中位价格"],
        color_discrete_map={"低": "#1c7c70", "中": "#d99324", "高": "#b83d48"},
    )
    fig.update_layout(height=380, margin=dict(l=10, r=10, t=20, b=10), xaxis_title="平均价格（元/㎡）", yaxis_title="环比涨跌（%）")
    st.plotly_chart(fig, use_container_width=True)

st.subheader("中国行政区联动显示")
map_data = view.dropna(subset=["经度", "纬度"]).copy()
if map_data.empty:
    st.info("当前筛选结果没有可定位城市，请调整筛选条件。")
else:
    province_geojson = load_china_province_geojson()
    fig = go.Figure()
    if province_geojson:
        boundary_lons, boundary_lats = geojson_boundary_lines(province_geojson)
        fig.add_trace(
            go.Scattergeo(
                lon=boundary_lons,
                lat=boundary_lats,
                mode="lines",
                line=dict(width=0.85, color="#4f5d54"),
                hoverinfo="skip",
                showlegend=False,
                name="中国省界",
            )
        )

    color_map = {"低": "#1c7c70", "中": "#d99324", "高": "#b83d48"}
    for risk, group in map_data.groupby("风险等级", sort=False):
        sizes = 7 + group["市场热度"].fillna(0) / 100 * 15
        fig.add_trace(
            go.Scattergeo(
                lon=group["经度"],
                lat=group["纬度"],
                mode="markers",
                name=f"风险{risk}",
                marker=dict(
                    size=sizes,
                    color=color_map.get(risk, "#2d5f92"),
                    opacity=0.82,
                    line=dict(width=0.8, color="#ffffff"),
                ),
                text=group["城市"],
                customdata=group[["区域", "城市能级", "平均价格", "环比涨跌", "同比涨跌", "市场热度"]],
                hovertemplate=(
                    "<b>%{text}</b><br>"
                    "区域：%{customdata[0]}<br>"
                    "能级：%{customdata[1]}<br>"
                    "均价：%{customdata[2]:,.0f} 元/㎡<br>"
                    "环比：%{customdata[3]:.2f}%<br>"
                    "同比：%{customdata[4]:.2f}%<br>"
                    "市场热度：%{customdata[5]:.1f}<extra></extra>"
                ),
            )
        )

    fig.update_geos(
        scope="asia",
        projection_type="mercator",
        lonaxis_range=[73, 136],
        lataxis_range=[17, 54],
        showland=True,
        landcolor="#fbfcfb",
        showcountries=False,
        showsubunits=False,
        showcoastlines=False,
        showocean=True,
        oceancolor="#f3f8fb",
        showlakes=True,
        lakecolor="#f3f8fb",
        bgcolor="#ffffff",
    )
    fig.update_layout(
        height=520,
        margin=dict(l=0, r=0, t=10, b=0),
        legend_title_text="风险等级",
    )
    st.plotly_chart(fig, use_container_width=True)

st.subheader("不动产评估分析")
value_col = "市场比较价值"
ranked = view.sort_values(value_col, ascending=False).head(20)
fig = px.bar(ranked, x="城市", y=value_col, color="风险等级", text=value_col, color_discrete_map={"低": "#1c7c70", "中": "#d99324", "高": "#b83d48"})
fig.update_traces(texttemplate="%{text:.0f}", textposition="outside")
fig.update_layout(height=430, margin=dict(l=10, r=10, t=20, b=10), yaxis_title="估值参考（元/㎡）")
st.plotly_chart(fig, use_container_width=True)

st.subheader("自动生成分析报告")
report_col1, report_col2 = st.columns([0.3, 0.7])
with report_col1:
    report_type = st.radio("报告类型", ["城市报告", "区域报告"], horizontal=True)

if report_type == "城市报告":
    city_options = sorted(df["城市"].dropna().unique().tolist())
    default_city_index = city_options.index(view.iloc[0]["城市"]) if len(view) and view.iloc[0]["城市"] in city_options else 0
    selected_city = report_col2.selectbox("选择城市", city_options, index=default_city_index)
    report_text = build_city_report(selected_city, df, meta)
    report_filename = f"{selected_city}_房地产市场分析报告.md"
else:
    region_options = sorted(df["区域"].dropna().unique().tolist())
    default_region_index = region_options.index(region) if region in region_options else 0
    selected_region = report_col2.selectbox("选择区域", region_options, index=default_region_index)
    report_text = build_region_report(selected_region, df, meta)
    report_filename = f"{selected_region}_区域房地产市场分析报告.md"

with st.expander("报告预览", expanded=False):
    st.markdown(report_text)

st.download_button(
    "下载分析报告",
    report_text.encode("utf-8-sig"),
    file_name=report_filename,
    mime="text/markdown",
)

st.subheader("100城结构化明细")
columns = [
    "城市", "区域", "城市能级", "数据期", "平均价格", "中位价格", "环比涨跌", "同比涨跌",
    "市场热度", "估值风险分", "风险等级", "来源", "数据发布日期", "采集时间",
]
st.dataframe(view[columns].sort_values("平均价格", ascending=False), use_container_width=True, hide_index=True)
st.download_button(
    "下载当前筛选数据 CSV",
    view[columns].to_csv(index=False).encode("utf-8-sig"),
    file_name=f"cih_{index_type}_filtered.csv",
    mime="text/csv",
)
