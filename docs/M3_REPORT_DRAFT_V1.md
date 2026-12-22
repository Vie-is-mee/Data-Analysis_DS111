# CHƯƠNG 4: MÔ HÌNH HÓA, THỰC NGHIỆM ĐỐI CHỨNG VÀ DIỄN GIẢI ĐỊNH GIÁ (TV3 · V1.0)

> **Tệp nguồn:** ABT V1.0 (`used_cars_clean_v1.parquet`, `193.399 × 29`, MD5 `7d728efc010e83386da6f2f4b555188b`, SHA-256 `b372a912a9be22feb330c251a0e380ec29d6603802893eb924a1d8b0168be067`).
> **Khóa chia tập:** `split_manifest_v1.parquet` (MD5 `da16316ded4e510f7f3e8f761af75bec`) — `train = 135.352` (69,99%), `val = 29.048` (15,02%), `test = 28.999` (14,99%).
> **Nguyên tắc nghiệm thu:** Các bước biến đổi, điền khuyết, chuẩn hóa và mã hóa được học trên phần train của từng fold (`GroupKFold` 5 fold theo `vehicle_group_id`). Khi chấm CV, Duan được học từ phần dư dự báo trên fold-train. Với mô hình cuối, Duan được học từ phần dư OOF toàn train, rồi pipeline được khớp trên toàn train và áp dụng cho val/test. Mô hình V1.0 được lựa chọn theo `CV RMSE (USD)` trên train. Cả `28.999` ID test V1.0 đã xuất hiện trong test v0.9 có kết quả được tham khảo trước đó, và EDA sử dụng toàn ABT. Khả năng khái quát cần được kiểm chứng trên dữ liệu mới độc lập.

---

## 4.1. Thiết kế thực nghiệm chống rò rỉ và Kiểm định đa cộng tuyến (Q4)

### 4.1.1. Khóa nhóm xe theo VIN và Quy trình chia tập không rò rỉ
Trên dữ liệu Craigslist 2026 (`295.451` tin gốc), hiện tượng đại lý đăng lặp cùng một chiếc xe xảy ra phổ biến (`78.413` tin trùng VIN: giảm `−38,4%` ở tin đại lý và `−2,0%` ở tin chính chủ). Nếu chia ngẫu nhiên theo dòng, cùng một chiếc xe có thể xuất hiện đồng thời trong `train` và `test`, làm điểm số bị thổi phồng giả tạo.

Do đó TV3 áp dụng 3 lớp khóa chặt chẽ trong [split_manifest.py](../src/models/split_manifest.py) và [preprocessing_bridge.py](../src/models/preprocessing_bridge.py):
1. **Khóa theo nhóm xe (`vehicle_group_id`):** Mỗi nhóm xe chỉ thuộc duy nhất một tập (`train`, `val` hoặc `test`); trong `train`, dùng `GroupKFold(n_splits=5)` nên `0%` nhóm xe bị chồng lấn giữa các fold. Khi nâng cấp từ `v0.9` sang `V1.0`, cờ `--base-manifest` bảo toàn `100%` phân tập của `193.397` xe trùng khớp (`0` xe nhảy từ `train` sang `test`), cho phép so sánh sòng phẳng giữa hai phiên bản.
2. **Điền khuyết xi-lanh trong từng fold (`CylinderModeImputer`):** Dựa trên cờ `cylinders_was_missing` do TV1 bàn giao, pipeline khôi phục nguyên trạng các ô xi-lanh bị khuyết trước khi huấn luyện, rồi học `mode` theo tầng `Hãng + Dòng → Hãng → Toàn fold train` riêng biệt cho từng fold.
3. **Quản lý tập trung (`ModelRegistry`):** Toàn bộ 17 cấu hình mô hình `Exp0–Exp5`, siêu tham số, thước đo `Train / CV / Val / Test` (cả thang `log` lẫn thang `USD`), thời gian huấn luyện và đường ống biến đổi được lưu thống nhất trong [model_registry.py](../src/models/model_registry.py) và tự động kết xuất sang Workbook (`Sheet 08`, `08b`, `08c`, `08d`).

