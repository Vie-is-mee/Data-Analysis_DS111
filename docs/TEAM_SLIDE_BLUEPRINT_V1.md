# KHUNG SLIDE CHUNG CẢ NHÓM DS111 (15 SLIDE CHÍNH + 3 PHỤ LỤC · V1.0)

> **Nguyên tắc "Chống Skip":** Tổng thời lượng trình bày ~15 phút (~1 phút/slide). Mỗi slide tối đa **3–4 gạch đầu dòng ngắn**, nổi bật **1–2 con số vàng** (khớp 100% giữa Slide – Workbook 12 sheet – Power BI – Báo cáo) và **1 biểu đồ 300 DPI**.
> **Phân bổ trang:** Slide 1 (Mở đầu) · Slide 2–4 (**TV1 · M1**, 3 trang) · Slide 5–9 (**TV2 · M2**, 5 trang, khớp `m2_slide_outline.md`) · Slide 10–14 (**TV3 · M3**, 5 trang) · Slide 15 (Kết luận) · Phụ lục A1–A3 (mở khi thầy hỏi sâu).

---

## TỔNG QUAN 15 SLIDE CHÍNH

| Slide | Phụ trách | Tiêu đề slide (dạng kết luận / câu hỏi) | Con số vàng cần nổi bật | Hình / Visual 300 DPI |
|---:|---|---|---|---|
| **1** | Cả nhóm / TV3 | **Định giá & Phân tích thị trường xe cũ Craigslist (2026)** | `295.451` tin gốc → `193.399` tin sạch · 5 câu hỏi Q1–Q5 | Sơ đồ quy trình 3 trụ cột M1 → M2 → M3 |
| **2** | **TV1** | **Dữ liệu thô rất nhiễu: 41 bước làm sạch giữ lại 65,5% tin sạch** | `−78.413` tin trùng VIN (`dealer −38,4%`, `private −2,0%`); hãng `unknown` còn `0,39%` | Biểu đồ phễu làm sạch (`295.451 → 193.399`) |
| **3** | **TV1** | **Kiến trúc chống rò rỉ: `FormulaStore`, cờ khuyết & tái lập 100%** | 6 công thức lưu tách `Series`/Metadata · Validator `36/36` · Rerun `18/18` khớp (`45s`) | Sơ đồ `FormulaStore` + ảnh Sheet `04` / `07` |
| **4** | **TV1** | **Chọn biến trên `train` (Sheet 06): Phát hiện đòn bẩy `odometer`** | `odometer` gốc (`r²=25,6%`) thắng `log_odometer` (`10,9%`); `car_age²` đẩy R² `6,2%→30,2%` | Bảng tóm tắt Sheet `06` + `year_era` & `seller_type` |
| **5** | **TV2** | **Q1: Giá rao lệch phải mạnh — 50% tin nằm trong khoảng 6k–20k USD** | Trung vị **`10.999 USD`** (Q1–Q3 `5.995–19.900 USD`); log giảm độ lệch, chưa chứng minh chuẩn | `eda_Q1_price_distribution.png` |
| **6** | **TV2** | **Q1b: Tương quan cấp `Series` & Biến nhiễu thiếu tình trạng** | `ρ(tuổi, log_giá) = −0,535`; đại lý thiếu tình trạng `50,6%` vs chính chủ `14,9%` | `eda_Q1_pearson_vs_spearman.png` |
| **7** | **TV2** | **Q2: JP có độ dốc tuổi âm nhẹ nhất trong ba cụm khảo sát** | Tuổi 1–20 (OLS HC3): **JP `−6,54%` · US `−7,04%` · DE `−7,39%/năm`**; bảy hãng trọng tâm | `eda_Q2_depreciation_by_cluster.png` |
| **8** | **TV2** | **Q3: Xe cổ `Classic` đảo chiều dương — không thể dùng 1 đường thẳng** | **`ρ(Classic <2000) = +0,427`** (ngược dấu với Old/Mid/Modern) | `eda_Q3_rho_by_era.png` |
| **9** | **TV2** *(+ TV1 demo)* | **Power BI Star Schema & DAX động: Nghiệm thu Gate 2 đạt 30/30** | Star Schema 1 Fact + 4 Dim · DAX Pearson/độ dốc khớp Python `30/30` (`1,55e-13`) | Ảnh Trang 1 & Trang 2 Power BI *(chuyển Demo trực tiếp!)* |
| **10** | **TV3** | **Q4: Chống rò rỉ nhóm xe (`GroupKFold`) & Xếp hạng biến chuẩn hóa** | `70/15/15` theo `vehicle_group_id` · **`odometer |β|=0,544`** `#1` · VIF `≤ 1,65` (khớp TV2 `52/52`) | Bảng Ranking `Sheet 08b` (4 biến, `n=100.667`) |
| **11** | **TV3** | **Nấc thang đối chứng `Exp0–Exp4`: Từng quyết định đều có bằng chứng** | Thô `12.861 USD` → `Exp2` thiếu `age²` vỡ `−4,19` → `Exp3B` thắng Label `−1.046 USD` → `Exp4` `7.694 USD` | `model_ablation_comparison.png` |
| **12** | **TV3** | **Sáng tạo `Exp5`: Phần dư hao mòn 5 tầng + Binned Duan + Huber** | `Exp5_Ridge` tuyến tính **`7.834 USD`** (`R² 72,1%`); Winner chốt **`Test R² = 81,5%`, `RMSE = 6.375 USD`** | Sơ đồ 3 bước `WearAdjHier` + bảng so sánh `FlatOOF` vs `WearAdjHier` |
| **13** | **TV3** | **Diễn giải kinh tế: 3 chế độ khấu hao & Trụ cột `Exp5` dẫn đầu 33,3%** | `0–15 năm: −9,46%`, `15–25: −3,53%`, `>25: +2,98%/năm` · **Đại lý `+17,65%`** so với chính chủ | `model_feature_importance.png` |
| **14** | **TV3** | **Q5: Đánh giá Test (`n=28.999`) — Giải mã `MdAPE 16,0%` vs `MAPE 40,0%`** | Xe `10k–50k USD` lệch chỉ **`12,7%`** (`MAE 2,2k` xe 2000–2016); `2,4%` tin trả góp `≤1,5k` gây `37,3%` MAPE | `model_error_by_price_band.png` + `model_distribution_actual_vs_predicted.png` |
| **15** | Cả nhóm / TV3 | **Tổng kết Q1–Q5, Khuyến nghị thực tiễn & Giới hạn nghiên cứu** | Giảm **50% RMSE**, tăng **3,3× R²**; khuyến nghị người mua/bán & hướng lọc tin trả góp V2 | Bảng tổng hợp trả lời Q1–Q5 gọn 5 dòng |

