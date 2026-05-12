from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd
import requests


CIH_PAGES = {
    "newHouse": "https://www.cih-index.com/data/index/newHouse.html",
    "esfHouse": "https://www.cih-index.com/data/index/esfHouse.html",
    "rentIndex": "https://www.cih-index.com/data/index/rentIndex.html",
}

TYPE_LABELS = {
    "newHouse": "百城新建住宅价格指数",
    "esfHouse": "百城二手住宅价格指数",
    "rentIndex": "50城住宅租赁价格指数",
}


def fetch_html(index_type: str = "newHouse") -> str:
    url = CIH_PAGES[index_type]
    headers = {"User-Agent": "RealEstateCoursePrototype/1.0 (+teaching research)"}
    response = requests.get(url, headers=headers, timeout=25)
    response.raise_for_status()
    response.encoding = response.apparent_encoding or "utf-8"
    return response.text


def extract_initial_state(html: str) -> dict[str, Any]:
    match = re.search(r"window\.__INITIAL_STATE__\s*=\s*(\{.*?\})\s*;</script>", html, re.S)
    if not match:
        raise ValueError("未在页面中找到 window.__INITIAL_STATE__ 数据块")
    return json.loads(match.group(1))


def parse_city_index(html: str, index_type: str, fetched_at: str | None = None) -> tuple[pd.DataFrame, dict[str, Any]]:
    state = extract_initial_state(html)
    data = state["data"]
    rows = data.get("cityIndexInfo") or []
    if not rows:
        raise ValueError("页面中没有 cityIndexInfo 城市明细")

    df = pd.DataFrame(rows)
    df = df.rename(
        columns={
            "city": "城市",
            "average": "平均价格",
            "averageUnit": "价格单位",
            "averageHuanBi": "环比涨跌",
            "averageTongBi": "同比涨跌",
            "date": "数据期",
            "median": "中位价格",
            "medianUnit": "中位价格单位",
            "cityId": "城市ID",
        }
    )
    numeric_cols = ["平均价格", "环比涨跌", "同比涨跌", "中位价格"]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    df["指标类型"] = TYPE_LABELS[index_type]
    df["来源"] = CIH_PAGES[index_type]
    df["采集时间"] = fetched_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    df["数据发布日期"] = data.get("topInfo", {}).get("publishDate")
    df["全国均价"] = data.get("topInfo", {}).get("average")
    df["全国中位价"] = data.get("topInfo", {}).get("median")

    meta = {
        "source_url": CIH_PAGES[index_type],
        "index_type": index_type,
        "index_label": TYPE_LABELS[index_type],
        "top_info": data.get("topInfo", {}),
        "top_info_date": data.get("topInfoDate"),
        "chart_data": data.get("chartData", []),
        "chart_date_info": data.get("chartDateInfo", {}),
        "city_count": int(len(df)),
        "fetched_at": df["采集时间"].iloc[0],
    }
    return df, meta


def load_or_fetch(index_type: str = "newHouse", cache_dir: str | Path = "data", refresh: bool = False) -> tuple[pd.DataFrame, dict[str, Any]]:
    cache_path = Path(cache_dir) / f"cih_{index_type}.csv"
    meta_path = Path(cache_dir) / f"cih_{index_type}_meta.json"
    if cache_path.exists() and meta_path.exists() and not refresh:
        return pd.read_csv(cache_path), json.loads(meta_path.read_text(encoding="utf-8"))

    html = fetch_html(index_type)
    fetched_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    df, meta = parse_city_index(html, index_type, fetched_at=fetched_at)
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(cache_path, index=False, encoding="utf-8-sig")
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return df, meta


def write_snapshot_from_html(html_path: str | Path, index_type: str = "newHouse", cache_dir: str | Path = "data") -> None:
    html = Path(html_path).read_text(encoding="utf-8")
    df, meta = parse_city_index(html, index_type, fetched_at="2026-04-26 21:32:00")
    cache_path = Path(cache_dir) / f"cih_{index_type}.csv"
    meta_path = Path(cache_dir) / f"cih_{index_type}_meta.json"
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(cache_path, index=False, encoding="utf-8-sig")
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="抓取并解析中指云百城价格指数公开页面")
    parser.add_argument("--type", choices=CIH_PAGES.keys(), default="newHouse")
    parser.add_argument("--html", help="从已下载 HTML 快照解析，便于课堂离线复现")
    parser.add_argument("--refresh", action="store_true", help="在线刷新公开页面数据")
    args = parser.parse_args()

    if args.html:
        write_snapshot_from_html(args.html, args.type)
        print(f"已从 {args.html} 写入 data/cih_{args.type}.csv")
    else:
        frame, metadata = load_or_fetch(args.type, refresh=args.refresh)
        print(f"已写入 {len(frame)} 条城市数据，来源：{metadata['source_url']}")
