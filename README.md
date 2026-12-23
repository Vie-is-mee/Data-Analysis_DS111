# DS111 – Phân tích dữ liệu & Định giá xe cũ Craigslist (2026)

Đồ án nhóm 3 thành viên (Python 3.11+, CPU-only) thực hiện trọn quy trình **CRISP-DM**: làm sạch & truy vết dữ liệu bằng `FormulaStore` + Workbook 12 sheet (TV1), khám phá tương quan cấp `pd.Series` + Power BI Star Schema/DAX (TV2), và đối chứng mô hình **`Exp0–Exp5`** từ truyền thống (`OLS`, `Ridge`) đến Ensemble (`Decision Tree`, `Random Forest`, `LightGBM`) cùng **mã hóa phân cấp phần dư giá theo tuổi và số dặm (`WearAdjHier`) + Binned Duan + Huber** (TV3).

## 1. Kết quả chính thức trên ABT V1.0 (`193.399` tin sạch từ `295.451` tin gốc)

- **ABT V1.0 (`used_cars_clean_v1.parquet`):** `193.399 × 29` cột, MD5 `7d728efc010e83386da6f2f4b555188b`, kiểm định hợp đồng **`36/36 PASS`**, chạy lại từ bản clone sạch khớp **`18/18`** (`M1-16`).
- **Chia tập chống rò rỉ (`split_manifest_v1.parquet`, MD5 `da16316d...`):** gộp `78.413` tin đăng lại trùng VIN (`dealer −38,4%`, `private −2,0%`), khóa theo `vehicle_group_id` (`train 135.352` / `val 29.048` / `test 28.999`, `0` chồng lấn nhóm).
- **EDA & Power BI (TV2):** giá trung vị `10.999 USD` (Q1–Q3 `5.995–19.900 USD`); độ dốc giá rao theo tuổi, kiểm soát số dặm và loại xe trong miền tuổi `1–20` (7 hãng trọng tâm): JP `−6,54%/năm`, US `−7,04%/năm`, DE `−7,39%/năm`; xe cổ `Classic` có liên hệ tuổi–giá dương (`ρ = +0,427`); xếp hạng `odometer` khớp **`52/52`** với Sheet `08b`; đối chiếu DAX Gate 2 đạt **`30/30 PASS`** (sai lệch tối đa `1,55e-13`) và KPI `% đại lý` khớp **`10/10`** ngữ cảnh.
- **Mô hình chốt theo CV USD (`Exp5_LightGBM_Huber_Reg`, TV3):**

| Giai đoạn đối chứng | Mô hình tiêu biểu | CV R² (USD) | CV RMSE (USD) | Test R² | Test RMSE (USD) | Test MAE (USD) |
|---|---|---:|---:|---:|---:|---:|
| `Exp0` (thô CSV, `raw_price`) | `Exp0_OLS` | 0.2483 | 12,861 | – | – | – |
| `Exp2` (`log_price` + `car_age²` + `odometer`) | `Exp2_OLS_AgeSquared` | 0.4374 | 11,125 | – | – | – |
| `Exp3A` vs `Exp3B` (Label vs One-Hot/Ordinal) | `Exp3B_OLS` | 0.5702 | 9,725 | – | – | – |
| `Exp4` (chuẩn giáo trình + One-Hot) | `Exp4_Ridge` / `Exp4_RF` | 0.5716 / 0.7308 | 9,709 / 7,694 | – | – | – |
| `Exp5` (sáng tạo TV3, tuyến tính) | `Exp5_Ridge_WearAdjHier` | **0.7211** | **7,834** | – | – | – |
| **`Exp5` (chốt Test V1.0, `n = 28.999`)** | **`Exp5_LightGBM_Huber_Reg`** | **0.8116** | **6,438** | **0.8153** | **6,375** | **3,244** |

