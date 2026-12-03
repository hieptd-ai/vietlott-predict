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
| Power 655 | 1431 | 2017-08-01 | 2026-12-01 | 1431 | 00001 | 01431 |
| Power 645 | 1399 | 2017-10-25 | 2026-12-02 | 1399 | 00198 | 01596 |
| Power 535 | 522 | 2025-06-29 | 2026-12-02 | 1044 | 00001 | 01044 |
| Keno | 756 | 2022-12-04 | 2026-12-03 | 94133 | #0110271 | #0305144 |
| 3D | 1166 | 2019-04-22 | 2026-12-02 | 1166 | 00001 | 01166 |
| 3D Pro | 812 | 2021-09-14 | 2026-12-01 | 812 | 00001 | 00812 |
| Bingo18 | 729 | 2024-12-03 | 2026-12-03 | 103251 | 0083123 | 0199087 |

## Power 6/55 Analysis

### Recent Results (Last 10 draws)
| date | id | result | process_time |
| --- | --- | --- | --- |
| 2026-12-01 | 01431 | [13, 16, 38, 40, 49, 52, 30] | 2026-12-01T12:00:06Z |
| 2026-11-28 | 01430 | [4, 27, 37, 39, 42, 49, 23] | 2026-11-28T12:00:15Z |
| 2026-11-26 | 01429 | [14, 18, 24, 28, 34, 55, 32] | 2026-11-26T12:00:05Z |
| 2026-11-24 | 01428 | [36, 40, 43, 46, 50, 55, 15] | 2026-11-24T12:00:05Z |
| 2026-11-21 | 01427 | [7, 29, 44, 45, 50, 54, 39] | 2026-11-21T12:00:05Z |
| 2026-11-19 | 01426 | [3, 13, 21, 23, 38, 43, 16] | 2026-11-19T12:00:05Z |
| 2026-11-17 | 01425 | [6, 20, 36, 41, 49, 52, 34] | 2026-11-18T00:00:05Z |
| 2026-11-14 | 01424 | [5, 28, 36, 42, 45, 47, 51] | 2026-11-14T12:00:05Z |
| 2026-11-12 | 01423 | [17, 25, 33, 34, 35, 36, 48] | 2026-11-12T12:00:05Z |
| 2026-11-10 | 01422 | [1, 2, 21, 38, 39, 51, 12] | 2026-11-10T12:00:05Z |

### Number Frequency (All Time)
| result | count | % | -1 | 1result | 1count | 1% | -2 | 2result | 2count | 2% |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 194 | 1.94 |  | 21 | 179 | 1.79 |  | 41 | 211 | 2.11 |
| 2 | 165 | 1.65 |  | 22 | 210 | 2.1 |  | 42 | 185 | 1.85 |
| 3 | 191 | 1.91 |  | 23 | 194 | 1.94 |  | 43 | 202 | 2.02 |
| 4 | 149 | 1.49 |  | 24 | 184 | 1.84 |  | 44 | 185 | 1.85 |
| 5 | 186 | 1.86 |  | 25 | 165 | 1.65 |  | 45 | 187 | 1.87 |
| 6 | 149 | 1.49 |  | 26 | 170 | 1.7 |  | 46 | 185 | 1.85 |
| 7 | 165 | 1.65 |  | 27 | 170 | 1.7 |  | 47 | 181 | 1.81 |
| 8 | 196 | 1.96 |  | 28 | 164 | 1.64 |  | 48 | 193 | 1.93 |
| 9 | 198 | 1.98 |  | 29 | 193 | 1.93 |  | 49 | 179 | 1.79 |
| 10 | 169 | 1.69 |  | 30 | 165 | 1.65 |  | 50 | 185 | 1.85 |
| 11 | 190 | 1.9 |  | 31 | 192 | 1.92 |  | 51 | 201 | 2.01 |
| 12 | 184 | 1.84 |  | 32 | 189 | 1.89 |  | 52 | 184 | 1.84 |
| 13 | 180 | 1.8 |  | 33 | 182 | 1.82 |  | 53 | 192 | 1.92 |
| 14 | 185 | 1.85 |  | 34 | 202 | 2.02 |  | 54 | 172 | 1.72 |
| 15 | 169 | 1.69 |  | 35 | 173 | 1.73 |  | 55 | 184 | 1.84 |
| 16 | 179 | 1.79 |  | 36 | 174 | 1.74 |  |  |  |  |
| 17 | 164 | 1.64 |  | 37 | 162 | 1.62 |  |  |  |  |
| 18 | 186 | 1.86 |  | 38 | 178 | 1.78 |  |  |  |  |
| 19 | 176 | 1.76 |  | 39 | 178 | 1.78 |  |  |  |  |
| 20 | 194 | 1.94 |  | 40 | 197 | 1.97 |  |  |  |  |

### Frequency Analysis by Period