---

## KỊCH BẢN NÓI CHI TIẾT CHO PHẦN TV3 (SLIDE 10–14 + SLIDE 15 · MỖI SLIDE ~50 GIÂY)

### Slide 10 — Chống rò rỉ nhóm xe & Xếp hạng biến (`Sheet 08b`)
- **Hiển thị trên slide:**
  - Khóa `vehicle_group_id` (`70/15/15`, `GroupKFold 5 fold`, điền khuyết xi-lanh & mã hóa hoàn toàn trong fold `train`).
  - Bảng 4 dòng gọn (`n = 100.667` dòng `train` có xi-lanh quan sát, khớp `52/52` với TV2): `odometer (|β|=0,544)` → `cylinders_num (+0,242)` → `miles_per_year (+0,215)` → `car_age (−0,106)`, tất cả `VIF ≤ 1,65`.
- **Lời nói gợi ý (45 giây):**
  > *"Tiếp nối phần khám phá của TV2, sang phần mô hình hóa em đặt kỷ luật chống rò rỉ lên hàng đầu. Toàn bộ `193.399` xe được khóa theo mã nhóm xe `vehicle_group_id` để chia `70/15/15` và kiểm định chéo `GroupKFold` 5 fold, đảm bảo không có chiếc xe nào vừa ở tập train vừa ở tập test. Mọi bước điền khuyết xi-lanh, chuẩn hóa hay mã hóa đều chỉ học bên trong tập train của từng fold; tập test `28.999` xe chỉ mở đúng một lần sau cùng. Trên `100.667` dòng train có xi-lanh quan sát thực, mọi biến số đều có `VIF ≤ 1,65` không đa cộng tuyến, và số dặm `odometer` gốc giữ hạng 1 (`|β| = 0,544`), khớp tuyệt đối `52/52` với bảng xếp hạng của TV2."*

### Slide 11 — Nấc thang đối chứng `Exp0–Exp4` (`model_ablation_comparison.png`)
- **Hiển thị trên slide:** Hình `model_ablation_comparison.png` (trái: CV RMSE, phải: Train vs CV R²) + 3 mũi tên nhấn mạnh:
  - `Exp2_OLS` thiếu `car_age²` → vỡ đuôi `CV R² = −4,19`; thêm `car_age²` giảm ngay `−16.614 USD`.
  - `Exp3B` (`9.725 USD`) thắng `Exp3A` Label Encoding (`10.771 USD`) tới **`−1.046 USD`**.
  - `Exp4` chuẩn giáo trình chạm trần ở `7.694 USD` (`RandomForest`, hơi overfit gap `+0,065`).