### 4.1.2. Phát hiện phối hợp 3 thành viên về biến số dặm và Kiểm định VIF (`Sheet 08b`)
Ban đầu nhóm đặt giả thuyết tuyến tính hóa lũy thừa $\ln(P) = \ln(P_0) - k\cdot\text{car\_age} - \beta\ln(1+\text{odometer})$. Tuy nhiên, phân tích Sheet `06` của TV1 và EDA của TV2 độc lập phát hiện `1,6%` tin có `odometer < 1.000` dặm (nhiều tin ghi `1` dặm) trở thành điểm đòn bẩy cực đoan cho hàm `log_odometer` (chỉ giải thích `10,9%` phương sai `log_price` so với `25,6%` của `odometer` gốc).

Các đối chứng 5-fold `GroupKFold` trên `train V1.0` (`135.352` dòng) của TV3 ghi nhận sai số dự báo thấp hơn khi dùng `odometer` gốc trong các cấu hình dưới đây. Những kết quả này cung cấp căn cứ lựa chọn biểu diễn số dặm trong phạm vi thực nghiệm đã xét.
- **`odometer` gốc thay `log_odometer`:** giảm `CV RMSE` tới **`−1.492 USD`** ở `Exp2 (+age²)`, **`−1.280 USD`** ở `Exp4_Ridge`, **`−437 USD`** ở `Exp5_Ridge` và **`−12 USD`** ở `Exp5_LightGBM_Huber`. Khi giữ cả hai biến `odometer + log_odometer` cùng lúc, `CV RMSE` thậm chí tệ hơn `+131 USD` so với chỉ dùng `odometer` gốc.
- **`seller_type` (One-Hot):** biết trước tại thời điểm đăng tin (`0%` rò rỉ), giúp giảm đồng đều `−91 USD` ở `Exp4_Ridge`, `−32 USD` ở `Exp5_Ridge` và `−39 USD` ở `Exp5_LightGBM_Huber`.
- **`year_era` (One-Hot):** giúp mạnh nhánh tuyến tính (`Exp4_Ridge −305 USD`, `Exp5_Ridge −9 USD`) nhưng làm kém nhánh cây (`+6 USD`) vì cây đã tự phân ngưỡng trên `car_age` — khớp 100% nhận định Sheet `06`.
- **`condition_missing`:** kiểm tra chéo trên `135.352` dòng `train V1.0` chứng minh trùng khớp tuyệt đối `100%` (`0` dòng lệch: `84.245` False / `51.107` True) với `condition_clean == 'unknown'`, vốn đã nằm trong bộ mã hóa `condition_clean` của mọi mô hình `Exp3B–Exp5`.

Trên tập `train V1.0` chỉ gồm các dòng có **xi-lanh quan sát thực** (`n = 100.667`, bỏ dòng điền để cùng hệ quy chiếu với TV2), sau khi loại `year` (cộng tuyến hoàn hảo với `car_age`, `VIF = 128.944`) và `posting_year` (hằng số `2026`), mọi biến độc lập đều đạt ngưỡng an toàn **`VIF ≤ 1,65`** và khớp tuyệt đối **`52/52`** trường với `src/analysis/ranking.py` của TV2:

| Hạng | Đặc trưng (`LINEARIZED_NUMERIC`) | VIF | Cờ VIF | $\beta_{\text{OLS}}$ chuẩn hóa | $\beta_{\text{Ridge}}$ chuẩn hóa | $n_{\text{train}}$ |
|---:|---|---:|---|---:|---:|---:|
| 1 | `odometer` | 1,3232 | Trong ngưỡng | −0,5435 | −0,5435 | 100.667 |
| 2 | `cylinders_num` | 1,1011 | Trong ngưỡng | +0,2417 | +0,2417 | 100.667 |
| 3 | `miles_per_year` | 1,6514 | Trong ngưỡng | +0,2150 | +0,2150 | 100.667 |
| 4 | `car_age` | 1,6026 | Trong ngưỡng | −0,1058 | −0,1058 | 100.667 |

---

## 4.2. Chuỗi thực nghiệm đối chứng `Exp0–Exp4` và Đóng góp sáng tạo `Exp5`