- **Chẩn đoán sai số phần trăm trên Test V1.0:** **`MdAPE = 16,03%`** (riêng xe phổ thông `10k–50k USD` đạt `MdAPE = 12,7%–12,8%`), trong khi **`MAPE = 40,01%`** bị kéo mạnh bởi `2,43%` tin giá `≤ 1.500 USD` (chứa nhiều tin đại lý rao giá trả góp hàng tháng `516–1.078 USD/tháng` trên xe đời mới, chiếm `37,3%` tổng MAPE).

## 2. Vai trò & Vùng sở hữu

| Thành viên | Nhánh | Vùng sở hữu | Tài liệu chính |
|---|---|---|---|
| **TV1** – Dữ liệu & Workbook | `feature/m1-data-workbook` | `src/data/`, `main_pipeline.py`, `workbook/` (Sheet `00–07`) | [M1_WORKSPACE.md](src/data/M1_WORKSPACE.md), [M1_WORKLOG.md](workbook/M1_WORKLOG.md) |
| **TV2** – EDA & Power BI | `feature/m2-eda-dashboard` | `src/analysis/`, `dashboard/` | [M2_HANDOFF.md](src/analysis/M2_HANDOFF.md), [GATE2_REVIEW](dashboard/GATE2_REVIEW_20261205.md) |
| **TV3** – Mô hình & Điều phối | `feature/m3-*` | `src/models/`, `scripts/`, `outputs/` (cục bộ) | [DATA_CONTRACT.md](docs/DATA_CONTRACT.md), [Defense_QA_Playbook.md](docs/Defense_QA_Playbook.md) |

Phần dùng chung gồm `src/core/`, `configs/`, `requirements.txt`, `docs/` và `README.md`.

## 3. Cài đặt & Kiểm thử trên Windows PowerShell

```powershell
git clone https://github.com/Vie-is-mee/Data-Analysis_DS111.git
cd Data-Analysis_DS111
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -X utf8 -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -X utf8 -m pytest -q
```

### Chạy thử nhanh không cần dữ liệu thô (Mock Mode)

```powershell
.\.venv\Scripts\python.exe -X utf8 -m src.core.bootstrap_and_validate bootstrap --samples 5000
.\.venv\Scripts\python.exe -X utf8 scripts/run_m3_baseline.py --mode mock --fast
```

## 4. Tái lập trọn quy trình chính thức V1.0

1. **TV1 — Làm sạch 41 bước, kiểm định `36/36` và xuất Workbook Sheet `00–07`:**
   ```powershell
   .\.venv\Scripts\python.exe -X utf8 main_pipeline.py --split-manifest data/processed/split_manifest_v1.parquet
   ```
   *(Đối chiếu tính tái lập giữa hai lần chạy: `python -X utf8 -m src.data.compare_runs --help`.)*

2. **TV2 — Phân tích tương quan cấp `pd.Series`, 12 hình 300 DPI và gói Power BI:**
   ```powershell
   .\.venv\Scripts\python.exe -X utf8 -m src.analysis.run_m2 --abt data/processed/used_cars_clean_v1.parquet --dataset-version v1.0 --transform-log data/processed/m1_transform_log.csv --out outputs/reports/m2_v1 --bi --drafts
   .\.venv\Scripts\python.exe -X utf8 -m src.analysis.parity_check --csv dashboard/dax_parity_check.csv --out outputs/reports/m2_v1/dax_parity_result.csv
   ```

3. **TV3 — Khóa manifest nhóm xe, chạy `Exp0–Exp5`, diễn giải và báo cáo phần dư Test:**
   ```powershell
   .\.venv\Scripts\python.exe -X utf8 -m src.models.split_manifest --vin-listings data/processed/vin_candidates_v1.parquet --output data/processed/split_manifest_v1.parquet
   .\.venv\Scripts\python.exe -X utf8 scripts/run_m3_baseline.py --mode production --abt data/processed/used_cars_clean_v1.parquet --split-manifest data/processed/split_manifest_v1.parquet --raw-csv data/raw/vehicles_exp0_thin.csv --require-raw-exp0 --dataset-version v1.0
   .\.venv\Scripts\python.exe -X utf8 -m scripts.report_m3_residuals --abt data/processed/used_cars_clean_v1.parquet --splits outputs/models/split_assignments.parquet --predictions outputs/predictions/predictions_test.parquet --summary outputs/models/ablation_summary.csv --dataset-version v1.0 --out outputs/reports/m3_v1_0
   ```