- **Lời nói gợi ý (55 giây):**
  > *"Thay vì nhảy thẳng vào mô hình phức tạp, em thiết kế chuỗi đối chứng `Exp0` đến `Exp5` trên cùng tập chia và cùng đơn vị USD. Ở mốc thô `Exp0`, hồi quy tuyến tính chỉ đạt `R² = 24,8%`, sai số `12.861 USD`. Điểm rất thú vị là ở `Exp2`: nếu chuyển sang `log_price` mà quên đặc trưng bậc 2 `car_age²`, mô hình vỡ ngoại suy ở đuôi xe cổ tới `R² = −4,19`; chỉ thêm đúng `car_age²` và đổi sang `odometer` gốc theo phát hiện Sheet 06 của TV1, sai số tụt ngay xuống `11.125 USD`. Ở `Exp3`, nhóm chứng minh bằng thực nghiệm rằng mã hóa đúng nguyên tắc `One-Hot + Ordinal` giảm tới `1.046 USD` so với Label Encoding bừa bãi. Lên tới `Exp4`, các mô hình cây chuẩn giáo trình đạt khoảng `7.694–7.715 USD` — nhưng vẫn chưa khai thác được cột tên dòng xe `model_clean` vì có tới `24.261` chuỗi chữ lộn xộn trên toàn ABT (`19.379` trên `train`)."*

### Slide 12 — Đóng góp sáng tạo `Exp5` (Phần dư hao mòn phân cấp 5 tầng + Binned Duan + Huber)
- **Hiển thị trên slide:** Sơ đồ 3 khối sạch + bảng đối chứng 4 dòng:
  - `Exp5_Ridge_FlatOOF` (`9.180 USD`) → **`Exp5_Ridge_WearAdjHier` (`7.834 USD`, `R² 72,1%`)**
  - `Exp5_LGBM_FlatOOF` (`7.395 USD`) → `Exp5_LGBM_WearAdjHier` (`6.852 USD`) → **`Exp5_LGBM_Huber_Reg` (`CV 6.438` · `Test 6.375 USD`, `Test R² = 81,5%`)**
- **Lời nói gợi ý (60 giây):**
  > *"Để giải quyết `24.261` tên dòng xe phân mảnh (`19.379` trên `train`) mà không rò rỉ dữ liệu, em đề xuất phương pháp ở `Exp5` gồm 3 ý tưởng: thứ nhất, rút gọn tên dòng xe về gốc 1–2 từ (`f150`, `silverado_hd`) kèm 6 cờ phiên bản; thứ hai, trong từng fold train, em trừ trước phần hao mòn vật lý theo tuổi 3 chế độ, số dặm và xi-lanh để lấy **giá trị nội tại thuần của dòng xe**, rồi co mượt Bayes phân cấp 5 tầng theo đời xe (`Hãng → Kiểu → Gốc1 → Gốc2 → Dòng`) hoàn toàn Out-of-Fold theo nhóm xe; thứ ba, đổi ngược `log_price` bằng **Binned Duan 10 phân vị** và dùng **hàm mất mát Huber** chống nhiễu giá ảo. Kết quả rất thuyết phục: chỉ với mô hình tuyến tính thuần `Exp5_Ridge`, sai số đã giảm từ `9.180` xuống **`7.834 USD`** — vượt cả Cây quyết định; còn trên LightGBM cùng tham số, đặc trưng này giảm thêm `−863 USD`. Mô hình chốt `Exp5_LightGBM_Huber_Reg` đạt **`Test R² = 81,5%`**, **`Test RMSE = 6.375 USD`**, giảm đúng một nửa sai số so với `Exp0` và cải thiện thêm `−137 USD` so với bản `v0.9` nhờ làm sạch V1.0."*

### Slide 13 — Diễn giải kinh tế & Đóng góp đặc trưng (`model_feature_importance.png`)
- **Hiển thị trên slide:** Hình `model_feature_importance.png` + 4 con số kinh tế nổi bật:
  - Tuổi xe 3 chế độ: `0–15 năm: −9,46%/năm` · `15–25: −3,53%/năm` · `>25 năm: +2,98%/năm`.
  - Số dặm: `−1,51%/10k dặm` + phạt chạy dư so với xe cùng tuổi `−2,77%/10k dặm`.
  - Đại lý cao hơn chính chủ **`+17,65%`** (đã kiểm soát tuổi, dặm, xi-lanh, dòng xe).
  - Trụ cột sáng tạo **`Exp5` đứng `#1` (`33,3%` Gain)**, vượt xa Hãng & Bang One-Hot (`1,3%`).