#### Last 30 Days
| result | count | % | -1 | 1result | 1count | 1% | -2 | 2result | 2count | 2% |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 1 | 1.1 |  | 24 | 1 | 1.1 |  | 44 | 2 | 2.2 |
| 2 | 1 | 1.1 |  | 25 | 1 | 1.1 |  | 45 | 2 | 2.2 |
| 3 | 1 | 1.1 |  | 26 | 1 | 1.1 |  | 46 | 1 | 1.1 |
| 4 | 1 | 1.1 |  | 27 | 1 | 1.1 |  | 47 | 1 | 1.1 |
| 5 | 2 | 2.2 |  | 28 | 2 | 2.2 |  | 48 | 1 | 1.1 |
| 6 | 2 | 2.2 |  | 29 | 1 | 1.1 |  | 49 | 4 | 4.4 |
| 7 | 1 | 1.1 |  | 30 | 1 | 1.1 |  | 50 | 2 | 2.2 |
| 10 | 1 | 1.1 |  | 31 | 1 | 1.1 |  | 51 | 2 | 2.2 |
| 12 | 1 | 1.1 |  | 32 | 1 | 1.1 |  | 52 | 3 | 3.3 |
| 13 | 2 | 2.2 |  | 33 | 1 | 1.1 |  | 53 | 1 | 1.1 |
| 14 | 2 | 2.2 |  | 34 | 4 | 4.4 |  | 54 | 2 | 2.2 |
| 15 | 1 | 1.1 |  | 35 | 1 | 1.1 |  | 55 | 2 | 2.2 |
| 16 | 2 | 2.2 |  | 36 | 5 | 5.49 |  |  |  |  |
| 17 | 1 | 1.1 |  | 37 | 1 | 1.1 |  |  |  |  |
| 18 | 1 | 1.1 |  | 38 | 3 | 3.3 |  |  |  |  |
| 19 | 1 | 1.1 |  | 39 | 5 | 5.49 |  |  |  |  |
| 20 | 3 | 3.3 |  | 40 | 2 | 2.2 |  |  |  |  |
| 21 | 2 | 2.2 |  | 41 | 2 | 2.2 |  |  |  |  |
| 22 | 1 | 1.1 |  | 42 | 2 | 2.2 |  |  |  |  |
| 23 | 2 | 2.2 |  | 43 | 3 | 3.3 |  |  |  |  |

#### Last 60 Days
| result | count | % | -1 | 1result | 1count | 1% | -2 | 2result | 2count | 2% |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 4 | 2.29 |  | 22 | 2 | 1.14 |  | 42 | 4 | 2.29 |
| 2 | 2 | 1.14 |  | 23 | 5 | 2.86 |  | 43 | 3 | 1.71 |
| 3 | 1 | 0.57 |  | 24 | 4 | 2.29 |  | 44 | 3 | 1.71 |
| 4 | 2 | 1.14 |  | 25 | 2 | 1.14 |  | 45 | 5 | 2.86 |
| 5 | 2 | 1.14 |  | 26 | 3 | 1.71 |  | 46 | 2 | 1.14 |
| 6 | 5 | 2.86 |  | 27 | 5 | 2.86 |  | 47 | 1 | 0.57 |
| 7 | 5 | 2.86 |  | 28 | 4 | 2.29 |  | 48 | 2 | 1.14 |
| 9 | 2 | 1.14 |  | 29 | 2 | 1.14 |  | 49 | 4 | 2.29 |
| 10 | 2 | 1.14 |  | 30 | 3 | 1.71 |  | 50 | 6 | 3.43 |
| 11 | 2 | 1.14 |  | 31 | 4 | 2.29 |  | 51 | 3 | 1.71 |
| 12 | 4 | 2.29 |  | 32 | 1 | 0.57 |  | 52 | 4 | 2.29 |
| 13 | 3 | 1.71 |  | 33 | 2 | 1.14 |  | 53 | 4 | 2.29 |
| 14 | 5 | 2.86 |  | 34 | 5 | 2.86 |  | 54 | 2 | 1.14 |
| 15 | 1 | 0.57 |  | 35 | 2 | 1.14 |  | 55 | 4 | 2.29 |
| 16 | 3 | 1.71 |  | 36 | 5 | 2.86 |  |  |  |  |
| 17 | 2 | 1.14 |  | 37 | 3 | 1.71 |  |  |  |  |
| 18 | 5 | 2.86 |  | 38 | 4 | 2.29 |  |  |  |  |
| 19 | 2 | 1.14 |  | 39 | 6 | 3.43 |  |  |  |  |
| 20 | 5 | 2.86 |  | 40 | 3 | 1.71 |  |  |  |  |
| 21 | 3 | 1.71 |  | 41 | 3 | 1.71 |  |  |  |  |

