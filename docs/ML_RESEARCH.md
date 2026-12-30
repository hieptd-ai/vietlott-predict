# Nghiên cứu: công nghệ & Machine Learning cho dự đoán xổ số Vietlott

> Tài liệu này tổng hợp các kỹ thuật dự đoán đã khảo sát, cách repo này hiện thực và đánh giá chúng,
> cùng các kết quả đo được trên dữ liệu thật. Kết quả đầy đủ, cập nhật hằng ngày, xem trên trang
> [Phân tích & Dự đoán](analysis/index.html) (`docs/analysis/`, được deploy lên GitHub Pages tại `/analysis/`).

**Tóm tắt kết luận**

1. Dữ liệu Power 6/55 (1.418 kỳ) và Mega 6/45 (1.386 kỳ) **không lệch có ý nghĩa thống kê khỏi một lồng cầu ngẫu nhiên**.
   Kiểm định đồng đều χ² cho p = 0,41 (6/55) và p = 0,86 (6/45). Kiểm định độc lập giữa hai kỳ liên tiếp cho p = 0,78 (6/55) và p = 0,73 (6/45).
2. Ba mô hình học máy (Logistic Regression, Random Forest, Gradient Boosting) cho **ROC-AUC 0,49 – 0,50** khi đánh giá walk-forward.
   Mức 0,5 tương đương đoán ngẫu nhiên. Log-loss của các mô hình bằng hoặc kém hơn mô hình hằng số `p = 6/N`.
3. Trong backtest 150 kỳ, không chiến lược nào vượt ngưỡng ý nghĩa sau hiệu chỉnh Bonferroni (|z| ≥ 2,87).
   Kỳ vọng hoàn vốn lý thuyết của mọi vé là khoảng **−70%**, bất kể chọn số theo cách nào.
4. Nghiên cứu mở rộng (§5c) so sánh 14 phương pháp, gồm ML huấn luyện lại sau mỗi kỳ, ML đa nguồn (thêm các sản phẩm khác và lịch quay) và ensemble đồng thuận. Mỗi phương pháp mua 10 vé mỗi kỳ trong năm 2026 và được chạy lại 10 lần. Kết quả: **không phương pháp nào vượt ngưỡng ý nghĩa thống kê**, tất cả đều lỗ 80–95%, và phương pháp đứng đầu khác nhau giữa 6/55 và 6/45.
5. Giá trị thực tế của phần "dự đoán" là **một khung đo lường trung thực**: chấm thưởng đúng luật, không nhìn trước tương lai, và luôn so với baseline ngẫu nhiên.
   Khung này không tạo ra lợi thế khi mua vé.

---

## 1. Khảo sát repo tham khảo `thanhnhu/vietlott`