- **Lời nói gợi ý (45 giây):**
  > *"Không chỉ dừng ở độ chính xác dự báo, mô hình còn trả về những quy luật kinh tế rất dễ hiểu và khớp với phần EDA của TV2. Nhờ hai khớp gãy tuổi, ta đọc trực tiếp được tốc độ mất giá `−9,46%/năm` trong 15 năm đầu, chậm lại còn `−3,53%/năm` ở tuổi 15–25 và tăng ngược `+2,98%/năm` với xe cổ trên 25 năm. Khi giữ cố định cùng dòng xe, tuổi và số dặm, giá rao đại lý cao hơn chính chủ trung bình `+17,65%`. Nhìn biểu đồ Gain, nhóm đặc trưng sáng tạo `Exp5` đóng góp lớn nhất (`33,3%`), chứng tỏ việc tách giá trị nội tại từng dòng xe giải quyết trúng trọng tâm bài toán."*

### Slide 14 — Đánh giá sai số Test & Giải mã `MdAPE 16,0%` vs `MAPE 40,0%`
- **Hiển thị trên slide:** Hình `model_error_by_price_band.png` (chính) + hộp tóm tắt 3 dòng:
  - Toàn Test (`n = 28.999`): **`MAE = 3.244 USD`**, **`MdAPE = 16,0%`** (xe `10k–50k USD`: **`12,7%–12,8%`**; xe 2000–2016: `MAE ~2.200 USD`).
  - Lý giải `MAPE = 40,0%`: chỉ **`2,4%` tin `≤ 1.500 USD`** (nhiều tin đại lý đăng giá trả góp `516–1.078 USD/tháng` trên xe đời 2023–2026) gây **`37,3%`** tổng MAPE!
  - Giới hạn lớn nhất: nhóm xe cổ `Classic` (`MAE 6.351 USD`) vì thiếu dữ liệu phục chế/độ hiếm.
- **Lời nói gợi ý (55 giây):**
  > *"Khi mở tập test `28.999` xe, nhìn thoáng qua thấy `MAPE` trung bình `40%`, nhưng khi bóc tách theo 7 dải giá như biểu đồ này, nhóm phát hiện **trung vị sai số phần trăm `MdAPE` thực ra chỉ `16,0%`**, và riêng nửa thị trường xe phổ thông từ `10.000` đến `50.000 USD`, sai số trung vị chỉ **`12,7%`**. Lý do `MAPE` trung bình bị kéo vọt lên `40%` nằm ở đúng **`2,4%` tin giá dưới `1.500 USD`** bên cột đỏ ngoài cùng — chiếm tới `37,3%` tổng MAPE. Soi thẳng các dòng lỗi nặng nhất đều là tin đại lý rao **giá trả góp hàng tháng** kiểu `516 USD` cho Toyota 4Runner 2026 hay `1.078 USD` cho Porsche Taycan 2023. Ngoài ra nhóm cũng thẳng thắn ghi nhận phân khúc xe cổ `Classic` có sai số cao nhất (`MAE 6.351 USD`) vì dữ liệu bảng thiếu thông tin phục chế và độ hiếm."*

---

## 3 SLIDE PHỤ LỤC (APPENDIX — MỞ NGAY TRONG 3 GIÂY KHI THẦY HỎI SÂU)
- **Phụ lục A1:** Hình `model_distribution_actual_vs_predicted.png` (KDE thực tế vs dự báo, trung vị `10.999` vs `11.515 USD`) + `model_residuals.png` (phân tán phần dư quanh 0).
- **Phụ lục A2:** Hình `model_validation_curve_ridge.png` (đường cong điều chuẩn Ridge `α = 0,1 → 500`, Bài 05) + công thức toán học `R²`, `Adjusted R²`, `Binned Duan Smearing`, `WearAdjustedHierarchicalEncoder`.
- **Phụ lục A3:** Bảng xếp hạng Top 10 & Bottom 5 giá trị nội tại dòng xe sau trừ hao mòn (`m3_intrinsic_model_ranking.csv`, `358` dòng xe `n ≥ 50`) + bảng đối chiếu tái lập 18/18 (`M1-16`) & DAX 30/30 (`Gate 2`).