## 5. Đầu ra chính

- `outputs/models/ablation_summary.csv` & `outputs/reports/m3_v1_0/m3_ablation_compact.csv`: đối chứng 17 mô hình `Exp0–Exp5` (kèm `Train vs CV R²` kiểm tra Underfit/Overfit).
- `outputs/predictions/predictions_test.parquet`: `28.999` dự báo tập `test` V1.0 của mô hình chốt (`Exp5_LightGBM_Huber_Reg`), được chọn theo CV RMSE trên train.
- `outputs/reports/m3_v1_0/`: `m3_key_numbers.csv` (gồm cả `test_mdape_pct`), `m3_residual_segments.csv`, `m3_error_by_price_band.csv`, `residual_run_manifest.json` và các biểu đồ 300 DPI.
- `workbook/Project_Workbook_M3_Tracking.xlsx`: 4 sheet TV3 (`08_Experiment_Tracking` bảng gọn 17 cột, `08b_VIF_Feature_Ranking`, `08c_Metrics_Explanation`, `08d_Full_Metrics` đầy đủ 121 cột) để ghép cùng Sheet `00–07` của TV1.
- Mọi dữ liệu thô, Parquet/Joblib/Workbook/PBIX đều được loại khỏi Git qua `.gitignore`; tuyệt đối không đưa VIN thô hay thông tin cá nhân lên repository.

## 6. Phạm vi diễn giải và giới hạn đánh giá

Dữ liệu gồm các tin rao trong khoảng 5 tuần. Các hệ số theo tuổi và số dặm mô tả liên hệ cắt ngang trong mẫu và theo đặc tả mô hình. Nhóm cần dữ liệu theo dõi cùng xe qua thời gian để đánh giá diễn biến giá của từng xe và thiết kế nghiên cứu phù hợp để kết luận nhân quả.

Trong lần chạy chốt V1.0, mô hình được lựa chọn theo CV RMSE USD trên train. Toàn bộ `28.999` ID test V1.0 đã xuất hiện trong test v0.9, và kết quả test đã được tham khảo ở phiên bản trước. EDA cũng sử dụng toàn ABT. Vì vậy, kết quả test cần được đọc cùng lịch sử phát triển này. Khả năng khái quát cần được kiểm chứng tiếp trên dữ liệu mới độc lập theo thời gian hoặc nguồn.

## 7. Website Demo & Ứng dụng Định giá Trực tiếp (`demo_web/`)

- **Website Demo 7 chặng thuyết trình** (`demo_web/server.py` + `demo_web/static/`): chạy trên cổng `8050`, tích hợp biểu đồ tương tác ECharts từ `demo_web/artifacts/analytics_data.json` và API `/api/predict` định giá trực tiếp từ checkpoint `Exp5_LightGBM_Huber_Reg` (kèm đối chứng `Exp5_Ridge_WearAdjHier`).
- **Ứng dụng Streamlit Checkpoint** (`demo_web/streamlit_app.py`): chạy trên cổng `8501`, nạp nguyên vẹn pipeline đã huấn luyện (Imputer → WearAdjHier 5 tầng → ColumnTransformer → LightGBM Huber → Binned Duan) không huấn luyện lại và đối chiếu trực tiếp với tập Test `n = 28.999`.
- **Chi tiết khởi chạy & tái tạo checkpoint:** xem [demo_web/README.md](demo_web/README.md).
