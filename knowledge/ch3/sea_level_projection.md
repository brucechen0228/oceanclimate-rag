---
draft: false
title: 臺灣周遭海平面高度未來推估
chapter: ch3
source: '國家氣候變遷科學報告 2024 第三章：臺灣未來氣候變遷推估'
source_url: 'https://tccip.ncdr.nat.gov.tw/'
year: 2024
topics:
  - sea_level_projection
  - sea_level_rise
  - ssp_scenarios
  - thermal_expansion
chart_ids:
  - ch3_sea_level_projection
---

# 研究背景

CMIP6 全球模式中的海洋模式受計算資源限制，空間解析度仍約 `100 km`，臺灣本島最多只占 2–3 個網格點，無法解析臺灣周遭處處可見的中尺度渦漩，也無法精準模擬黑潮與渦漩交互作用（3.4 節，p.232）。因此第三章海平面推估引用 **IPCC AR6 海平面推估工具**（NASA Sea Level Projection Tool）的結果，以**所有氣候模式中位數**代表，推估**相對於 `1995–2014` 年**的 21 世紀末海平面變化（p.232）。

以下皆為**未來情境推估**；第二章的潮位站與衛星資料（`1993–2015`）則屬歷史觀測。

## 主要推估發現

### 1. 基隆與高雄世紀末海平面上升（p.232）

| 位置 | `SSP1-2.6` | `SSP2-4.5` | `SSP5-8.5` |
| --- | --- | --- | --- |
| 基隆（中位數） | 約 `0.48 m` | 約 `0.57 m` | 約 `0.82 m` |
| 基隆（模式四分位差） | 約 `0.20 m` | 約 `0.23 m` | 約 `0.26 m` |
| 高雄（中位數） | 約 `0.41 m` | 約 `0.56 m` | 約 `0.78 m` |
| 高雄（模式四分位差） | 約 `0.25 m` | 約 `0.27 m` | 約 `0.29 m` |
| 全球平均 | `0.44 m` | `0.56 m` | `0.77 m` |

- 摘要（p.208）概述：在 `SSP1-2.6`、`SSP2-4.5` 及 `SSP5-8.5` 情境下，基隆世紀末上升 **`0.48–0.82 m`**、高雄上升 **`0.41–0.78 m`**。
- 不同模式推估差異不小，四分位差約 `0.20–0.29 m`，且排放情境越高，模式差異越大。

### 2. 物理機制與空間差異（p.232）

- 海平面上升幅度可用海表增溫值的函數表示，兩者為**非線性正相關**（Hermans et al., 2021）。
- 海平面同時受溫度、鹽度變化伴隨的密度改變，以及極區冰川融化、河川逕流流入等物理過程影響，其中**熱膨脹效應約占 3 至 4 成**。
- 冰原過程因模式低一致性和證據有限，潛在影響具較高不確定性。
- 21 世紀末臺灣周遭平均海平面上升較全球平均高，且**臺灣東岸的變化較西岸大**（Sung et al., 2021），與海水熱膨脹及大氣風場驅動之海洋環流改變有關（Yamanaka et al., 2021）。
- 臺灣南北海平面趨勢差異受區域性洋流（如黑潮）分布和海水熱結構變化影響，仍需高解析度區域海洋模式動力降尺度資料，才能分析更細節的空間分布。

## 海洋與環境影響

- **與第二章歷史觀測的銜接**：第二章指出臺灣 `1993–2015` 年絕對海平面平均上升 `2.2 mm/yr`，西南沿海部分潮位站地層下陷每年達 `17.8–31.0 mm`。第三章推估的世紀末海平面上升（`0.41–0.82 m`）為**絕對海平面**變化，未包含地層下陷；地層下陷地區實際面臨的相對海平面上升可能更高。
- **沿海風險**：海平面上升疊加暴潮與颱風，將提高低窪沿海地區的溢淹、海岸侵蝕與排水不良風險；高排放情境（`SSP5-8.5`）與低排放情境（`SSP1-2.6`）的基隆世紀末差距約 `0.34 m`。
- **推估限制**：氣候模式推估一致性較低，且冰原模擬過程的潛在因子了解不足（摘要，p.208）。

## References

1. 國家科學及技術委員會、環境部（2024）。《國家氣候變遷科學報告 2024》第三章〈臺灣未來氣候變遷推估〉3.4 節〈海平面高度推估〉，p.232；摘要 p.208。
2. IPCC AR6 Sea Level Projection Tool. https://sealevel.nasa.gov/ipcc-ar6-sea-level-projection-tool
3. Fox-Kemper, B., et al. (2021). Ocean, Cryosphere and Sea Level Change. IPCC AR6 WGI, Chapter 9.
4. Hermans, T. H., et al. (2021). Projecting global mean sea-level change using CMIP6 models. Geophysical Research Letters, 48(5).
5. Sung, H. M., et al. (2021). Future changes in the global and regional sea level rise and sea surface temperature based on CMIP6 models. Atmosphere, 12(1), 90.
6. Yamanaka, G., et al. (2021). Projected climate change in the western North Pacific at the end of the 21st century from ensemble simulations with a high-resolution regional ocean model. Journal of Oceanography, 77(3), 539–560.