### 4.2.1. Ý tưởng sáng tạo `Exp5`: Mã hóa phân cấp phần dư giá + Binned Duan + Huber
Phân tích sâu dữ liệu ABT V1.0 cho thấy 3 nút thắt khiến các mô hình chuẩn giáo trình (`Exp4`) bị chững quanh `CV RMSE ≈ 7.700 USD`:
1. **Phân mảnh chuỗi dòng xe:** Cột `model_clean` có **`24.261` giá trị chuỗi tự do trên toàn ABT** (`19.379` giá trị trên tập `train`; riêng `Ford F-150` xuất hiện dưới `622` biến thể chính tả/trim trên toàn ABT, `500` trên `train`), nên `One-Hot` chuẩn (`Exp4`) không thể sử dụng `model_clean` và `region`.
2. **Khác biệt tuổi và số dặm giữa các dòng xe:** `Target Encoding` phẳng (`FlatOOF`) trực tiếp trên `log_price` gộp tín hiệu dòng xe với khác biệt về tuổi, số dặm và cơ cấu mẫu. Exp5 thử mã hóa phần dư sau một mô hình nền theo tuổi, số dặm và xi-lanh để kiểm tra giá trị dự báo của cách biểu diễn này.
3. **Phương sai không đồng nhất & ngoại lai giá rao:** Sai số log ở phân khúc xe rẻ/xe cổ rộng hơn nhiều so với xe mới, đồng thời trên Craigslist vẫn còn sót các tin rao giá trả góp hoặc rao ảo.

TV3 đề xuất kiến trúc **3 thành phần bổ trợ nhau** trong [domain_features.py](../src/models/domain_features.py) và [metrics.py](../src/models/metrics.py):
- **Biểu diễn tuổi gãy khúc theo 3 khoảng + Chuẩn hóa gốc dòng xe 1–2 từ:** Bổ sung `age_hinge_15 = max(car_age − 15, 0)` và `age_hinge_25 = max(car_age − 25, 0)` để cho phép độ dốc giá theo tuổi thay đổi tại hai mốc đặc tả; rút gọn `model_clean` thành gốc 1 từ (`model_stem`, vd `f150`, phủ `97,4%` toàn ABT / `96,7%` tập `train` ở `n ≥ 10`), gốc con 2 từ (`model_stem2`, tách được `silverado_hd` vs `silverado_lt`, `1500_trx` vs `1500_quad`) và 6 cờ phiên bản (`tok_performance`, `tok_heavy_duty`, `tok_luxury_trim`, `tok_hybrid_ev`, `tok_awd_4wd`, `tok_commercial_van`).
- **Bộ mã hóa phân cấp phần dư giá theo nhóm xe (`WearAdjustedHierarchicalEncoder`):**
  - *Stage-1 (trong từng fold `train`):* Khớp mô hình Ridge nền từ `(car_age, car_age², age_hinge_15, age_hinge_25, odometer, cylinders_num)` rồi tính phần dư log giá $r_i = \ln(P_i) - \hat{y}_{\text{wear}, i}$. Phần dư phụ thuộc đặc tả và các biến quan sát trong mô hình.
  - *Stage-2 (Out-of-Fold theo `GroupKFold(vehicle_group_id)`):* Co mượt Bayes thực nghiệm (Empirical Bayes shrinkage) phần dư $r_i$ qua **5 tầng kế thừa**: `Toàn tập → Hãng → Hãng|Kiểu xe → Hãng|Gốc1 → Hãng|Gốc2 → Hãng|Dòng`, song song nhánh theo đời xe (`Hãng|Gốc1 → Hãng|Gốc1|Đời xe`) và địa lý (`Bang → Vùng`), bổ sung độ lệch số dặm so với xe cùng tuổi (`rel_odometer_by_age`), độ lệch tuổi trong dòng xe (`rel_age_within_stem`) và độ phân tán phần dư. Khi gặp phiên bản xe mới chưa xuất hiện trong `train`, hệ thống tự lùi về đúng tầng cha gần nhất.
