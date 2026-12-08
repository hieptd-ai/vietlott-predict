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
| Power 655 | 1433 | 2017-08-01 | 2026-12-05 | 1433 | 00001 | 01433 |
| Power 645 | 1401 | 2017-10-25 | 2026-12-06 | 1401 | 00198 | 01598 |
| Power 535 | 527 | 2025-06-29 | 2026-12-07 | 1054 | 00001 | 01054 |
| Keno | 761 | 2022-12-04 | 2026-12-08 | 94728 | #0110271 | #0305739 |
| 3D | 1168 | 2019-04-22 | 2026-12-07 | 1168 | 00001 | 01168 |
| 3D Pro | 814 | 2021-09-14 | 2026-12-05 | 814 | 00001 | 00814 |
| Bingo18 | 734 | 2024-12-03 | 2026-12-08 | 104046 | 0083123 | 0199882 |

## Power 6/55 Analysis

### Recent Results (Last 10 draws)
| date | id | result | process_time |
| --- | --- | --- | --- |
| 2026-12-05 | 01433 | [8, 11, 17, 21, 25, 50, 38] | 2026-12-05T12:00:06Z |
| 2026-12-03 | 01432 | [2, 8, 9, 11, 28, 37, 19] | 2026-12-04T00:00:04Z |
| 2026-12-01 | 01431 | [13, 16, 38, 40, 49, 52, 30] | 2026-12-01T12:00:06Z |
| 2026-11-28 | 01430 | [4, 27, 37, 39, 42, 49, 23] | 2026-11-28T12:00:15Z |
| 2026-11-26 | 01429 | [14, 18, 24, 28, 34, 55, 32] | 2026-11-26T12:00:05Z |
| 2026-11-24 | 01428 | [36, 40, 43, 46, 50, 55, 15] | 2026-11-24T12:00:05Z |
| 2026-11-21 | 01427 | [7, 29, 44, 45, 50, 54, 39] | 2026-11-21T12:00:05Z |
| 2026-11-19 | 01426 | [3, 13, 21, 23, 38, 43, 16] | 2026-11-19T12:00:05Z |
| 2026-11-17 | 01425 | [6, 20, 36, 41, 49, 52, 34] | 2026-11-18T00:00:05Z |
| 2026-11-14 | 01424 | [5, 28, 36, 42, 45, 47, 51] | 2026-11-14T12:00:05Z |

### Number Frequency (All Time)
| result | count | % | -1 | 1result | 1count | 1% | -2 | 2result | 2count | 2% |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 194 | 1.93 |  | 21 | 180 | 1.79 |  | 41 | 211 | 2.1 |
| 2 | 166 | 1.66 |  | 22 | 210 | 2.09 |  | 42 | 185 | 1.84 |
| 3 | 191 | 1.9 |  | 23 | 194 | 1.93 |  | 43 | 202 | 2.01 |
| 4 | 149 | 1.49 |  | 24 | 184 | 1.83 |  | 44 | 185 | 1.84 |
| 5 | 186 | 1.85 |  | 25 | 166 | 1.66 |  | 45 | 187 | 1.86 |
| 6 | 149 | 1.49 |  | 26 | 170 | 1.69 |  | 46 | 185 | 1.84 |
| 7 | 165 | 1.65 |  | 27 | 170 | 1.69 |  | 47 | 181 | 1.8 |
| 8 | 198 | 1.97 |  | 28 | 165 | 1.65 |  | 48 | 193 | 1.92 |
| 9 | 199 | 1.98 |  | 29 | 193 | 1.92 |  | 49 | 179 | 1.78 |
| 10 | 169 | 1.68 |  | 30 | 165 | 1.65 |  | 50 | 186 | 1.85 |
| 11 | 192 | 1.91 |  | 31 | 192 | 1.91 |  | 51 | 201 | 2.0 |
| 12 | 184 | 1.83 |  | 32 | 189 | 1.88 |  | 52 | 184 | 1.83 |
| 13 | 180 | 1.79 |  | 33 | 182 | 1.81 |  | 53 | 192 | 1.91 |
| 14 | 185 | 1.84 |  | 34 | 202 | 2.01 |  | 54 | 172 | 1.71 |
| 15 | 169 | 1.68 |  | 35 | 173 | 1.72 |  | 55 | 184 | 1.83 |
| 16 | 179 | 1.78 |  | 36 | 174 | 1.73 |  |  |  |  |
| 17 | 165 | 1.65 |  | 37 | 163 | 1.63 |  |  |  |  |
| 18 | 186 | 1.85 |  | 38 | 179 | 1.78 |  |  |  |  |
| 19 | 177 | 1.76 |  | 39 | 178 | 1.77 |  |  |  |  |
| 20 | 194 | 1.93 |  | 40 | 197 | 1.96 |  |  |  |  |

### Frequency Analysis by Period

