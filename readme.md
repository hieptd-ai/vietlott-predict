# Vietlott Data

[![Go](https://img.shields.io/badge/go-1.27%2B-00ADD8.svg)](https://go.dev/)
[![Python](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Data Updated](https://img.shields.io/badge/data-daily%20updated-brightgreen.svg)](https://github.com/hieptd-ai/vietlott-predict/commits/main)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Deployed-blue)](https://hieptd-ai.github.io/vietlott-predict/)

> **Open Historical Vietlott Lottery Dataset — Free NDJSON Downloads, Daily Updates, Statistics & Go/Python Tools**
>
> Complete draw history crawled daily from [vietlott.vn](https://vietlott.vn/) for all seven official Vietlott games: Power 6/55, Mega 6/45, Power 5/35, Keno, Max 3D, Max 3D Pro, and Bingo18.

**Dữ liệu kết quả xổ số Vietlott đầy đủ, miễn phí, cập nhật hàng ngày** (Power 6/55, Mega 6/45, Power 5/35, Keno, Max 3D, Max 3D Pro, Bingo18) - open historical Vietlott draw results in NDJSON, from the first draw, MIT licensed. Raw files live in [data/](data/); see [llms.txt](https://hieptd-ai.github.io/vietlott-predict/llms.txt) and [Data Schema](https://hieptd-ai.github.io/vietlott-predict/data-schema/) for machine-readable and developer references.

## Links

- [Website (Vietnamese)](https://hieptd-ai.github.io/vietlott-predict/) & [English Portal (/en/)](https://hieptd-ai.github.io/vietlott-predict/en/) - Interactive dataset portal & statistics
- [Data Schema Reference](https://hieptd-ai.github.io/vietlott-predict/data-schema/) & [Python/Polars Examples](https://hieptd-ai.github.io/vietlott-predict/python-examples/)
- [Blog Post](https://open.substack.com/pub/vietvudanh/p/minh-a-tao-repo-vietlott-data-the) - About this project
- [Crawler Performance Benchmark](docs/BENCHMARK.md) - Speed & resource comparison: Go vs Python crawler

## Supported Lottery Products & Data Schema

| Product | Raw NDJSON File | Dedicated Page | Official Results | `result` Field Structure |
|---------|-----------------|----------------|------------------|--------------------------|
| **Power 6/55** | [data/power655.jsonl](data/power655.jsonl) | [/power-6-55/](https://hieptd-ai.github.io/vietlott-predict/power-6-55/) | [Vietlott 6/55](https://vietlott.vn/vi/trung-thuong/ket-qua-trung-thuong/655) | `int[7]`: 6 main numbers (1–55) + **1 bonus number** (`result[6]`) |
| **Mega 6/45** | [data/power645.jsonl](data/power645.jsonl) | [/mega-6-45/](https://hieptd-ai.github.io/vietlott-predict/mega-6-45/) | [Vietlott 6/45](https://vietlott.vn/vi/trung-thuong/ket-qua-trung-thuong/645) | `int[6]`: 6 winning numbers (1–45), **NO bonus number** |
| **Power 5/35** | [data/power535.jsonl](data/power535.jsonl) | [/power-5-35/](https://hieptd-ai.github.io/vietlott-predict/power-5-35/) | [Vietlott 5/35](https://vietlott.vn/vi/trung-thuong/ket-qua-trung-thuong/535) | `int[6]`: 5 main numbers (1–35) + **1 special number** (`result[5]`) |
| **Keno** | [data/keno.jsonl](data/keno.jsonl) | [/keno/](https://hieptd-ai.github.io/vietlott-predict/keno/) | [Vietlott Keno](https://vietlott.vn/vi/trung-thuong/ket-qua-trung-thuong/winning-number-keno) | `int[20]`: 20 numbers (1–80), plus `big_small` & `odd_even` |
| **Max 3D** | [data/3d.jsonl](data/3d.jsonl) | [/max-3d/](https://hieptd-ai.github.io/vietlott-predict/max-3d/) | [Vietlott Max 3D](https://vietlott.vn/vi/trung-thuong/ket-qua-trung-thuong/max-3d) | `object`: 4 prize tiers (`Giải Đặc biệt`, `Nhất`, `Nhì`, `ba`) -> 20 3-digit strings |
| **Max 3D Pro** | [data/3d_pro.jsonl](data/3d_pro.jsonl) | [/max-3d-pro/](https://hieptd-ai.github.io/vietlott-predict/max-3d-pro/) | [Vietlott Max 3D Pro](https://vietlott.vn/vi/trung-thuong/ket-qua-trung-thuong/max-3dpro) | `object`: 4 prize tiers -> 20 3-digit strings |
| **Bingo18** | [data/bingo18.jsonl](data/bingo18.jsonl) | [/bingo18/](https://hieptd-ai.github.io/vietlott-predict/bingo18/) | [Vietlott Bingo18](https://vietlott.vn/vi/trung-thuong/ket-qua-trung-thuong/winning-number-bingo18) | `int[3]`: 3 numbers (1–6), plus `total` (3–18) & `large_small` |


## Table of Contents

- [Links](#links)
- [Supported Lottery Products & Data Schema](#supported-lottery-products--data-schema)
- [Quick Python Usage Example](#quick-python-usage-example)
- [Predictions](#predictions)
- [Data Statistics](#data-statistics)
- [Power 6/55 Analysis](#power-655-analysis)
  - [Recent Results](#recent-results-last-10-draws)
  - [Number Frequency (All Time)](#number-frequency-all-time)
  - [Frequency Analysis by Period](#frequency-analysis-by-period)
  - [Top 10 Numbers by Days Since Last Appearance](#top-10-numbers-by-days-since-last-appearance)
  - [Days Since Last Appearance - All Numbers](#days-since-last-appearance---all-numbers)
- [How It Works](#how-it-works)
- [Installation & Usage](#installation--usage)
- [Citation & Attribution](#citation--attribution)
- [License](#license)

## Quick Python Usage Example

```python
import polars as pl

# Load Power 6/55 directly from raw NDJSON
df = pl.read_ndjson("https://raw.githubusercontent.com/hieptd-ai/vietlott-predict/main/data/power655.jsonl")
df = df.with_columns([
    pl.col("date").str.to_date(),
    pl.col("result").list.slice(0, 6).alias("main_numbers"),
    pl.col("result").list.get(6).alias("bonus_number"),
])
print(df.head(5))
```


## Predictions

Prediction models are at [/src/machine_learning](./src/machine_learning/).

For background on these models, see the [Machine Learning README](./src/machine_learning/).

## Data Statistics

| Product | Total Draws | Start Date | End Date | Total Records | First ID | Latest ID |
| --- | --- | --- | --- | --- | --- | --- |
| Power 655 | 1439 | 2017-08-01 | 2026-12-19 | 1439 | 00001 | 01439 |
| Power 645 | 1407 | 2017-10-25 | 2026-12-20 | 1407 | 00198 | 01604 |
| Power 535 | 541 | 2025-06-29 | 2026-12-21 | 1082 | 00001 | 01082 |
| Keno | 775 | 2022-12-04 | 2026-12-22 | 96388 | #0110271 | #0307405 |
| 3D | 1174 | 2019-04-22 | 2026-12-21 | 1174 | 00001 | 01174 |
| 3D Pro | 820 | 2021-09-14 | 2026-12-19 | 820 | 00001 | 00820 |
| Bingo18 | 748 | 2024-12-03 | 2026-12-22 | 106264 | 0083123 | 0202108 |

## Power 6/55 Analysis

### Recent Results (Last 10 draws)
| date | id | result | process_time |
| --- | --- | --- | --- |
| 2026-12-19 | 01439 | [2, 6, 9, 10, 27, 51, 14] | 2026-12-19T12:00:06Z |
| 2026-12-17 | 01438 | [14, 23, 39, 44, 53, 55, 24] | 2026-12-17T12:00:07Z |
| 2026-12-15 | 01437 | [4, 7, 12, 20, 34, 40, 39] | 2026-12-15T12:00:06Z |
| 2026-12-12 | 01436 | [3, 17, 39, 41, 42, 43, 49] | 2026-12-12T12:00:05Z |
| 2026-12-10 | 01435 | [3, 16, 37, 41, 43, 54, 9] | 2026-12-10T12:00:05Z |
| 2026-12-08 | 01434 | [2, 3, 5, 15, 34, 44, 29] | 2026-12-08T12:00:05Z |
| 2026-12-05 | 01433 | [8, 11, 17, 21, 25, 50, 38] | 2026-12-05T12:00:06Z |
| 2026-12-03 | 01432 | [2, 8, 9, 11, 28, 37, 19] | 2026-12-04T00:00:04Z |
| 2026-12-01 | 01431 | [13, 16, 38, 40, 49, 52, 30] | 2026-12-01T12:00:06Z |
| 2026-11-28 | 01430 | [4, 27, 37, 39, 42, 49, 23] | 2026-11-28T12:00:15Z |

### Number Frequency (All Time)
| result | count | % | -1 | 1result | 1count | 1% | -2 | 2result | 2count | 2% |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 194 | 1.93 |  | 21 | 180 | 1.79 |  | 41 | 213 | 2.11 |
| 2 | 168 | 1.67 |  | 22 | 210 | 2.08 |  | 42 | 186 | 1.85 |
| 3 | 194 | 1.93 |  | 23 | 195 | 1.94 |  | 43 | 204 | 2.03 |
| 4 | 150 | 1.49 |  | 24 | 185 | 1.84 |  | 44 | 187 | 1.86 |
| 5 | 187 | 1.86 |  | 25 | 166 | 1.65 |  | 45 | 187 | 1.86 |
| 6 | 150 | 1.49 |  | 26 | 170 | 1.69 |  | 46 | 185 | 1.84 |
| 7 | 166 | 1.65 |  | 27 | 171 | 1.7 |  | 47 | 181 | 1.8 |
| 8 | 198 | 1.97 |  | 28 | 165 | 1.64 |  | 48 | 193 | 1.92 |
| 9 | 201 | 2.0 |  | 29 | 194 | 1.93 |  | 49 | 180 | 1.79 |
| 10 | 170 | 1.69 |  | 30 | 165 | 1.64 |  | 50 | 186 | 1.85 |
| 11 | 192 | 1.91 |  | 31 | 192 | 1.91 |  | 51 | 202 | 2.01 |
| 12 | 185 | 1.84 |  | 32 | 189 | 1.88 |  | 52 | 184 | 1.83 |
| 13 | 180 | 1.79 |  | 33 | 182 | 1.81 |  | 53 | 193 | 1.92 |
| 14 | 187 | 1.86 |  | 34 | 204 | 2.03 |  | 54 | 173 | 1.72 |
| 15 | 170 | 1.69 |  | 35 | 173 | 1.72 |  | 55 | 185 | 1.84 |
| 16 | 180 | 1.79 |  | 36 | 174 | 1.73 |  |  |  |  |
| 17 | 166 | 1.65 |  | 37 | 164 | 1.63 |  |  |  |  |
| 18 | 186 | 1.85 |  | 38 | 179 | 1.78 |  |  |  |  |
| 19 | 177 | 1.76 |  | 39 | 181 | 1.8 |  |  |  |  |
| 20 | 195 | 1.94 |  | 40 | 198 | 1.97 |  |  |  |  |

### Frequency Analysis by Period

#### Last 30 Days
| result | count | % | -1 | 1result | 1count | 1% | -2 | 2result | 2count | 2% |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2 | 3 | 3.57 |  | 23 | 2 | 2.38 |  | 50 | 2 | 2.38 |
| 3 | 3 | 3.57 |  | 24 | 2 | 2.38 |  | 51 | 1 | 1.19 |
| 4 | 2 | 2.38 |  | 25 | 1 | 1.19 |  | 52 | 1 | 1.19 |
| 5 | 1 | 1.19 |  | 27 | 2 | 2.38 |  | 53 | 1 | 1.19 |
| 6 | 1 | 1.19 |  | 28 | 2 | 2.38 |  | 54 | 1 | 1.19 |
| 7 | 1 | 1.19 |  | 29 | 1 | 1.19 |  | 55 | 3 | 3.57 |
| 8 | 2 | 2.38 |  | 30 | 1 | 1.19 |  |  |  |  |
| 9 | 3 | 3.57 |  | 32 | 1 | 1.19 |  |  |  |  |
| 10 | 1 | 1.19 |  | 34 | 3 | 3.57 |  |  |  |  |
| 11 | 2 | 2.38 |  | 36 | 1 | 1.19 |  |  |  |  |
| 12 | 1 | 1.19 |  | 37 | 3 | 3.57 |  |  |  |  |
| 13 | 1 | 1.19 |  | 38 | 2 | 2.38 |  |  |  |  |
| 14 | 3 | 3.57 |  | 39 | 4 | 4.76 |  |  |  |  |
| 15 | 2 | 2.38 |  | 40 | 3 | 3.57 |  |  |  |  |
| 16 | 2 | 2.38 |  | 41 | 2 | 2.38 |  |  |  |  |
| 17 | 2 | 2.38 |  | 42 | 2 | 2.38 |  |  |  |  |
| 18 | 1 | 1.19 |  | 43 | 3 | 3.57 |  |  |  |  |
| 19 | 1 | 1.19 |  | 44 | 2 | 2.38 |  |  |  |  |
| 20 | 1 | 1.19 |  | 46 | 1 | 1.19 |  |  |  |  |
| 21 | 1 | 1.19 |  | 49 | 3 | 3.57 |  |  |  |  |

#### Last 60 Days
| result | count | % | -1 | 1result | 1count | 1% | -2 | 2result | 2count | 2% |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 1 | 0.57 |  | 21 | 3 | 1.71 |  | 41 | 5 | 2.86 |
| 2 | 4 | 2.29 |  | 22 | 2 | 1.14 |  | 42 | 3 | 1.71 |
| 3 | 4 | 2.29 |  | 23 | 3 | 1.71 |  | 43 | 5 | 2.86 |
| 4 | 2 | 1.14 |  | 24 | 2 | 1.14 |  | 44 | 5 | 2.86 |
| 5 | 3 | 1.71 |  | 25 | 2 | 1.14 |  | 45 | 3 | 1.71 |
| 6 | 4 | 2.29 |  | 26 | 2 | 1.14 |  | 46 | 2 | 1.14 |
| 7 | 3 | 1.71 |  | 27 | 3 | 1.71 |  | 47 | 1 | 0.57 |
| 8 | 2 | 1.14 |  | 28 | 5 | 2.86 |  | 48 | 1 | 0.57 |
| 9 | 5 | 2.86 |  | 29 | 3 | 1.71 |  | 49 | 5 | 2.86 |
| 10 | 2 | 1.14 |  | 30 | 1 | 0.57 |  | 50 | 5 | 2.86 |
| 11 | 3 | 1.71 |  | 31 | 2 | 1.14 |  | 51 | 3 | 1.71 |
| 12 | 3 | 1.71 |  | 32 | 1 | 0.57 |  | 52 | 3 | 1.71 |
| 13 | 2 | 1.14 |  | 33 | 2 | 1.14 |  | 53 | 4 | 2.29 |
| 14 | 4 | 2.29 |  | 34 | 6 | 3.43 |  | 54 | 3 | 1.71 |
| 15 | 2 | 1.14 |  | 35 | 2 | 1.14 |  | 55 | 4 | 2.29 |
| 16 | 3 | 1.71 |  | 36 | 5 | 2.86 |  |  |  |  |
| 17 | 3 | 1.71 |  | 37 | 3 | 1.71 |  |  |  |  |
| 18 | 4 | 2.29 |  | 38 | 5 | 2.86 |  |  |  |  |
| 19 | 2 | 1.14 |  | 39 | 8 | 4.57 |  |  |  |  |
| 20 | 4 | 2.29 |  | 40 | 3 | 1.71 |  |  |  |  |

#### Last 90 Days
| result | count | % | -1 | 1result | 1count | 1% | -2 | 2result | 2count | 2% |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 5 | 1.88 |  | 21 | 5 | 1.88 |  | 41 | 6 | 2.26 |
| 2 | 6 | 2.26 |  | 22 | 2 | 0.75 |  | 42 | 5 | 1.88 |
| 3 | 4 | 1.5 |  | 23 | 7 | 2.63 |  | 43 | 5 | 1.88 |
| 4 | 5 | 1.88 |  | 24 | 5 | 1.88 |  | 44 | 5 | 1.88 |
| 5 | 4 | 1.5 |  | 25 | 4 | 1.5 |  | 45 | 5 | 1.88 |
| 6 | 6 | 2.26 |  | 26 | 4 | 1.5 |  | 46 | 2 | 0.75 |
| 7 | 7 | 2.63 |  | 27 | 7 | 2.63 |  | 47 | 1 | 0.38 |
| 8 | 2 | 0.75 |  | 28 | 6 | 2.26 |  | 48 | 3 | 1.13 |
| 9 | 5 | 1.88 |  | 29 | 3 | 1.13 |  | 49 | 6 | 2.26 |
| 10 | 3 | 1.13 |  | 30 | 3 | 1.13 |  | 50 | 7 | 2.63 |
| 11 | 6 | 2.26 |  | 31 | 4 | 1.5 |  | 51 | 4 | 1.5 |
| 12 | 5 | 1.88 |  | 32 | 1 | 0.38 |  | 52 | 6 | 2.26 |
| 13 | 7 | 2.63 |  | 33 | 2 | 0.75 |  | 53 | 5 | 1.88 |
| 14 | 8 | 3.01 |  | 34 | 8 | 3.01 |  | 54 | 4 | 1.5 |
| 15 | 3 | 1.13 |  | 35 | 3 | 1.13 |  | 55 | 6 | 2.26 |
| 16 | 5 | 1.88 |  | 36 | 6 | 2.26 |  |  |  |  |
| 17 | 5 | 1.88 |  | 37 | 5 | 1.88 |  |  |  |  |
| 18 | 7 | 2.63 |  | 38 | 6 | 2.26 |  |  |  |  |
| 19 | 3 | 1.13 |  | 39 | 9 | 3.38 |  |  |  |  |
| 20 | 6 | 2.26 |  | 40 | 4 | 1.5 |  |  |  |  |

### Top 10 Numbers by Days Since Last Appearance
| result | last_date | days_since |
| --- | --- | --- |
| 22 | 2026-11-03 | 46 |
| 31 | 2026-11-03 | 46 |
| 26 | 2026-11-07 | 42 |
| 1 | 2026-11-10 | 39 |
| 33 | 2026-11-12 | 37 |
| 35 | 2026-11-12 | 37 |
| 48 | 2026-11-12 | 37 |
| 47 | 2026-11-14 | 35 |
| 45 | 2026-11-21 | 28 |
| 36 | 2026-11-24 | 25 |

### Days Since Last Appearance - All Numbers
| result | last_date | days_since |
| --- | --- | --- |
| 1 | 2026-11-10 | 39 |
| 2 | 2026-12-19 | 0 |
| 3 | 2026-12-12 | 7 |
| 4 | 2026-12-15 | 4 |
| 5 | 2026-12-08 | 11 |
| 6 | 2026-12-19 | 0 |
| 7 | 2026-12-15 | 4 |
| 8 | 2026-12-05 | 14 |
| 9 | 2026-12-19 | 0 |
| 10 | 2026-12-19 | 0 |
| 11 | 2026-12-05 | 14 |
| 12 | 2026-12-15 | 4 |
| 13 | 2026-12-01 | 18 |
| 14 | 2026-12-19 | 0 |
| 15 | 2026-12-08 | 11 |
| 16 | 2026-12-10 | 9 |
| 17 | 2026-12-12 | 7 |
| 18 | 2026-11-26 | 23 |
| 19 | 2026-12-03 | 16 |
| 20 | 2026-12-15 | 4 |
| 21 | 2026-12-05 | 14 |
| 22 | 2026-11-03 | 46 |
| 23 | 2026-12-17 | 2 |
| 24 | 2026-12-17 | 2 |
| 25 | 2026-12-05 | 14 |
| 26 | 2026-11-07 | 42 |
| 27 | 2026-12-19 | 0 |
| 28 | 2026-12-03 | 16 |
| 29 | 2026-12-08 | 11 |
| 30 | 2026-12-01 | 18 |
| 31 | 2026-11-03 | 46 |
| 32 | 2026-11-26 | 23 |
| 33 | 2026-11-12 | 37 |
| 34 | 2026-12-15 | 4 |
| 35 | 2026-11-12 | 37 |
| 36 | 2026-11-24 | 25 |
| 37 | 2026-12-10 | 9 |
| 38 | 2026-12-05 | 14 |
| 39 | 2026-12-17 | 2 |
| 40 | 2026-12-15 | 4 |
| 41 | 2026-12-12 | 7 |
| 42 | 2026-12-12 | 7 |
| 43 | 2026-12-12 | 7 |
| 44 | 2026-12-17 | 2 |
| 45 | 2026-11-21 | 28 |
| 46 | 2026-11-24 | 25 |
| 47 | 2026-11-14 | 35 |
| 48 | 2026-11-12 | 37 |
| 49 | 2026-12-12 | 7 |
| 50 | 2026-12-05 | 14 |
| 51 | 2026-12-19 | 0 |
| 52 | 2026-12-01 | 18 |
| 53 | 2026-12-17 | 2 |
| 54 | 2026-12-10 | 9 |
| 55 | 2026-12-17 | 2 |



## How It Works

Vietlott blocks non-Vietnam IPs ([upstream issue #13](https://github.com/vietvudanh/vietlott-data/issues/13)), so GitHub-hosted runners cannot crawl it. This repository (a fork of [vietvudanh/vietlott-data](https://github.com/vietvudanh/vietlott-data)) keeps its data fresh with the `sync-data.yml` workflow, which copies the NDJSON files crawled in Vietnam by the upstream project twice a day, re-renders this README and the website, and deploys GitHub Pages. A local runner in Vietnam (`bin/github_data.sh`) can crawl vietlott.vn directly instead.

The [analysis & ML dashboard](https://hieptd-ai.github.io/vietlott-predict/analysis/) adds randomness tests, strategy backtests and a "play since 2026" profit simulator; see [docs/ML_RESEARCH.md](docs/ML_RESEARCH.md).

For architecture and runner setup, see [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md). For performance and speed metrics comparing Go vs Python, see [docs/BENCHMARK.md](docs/BENCHMARK.md).


## Installation & Usage

### Go crawler (recommended)

Requires Go 1.27+. Vietlott only answers Vietnamese IPs, so run it from Vietnam.

```bash
make build-crawler                       # builds bin/vietlott-crawler
./bin/vietlott-crawler status            # existing vs latest draw per product
./bin/vietlott-crawler sync --all        # fetch latest draws and backfill gaps
./bin/vietlott-crawler sync --product keno --max-draws 100
./bin/vietlott-crawler render-readme     # regenerate readme.md
./bin/vietlott-crawler render-docs       # regenerate docs/index.html

# Products: power655, power645, power535, keno, bingo18, 3d, 3d_pro
```

### Python CLI (legacy, deprecated)

The Python crawler stays available through the PyPI package and will be removed in a future release.

```bash
# Crawl latest data
uv run vietlott-crawl keno

# Backfill missing data
uv run vietlott-missing power_655

# Available products: power_655, power_645, power_535, keno, 3d, 3d_pro, bingo18
```

### Development Setup

```bash
git clone https://github.com/hieptd-ai/vietlott-predict.git
cd vietlott-predict
uv sync --dev
uv run pytest
```

## Citation & Attribution

If you use this dataset in research, articles, or applications, please cite it as:

```bibtex
@misc{vietlott_data,
  author       = {Viet Vu Danh and hieptd-ai},
  title        = {Vietlott Data: Open Historical Vietnamese Lottery Dataset (NDJSON)},
  year         = {2026},
  url          = {https://github.com/hieptd-ai/vietlott-predict},
  note         = {MIT License. Fork of https://github.com/vietvudanh/vietlott-data. Source data from vietlott.vn, updated daily.}
}
```

## License

This project is licensed under the MIT License - see [LICENSE](LICENSE).

---

<div align="center">
  <strong>If you find this project useful, please consider giving it a star!</strong>
</div>

