# 全国100城公开房地产数据分析平台

这是一个基于 Python + Streamlit 的不动产评估课程设计原型。平台使用真实公开来源数据，当前默认接入中指云 / 中国房地产指数系统的“百城新建住宅价格指数”公开页面。

## 数据来源

- 来源名称：中指云 / 中国房地产指数系统
- 来源页面：https://www.cih-index.com/data/index/newHouse.html
- 指标口径：百城新建住宅价格指数
- 当前快照：2026年03月
- 发布日期：2026-04-01
- 覆盖城市：100 个城市
- 已落地数据：`data/cih_newHouse.csv`

页面公开说明显示，中国房地产指数系统自 2010 年起每月发布 100 个城市新建住宅价格指数；2020 年 7 月起发布 100 个城市二手住宅价格指数；2022 年 7 月起发布 50 个城市住宅租赁价格指数。

## 运行方式

安装依赖：

```powershell
pip install -r requirements.txt
```

启动平台：

```powershell
streamlit run app.py
```

## 项目结构

```text
app.py                         Streamlit 可视化平台
src/cih_fetcher.py             公开页面采集、解析、缓存
crawler.py                     兼容入口，转发到 src.cih_fetcher
data/cih_newHouse.csv          真实数据快照
data/cih_newHouse_meta.json    数据来源、发布日期、采集时间、趋势数据
data/china_provinces.geojson   中国省级行政区边界，用于地图省界显示
requirements.txt               Python 依赖
```

## 已实现功能

- 真实公开数据采集：解析中指云页面内嵌的 `window.__INITIAL_STATE__`。
- 数据结构化：城市、平均价格、中位价格、环比、同比、数据期、来源、采集时间。
- 数据质量校验：默认快照包含 100 条城市记录。
- 价值分析：市场比较法、收益法校核、成本法校核三个视角。
- 风险识别：根据价格分位、均价与中位价偏离、同比下跌压力、短期动量生成风险等级。
- 可视化展示：KPI、区域均价、价格动量矩阵、中国省界联动地图、估值排序、结构化明细表。
- 自动报告：支持选择城市或区域，自动生成房地产市场分析报告并下载 Markdown 文件。
- 数据导出：按当前筛选结果导出 CSV。

## 地图边界

地图使用 Plotly 绘制国界线，并叠加 `data/china_provinces.geojson` 中的中国省级行政区边界。城市点会随侧边栏筛选条件同步变化。

## 在线刷新数据

平台侧边栏提供“在线刷新公开数据”按钮。也可以命令行刷新：

```powershell
python src\cih_fetcher.py --type newHouse --refresh
```

如要解析离线 HTML 快照：

```powershell
python src\cih_fetcher.py --html cih_newhouse.html --type newHouse
```

## 课程设计说明

本原型把不动产评估专业知识抽象到三个分析层：

- 市场比较法：以城市真实均价为基础，结合价格分位、环比和同比动量进行相对修正。
- 收益法校核：当前公开源未提供 100 城租金明细，因此用价格动量和风险折减作为课程原型校核；后续可接入租赁指数或租金公开数据后替换为租金资本化模型。
- 成本法校核：用中位价格降低极端项目影响，再按城市价格分位作区位修正。

正式评估报告仍需进一步核验原始样本、交易可比性、权属、估价时点和数据授权边界。