#### Last 30 Days
| result | count | % | -1 | 1result | 1count | 1% | -2 | 2result | 2count | 2% |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 1 | 1.19 |  | 23 | 2 | 2.38 |  | 45 | 2 | 2.38 |
| 2 | 2 | 2.38 |  | 24 | 1 | 1.19 |  | 46 | 1 | 1.19 |
| 3 | 1 | 1.19 |  | 25 | 2 | 2.38 |  | 47 | 1 | 1.19 |
| 4 | 1 | 1.19 |  | 27 | 1 | 1.19 |  | 48 | 1 | 1.19 |
| 5 | 1 | 1.19 |  | 28 | 3 | 3.57 |  | 49 | 3 | 3.57 |
| 6 | 1 | 1.19 |  | 29 | 1 | 1.19 |  | 50 | 3 | 3.57 |
| 7 | 1 | 1.19 |  | 30 | 1 | 1.19 |  | 51 | 2 | 2.38 |
| 8 | 2 | 2.38 |  | 32 | 1 | 1.19 |  | 52 | 2 | 2.38 |
| 9 | 1 | 1.19 |  | 33 | 1 | 1.19 |  | 54 | 1 | 1.19 |
| 11 | 2 | 2.38 |  | 34 | 3 | 3.57 |  | 55 | 2 | 2.38 |
| 12 | 1 | 1.19 |  | 35 | 1 | 1.19 |  |  |  |  |
| 13 | 2 | 2.38 |  | 36 | 4 | 4.76 |  |  |  |  |
| 14 | 1 | 1.19 |  | 37 | 2 | 2.38 |  |  |  |  |
| 15 | 1 | 1.19 |  | 38 | 4 | 4.76 |  |  |  |  |
| 16 | 2 | 2.38 |  | 39 | 3 | 3.57 |  |  |  |  |
| 17 | 2 | 2.38 |  | 40 | 2 | 2.38 |  |  |  |  |
| 18 | 1 | 1.19 |  | 41 | 1 | 1.19 |  |  |  |  |
| 19 | 1 | 1.19 |  | 42 | 2 | 2.38 |  |  |  |  |
| 20 | 1 | 1.19 |  | 43 | 2 | 2.38 |  |  |  |  |
| 21 | 3 | 3.57 |  | 44 | 1 | 1.19 |  |  |  |  |

#### Last 60 Days
| result | count | % | -1 | 1result | 1count | 1% | -2 | 2result | 2count | 2% |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2 | 1.14 |  | 21 | 4 | 2.29 |  | 41 | 3 | 1.71 |
| 2 | 3 | 1.71 |  | 22 | 2 | 1.14 |  | 42 | 4 | 2.29 |
| 3 | 1 | 0.57 |  | 23 | 5 | 2.86 |  | 43 | 3 | 1.71 |
| 4 | 2 | 1.14 |  | 24 | 3 | 1.71 |  | 44 | 3 | 1.71 |
| 5 | 2 | 1.14 |  | 25 | 3 | 1.71 |  | 45 | 5 | 2.86 |
| 6 | 3 | 1.71 |  | 26 | 3 | 1.71 |  | 46 | 2 | 1.14 |
| 7 | 3 | 1.71 |  | 27 | 3 | 1.71 |  | 47 | 1 | 0.57 |
| 8 | 2 | 1.14 |  | 28 | 5 | 2.86 |  | 48 | 2 | 1.14 |
| 9 | 3 | 1.71 |  | 29 | 2 | 1.14 |  | 49 | 4 | 2.29 |
| 10 | 2 | 1.14 |  | 30 | 3 | 1.71 |  | 50 | 7 | 4.0 |
| 11 | 4 | 2.29 |  | 31 | 3 | 1.71 |  | 51 | 3 | 1.71 |
| 12 | 3 | 1.71 |  | 32 | 1 | 0.57 |  | 52 | 3 | 1.71 |
| 13 | 3 | 1.71 |  | 33 | 2 | 1.14 |  | 53 | 4 | 2.29 |
| 14 | 5 | 2.86 |  | 34 | 5 | 2.86 |  | 54 | 2 | 1.14 |
| 15 | 1 | 0.57 |  | 35 | 2 | 1.14 |  | 55 | 4 | 2.29 |
| 16 | 3 | 1.71 |  | 36 | 5 | 2.86 |  |  |  |  |
| 17 | 3 | 1.71 |  | 37 | 4 | 2.29 |  |  |  |  |
| 18 | 4 | 2.29 |  | 38 | 5 | 2.86 |  |  |  |  |
| 19 | 3 | 1.71 |  | 39 | 6 | 3.43 |  |  |  |  |
| 20 | 4 | 2.29 |  | 40 | 3 | 1.71 |  |  |  |  |