#### Last 90 Days
| result | count | % | -1 | 1result | 1count | 1% | -2 | 2result | 2count | 2% |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 6 | 2.26 |  | 21 | 5 | 1.88 |  | 41 | 5 | 1.88 |
| 2 | 4 | 1.5 |  | 22 | 4 | 1.5 |  | 42 | 4 | 1.5 |
| 3 | 2 | 0.75 |  | 23 | 7 | 2.63 |  | 43 | 4 | 1.5 |
| 4 | 5 | 1.88 |  | 24 | 7 | 2.63 |  | 44 | 3 | 1.13 |
| 5 | 4 | 1.5 |  | 25 | 6 | 2.26 |  | 45 | 6 | 2.26 |
| 6 | 6 | 2.26 |  | 26 | 4 | 1.5 |  | 46 | 3 | 1.13 |
| 7 | 8 | 3.01 |  | 27 | 8 | 3.01 |  | 47 | 4 | 1.5 |
| 8 | 1 | 0.38 |  | 28 | 6 | 2.26 |  | 48 | 3 | 1.13 |
| 9 | 4 | 1.5 |  | 29 | 2 | 0.75 |  | 49 | 5 | 1.88 |
| 10 | 3 | 1.13 |  | 30 | 3 | 1.13 |  | 50 | 8 | 3.01 |
| 11 | 9 | 3.38 |  | 31 | 6 | 2.26 |  | 51 | 4 | 1.5 |
| 12 | 4 | 1.5 |  | 32 | 3 | 1.13 |  | 52 | 7 | 2.63 |
| 13 | 7 | 2.63 |  | 33 | 3 | 1.13 |  | 53 | 5 | 1.88 |
| 14 | 7 | 2.63 |  | 34 | 6 | 2.26 |  | 54 | 5 | 1.88 |
| 15 | 3 | 1.13 |  | 35 | 3 | 1.13 |  | 55 | 5 | 1.88 |
| 16 | 4 | 1.5 |  | 36 | 7 | 2.63 |  |  |  |  |
| 17 | 4 | 1.5 |  | 37 | 4 | 1.5 |  |  |  |  |
| 18 | 8 | 3.01 |  | 38 | 6 | 2.26 |  |  |  |  |
| 19 | 2 | 0.75 |  | 39 | 6 | 2.26 |  |  |  |  |
| 20 | 5 | 1.88 |  | 40 | 3 | 1.13 |  |  |  |  |

### Top 10 Numbers by Days Since Last Appearance
| result | last_date | days_since |
| --- | --- | --- |
| 8 | 2026-09-08 | 84 |
| 9 | 2026-10-29 | 33 |
| 11 | 2026-10-31 | 31 |
| 10 | 2026-11-03 | 28 |
| 22 | 2026-11-03 | 28 |
| 31 | 2026-11-03 | 28 |
| 19 | 2026-11-07 | 24 |
| 26 | 2026-11-07 | 24 |
| 53 | 2026-11-07 | 24 |
| 1 | 2026-11-10 | 21 |

### Days Since Last Appearance - All Numbers
| result | last_date | days_since |
| --- | --- | --- |
| 1 | 2026-11-10 | 21 |
| 2 | 2026-11-10 | 21 |
| 3 | 2026-11-19 | 12 |
| 4 | 2026-11-28 | 3 |
| 5 | 2026-11-14 | 17 |
| 6 | 2026-11-17 | 14 |
| 7 | 2026-11-21 | 10 |
| 8 | 2026-09-08 | 84 |
| 9 | 2026-10-29 | 33 |
| 10 | 2026-11-03 | 28 |
| 11 | 2026-10-31 | 31 |
| 12 | 2026-11-10 | 21 |
| 13 | 2026-12-01 | 0 |
| 14 | 2026-11-26 | 5 |
| 15 | 2026-11-24 | 7 |
| 16 | 2026-12-01 | 0 |
| 17 | 2026-11-12 | 19 |
| 18 | 2026-11-26 | 5 |
| 19 | 2026-11-07 | 24 |
| 20 | 2026-11-17 | 14 |
| 21 | 2026-11-19 | 12 |
| 22 | 2026-11-03 | 28 |
| 23 | 2026-11-28 | 3 |
| 24 | 2026-11-26 | 5 |
| 25 | 2026-11-12 | 19 |
| 26 | 2026-11-07 | 24 |
| 27 | 2026-11-28 | 3 |
| 28 | 2026-11-26 | 5 |
| 29 | 2026-11-21 | 10 |
| 30 | 2026-12-01 | 0 |
| 31 | 2026-11-03 | 28 |
| 32 | 2026-11-26 | 5 |
| 33 | 2026-11-12 | 19 |
| 34 | 2026-11-26 | 5 |
| 35 | 2026-11-12 | 19 |
| 36 | 2026-11-24 | 7 |
| 37 | 2026-11-28 | 3 |
| 38 | 2026-12-01 | 0 |
| 39 | 2026-11-28 | 3 |
| 40 | 2026-12-01 | 0 |
| 41 | 2026-11-17 | 14 |
| 42 | 2026-11-28 | 3 |
| 43 | 2026-11-24 | 7 |
| 44 | 2026-11-21 | 10 |
| 45 | 2026-11-21 | 10 |
| 46 | 2026-11-24 | 7 |
| 47 | 2026-11-14 | 17 |
| 48 | 2026-11-12 | 19 |
| 49 | 2026-12-01 | 0 |
| 50 | 2026-11-24 | 7 |
| 51 | 2026-11-14 | 17 |
| 52 | 2026-12-01 | 0 |
| 53 | 2026-11-07 | 24 |
| 54 | 2026-11-21 | 10 |
| 55 | 2026-11-26 | 5 |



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