- **Hiệu chỉnh Duan theo phân vị (`Binned Duan Smearing`) & Hàm mất mát `Huber` (`alpha = 0,8`):** Nhóm học hệ số Duan riêng theo tối đa 10 phân vị dự báo log giá để xét khác biệt phân phối phần dư giữa các vùng dự báo. Khi tính điểm CV, phần dư được tính từ dự báo lại trên fold-train. Khi xây mô hình cuối, phần dư lấy từ dự báo OOF toàn train. Hệ số chỉ học từ dữ liệu train. Cấu hình cuối kết hợp `Huber` và điều chuẩn L2 (`reg_lambda = 5,0`, `subsample = 0,8`, `colsample_bytree = 0,8`) cho LightGBM.

### 4.2.2. Bảng tổng hợp kết quả 17 mô hình `Exp0–Exp5` trên ABT V1.0

| Mô hình (`model_id`) | Đích | Train R² | CV R² | Gap (Tr−CV) | CV RMSE (USD) | CV MAE (USD) | Val RMSE (USD) | **Test RMSE (USD)** | **Test R²** |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Exp0_OLS` (thô CSV, `year`, `odometer`) | `raw_price` | 0,2484 | 0,2483 | +0,0001 | 12.861 | 8.316 | 13.003 | – | – |
| `Exp1_OLS` (tuổi & số dặm sạch) | `raw_price` | 0,2484 | 0,2482 | +0,0001 | 12.861 | 8.316 | 13.004 | – | – |
| `Exp2_OLS` (`log_price`, thiếu `car_age²`) | `log_price` | −3,3966 | −4,1912 | +0,7945 | 27.740 | 7.206 | 49.664 | – | – |
| `Exp2_OLS_AgeSquared` (+ `car_age²`, 5 biến) | `log_price` | 0,4384 | 0,4374 | +0,0011 | 11.125 | 6.431 | 11.133 | – | – |
| `Exp3A_OLS` (Label Encoding chữ cái) | `log_price` | 0,4738 | 0,4727 | +0,0011 | 10.771 | 6.042 | 10.719 | – | – |
| `Exp3B_OLS` (One-Hot + Ordinal chuẩn) | `log_price` | 0,5750 | 0,5702 | +0,0048 | 9.725 | 5.072 | 9.642 | – | – |
| `Exp3B_OLS_TitleOrdinal` (đối chứng Title) | `log_price` | 0,5733 | 0,5686 | +0,0048 | 9.743 | 5.080 | 9.675 | – | – |
| `Exp4_OLS` | `log_price` | 0,5750 | 0,5702 | +0,0048 | 9.725 | 5.072 | 9.642 | – | – |
| `Exp4_Ridge` (L2, chuẩn giáo trình) | `log_price` | 0,5753 | 0,5716 | +0,0037 | 9.709 | 5.070 | 9.646 | – | – |
| `Exp4_DecisionTree` | `log_price` | 0,6852 | 0,6464 | +0,0388 | 8.818 | 4.969 | 8.823 | – | – |
| `Exp4_LightGBM` (`31/300`) | `log_price` | 0,7444 | 0,7294 | +0,0150 | 7.715 | 4.065 | 7.835 | – | – |
| `Exp4_RandomForest` (80 cây) | `log_price` | 0,7963 | 0,7308 | +0,0655 | 7.694 | 4.122 | 7.650 | – | – |
| `Exp5_Ridge_FlatOOF` (đối chứng TE phẳng) | `log_price` | 0,6263 | 0,6170 | +0,0092 | 9.180 | 4.802 | 9.179 | – | – |
| **`Exp5_Ridge_WearAdjHier`** (sáng tạo tuyến tính) | `log_price` | **0,7531** | **0,7211** | **+0,0321** | **7.834** | **4.080** | **7.789** | – | – |
| `Exp5_LightGBM_FlatOOF` (`31/300`) | `log_price` | 0,7714 | 0,7514 | +0,0199 | 7.395 | 3.879 | 7.562 | – | – |
| `Exp5_LightGBM_WearAdjHier` (`31/300`, thuần đặc trưng) | `log_price` | 0,8156 | 0,7866 | +0,0290 | 6.852 | 3.556 | 6.863 | – | – |
| **`Exp5_LightGBM_Huber_Reg` (MÔ HÌNH CHỐT)** | `log_price` | **0,8489** | **0,8116** | **+0,0373** | **6.438** | **3.255** | **6.416** | **6.375** | **0,8153** |

*Nguồn biểu đồ đối chứng:* `model_ablation_comparison.png`, `model_validation_curve_ridge.png`, Workbook `08_Experiment_Tracking` & `08d_Full_Metrics`.

### 4.2.3. Các kết luận định lượng rút ra từ chuỗi Ablation
1. **Lý giải `Exp0 == Exp1` và bằng chứng thực của bước làm sạch TV1:** Trên cùng `193.399` ID sạch, `posting_year = 2026` cố định và `year`/`odometer` thô trùng dữ liệu sạch nên OLS bất biến với phép tịnh tiến `car_age = 2026 − year` (`12.861 USD`). Giá trị thật của 41 bước làm sạch TV1 được chứng minh bằng việc loại `102.052` dòng rác/trùng VIN và **mức giảm trực tiếp `−137,4 USD` Test RMSE (`6.512 → 6.375 USD`, `R² 0,8075 → 0,8153`)** khi chuyển từ `v0.9` lên `V1.0` trên đúng cùng `28.999` xe test.
2. **Tầm quan trọng của đặc trưng đa thức (`Exp2_OLS` vs `Exp2_OLS_AgeSquared`):** Chuyển sang `log_price` mà thiếu `car_age²` làm vỡ ngoại suy ở đuôi xe cổ/xe mới chạy nhiều (`CV R² = −4,19`, `RMSE = 27.740 USD`); chỉ bổ sung đúng `car_age²` lập tức hạ sai số **`−16.614 USD`** xuống `11.125 USD` (`R² = 43,7%`).
3. **Bằng chứng chống Label Encoding (`Exp3A` vs `Exp3B`):** Mã hóa đúng nguyên tắc (`One-Hot` + `Ordinal` cho `condition`) đánh bại Label Encoding theo chữ cái **`−1.046 USD`** (`10.771 → 9.725 USD`), và `One-Hot` cho `title_status_clean` (`9.725 USD`) thắng giả thuyết Ordinal (`9.743 USD`).
4. **Sức mạnh của kỹ thuật sáng tạo `Exp5` (đối chứng 2×2 trên cùng siêu tham số):**
   - Trên mô hình tuyến tính (`Ridge α=10`), `WearAdjHier` đánh bại `FlatOOF` tới **`−1.346 USD`** (`9.180 → 7.834 USD`, `R² 0,617 → 0,721`), vượt xa `Decision Tree` (`8.818 USD`) và tiệm cận `Exp4_LightGBM` (`7.715 USD`).
   - Trên `LightGBM` cố định `31/300` lá/cây (tách thuần hiệu quả đặc trưng), `WearAdjHier` giảm thêm **`−543 USD`** so với `FlatOOF` (`7.395 → 6.852 USD`) và **`−863 USD`** so với `Exp4_LightGBM` (`7.715 → 6.852 USD`).
   - Cấu hình `Huber` và điều chuẩn (`Exp5_LightGBM_Huber_Reg`) đạt **`CV RMSE = 6.438 USD`**, độ chênh `Train − CV R² = +0,0373`, so với `+0,0655` ở `Exp4_RandomForest`. Gap được dùng như một chỉ báo chẩn đoán cùng các metric khác. So với Exp0 trên cùng thiết kế CV, RMSE giảm khoảng **`50,0%`** và CV `R²` tăng khoảng **3,3 lần**. Trên test V1.0 `n = 28.999`, mô hình đạt **`Test R² = 0,8153`**, **`Test RMSE = 6.374,59 USD`**, **`Test MAE = 3.244,36 USD`**. Lịch sử tham khảo test giữa các phiên bản được nêu trong phần giới hạn.

---

## 4.3. Diễn giải kinh tế học và Mức đóng góp đặc trưng

Mô hình Ridge diễn giải trên tập `train V1.0` (`m3_depreciation_slopes.csv`) mô tả liên hệ có điều kiện giữa thuộc tính và log giá rao trong dữ liệu cắt ngang. Các phần trăm dưới đây được quy đổi từ hệ số của Ridge diễn giải riêng. Giá trị sưu tầm, phục chế và chi phí người bán là các giả thuyết cần dữ liệu bổ sung để kiểm chứng. Gain của `Exp5_LightGBM_Huber_Reg` (`m3_feature_importance_grouped.csv`, hình `model_feature_importance.png`) mô tả cách mô hình cây sử dụng các nhóm đặc trưng.

- **Độ dốc giá rao theo 3 khoảng tuổi xe:** `0–15 năm: −9,46%/năm`; `15–25 năm: −3,53%/năm`; `>25 năm: +2,98%/năm`, theo đặc tả Ridge và các biến kiểm soát đã xét.
- **Liên hệ với quãng đường:** hệ số theo mỗi `+10.000 dặm` tương ứng `−1,51%`. Hệ số riêng của độ lệch dặm so với trung vị xe cùng tuổi tương ứng `−2,77%` mỗi `+10.000 dặm`. Khi diễn giải thay đổi đồng thời hai biến cần xác định rõ phép so sánh trong mô hình.
- **Chênh lệch kênh bán & phiên bản:** Sau khi kiểm soát các biến trong đặc tả, giá rao của **đại lý cao hơn chính chủ `+17,65%`**, số xi-lanh có hệ số `+13,52%` mỗi đơn vị. Các cờ phiên bản có hệ số thể thao (AMG/GT/911/Raptor) `+10,29%`, tải nặng (2500/3500/HD) `+6,62%`, Hybrid/EV `+4,03%`, bản cao cấp (Limited/Denali) `+3,58%`.
- **Cơ cấu Gain (%) của mô hình chốt:** Nhóm mã hóa phân cấp phần dư dòng xe & vùng (`Exp5`) chiếm `33,3%`, Tuổi xe & biểu diễn phi tuyến `30,7%`, Số dặm & độ lệch cùng tuổi `20,1%`, Thông số kỹ thuật `8,7%`, Tình trạng & Pháp lý `3,7%`, Loại người bán `1,9%`, Hãng & Bang One-Hot `1,3%`. Các nhóm biểu diễn có thể cùng sử dụng thông tin hãng và dòng xe. Tỷ trọng Gain cần được đọc cùng các đối chứng CV khi đánh giá giá trị dự báo.

---

## 4.4. Đánh giá phần dư trên tập Test, Chẩn đoán `MdAPE` và Giới hạn (Q5)

### 4.4.1. Sai số theo phân khúc đời xe và người bán (`m3_residual_segments.csv`)

| Phân khúc Test (`n = 28.999`) | Số tin (`n`) | MAE (USD) | RMSE (USD) | Phần dư TB (USD) | Nhận định nghiệp vụ |
|---|---:|---:|---:|---:|---|
| `Old` (2000–2010) | 6.453 | **2.188** | **4.251** | +45 | Chính xác cao, biên giá ổn định |
| `Mid` (2011–2016) | 9.614 | **2.240** | **4.121** | −178 | Chính xác cao nhất theo RMSE |
| `Modern` (≥ 2017) | 10.741 | 4.144 | 7.344 | −243 | Biên giá rộng (`25k–150k`), thiếu gói option |
| `Classic` (< 2000) | 2.191 | 6.351 | 12.069 | +1.544 | RMSE cao nhất trong bốn đời xe, nguyên nhân cần dữ liệu bổ sung |
| `dealer` (đại lý) | 18.510 | 3.251 | 6.079 | −226 | Ổn định hơn chính chủ theo RMSE |
| `private` (chính chủ) | 10.489 | 3.232 | 6.866 | +337 | Phân tán cao hơn ở đuôi xe cổ & tự định giá |

### 4.4.2. Giải mã chênh lệch `MAPE = 40,01%` vs `MdAPE = 16,03%` (`m3_error_by_price_band.csv`)
Một phát hiện quan trọng khi chẩn đoán phần dư trên tập Test (hình `model_error_by_price_band.png`): mặc dù **`Test R² = 0,8153`** và **`MAE = 3.244 USD`**, chỉ số `MAPE` trung bình vẫn ở mức `40,01%`, trong khi **trung vị sai số phần trăm (`MdAPE`) chỉ là `16,03%`**. Tách theo 7 dải giá thực tế cho thấy nguyên nhân rõ rệt:

| Dải giá thực tế (USD) | Số tin (`n`) | Tỷ trọng tin (%) | MAE (USD) | MAPE (%) | **MdAPE (%)** | Đóng góp vào tổng MAPE (%) |
|---|---:|---:|---:|---:|---:|---:|
| `≤ 1.500` | 704 | **2,43%** | 5.092 | **615,31%** | 210,95% | **37,33%** |
| `1.500 – 3.000` | 1.802 | 6,21% | 2.073 | 88,23% | 47,48% | 13,70% |
| `3.000 – 5.000` | 3.480 | 12,00% | 1.489 | 35,75% | 21,96% | 10,72% |
| `5.000 – 10.000` | 7.680 | 26,48% | 1.723 | 22,81% | 16,08% | 15,09% |
| **`10.000 – 25.000`** | **10.636** | **36,68%** | **2.798** | **17,14%** | **12,73%** | 15,71% |
| **`25.000 – 50.000`** | **3.750** | **12,93%** | **5.990** | **17,38%** | **12,84%** | 5,62% |
| `> 50.000` | 947 | 3,27% | 17.031 | 22,40% | 16,97% | 1,83% |

Chỉ **`2,43%` tin ở dải `≤ 1.500 USD`** gây ra tới **`37,33%` tổng MAPE**. Kiểm tra trực tiếp 12 tin sai số phần trăm lớn nhất cho thấy đa số là **tin đại lý rao giá trả góp hàng tháng trên xe đời mới** lọt qua ngưỡng lọc `≥ 500 USD` (ví dụ `2026 Toyota 4Runner SR5` rao `516 USD` trong khi mô hình định giá `48.847 USD`, `2026 Toyota Land Cruiser` rao `903 USD`, `2023 Porsche Taycan GTS` rao `1.078 USD`, `2026 BMW 228` rao `539 USD`). Trên **50% thị trường xe phổ thông (`10.000–50.000 USD`)**, mô hình đạt **`MdAPE = 12,7%–12,8%`** (`MAPE = 17,1%–17,4%`), và biểu đồ mật độ KDE (`model_distribution_actual_vs_predicted.png`) cho thấy phân phối giá dự báo bám sát phân phối thực tế (trung vị `11.515 USD` so với thực tế `10.999 USD`).

### 4.4.3. Giới hạn thực tế và Hướng cải thiện tương lai
1. **Dữ liệu cắt ngang về giá rao (5 tuần năm 2026):** Chưa phải giá giao dịch chốt thực tế và không theo dõi cùng một chiếc xe theo thời gian, nên các hệ số chỉ phản ánh liên hệ có kiểm soát.
2. **Thiếu đặc trưng vi mô:** Dữ liệu bảng không có lịch sử tai nạn, số chủ sở hữu, tình trạng phục chế (yếu tố quyết định giá xe cổ `Classic`) hay gói trang bị chi tiết của xe mới (`Modern`).
3. **Lịch sử sử dụng test:** Cả `28.999` ID test V1.0 đã nằm trong test v0.9 và kết quả test đã được tham khảo trong quá trình phát triển. EDA dùng toàn ABT. Các số test công bố cần được đọc cùng giới hạn này, và việc kiểm chứng khả năng khái quát cần một tập dữ liệu mới độc lập theo thời gian hoặc nguồn.
4. **Hướng mở rộng V2:** Lọc kết hợp tin trả góp theo tháng (`price < 2.000 USD` ở xe `car_age ≤ 5` hoặc trích xuất mẫu `/mo`, `down` từ cột mô tả `description`) và kết hợp thêm đặc trưng văn bản/hình ảnh xe để thu hẹp thêm sai số ở phân khúc `Classic` và `Modern`.