#### Last 90 Days
| result | count | % | -1 | 1result | 1count | 1% | -2 | 2result | 2count | 2% |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 6 | 2.26 |  | 21 | 5 | 1.88 |  | 41 | 5 | 1.88 |
| 2 | 5 | 1.88 |  | 22 | 4 | 1.5 |  | 42 | 4 | 1.5 |
| 3 | 2 | 0.75 |  | 23 | 6 | 2.26 |  | 43 | 4 | 1.5 |
| 4 | 5 | 1.88 |  | 24 | 6 | 2.26 |  | 44 | 3 | 1.13 |
| 5 | 4 | 1.5 |  | 25 | 6 | 2.26 |  | 45 | 6 | 2.26 |
| 6 | 6 | 2.26 |  | 26 | 4 | 1.5 |  | 46 | 3 | 1.13 |
| 7 | 8 | 3.01 |  | 27 | 8 | 3.01 |  | 47 | 3 | 1.13 |
| 8 | 2 | 0.75 |  | 28 | 7 | 2.63 |  | 48 | 3 | 1.13 |
| 9 | 4 | 1.5 |  | 29 | 2 | 0.75 |  | 49 | 5 | 1.88 |
| 10 | 3 | 1.13 |  | 30 | 3 | 1.13 |  | 50 | 9 | 3.38 |
| 11 | 9 | 3.38 |  | 31 | 5 | 1.88 |  | 51 | 4 | 1.5 |
| 12 | 4 | 1.5 |  | 32 | 3 | 1.13 |  | 52 | 7 | 2.63 |
| 13 | 7 | 2.63 |  | 33 | 2 | 0.75 |  | 53 | 5 | 1.88 |
| 14 | 6 | 2.26 |  | 34 | 6 | 2.26 |  | 54 | 4 | 1.5 |
| 15 | 3 | 1.13 |  | 35 | 3 | 1.13 |  | 55 | 5 | 1.88 |
| 16 | 4 | 1.5 |  | 36 | 7 | 2.63 |  |  |  |  |
| 17 | 4 | 1.5 |  | 37 | 5 | 1.88 |  |  |  |  |
| 18 | 8 | 3.01 |  | 38 | 7 | 2.63 |  |  |  |  |
| 19 | 3 | 1.13 |  | 39 | 6 | 2.26 |  |  |  |  |
| 20 | 5 | 1.88 |  | 40 | 3 | 1.13 |  |  |  |  |

### Top 10 Numbers by Days Since Last Appearance
| result | last_date | days_since |
| --- | --- | --- |
| 10 | 2026-11-03 | 32 |
| 22 | 2026-11-03 | 32 |
| 31 | 2026-11-03 | 32 |
| 26 | 2026-11-07 | 28 |
| 53 | 2026-11-07 | 28 |
| 1 | 2026-11-10 | 25 |
| 12 | 2026-11-10 | 25 |
| 33 | 2026-11-12 | 23 |
| 35 | 2026-11-12 | 23 |
| 48 | 2026-11-12 | 23 |

### Days Since Last Appearance - All Numbers
| result | last_date | days_since |
| --- | --- | --- |
| 1 | 2026-11-10 | 25 |
| 2 | 2026-12-03 | 2 |
| 3 | 2026-11-19 | 16 |
| 4 | 2026-11-28 | 7 |
| 5 | 2026-11-14 | 21 |
| 6 | 2026-11-17 | 18 |
| 7 | 2026-11-21 | 14 |
| 8 | 2026-12-05 | 0 |
| 9 | 2026-12-03 | 2 |
| 10 | 2026-11-03 | 32 |
| 11 | 2026-12-05 | 0 |
| 12 | 2026-11-10 | 25 |
| 13 | 2026-12-01 | 4 |
| 14 | 2026-11-26 | 9 |
| 15 | 2026-11-24 | 11 |
| 16 | 2026-12-01 | 4 |
| 17 | 2026-12-05 | 0 |
| 18 | 2026-11-26 | 9 |
| 19 | 2026-12-03 | 2 |
| 20 | 2026-11-17 | 18 |
| 21 | 2026-12-05 | 0 |
| 22 | 2026-11-03 | 32 |
| 23 | 2026-11-28 | 7 |
| 24 | 2026-11-26 | 9 |
| 25 | 2026-12-05 | 0 |
| 26 | 2026-11-07 | 28 |
| 27 | 2026-11-28 | 7 |
| 28 | 2026-12-03 | 2 |
| 29 | 2026-11-21 | 14 |
| 30 | 2026-12-01 | 4 |
| 31 | 2026-11-03 | 32 |
| 32 | 2026-11-26 | 9 |
| 33 | 2026-11-12 | 23 |
| 34 | 2026-11-26 | 9 |
| 35 | 2026-11-12 | 23 |
| 36 | 2026-11-24 | 11 |
| 37 | 2026-12-03 | 2 |
| 38 | 2026-12-05 | 0 |
| 39 | 2026-11-28 | 7 |
| 40 | 2026-12-01 | 4 |
| 41 | 2026-11-17 | 18 |
| 42 | 2026-11-28 | 7 |
| 43 | 2026-11-24 | 11 |
| 44 | 2026-11-21 | 14 |
| 45 | 2026-11-21 | 14 |
| 46 | 2026-11-24 | 11 |
| 47 | 2026-11-14 | 21 |
| 48 | 2026-11-12 | 23 |
| 49 | 2026-12-01 | 4 |
| 50 | 2026-12-05 | 0 |
| 51 | 2026-11-14 | 21 |
| 52 | 2026-12-01 | 4 |
| 53 | 2026-11-07 | 28 |
| 54 | 2026-11-21 | 14 |
| 55 | 2026-11-26 | 9 |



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