[`thanhnhu/vietlott`](https://github.com/thanhnhu/vietlott) cũng là bản sao của `vietvudanh/vietlott-data`. Repo đó chỉ dùng crawler Python và GitHub Actions, không có crawler Go. Họ bổ sung một tầng dự đoán gọn:

| Thành phần | Ý tưởng | Đánh giá & cách dùng trong repo này |
|---|---|---|
| `datasource.py` | Một điểm nạp dữ liệu duy nhất (jsonl/xlsx), tách số chính khỏi số đặc biệt | Áp dụng: `analysis.prepare_draws()` và `PredictModel._split_bonus()` tách số đặc biệt ngay khi nạp |
| `BaseStrategy._history_before(date)` | Chỉ dùng các kỳ trước ngày dự đoán (causal) | Áp dụng cho mọi chiến lược mới và cho phần đặc trưng ML |
| `FrequencyStrategy` | Tần suất có làm mượt Laplace, lọc vé theo dải tổng và chẵn/lẻ, kèm kiểm định χ² `uniformity_test()` | Lấy ý tưởng kiểm định χ², nhưng **hiệu chỉnh cho việc quay không hoàn lại** (xem §3.1) |
| `PositionalStrategy` | Mô hình hoá riêng từng vị trí đã sắp xếp (order statistic), rồi sinh vé tăng dần | Đã port thành `strategies/positional.py`, dùng phương án histogram |
| `RandomForestStrategy` | `RandomForestRegressor.fit(X, X)`, tức là học ánh xạ đồng nhất từ vé sang vé | **Không áp dụng.** Mục tiêu bằng chính đầu vào nên mô hình không học được quy luật nào về kỳ sau |
| `LSTMStrategy` | Mạng LSTM (TensorFlow) trên ma trận các kỳ, `fit(train, train)` | **Không áp dụng.** Mục tiêu cũng bằng đầu vào và cần TensorFlow (~600 MB). Bài toán dạng chuỗi đã được đánh giá bằng đặc trưng cửa sổ trượt (§2.4) |
| Bảng giải `prices` | `{6: 40 tỷ, 5: 5 tỷ, ...}` | **Sai**, và repo này từng mắc lỗi y hệt (xem §3.3) |

---

## 2. Các họ kỹ thuật dự đoán đã khảo sát

### 2.1 Thống kê tần suất (heuristic)
Gồm số nóng, số lạnh, số lâu chưa về, suy giảm mũ và cặp số hay đi cùng.
- *Giả thuyết:* tần suất trong quá khứ có thông tin về kỳ tới.
- *Thực tế:* với lồng cầu công bằng, mọi bộ số đều có cùng xác suất. "Lâu chưa về" chính là ngộ nhận của người chơi (*gambler's fallacy*).
- *Trong repo:* `frequency.py`, `long_absence.py`, `exponential_decay.py`, `pair_frequency.py`, `not_repeat.py`.

### 2.2 Mô hình xác suất Bayes (Dirichlet – Multinomial)
- Coi xác suất ra của từng số là ẩn, đặt prior Dirichlet(α). Posterior sau T kỳ là `(count_n + α) / (6T + Nα)`.
- Mô hình này chính là "tần suất làm mượt Laplace" của `thanhnhu`. Khi T lớn, posterior hội tụ về `1/N` nếu lồng cầu công bằng, và đó là điều ta quan sát được.

### 2.3 Chuỗi Markov và mẫu khoảng cách
- Chuỗi Markov ước lượng ma trận chuyển `T[a][b]`: số a ở kỳ t được theo sau bởi số b ở kỳ t+1. Mẫu khoảng cách thống kê các khoảng giữa những số liền nhau trong một kỳ.
- Chỉ có tác dụng nếu các kỳ phụ thuộc nhau. Kiểm định số trùng giữa hai kỳ liên tiếp (§3.2) không thấy dấu hiệu phụ thuộc.
- *Trong repo:* `markov_chain.py`, `pattern.py`.

### 2.4 Học có giám sát theo từng số (repo này hiện thực)
Bài toán được đặt lại thành **phân loại nhị phân**:

| Mỗi mẫu | Đặc trưng (chỉ dùng các kỳ < t) | Nhãn |
|---|---|---|
| (kỳ t, số n) | tần suất trong 10/30/100 kỳ gần nhất, tần suất toàn bộ, số kỳ chưa về (chuẩn hoá theo N), có ra ở kỳ t−1 hay không | n có nằm trong 6 số chính của kỳ t không |

- Mô hình: `LogisticRegression` (đã chuẩn hoá đặc trưng), `RandomForestClassifier`, `HistGradientBoostingClassifier` (scikit-learn).
- Huấn luyện **walk-forward**: tại kỳ t chỉ huấn luyện trên các kỳ < t, và huấn luyện lại sau mỗi `refit_every` kỳ.
- Từ xác suất dự đoán sinh ra vé theo hai cách: lấy mẫu không hoàn lại theo trọng số (`selection="sample"`) hoặc lấy 6 số có xác suất cao nhất (`"top"`).
- Cách đặt bài toán này đúng chuẩn hơn `fit(X, X)`. Nó cho phép đo khả năng dự đoán bằng các chỉ số tiêu chuẩn: ROC-AUC, log-loss, Brier và hiệu chuẩn (calibration).
- *Trong repo:* `features.py`, `strategies/ml_classifier.py`.

### 2.5 Học sâu theo chuỗi (LSTM / GRU / Transformer)
- Có thể đưa chuỗi các kỳ (one-hot 55 chiều mỗi kỳ) vào LSTM hoặc Transformer để dự đoán vector xác suất của kỳ tới, huấn luyện bằng binary cross-entropy.
- Về lý thuyết, mạng sâu chỉ khai thác được những phụ thuộc thực sự có trong dữ liệu. Các mô hình tuyến tính và cây với đặc trưng cửa sổ trượt (vốn đã bao phủ tần suất ngắn hạn và dài hạn) cho AUC ≈ 0,5.
  Mạng sâu với ~1.400 mẫu lại rất dễ overfit.
- Vì vậy repo **không thêm TensorFlow hoặc PyTorch**. Nếu muốn thử, nên dùng đúng khung đánh giá ở §3.4 (walk-forward, so log-loss với baseline) thay vì `fit(X, X)`.

### 2.6 Mô phỏng Monte Carlo và "vé đẹp"
- Có thể sinh vé ngẫu nhiên rồi lọc theo dải tổng hoặc tỉ lệ chẵn/lẻ phổ biến (như `FrequencyStrategy(shape=True)` của `thanhnhu`).
- Cách này không đổi xác suất trúng của từng vé. Lợi ích hợp lý duy nhất là **tránh các bộ số nhiều người chọn** (1-2-3-4-5-6, ngày sinh ≤ 31), để nếu trúng jackpot thì ít phải chia giải hơn.

---

## 3. Phương pháp đánh giá (đã hiện thực trong `src/machine_learning/analysis.py`)

### 3.1 Kiểm định đồng đều χ², hiệu chỉnh cho quay không hoàn lại
Mỗi kỳ có đúng 6 số khác nhau, nên số lần xuất hiện của các số tương quan âm với nhau. Với `p = 6/N`, thống kê sau xấp xỉ χ² với N−1 bậc tự do khi lồng cầu công bằng:

```
χ² = Σ (O_n − T·p)² / (T · p · (1−p) · N/(N−1))
```

Nếu dùng công thức χ² thông thường, thống kê sẽ bị lệch (và lệch theo hướng có hệ thống) vì bỏ qua tương quan âm này.

### 3.2 Độc lập giữa hai kỳ liên tiếp
Số trùng giữa kỳ t và kỳ t+1 tuân theo phân phối siêu bội với kỳ vọng `36/N`. Ta làm z-test trên trung bình quan sát được.

### 3.3 Chấm thưởng đúng luật
- Power 6/55 lưu `result = [6 số chính…, số đặc biệt]`. Trước đây code đếm cả số đặc biệt như một số thường, và gán **5 số = 5 tỷ**.
  Lỗi này khiến báo cáo cũ cho ra ROI **+3.647%**.
- Luật đúng với Power 6/55:

| Giải | Điều kiện | Giá trị (mức khởi điểm) |
|---|---|---|
| Jackpot 1 | 6 số chính | 30 tỷ |
| Jackpot 2 | 5 số chính + số đặc biệt | 3 tỷ |
| Giải Nhất | 5 số chính | 40 triệu |
| Giải Nhì | 4 số chính | 500 nghìn |
| Giải Ba | 3 số chính | 50 nghìn |

- Luật đúng với Mega 6/45: Jackpot (6 số) 12 tỷ, Giải Nhất (5 số) 10 triệu, Giải Nhì (4 số) 300 nghìn, Giải Ba (3 số) 30 nghìn.
- Đã sửa trong `games.py`, `strategies/base.py` và `backtest.py`. `StrategyBacktester` trước đây tính chi phí cho `time_predict` vé nhưng chỉ chấm một vé. Nay mọi vé đều được chấm.

### 3.4 Backtest walk-forward và ý nghĩa thống kê
- Mỗi chiến lược mua K vé mỗi kỳ trong W kỳ gần nhất. Chỉ số chính là số trúng trung bình mỗi vé, so với kỳ vọng `36/N`.
- Sai số chuẩn được tính trên trung bình từng kỳ, vì các vé trong cùng một kỳ tương quan với nhau.
- Có 12 chiến lược được so cùng lúc, nên dùng **hiệu chỉnh Bonferroni**: chỉ coi là có ý nghĩa khi |z| ≥ 2,87.
- ROI chỉ dùng để tham khảo. Nó bị chi phối bởi các giải hiếm, nên phương sai rất lớn.

### 3.5 Đánh giá mô hình ML
- So với **baseline hằng số** `p = 6/N`, dùng log-loss và Brier.
- Dùng **ROC-AUC** để đo khả năng xếp hạng số nào dễ ra hơn (0,5 là ngẫu nhiên).
- Xem **calibration** theo 5 nhóm xác suất.
- So **số trúng trung bình khi chọn top-6** với kỳ vọng `36/N`.

---

## 4. Kết quả (snapshot 2026-11-02)

| | Power 6/55 | Mega 6/45 |
|---|---|---|
| Số kỳ | 1.418 | 1.386 |
| χ² đồng đều, p-value | 0,414 | 0,857 |
| Độc lập 2 kỳ liên tiếp, p-value | 0,784 | 0,732 |
| Kỳ vọng hoàn vốn lý thuyết / vé | −70,1% | −71,6% |
| ROC-AUC: Logistic / RF / GBM | 0,504 / 0,488 / 0,505 | 0,492 / 0,487 / 0,492 |
| Log-loss: Logistic so với baseline | 0,34461 so với 0,34461 | 0,39274 so với 0,39267 |
| |z| lớn nhất trong backtest 150 kỳ | 1,79 (Số lạnh, âm) | 1,66 (Lâu chưa về) |

Với cả hai sản phẩm, không có bằng chứng nào cho thấy dữ liệu có cấu trúc khai thác được. Các xác suất mô hình logistic dự đoán cho kỳ tới chỉ nằm trong khoảng 10,5% – 11,2%, sát mức nền 10,9% của 6/55.

---

## 5. Kiến trúc đã hiện thực

```text
data/power655.jsonl, power645.jsonl
        │  analysis.load_draws()  (tách số đặc biệt)
        ▼
features.py ── đặc trưng causal (T+1, N, F)
strategies/*  ── 12 chiến lược, gồm PositionalStrategy và MLClassifierStrategy
games.py      ── luật giải, xác suất siêu bội chính xác, kỳ vọng hoàn vốn
        │
analysis.py   ── tần suất, χ², độc lập, phân phối tổng/chẵn lẻ/nhỏ lớn, cặp số,
        │        backtest walk-forward, đánh giá ML, vé gợi ý
        ▼
render_analysis.py ──▶ docs/analysis/analysis.json + analysis-data.js
        ▼
docs/analysis/index.html  (HTML + SVG thuần, không phụ thuộc thư viện, có dark mode, dùng được trên điện thoại)
```

- Chạy cục bộ:

```bash
make render-analysis
```

  Lệnh này tương đương `uv run --extra ml python src/machine_learning/render_analysis.py`. Sau đó mở `docs/analysis/index.html`.

- Trên CI: workflow **Deploy GitHub Pages** tự sinh lại dữ liệu phân tích mỗi ngày trước khi deploy.

## 5b. Mô phỏng "chơi từ năm 2026"

Mục **Mô phỏng 2026** trên dashboard cho phép bạn chọn chiến lược hoặc mô hình ML (hoặc tự nhập một bộ số), số vé mỗi kỳ (1–10) và ngày bắt đầu (từ 01/01/2026). Trang sẽ tính cho từng kỳ: tiền mua vé, tiền thưởng, lãi/lỗ lũy kế và ROI. Trang cũng hiển thị vé dự đoán cho kỳ tới và xếp hạng mọi chiến lược với cùng thiết lập.

- **Phần sinh vé (Python, chạy trong GitHub Actions):** `analysis.play_simulation()` sinh trước tối đa 10 vé cho mỗi kỳ từ 2026 theo kiểu walk-forward, tức là chỉ dùng các kỳ trước ngày quay. Kết quả được nén thành chuỗi số 2 chữ số trong `analysis-data.js`.
- **Phần tính lợi nhuận (trình duyệt):** chấm vé theo đúng luật giải (số đặc biệt chỉ xét Jackpot 2), với jackpot tính ở mức khởi điểm vì dữ liệu không có giá trị jackpot thực tế từng kỳ.
- Cách làm này không cần server, nên chạy được trên GitHub Pages miễn phí. Kết quả trên trang đã được đối chiếu với cách tính độc lập bằng Python.

Kết quả mẫu (Power 6/55, 130 kỳ từ 01/01/2026, 5 vé mỗi kỳ):
- ML Logistic Regression: chi 6,5 triệu, thu 350 nghìn, ROI **−94,6%**.
- Chiến lược tốt nhất trong bảng xếp hạng: ROI −81,5%.
- Kỳ vọng lý thuyết: −70,1%.

Sai khác giữa các chiến lược chỉ là do may rủi trên số vé nhỏ.

## 5c. Nghiên cứu mở rộng: nhiều nguồn dữ liệu, huấn luyện lại sau mỗi kỳ, bảng so sánh năm 2026

### Câu hỏi
Có phương pháp nào chọn bộ số trúng tốt hơn chọn ngẫu nhiên không, khi dùng thêm nhiều nguồn dữ liệu và huấn luyện lại mô hình sau mỗi kỳ quay mới?

### Các nguồn dữ liệu đã khảo sát
| Nguồn | Có trong repo? | Dùng thế nào |
|---|---|---|
| Lịch sử kỳ quay của chính sản phẩm (vietlott.vn, đồng bộ qua `vietvudanh/vietlott-data`) | Có | Mọi phương pháp |
| Kết quả các sản phẩm khác (6/55, 6/45, 5/35) | Có | Đặc trưng chéo: tần suất của số *n* trong 10/30 kỳ gần nhất của sản phẩm khác, và *n* có ra ở kỳ gần nhất của sản phẩm đó không. Chỉ dùng các kỳ quay **trước** ngày đang xét (`cross_game_features`) |
| Lịch quay | Có (suy ra từ ngày) | Thứ trong tuần, tháng, vị trí của số. Cho phép mô hình cây tìm tương tác số × lịch (`calendar_features`) |
| Kết quả của nhiều phương pháp | Tự sinh | Phương pháp đồng thuận: 6 phương pháp bỏ phiếu cho các số (`ConsensusStrategy`) |
| Repo `thanhnhu/vietlott` | Có | Dữ liệu trùng với repo gốc (cùng nguồn vietlott.vn). Đã lấy ý tưởng chiến lược theo vị trí |
| Giá trị jackpot từng kỳ, số vé bán ra, độ phổ biến của bộ số | **Không** (vietlott.vn không cung cấp dạng mở) | Không ảnh hưởng xác suất ra số. Nếu có thì chỉ giúp ước lượng tiền thưởng (chia jackpot), không giúp đoán số |

### Huấn luyện lại sau mỗi kỳ
- `MLClassifierStrategy` mặc định huấn luyện lại sau **mỗi** kỳ (`refit_every=1`), kể cả khi mô phỏng năm 2026 (mỗi kỳ chỉ học từ các kỳ trước nó).
- Workflow `sync-data.yml` chạy 2 lần/ngày. Khi có kết quả mới, nó chạy `predict_next.py` để huấn luyện lại mọi phương pháp trên toàn bộ dữ liệu, sinh 10 vé cho kỳ tới và ghi vào `predictions/<sản phẩm>.jsonl` (chỉ thêm, không sửa).
- Sau mỗi kỳ quay, dashboard chấm các dự đoán đã ghi trước đó. Đây là kết quả "thật", bổ sung cho mô phỏng.

### Bảng thống kê chung năm 2026 (10 vé/kỳ, 10 lần chạy, snapshot 2026-11-03)
**Power 6/55:** 130 kỳ, chi 13 triệu đồng mỗi lần chạy. Vé ngẫu nhiên trúng trung bình 0,6545 số/vé, ROI kỳ vọng −70,1%.

| # | Phương pháp | Trúng TB/vé | z | ROI TB | ROI thấp → cao |
|---|---|---|---|---|---|
| 1 | Tránh số vừa ra | 0,7022 | +1,08 | −91,7% | −94,2% → −88,1% |
| 2 | Lâu chưa về | 0,7012 | +1,28 | −91,5% | −95,8% → −82,3% |
| 3 | ML: Gradient Boosting | 0,6622 | +1,20 | −91,6% | −95,8% → −83,5% |
| 4 | Chuỗi Markov | 0,6579 | +0,38 | −90,5% | −94,2% → −86,5% |
| 7 | ML đa nguồn (sản phẩm khác + lịch) | 0,6535 | −0,16 | −91,6% | −95,0% → −86,9% |
| 11 | Ngẫu nhiên (baseline) | 0,6518 | −0,42 | −91,1% | −95,4% → −86,9% |
| 12 | Đồng thuận (ensemble) | 0,6509 | −0,36 | −92,4% | −96,2% → −89,2% |
| 13 | ML: Logistic Regression | 0,6460 | −1,30 | −89,6% | −94,6% → −83,1% |

**Mega 6/45:** 131 kỳ. Vé ngẫu nhiên trúng trung bình 0,8000 số/vé, ROI kỳ vọng −71,6%.

| # | Phương pháp | Trúng TB/vé | z | ROI TB | ROI thấp → cao |
|---|---|---|---|---|---|
| 1 | Lâu chưa về | 0,8431 | +1,18 | −88,5% | −92,7% → −84,0% |
| 2 | Theo vị trí | 0,8203 | +1,51 | −90,2% | −93,6% → −85,6% |
| 4 | Đồng thuận (ensemble) | 0,8168 | +1,35 | −86,9% | −92,2% → −79,2% |
| 6 | ML đa nguồn | 0,8021 | +0,31 | −90,4% | −95,2% → −84,7% |
| 12 | Ngẫu nhiên (baseline) | 0,7957 | −0,62 | −88,8% | −94,5% → −83,5% |

Bảng đầy đủ 14 phương pháp, kèm số vé trúng từng giải, xem trên dashboard (mục **Bảng so sánh 2026**).

**Đánh giá ML (walk-forward 300 kỳ, huấn luyện lại sau mỗi 10 kỳ):**

| Mô hình | ROC-AUC 6/55 | ROC-AUC 6/45 |
|---|---|---|
| Logistic Regression | 0,503 | 0,491 |
| Random Forest | 0,492 | 0,485 |
| Gradient Boosting | 0,496 | 0,494 |
| GBM đa nguồn | 0,496 | 0,487 |

Log-loss của mọi mô hình bằng hoặc **kém hơn** mô hình hằng số `p = 6/N`.

### Kết luận: phương pháp nào tốt nhất?
1. **Không có phương pháp nào tốt hơn chọn ngẫu nhiên một cách có ý nghĩa thống kê.**
   - Với 14 phương pháp so sánh cùng lúc, ngưỡng Bonferroni là |z| ≥ 2,91. |z| lớn nhất chỉ là 1,51.
   - Phương pháp đứng đầu khác nhau giữa hai sản phẩm ("Tránh số vừa ra" ở 6/55, "Lâu chưa về" ở 6/45). Đó là dấu hiệu của nhiễu, không phải của một quy luật.
2. **Thêm nguồn dữ liệu không giúp được gì.**
   - Mô hình đa nguồn có AUC ≈ 0,49–0,50 và log-loss kém hơn mô hình chỉ dùng một nguồn: đặc trưng thừa chỉ làm tăng overfit.
   - Điều này đúng với giả thuyết các lồng cầu độc lập nhau.
3. **Ensemble không tạo ra lợi thế.** Kết hợp các phương pháp vốn không có tín hiệu vẫn cho ra một phương pháp không có tín hiệu.
4. **Mọi phương pháp đều lỗ 80–95% số tiền mua vé trong năm 2026.**
   - Mức này còn tệ hơn kỳ vọng lý thuyết −70%, vì kỳ vọng lý thuyết đã tính phần đóng góp của jackpot, mà không phương pháp nào trúng jackpot.
   - Không lần chạy nào có lãi.
5. **Nên dùng tên nào làm "phương pháp tốt nhất"?**
   - Dashboard tự gắn nhãn cho phương pháp đứng đầu bảng (theo số trúng trung bình), kèm cảnh báo "không có ý nghĩa thống kê".
   - Cách duy nhất để biết một phương pháp có lợi thế thật là theo dõi **nhật ký dự đoán** qua nhiều kỳ trong tương lai. Kỳ vọng là thứ hạng sẽ xáo trộn liên tục.

## 5d. Gợi ý trên trang chủ: 20 bộ "xác suất cao nhất" và 10 bộ "dễ trúng nhất"

- **20 bộ có xác suất ra cao nhất (theo mô hình):**
  - Lấy trung bình xác suất ra của từng số từ 3 mô hình ML (Logistic, Gradient Boosting, ML đa nguồn), được huấn luyện lại trên toàn bộ dữ liệu sau mỗi kỳ.
  - Coi các số là độc lập: điểm của một bộ là tổng log xác suất của 6 số. Xét mọi tổ hợp 6 số trong 14 số có xác suất cao nhất, rồi lấy 20 bộ điểm cao nhất (`top_probability_tickets`).
  - Hệ số `×r` là mức cao hơn vé ngẫu nhiên *theo mô hình*. Thực tế r chỉ khoảng 1,0–1,2, vì các mô hình gần như không phân biệt được số nào dễ ra hơn (AUC ≈ 0,5).
- **10 bộ dễ trúng nhất:**
  - Là 10 vé kỳ tới của phương pháp đứng đầu bảng so sánh năm 2026 (nhiều số trúng nhất mỗi vé khi chơi 10 vé mỗi kỳ).
  - Hiện là "Tránh số vừa ra" cho 6/55 và "Lâu chưa về" cho 6/45.
- **Ghi lại và thẩm định:**
  - Cả 30 bộ được ghi vào nhật ký trước giờ quay (`picks_top20`, `picks_best10`) và được chấm tự động khi có kết quả.
  - Trang chủ hiển thị kết quả thẩm định kỳ trước và kết quả lũy kế.
  - Đây là cách trung thực để kiểm chứng: nếu các bộ "xác suất cao" không thực sự trúng nhiều hơn vé ngẫu nhiên qua nhiều kỳ, chúng không có giá trị dự đoán.

## 5e. Chiến lược "Kết hợp 5 ROI cao nhất" và phân tích từ 01/01/2025 đến nay

### Cách hoạt động (`top5_roi`)
- Trước **mỗi kỳ quay**, xếp hạng 14 phương pháp còn lại theo lãi/lỗ tích lũy (cùng số vé nên tương đương ROI) của chính các vé chúng đã mua ở các kỳ **trước đó**.
- Có 30 kỳ "khởi động" trước 01/01/2025 để chiến lược có bảng xếp hạng ngay từ kỳ đầu.
- Lấy 2 vé của mỗi phương pháp trong top 5, được 10 vé.
- Vé cho kỳ tới lấy từ top 5 theo ROI trung bình của cả giai đoạn. Danh sách top 5 được ghi kèm trong nhật ký dự đoán.
- Có test kiểm tra không nhìn trước kết quả: đổi kết quả kỳ cuối thì vé của chiến lược không đổi.

### Kết quả (10 vé/kỳ, 5 lần chạy, 2025-01-01 → 2026-11, snapshot 2026-11-03)
| | Power 6/55 (285 kỳ) | Mega 6/45 (287 kỳ) |
|---|---|---|
| Vé ngẫu nhiên kỳ vọng | 0,6545 số/vé, ROI −70,1% | 0,8000 số/vé, ROI −71,6% |
| Đứng đầu (trúng TB/vé) | Tránh số vừa ra 0,6839 (z +0,95) | Lâu chưa về 0,8281 (z +1,08) |
| \|z\| lớn nhất | 1,52 (Mẫu khoảng cách, âm) | 2,22 (Theo vị trí) |
| Ngưỡng Bonferroni (15 phương pháp) | 2,94 | 2,94 |
| **Kết hợp 5 ROI cao nhất** | hạng 6/15: 0,6594 số/vé, ROI −90,1% | hạng 12/15: 0,7981 số/vé, ROI −90,0% |
| Ngẫu nhiên (baseline) | hạng 5: 0,6596, ROI −89,6% | hạng 11: 0,7990, ROI −89,7% |
| Lần chạy có lãi | 2/75 (Cặp số và Số lạnh, mỗi phương pháp 1 lần, nhờ trúng Giải Nhất 40 triệu) | 0/75 |

### Nhận xét
1. **Kết hợp 5 ROI cao nhất không tốt hơn chọn ngẫu nhiên**, và cũng không tốt hơn từng phương pháp thành phần.
   - Xếp hạng theo ROI chủ yếu bám theo các lần trúng Giải Nhì/Nhất hiếm hoi, tức là bám theo may rủi.
   - Ở lần chạy 1 của 6/55, chính phương pháp **Ngẫu nhiên** nằm trong top 5 ở cả 285 kỳ.
   - Nói cách khác, "chọn phương pháp đang thắng" không có quán tính: phương pháp ROI cao ở các kỳ trước không tiếp tục cao ở kỳ sau.
2. Mở rộng dữ liệu từ 2025 (gấp đôi số kỳ) không thay đổi kết luận của §5c. Không phương pháp nào vượt ngưỡng ý nghĩa thống kê, và phương pháp đứng đầu vẫn khác nhau giữa 6/55 và 6/45.
3. Hai lần chạy có lãi (+48–50%) đều đến từ **một** vé trúng Giải Nhất trong khoảng 2.850 vé. Đây là ví dụ điển hình cho thấy ROI dao động rất mạnh và không thể dùng ROI của vài trăm kỳ để chọn chiến lược.

## 5f. Chạy lại "dự đoán → thẩm định" cho từng kỳ năm 2026 (không lộ dữ liệu tương lai)

### Cách chạy (`src/machine_learning/replay.py`)
Với **mỗi** kỳ quay từ 01/07/2025 (79 kỳ khởi động) đến kỳ mới nhất, replay làm đúng như `predict_next.py` chạy ngay trước kỳ đó:
1. Cắt lịch sử của sản phẩm và mọi nguồn dữ liệu phụ, chỉ còn các kỳ có ngày nhỏ hơn ngày quay. Có `assert` chặn trường hợp ngược lại.
2. Dựng lại mọi phương pháp và mô hình ML từ đầu trên dữ liệu đã cắt.
3. Sinh 10 vé cho mỗi phương pháp, 20 bộ "xác suất cao nhất", 10 bộ "dễ trúng nhất" và "Kết hợp 5 ROI cao nhất". "Phương pháp tốt nhất" và "top 5 ROI" chỉ dựa trên điểm thẩm định các kỳ trước trong chính lần replay.
4. Chấm mọi vé với kết quả thật. Kết quả lưu ở `predictions/replay/<sản phẩm>.jsonl` (đủ vé và kết quả để kiểm toán) và `-summary.json`.

### Bằng chứng không lộ dữ liệu tương lai
- **Kiểm tra trên file kết quả:** cả 419 lần dự đoán đều có `trained_until_id = draw_id − 1` và ngày học < ngày quay. Không có vi phạm nào.
- **Test xác suất ML:** mô hình walk-forward (dùng trong bảng so sánh) cho xác suất **giống hệt** mô hình chỉ học trên dữ liệu đã cắt, với cả Logistic lẫn GBM.
- **Test vé:** với cùng seed, cả 13 phương pháp cho **cùng bộ vé** dù có hay không có dữ liệu các kỳ sau. ML đa nguồn được loại khỏi test này chỉ vì đặc trưng lịch của kỳ kế tiếp dùng ngày ước lượng; nó vẫn chỉ học từ dữ liệu quá khứ.
- **Test thay kết quả:** thay kết quả của kỳ đang dự đoán và mọi kỳ sau thì vé dự đoán của kỳ đó không đổi.

### Kết quả năm 2026 (10 vé/kỳ; riêng 20 bộ xác suất cao là 20 vé/kỳ)
| | Power 6/55 (130 kỳ) | Mega 6/45 (131 kỳ) |
|---|---|---|
| Vé ngẫu nhiên kỳ vọng | 0,6545 số/vé, ROI −70,1% | 0,8000 số/vé, ROI −71,6% |
| **20 bộ xác suất cao nhất** | 0,6458 (z −0,15), 45 vé trúng / 2.600, ROI −84,4%, hạng 14/17 | 0,7786 (z −0,39), 45 / 2.620, ROI −91,8%, hạng 15/17 |
| **10 bộ dễ trúng nhất** | 0,6415 (z −0,50), 14 / 1.300, ROI −91,2%, hạng 15/17 | 0,8351 (z +0,94), 37 / 1.310, ROI −87,4%, hạng 2/17 |
| **Kết hợp 5 ROI cao nhất** | 0,6492 (z −0,25), 22 / 1.300, ROI −91,5%, hạng 11/17 | 0,7656 (z −1,27), 20 / 1.310, ROI −95,4%, hạng 17/17 |
| Đứng đầu | Lâu chưa về 0,7123 (z +1,44) | Lâu chưa về 0,8718 (z +1,74) |
| \|z\| lớn nhất / ngưỡng | 2,21 (ML Logistic) / 2,97 | 1,74 / 2,97 |
| Giải cao nhất trúng được | Giải Nhì (4 số) | Giải Nhì (4 số) |

### Đánh giá
1. **Không bộ gợi ý nào tốt hơn vé ngẫu nhiên.**
   - Cả 3 bộ gợi ý trên trang chủ đều có |z| < 1,3, rất xa ngưỡng 2,97. Không phương pháp nào trong 17 phương pháp vượt ngưỡng.
   - Không vé nào trúng từ Giải Nhất trở lên. ROI từ −77% đến −97%, đều tệ hơn mức kỳ vọng lý thuyết −70%, vì mức kỳ vọng đó đã tính cả phần jackpot.
2. **"20 bộ xác suất cao nhất" không đáng tin hơn mà còn rủi ro hơn.**
   - 20 bộ này gần như chỉ xoay quanh khoảng 10 số mà mô hình chấm cao nhất (hệ số chỉ khoảng ×1,07 so với ngẫu nhiên), nên chúng trúng hoặc trượt cùng nhau.
   - Với 6/55: 36/130 kỳ không trúng số nào trên cả 20 vé, và chỉ 11 kỳ có vé trúng thưởng. Với 20 vé ngẫu nhiên độc lập, kỳ vọng là khoảng 33 kỳ.
   - Số tiền trung bình không đổi nhưng rủi ro tăng. Nếu vẫn muốn mua nhiều vé, nên chọn vé *khác nhau* để phủ nhiều số hơn.
3. **"10 bộ dễ trúng nhất" xếp hạng 2 ở 6/45 nhưng hạng 15 ở 6/55.**
   - Phương pháp được chọn thay đổi liên tục, vì nó phụ thuộc vào thành tích các kỳ trước. Ở 6/55 có tới 9 phương pháp khác nhau từng được chọn, kể cả "Ngẫu nhiên" trong 18 kỳ.
   - Không có quán tính: phương pháp đang dẫn đầu không tiếp tục dẫn đầu.
4. **"Kết hợp 5 ROI cao nhất" là phương pháp kém nhất ở 6/45** (hạng 17/17). Điều này khớp với kết luận ở §5e: chạy theo ROI quá khứ là chạy theo may rủi.
5. **ML Logistic có z +2,21 ở 6/55** nhưng không lặp lại ở 6/45 (z +0,42) và vẫn dưới ngưỡng sau hiệu chỉnh. Với 17 phép so sánh trên 2 sản phẩm, xuất hiện một giá trị |z| > 2 là chuyện bình thường do ngẫu nhiên.

**Kết luận:** quy trình đã được kiểm chứng là không nhìn trước kết quả. Chính vì vậy, kết quả thẩm định là trung thực: dự đoán bằng ML hay thống kê không giúp trúng nhiều hơn. Nhật ký dự đoán thật (ghi trước giờ quay) sẽ tiếp tục kiểm chứng điều này qua các kỳ tới.

## 5g. 10 bộ số "bỏ phiếu" từ bảng xác suất từng con số

### Quy tắc (`vote_picks` trong `src/machine_learning/probabilities.py`)
1. Với mỗi kỳ, bảng xác suất từng con số (ghi trước giờ quay) có một cột cho mỗi phương pháp. Mỗi phương pháp **chọn 7 số** có xác suất cao nhất. "Ngẫu nhiên" và các cột tổng hợp (Kết hợp 5 ROI, TB 3 mô hình ML) không bỏ phiếu.
2. Cột "Được chọn theo phương pháp" ghi mã 3 ký tự của các phương pháp đã chọn số đó, ví dụ SNG (Số nóng), SLH (Số lạnh), LCV (Lâu chưa về), TSR (Tránh số vừa ra), MKC (Mẫu khoảng cách), MKV (Markov), SGM (Suy giảm mũ), CSO (Cặp số), TVT (Theo vị trí), MLR/MLG/MLD (ML Logistic/GBM/đa nguồn), DTH (Đồng thuận).
3. Giữ **8 số có nhiều phiếu nhất**. Nếu bằng phiếu thì xét "TB các phương pháp".
4. **5 bộ đầu**: các tổ hợp 6 trong 8 số có tổng phiếu cao nhất (bằng nhau thì xét tổng TB các phương pháp).
5. **5 bộ sau**: 6 số xác suất cao nhất của **5 phương pháp tốt nhất**. Phương pháp được xếp hạng bằng AUC trung bình trên các kỳ **trước** kỳ đang đề xuất (khởi động từ 07/2025); bộ trùng với bộ đã có thì chuyển sang phương pháp kế tiếp.
6. Gộp lại thành **10 bộ đề xuất**. Trang chủ hiển thị 10 bộ cho kỳ tới, 8 số được chọn kèm số phiếu và mã phương pháp. "Chi tiết từng kỳ" có thêm bộ "10 bộ bỏ phiếu". Trang Phân tích (`#numbers`) có cột phiếu, cột mã, ★ cho 8 số được chọn và bảng tổng kết.

Không lộ dữ liệu tương lai: bảng xác suất của mỗi kỳ được tạo từ dữ liệu trước ngày quay (§5f). Xếp hạng phương pháp chỉ thêm AUC của một kỳ **sau khi** kỳ đó được chấm. Test `test_vote_history_ranks_methods_only_with_earlier_draws` thay kết quả kỳ cuối và kiểm tra rằng mọi vé đề xuất không đổi.

### Kết quả chạy lại (10 vé/kỳ)
Các vé trong cùng một kỳ dùng chung số (5 bộ đầu chỉ từ 8 số), nên chúng **không độc lập**. Vì vậy z được tính trên trung bình trúng của **từng kỳ**. Nếu coi 1.310 vé là độc lập, z của 6/55 sẽ bị thổi lên +3,63, một kết luận sai.

| | Power 6/55 | Mega 6/45 |
|---|---|---|
| **2026 (131 kỳ)**: 10 bộ đề xuất | 0,7275 / 0,6545 số/vé, z +1,75 (p 0,08), 31 vé trúng (30 Giải Ba, 1 Giải Nhì), ROI −84,7% | 0,8344 / 0,8000, z +0,77 (p 0,44), 38 vé trúng (35 Ba, 3 Nhì), ROI −85,1% |
| 2026: 5 bộ bỏ phiếu | 0,7679, z +1,82 (p 0,07), ROI −77,9% | 0,8275, z +0,44, ROI −84,0% |
| 2026: 5 bộ của 5 phương pháp tốt nhất | 0,6870, z +1,02, ROI −91,6% | 0,8412, z +1,09, ROI −86,3% |
| 2026: 8 số được chọn trúng TB/kỳ | 1,038 / 0,873, z +2,30 (p 0,021) | 1,092 / 1,067, z +0,32 |
| **07–12/2025 (79 kỳ, kiểm tra độc lập)**: 10 bộ | 0,5519 / 0,6545, z −2,28, ROI −98,1% | 0,7544 / 0,8000, z −0,80, ROI −85,2% |
| 07–12/2025: 8 số được chọn | 0,734 / 0,873, z −1,50 | 1,000 / 1,067, z −0,67 |

So với các bộ khác năm 2026: ở 6/55, 10 bộ bỏ phiếu (ROI −84,7%) ngang 20 bộ xác suất cao nhất (−84,4%) và hơn 10 bộ dễ trúng nhất (−91,2%). Ở 6/45 nó đứng giữa (10 bộ dễ trúng −87,4%, 20 bộ −91,8%).

### Đánh giá
1. **Không có bằng chứng tốt hơn ngẫu nhiên.**
   - Kết quả tốt nhất là 8 số được chọn ở 6/55 năm 2026 (z +2,30, p 0,021). Đây chỉ là 1 trong khoảng 16 phép so sánh (2 sản phẩm × 2 giai đoạn × 4 chỉ số), nên vẫn dưới ngưỡng sau hiệu chỉnh (2,97).
   - Quan trọng hơn, **cùng quy tắc đó cho z −1,50 ở nửa cuối 2025** và chỉ +0,32 ở 6/45. Một lợi thế thật phải lặp lại qua giai đoạn và sản phẩm.
2. **Bỏ phiếu không tạo ra thông tin mới.** Các phương pháp thành phần đều có AUC khoảng 0,48–0,51 (§5f). Gộp nhiều tín hiệu gần như bằng 0 vẫn cho tín hiệu gần như bằng 0.
3. **5 bộ từ 8 số làm tăng rủi ro, không tăng kỳ vọng.** Các bộ dùng chung 8 số nên trúng hoặc trượt cùng nhau, giống nhận xét về 20 bộ ở §5f.
4. **ROI vẫn từ −78% đến −98%** và không có vé nào trúng từ Giải Nhất trở lên. Đây là kết quả của trò chơi có kỳ vọng âm; chọn số không thay đổi điều đó.

**Kết luận:** chức năng bỏ phiếu đã hoạt động đúng quy tắc và được thẩm định trung thực. Nó là cách trình bày minh bạch "các phương pháp đang đồng ý ở đâu", không phải lợi thế khi chơi. Từ kỳ #01420 (6/55) và #01584 (6/45), 10 bộ được suy ra từ bảng xác suất ghi trực tiếp trước giờ quay, nên tiếp tục được thẩm định thật sau mỗi kỳ.

## 5h. Thẩm định sau mỗi kỳ: hướng nào liên quan nhất đến lô số trúng?

### Cách làm (`src/machine_learning/directions.py`)
1. **Hướng** là một cách xếp hạng các số **trước giờ quay**. Có 31–32 hướng, gồm 3 nhóm:
   - **Đặc điểm lịch sử:** lâu chưa về; nóng/lạnh 10, 30, 100 kỳ và cả lịch sử; đang nóng lên/nguội đi; lặp, kề (±1), cùng đuôi và hay đi cùng số kỳ trước; ra nhiều trong 3 kỳ gần nhất; chẵn/lẻ; nửa lớn/nhỏ; số đặc biệt kỳ trước (6/55); số vừa ra ở sản phẩm khác (6/55, 6/45, 5/35, lấy kỳ gần nhất có ngày trước ngày quay).
   - **Xác suất từng số mà mỗi phương pháp đã ghi trước giờ quay**, lấy từ `predictions/probabilities`.
   - **Một hướng đối chứng:** thứ tự ngẫu nhiên bốc trước giờ quay, không chứa thông tin gì.
2. Khi có kết quả, mỗi hướng được chấm bằng **AUC của 6 số trúng**:
   - 0,5 là không liên quan; 1 là cả 6 số trúng đứng đầu hướng đó.
   - AUC < 0,5 nghĩa là **hướng ngược lại** liên quan, ví dụ "Lạnh 30 kỳ" thay vì "Nóng 30 kỳ". Tên và AUC luôn được báo theo chiều liên quan.
   - Với hướng có/không (ví dụ "Số lẻ"), báo thêm số số trúng thuộc nhóm so với kỳ vọng.
3. Với khoảng 30 hướng, hướng mạnh nhất kỳ nào cũng *trông* liên quan. Vì vậy mỗi kỳ được so với **1.000 kết quả ngẫu nhiên**:
   - `p_best` là tỉ lệ kết quả ngẫu nhiên mà hướng mạnh nhất cũng mạnh bằng hoặc hơn.
   - Tổng hợp cả năm dùng z với phương sai **chính xác** của AUC khi kết quả là ngẫu nhiên (có tính các giá trị bằng nhau).
4. **"Đi theo hướng"**: trước mỗi kỳ, chọn hướng có AUC trung bình xa 0,5 nhất trong 1, 10, 30 kỳ trước hoặc mọi kỳ trước (chỉ dùng các lần thẩm định trước), rồi mua 6 số đứng đầu hướng đó.
5. **Kiểm tra dài hạn 2018–2025** (khoảng 1.220 kỳ mỗi sản phẩm): làm lại tất cả với các đặc điểm lịch sử. Các phương pháp chưa ghi xác suất trước 07/2025 nên không có trong phần này.
6. **Tích hợp:**
   - `predict_next.py` (chạy mỗi giờ) ghi 3 hướng liên quan nhất của kỳ vừa quay vào `predictions/scorecard.json` và job summary.
   - Trang chủ hiển thị chúng trong "Thẩm định dự đoán kỳ trước" và cột "Hướng liên quan nhất" của "Chi tiết từng kỳ".
   - Trang Phân tích có mục `#directions`.

Không lộ dữ liệu tương lai, đã có test kiểm chứng:
- đặc điểm của một kỳ không đổi khi thay kết quả của kỳ đó và các kỳ sau;
- hướng được "đi theo" của một kỳ không đổi khi thay kết quả của chính kỳ đó;
- một xổ số giả lập luôn chép 5 số của kỳ Mega 6/45 trước đó thì hướng "Vừa ra ở 6/45" đứng đầu, vượt ngưỡng, và vé đi theo nó trúng hơn 3 số/vé. Điều này chứng minh công cụ **tìm được** mối liên quan khi nó thật sự tồn tại.

### Kết quả năm 2026 (131 kỳ mỗi sản phẩm)
| | Power 6/55 | Mega 6/45 |
|---|---|---|
| Hướng mạnh nhất mỗi kỳ, \|AUC − 0,5\| TB | 0,249, với kết quả ngẫu nhiên 0,252 | 0,252, với kết quả ngẫu nhiên 0,258 |
| Kỳ có hướng nổi bật (p_best < 0,05) | 6/131 (may rủi ≈ 6,6) | 1/131 |
| Hướng ổn định nhất cả năm | Nửa nhỏ, AUC 0,518, z +1,86 (ngưỡng 3,16) | Lâu chưa về (LCV), 0,514, z +1,45 (ngưỡng 3,15) |
| **Đối chứng ngẫu nhiên** | đứng đầu 11 kỳ (nhiều nhất cùng MLD), hạng 17/32 | đứng đầu 7 kỳ, **hạng 2/31** |
| Đi theo hướng của 1 kỳ trước | AUC 0,486 (z −1,28); vé 0,718/0,655 số (z +0,99) | 0,491 (z −0,79); 0,786/0,800 |
| Đi theo hướng của 10 kỳ trước | 0,507 (z +0,63); 0,649 | 0,485 (z −1,39); 0,718 (z −1,20) |
| Đi theo hướng của 30 kỳ trước | 0,500 (z −0,02); 0,634 | 0,481 (z −1,77); 0,748 |
| Đi theo hướng của mọi kỳ trước | 0,476 (z −2,27); 0,641 | 0,478 (z −2,03); 0,771 |

### Kiểm tra dài hạn 2018–2025 (chỉ đặc điểm lịch sử)
| | Power 6/55 (1.222 kỳ) | Mega 6/45 (1.225 kỳ) |
|---|---|---|
| Hướng mạnh nhất mỗi kỳ | 0,219, với kết quả ngẫu nhiên 0,221 | 0,224, với kết quả ngẫu nhiên 0,226 |
| Kỳ nổi bật | 46 (may rủi ≈ 61) | 50 (may rủi ≈ 61) |
| Hướng ổn định nhất | Nửa lớn, z +2,10 (ngưỡng 2,97) | **Đối chứng ngẫu nhiên**, z +1,94, hạng 1/16 |
| z khi đi theo hướng 1/10/30/mọi kỳ | −0,15 / +0,65 / −1,16 / −1,15 | −1,66 / +0,28 / +1,11 / −0,09 |

### Đánh giá
1. **Kỳ nào cũng có một hướng "liên quan", nhưng chỉ ở mức may rủi.**
   - Ví dụ kỳ #01419 (6/55): "Lạnh 30 kỳ" AUC 0,673, và "Khác đuôi số kỳ trước" có cả 6/6 số trúng thuộc nhóm (kỳ vọng 4,3).
   - Tuy nhiên 93% kết quả ngẫu nhiên cũng có một hướng mạnh như vậy.
   - Tính chung, độ lệch của hướng mạnh nhất (0,249 và 0,252) **bằng** mức của kết quả ngẫu nhiên. Số kỳ nổi bật cũng không vượt mức may rủi, cả năm 2026 lẫn 2018–2025.
2. **Hướng đứng đầu thay đổi liên tục.**
   - Ở 6/55, hướng hay đứng đầu nhất chỉ đứng đầu 11/131 kỳ.
   - Chính hướng đối chứng, vốn là thứ tự ngẫu nhiên, cũng đứng đầu 11 kỳ.
   - Ở 6/45 năm 2026 nó xếp hạng 2, và trên 1.225 kỳ của 2018–2025 nó xếp **hạng 1**. Đây là bằng chứng trực tiếp rằng việc một hướng xếp đầu chỉ là nhiễu.
3. **Không hướng nào ổn định qua thời gian.**
   - Mọi |z| đều dưới ngưỡng sau hiệu chỉnh.
   - Hướng mạnh nhất cũng đổi theo giai đoạn: 6/55 năm 2026 là "Nửa nhỏ", còn 2018–2025 lại là chiều ngược "Nửa lớn".
4. **Kết quả thẩm định không dùng được cho kỳ sau.**
   - Đi theo hướng mạnh nhất của 1, 10, 30 kỳ hay mọi kỳ trước đều cho AUC kỳ sau ≈ 0,5 và vé trúng ≈ mức ngẫu nhiên.
   - Năm 2026, cách "mọi kỳ trước" cho z khoảng −2 ở cả hai sản phẩm. Nhưng trên 2018–2025 chỉ còn −1,15 và −0,09, và ở 07–12/2025 cũng quanh 0. Vậy đó là dao động ngẫu nhiên, không phải "đảo chiều" có thật.

**Kết luận:** sau mỗi kỳ, công cụ chỉ ra hướng nào liên quan nhất tới lô số trúng và mức đó so với may rủi ra sao. Câu trả lời nhất quán là: mối liên quan tìm được sau khi biết kết quả không lặp lại ở kỳ sau. Các kỳ quay vẫn hành xử như ngẫu nhiên độc lập.

## 5i. Không đoán được số thì chơi thế nào cho "dễ trúng" hơn?

Các mục 5–5h cho cùng một kết luận: chưa phương pháp nào (thống kê, ML, kết hợp, bỏ phiếu, đi theo hướng) đoán số tốt hơn ngẫu nhiên. Vì vậy mọi bộ số có **cùng xác suất**. Người chơi vẫn kiểm soát được 4 điều, tính chính xác bằng `src/machine_learning/smart_play.py` và hiển thị ở mục "Chơi thông minh" (`analysis/#smart`).

### 1. Chọn loại vé: Mega 6/45 dễ trúng giải hơn

| Một vé 10.000 đ | Power 6/55 | Mega 6/45 |
|---|---|---|
| Trúng ít nhất giải Ba (3 số) | 1/75 | **1/42** |
| Trúng jackpot | 1/28.989.675 | **1/8.145.060** |
| Trả lại trung bình khi jackpot ở mức tối thiểu (sau thuế) | 2.798 đ (28%) | 2.696 đ (27%) |

Ở mức jackpot tối thiểu, cả hai mất khoảng 72% tiền vé. Mega 6/45 trúng giải nhỏ thường gấp gần 2 lần và trúng jackpot dễ gấp 3,6 lần. Power 6/55 bù lại bằng jackpot lớn hơn.

### 2. Chọn thời điểm: chỉ jackpot rất cao mới giảm lỗ

Tiền trả lại trung bình của một vé tăng theo jackpot. Jackpot "hòa vốn" là mức mà vé trả lại đúng 10.000 đ về kỳ vọng. Mức này đã tính:
- thuế TNCN 10% phần vượt 10 triệu;
- chia jackpot khi có người khác cùng trúng (số người trúng chung theo phân phối Poisson với trung bình = số vé bán × xác suất jackpot).

| Vé bán ra trong kỳ | Power 6/55 | Mega 6/45 |
|---|---|---|
| Không ai trúng chung | 262 tỷ (233 tỷ trước thuế) | 78 tỷ (70 tỷ trước thuế) |
| 3 triệu vé | 281 tỷ | 93 tỷ |
| 10 triệu vé | 322 tỷ | 136 tỷ |

Jackpot hiếm khi đạt các mức này, và khi jackpot cao thì vé bán ra cũng nhiều hơn. Kể cả khi "hòa vốn về kỳ vọng", gần như chắc chắn người chơi vẫn mất tiền vé. Ý nghĩa thực tế: **nếu chơi, chơi khi jackpot cao**, vì lúc đó mỗi vé lỗ ít nhất.

### 3. Xếp vé: cùng số tiền, vé phủ đều trúng giải ở nhiều kỳ hơn

Số giải trung bình **không phụ thuộc** cách chọn vé (= số vé × xác suất một vé). Nhưng cách xếp vé thay đổi việc các giải đó dồn vào ít kỳ hay rải ra nhiều kỳ:

| 10 vé/kỳ: tỉ lệ kỳ trúng ít nhất một giải | Power 6/55 | Mega 6/45 |
|---|---|---|
| Phủ đều (các vé ít trùng số nhau) | 13,0% | 22,8% |
| Ngẫu nhiên độc lập (chính xác) | 12,6% | 21,4% |
| Dồn quanh 8 số (như bao 8, hay 5 bộ từ 8 số bỏ phiếu ở §5g) | 3,4% | 6,0% |
| Kiểm tra trên 155 kỳ thật 2026: phủ đều / ngẫu nhiên / dồn 8 số | 13,0% / 12,5% / 3,3% | 22,3% / 21,2% / 6,0% |

- Vé phủ đều tốt hơn vé ngẫu nhiên một chút (+0,4 đến +1,4 điểm %).
- Vé dồn quanh vài số trượt cùng nhau: cả năm chỉ trúng giải ở khoảng 3–6% số kỳ, dù tổng số giải vẫn như nhau. Đổi lại, khi trúng thì trúng nhiều vé cùng lúc. Đây cũng là lý do §5g phải tính z theo từng kỳ.

### 4. Chọn bộ số ít người chọn: không tăng xác suất, nhưng không phải chia jackpot

Nhiều người chọn theo mẫu dễ nhớ, nên jackpot trên các bộ đó bị chia cho nhiều người hơn. Bộ lọc `popular_flags` đánh dấu:
- toàn số ≤ 31 (ngày sinh);
- cấp số cộng 4+ số;
- 3+ số liên tiếp;
- 4+ số cùng đuôi;
- dồn trong khoảng hẹp;
- lặp 3+ số kỳ trước;
- toàn chẵn hoặc toàn lẻ.

Khoảng 11% (6/55) và 20% (6/45) vé ngẫu nhiên rơi vào ít nhất một mẫu. Trang Phân tích có nút tạo vé phủ đều, đã bỏ các mẫu này. Xác suất trúng của các vé đó vẫn **y như mọi vé khác**.

### Kết luận
- Không có cách nào làm tăng xác suất trúng jackpot của một vé.
- Các cách có cơ sở toán học:
  1. chọn Mega 6/45 nếu muốn hay trúng giải nhỏ;
  2. chơi khi jackpot cao để lỗ ít nhất;
  3. xếp vé phủ đều để giải rải ra nhiều kỳ, không dồn vé quanh vài số;
  4. tránh bộ số phổ biến để không phải chia jackpot.
- Ở mọi mức jackpot thực tế, mua vé vẫn lỗ khoảng 70% tiền vé về kỳ vọng. Nên coi đó là chi phí giải trí và đặt hạn mức trước.

## 6. Hướng phát triển đề xuất

- Thêm Power 5/35 làm sản phẩm được dự đoán (hiện chỉ dùng làm nguồn dữ liệu phụ) sau khi xác nhận cơ cấu giải chính thức. Keno và Bingo18 cũng cần định nghĩa `GameSpec` riêng.
- Tính kiểm định χ² theo cửa sổ trượt để phát hiện thay đổi lồng cầu hoặc bộ bi theo thời gian. Đây là ứng dụng thống kê hữu ích nhất của bộ dữ liệu.
- Ước lượng độ phổ biến của từng bộ số từ số người trúng giải Nhì/Ba mỗi kỳ (nếu thu thập được) thay cho bộ lọc mẫu ở §5i.
- Thu thập giá trị jackpot và số vé bán từng kỳ để tính "jackpot hòa vốn" cho kỳ tới một cách tự động.
- Nếu thử LSTM hoặc Transformer: dùng PyTorch dưới dạng extra tuỳ chọn, giữ nguyên khung walk-forward và baseline log-loss ở §3.5.
