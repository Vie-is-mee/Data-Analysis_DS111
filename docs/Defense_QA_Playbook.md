# SỔ TAY PHẢN BIỆN & VẤN ĐÁP ĐỒ ÁN DS111 (25 CÂU HỎI TỬ HUYỆT — V1.0)

> **Mục tiêu:** Bất kỳ thành viên nào (TV1, TV2, TV3) cũng trả lời trôi chảy mọi câu hỏi cốt lõi trong **30 giây** bằng tiếng Việt tự nhiên và mở được đúng bằng chứng trong **3 giây** (`Slide` – `Power BI` – `Workbook` – `VS Code`).
> **Nguồn số liệu:** ABT V1.0 (`193.399` tin sạch từ `295.451` tin gốc · SHA-256 `b372a912...` · `train 135.352 / val 29.048 / test 28.999`).

---

## PHẦN I — 5 CÂU HỎI NỀN TẢNG MỌI THÀNH VIÊN PHẢI THUỘC LÒNG

### Q1. Bản chất toán học của $R^2$ là gì? Vì sao không dùng mỗi $R^2$ mà phải thêm Adjusted $R^2$, RMSE, MAE?
- **Trả lời 30 giây:** $R^2 = 1 - SS_{\text{res}} / SS_{\text{tot}}$ đo mức mô hình tốt hơn bao nhiêu so với **một mô hình ngây thơ luôn đoán bằng giá trung bình $\bar{y}$**. Nếu $R^2 = 0$ nghĩa là mô hình ngang đoán trung bình, còn $R^2 < 0$ là tệ hơn cả đoán trung bình (như `Exp2_OLS = −4,19` khi thiếu `car_age²`). Nhóm báo thêm **Adjusted $R^2$** để phạt việc thêm biến vô ích, **RMSE** (USD, phạt nặng sai số lớn ở đuôi) và **MAE / MdAPE** để biết độ lệch trung bình và trung vị thực tế.
- **Mở bằng chứng (3 giây):** Workbook `08c_Metrics_Explanation`; code `src/models/metrics.py` (`evaluate_regression`).

### Q2. Nhóm biểu diễn quan hệ phi tuyến trong mô hình tuyến tính theo hệ số như thế nào?
- **Trả lời 30 giây:** EDA ghi nhận giá rao lệch phải và quan hệ tuổi–giá khác nhau giữa các đời xe. Nhóm thử `log_price = ln(price)`, `z₁ = car_age`, `z₂ = car_age²`, rồi ở Exp5 thêm `age_hinge_15` và `age_hinge_25`. OLS/Ridge vẫn tuyến tính theo hệ số $\beta$ khi dùng các biến đã biến đổi này. Các đối chứng CV kiểm tra giá trị dự báo của từng biểu diễn. Đường cong ước lượng mô tả khác biệt giữa các xe trong mẫu cắt ngang và phụ thuộc đặc tả mô hình.
- **Mở bằng chứng (3 giây):** Workbook `04_Features` (FormulaStore); code `src/models/domain_features.py`.

### Q3. Cơ sở chọn Ordinal vs One-Hot và tại sao cấm dùng Label Encoding bừa bãi?
- **Trả lời 30 giây:** Chỉ dùng **Ordinal** khi biến có thứ bậc chất lượng thực sự đã kiểm chứng (như `condition_clean`: `salvage=0 ... new=5`, giá trung vị tăng đều; tách riêng `unknown` không ép thành số). Các biến không có thứ tự tự nhiên (`fuel`, `transmission`, `drive`, `type`, `title_status_clean`, `manufacturer_clean`, `state`, `seller_type`) dùng **One-Hot** (`drop_first=True` cho OLS/Ridge). Nếu dùng Label Encoding theo chữ cái A–Z sẽ ép khoảng cách giả tạo — nhóm đã chứng minh bằng đối chứng `Exp3A_OLS` (`10.771 USD`) thua thẳng `Exp3B_OLS` (`9.725 USD`, chênh **`1.046 USD`**), và `title_status` One-Hot (`9.725 USD`) cũng thắng giả thuyết Ordinal (`9.743 USD`).
- **Mở bằng chứng (3 giây):** Workbook `05_Encoding` & `08_Experiment_Tracking`; hình `model_ablation_comparison.png`.

### Q4. Phân biệt Pearson, Spearman và Kendall? Tại sao nhóm cấm gọi `df.corr()` mặc định?
- **Trả lời 30 giây:** **Pearson ($r$)** đo quan hệ *tuyến tính* (nhạy ngoại lai/lệch phân phối); **Spearman ($\rho$)** đo quan hệ *đơn điệu theo thứ hạng* (bền với ngoại lai và không đổi qua phép lấy `log` giá dương); **Kendall ($\tau_b$)** kiểm tra độ bền khi có nhiều giá trị đồng hạng. Nhóm không gọi `df.corr()` vì nó trộn mọi biến vào một bảng dày đặc, dễ bỏ sót quan hệ cong và cộng gộp các miền tuổi ngược dấu; thay vào đó nhóm tự viết hàm tính riêng trên từng cặp `pd.Series` kèm `n` và KTC 95%, rồi tách cụm theo hãng và đời xe.
- **Mở bằng chứng (3 giây):** `src/analysis/correlation_engine.py` (`compute_series_correlation`, 0 lần gọi `.corr(`).

### Q5. Khi xếp hạng mức độ ảnh hưởng các biến số (Ranking), điều kiện bắt buộc là gì?
- **Trả lời 30 giây:** Phải tính trên **đúng cùng tập dòng quan sát** (`100.667` dòng `train` có xi-lanh quan sát thực, không dùng xi-lanh điền), **kiểm soát đa cộng tuyến bằng VIF** (loại `year` trùng `car_age`, mọi biến còn lại `VIF ≤ 1,65`), và **chuẩn hóa về cùng thang đo** (`StandardScaler`) trước khi so sánh $|\beta|$ OLS/Ridge. Nhóm đối chiếu độc lập giữa TV2 (`ranking.py`) và TV3 (`Sheet 08b`): khớp `52/52` trường (`odometer |β|=0,544 → cylinders 0,242 → miles_per_year 0,215 → car_age 0,106`).
- **Mở bằng chứng (3 giây):** Workbook `08b_VIF_Feature_Ranking`; `src/analysis/M2_M3_SYNC_20261205.md`.

---

## PHẦN II — HỎI XOÁY M1 (DỮ LIỆU, LÀM SẠCH & CHỌN BIẾN)

### Q6. Tại sao TV1 xóa 4.023 dòng thiếu `odometer` thay vì điền trung vị, còn `cylinders` lại điền?
- **Trả lời 30 giây:** `odometer` chỉ thiếu khoảng `1,4%` nhưng là biến giải thích giá mạnh số 1 (`|β|=0,544`); nếu điền theo nhóm trên toàn bộ bảng trước khi chia tập sẽ rò rỉ thông tin từ `val/test`, nên xóa dòng sạch và ít tốn mẫu hơn. Ngược lại `cylinders` thiếu gần `26%`: TV1 điền median theo `(hãng, dòng)` để ABT đủ số cho tổng quan, **đồng thời ghi cờ `cylinders_was_missing`** để TV2 chỉ tính tương quan trên xi-lanh quan sát thực, còn TV3 khôi phục lại vị trí khuyết và học `mode` chỉ trong từng fold `train`.
- **Mở bằng chứng (3 giây):** Workbook `02_Missing`; `src/models/preprocessing_bridge.py` (`CylinderModeImputer`).

### Q7. Việc gộp 78.413 tin trùng VIN có ảnh hưởng gì đến cơ cấu dữ liệu và mô hình?
- **Trả lời 30 giây:** Đại lý thường đăng lặp một chiếc xe hàng chục lần nên gộp VIN giảm tới **`−38,4%` tin đại lý** trong khi chính chủ chỉ giảm **`−2,0%`**, làm tỷ trọng tin đại lý giảm từ **`73,8% → 63,9%`** (`200.578/271.812` xuống `123.590/193.399`). Nếu không gộp VIN và khóa nhóm `vehicle_group_id` trước khi chia `train/test`, cùng một chiếc xe vừa nằm trong `train` vừa nằm trong `test` sẽ gây rò rỉ nghiêm trọng và làm điểm R² cao giả tạo.
- **Mở bằng chứng (3 giây):** Workbook `03_Format` (bảng báo cáo gộp VIN); `src/models/split_manifest.py`.

### Q8. `FormulaStore` được thiết kế thế nào để đúng yêu cầu tách vùng nhớ `Series` và siêu dữ liệu?
- **Trả lời 30 giây:** `FormulaStore` lưu 2 cấu trúc tách biệt hoàn toàn: `_series_memory: dict[str, pd.Series]` giữ nguyên `index` đồng bộ với ABT (xóa sạch `Series.attrs` để không nhét rác vào Series), và `_metadata_registry: dict[str, FormulaMetadata]` lưu công thức LaTeX, cột đầu vào, lý do toán học, skewness trước/sau. Nhờ vậy Sheet `04_Features` được sinh tự động 100% từ code, không gõ tay.
- **Mở bằng chứng (3 giây):** `src/core/formula_store.py`; `tests/test_baseline_smoke.py::test_formula_store_separation`.

### Q9. Ban đầu hợp đồng ghi dùng `log_odometer`, sao bản V1.0 lại đổi sang `odometer` gốc?
- **Trả lời 30 giây:** Đây là phát hiện phối hợp đắt giá giữa cả 3 thành viên. TV1 (Sheet `06`, tính trên `train n = 135.352`) và TV2 (toàn ABT `n = 193.399`, `25,53%` vs `10,74%`) phát hiện trên dữ liệu thật có `1,6%` xe ghi `odometer < 1.000` dặm (có `376` xe trên `train` / `558` xe toàn ABT ghi `1` dặm): hàm `ln(1+x)` kéo giãn khoảng `1 → 1.000` dặm tới `6,2` đơn vị log trong khi `100.000 → 200.000` chỉ chênh `0,69`, tạo điểm đòn bẩy làm `log_odometer` chỉ giải thích `10,9%` phương sai `log_price` so với `odometer` gốc `25,6%`. TV3 kiểm chứng 5-fold CV trên `train V1.0`: đổi sang `odometer` gốc giảm **`−1.492 USD`** ở `Exp2`, **`−1.280 USD`** ở `Exp4_Ridge` và **`−437 USD`** ở `Exp5_Ridge`; thêm lại `log_odometer` cùng lúc còn làm tăng sai số `+131 USD`.
- **Mở bằng chứng (3 giây):** Workbook `06_Selection` dòng `odometer` & `log_odometer`; `docs/DATA_CONTRACT.md` §2.

### Q10. Sheet `06` ghi `condition_missing` là "TV3 thử qua CV", vậy TV3 đã thử chưa?
- **Trả lời 30 giây:** Đã kiểm tra trực tiếp trên `135.352` dòng `train V1.0`: cột `condition_missing` **trùng khớp 100,000% (`0` dòng lệch: `84.245` False / `51.107` True)** với nhãn `condition_clean == 'unknown'`. Vì `condition_clean` trong pipeline TV3 đã tách riêng cột chỉ báo `unknown`, tín hiệu khuyết tình trạng **đã nằm sẵn trong mọi mô hình `Exp3B–Exp5`**; đưa thêm `condition_missing` riêng sẽ tạo đa cộng tuyến hoàn hảo (`VIF = ∞`).
- **Mở bằng chứng (3 giây):** Workbook `08c_Metrics_Explanation` dòng `Cờ condition_missing`.

### Q11. Làm sao chứng minh quy trình làm sạch 41 bước là tất định, chạy lại không lỗi?
- **Trả lời 30 giây:** TV1 đã viết công cụ `src/data/compare_runs.py` và chạy lại `main_pipeline.py` từ bản clone sạch `main` trên môi trường ảo mới (`45` giây, validator `36/36`). Đối chiếu 18 hạng mục với bản chốt lần chạy 11: **`18/18` khớp hoàn toàn** (ABT trùng từng byte MD5 `7d728efc...`, Workbook trùng từng ô trừ thời điểm xuất, `0` lỗi `#REF!/#DIV/0!`, `0` liên kết ngoài).
- **Mở bằng chứng (3 giây):** `workbook/M1-16_doi_chieu_lan_chay.csv`; `src/data/compare_runs.py`.

---

## PHẦN III — HỎI XOÁY M2 (EDA, TƯƠNG QUAN & POWER BI)

### Q12. Tại sao Spearman của `car_age` với `price` và với `log_price` bằng hệt nhau?
- **Trả lời 30 giây:** Hàm `ln(price)` đồng biến nghiêm ngặt trên miền giá dương, nên nó giữ nguyên thứ tự xếp hạng của mọi chiếc xe. Spearman chỉ tính trên hạng nên bất biến qua `log`, còn Pearson thay đổi vì khoảng cách tuyệt đối giữa các mức giá bị nén lại.
- **Mở bằng chứng (3 giây):** `src/analysis/M2_DEFENSE_QA.md` (Câu 2); hình `eda_Q1_pearson_vs_spearman.png`.

### Q13. Mẫu lớn `193.399` tin làm `p-value ≈ 0` hết, vậy đọc ý nghĩa thống kê thế nào?
- **Trả lời 30 giây:** Với gần 200.000 dòng, ngay cả liên hệ rất yếu cũng cho `p < 10⁻¹⁰`. Do đó nhóm không dựa vào `p-value` mà đọc **độ lớn hiệu ứng** (`r`, `ρ`, `r²`, `η²/ω²`), **khoảng tin cậy 95%** (Fisher z / Bonett–Wright) và **ý nghĩa kinh tế** (ví dụ `%/năm` giảm giá).
- **Mở bằng chứng (3 giây):** `m2_v1_20261205/correlation_results.csv`.

### Q14. Tương quan và độ dốc giá theo tuổi trả lời hai câu hỏi nào?
- **Trả lời 30 giây:** Pearson đo mức liên hệ tuyến tính, Spearman đo liên hệ đơn điệu theo hạng. Độ dốc OLS log giá được quy đổi bằng `100 × (exp(b) − 1)` để mô tả chênh lệch giá rao theo mỗi năm tuổi khi kiểm soát số dặm và loại xe. Trong mẫu 7 hãng, tuổi `1–20`, các ước lượng là JP **`−6,54%/năm`**, US **`−7,04%/năm`**, DE **`−7,39%/năm`**, kèm KTC 95% HC3. Đây là liên hệ cắt ngang giữa các xe khác nhau. Đánh giá diễn biến giá của cùng một xe qua các năm cần dữ liệu theo dõi theo thời gian.
- **Mở bằng chứng (3 giây):** Power BI Trang 2 bảng `Độ dốc có kiểm soát`; `group_depreciation.csv`.

### Q15. Trình bày kiến trúc Star Schema và các DAX Measures trong Power BI?
- **Trả lời 30 giây:** Dashboard dùng Star Schema gồm **1 bảng `Fact_Listings`** (`193.399` dòng) nối quan hệ `1 → *` (`*:1`, lọc một chiều `Single`, `Active`) tới **4 bảng Dimension** (`Dim_Manufacturer`, `Dim_State`, `Dim_Condition`, `Dim_YearEra`), cộng 2 bảng tham chiếu rời (`Ref_CleaningFunnel`, `Ref_GroupDepreciation` ghi rõ tĩnh không đổi theo slicer). Measure phức tạp nhất là **Pearson động & độ dốc `%/năm` viết bằng DAX hai lượt (`VAR`, `AVERAGEX`, `SUMX`, `SQRT`)** ẩn khi `n < 100`, đã kiểm khớp **30/30 ô** với Python (sai lệch tối đa `1,55e-13`) và đo **Performance Analyzer trên máy demo chỉ `0,20–0,24 giây/lần lọc` (`0,36 giây` đổi trang — đạt chuẩn `< 2 giây`)**. *(Lưu ý khi demo Trang 2: slicer mặc định `1–20` ẩn `Classic` tuổi `27–76`; kéo slicer lên `0–80` sẽ hiện cột `Classic` với **Pearson `+0,431`** trên Power BI, khác nhẹ **Spearman `+0,427`** trên slide Python.)*
- **Mở bằng chứng (3 giây):** Power BI `Manage relationships` (`anh_quan_he_4_dim.png`), `performance_analyzer_0912_tom_tat.csv`; `dashboard/dax_measures.md` & `dashboard/GATE2_REVIEW_20261205.md`.

### Q16. Lỗi KPI `% đại lý` từng gặp ở Gate 2 là gì và sửa bằng cách nào?
- **Trả lời 30 giây:** Công thức cũ `CALCULATE([Số tin], seller_type = "dealer")` tự ghi đè bộ lọc slicer trên cùng cột, nên khi chọn `private` thì tử số vẫn lấy 123.590 tin `dealer` chia cho 69.809 tin `private` ra **`177%`**! Nhóm sửa bằng **`KEEPFILTERS(Fact_Listings[seller_type] = "dealer")`** kết hợp `COALESCE` (giữ nguyên giao với bộ lọc hiện tại): kiểm lại ra đúng **`All = 63,9%`**, **`private = 0,0%`**, **`dealer = 100,0%`**, ngữ cảnh rỗng trả `BLANK`.
- **Mở bằng chứng (3 giây):** `dashboard/GATE2_REVIEW_20261205.md`; ảnh `anh_trang1_kpi_private.png`.

### Q17. Tại sao có chênh lệch thiếu tình trạng giữa đại lý (`50,6%`) và chính chủ (`14,9%`)?
- **Trả lời 30 giây:** Dữ liệu ghi nhận đại lý thiếu tình trạng xe nhiều hơn chính chủ. Cách đăng tin hoặc mức độ khai báo có thể góp phần giải thích, nhưng dataset chưa đo trực tiếp các cơ chế này. Nhóm giữ `unknown` thành một trạng thái khai báo riêng và phân tầng theo `seller_type` khi phân tích. Kết quả này cung cấp bằng chứng về liên hệ với nhóm quan sát được, còn cơ chế MAR/MNAR cần giả định và kiểm tra bổ sung.
- **Mở bằng chứng (3 giây):** `src/analysis/M2_V1_RESULTS_20261204.md`; Power BI Trang 1 cột `unknown`.

---

## PHẦN IV — HỎI XOÁY M3 (MÔ HÌNH, ABLATION & SÁNG TẠO EXP5)

### Q18. Tại sao `Exp0_OLS` (`12.861 USD`) và `Exp1_OLS` (`12.861 USD`) ra kết quả giống hệt nhau? Vậy làm sạch của TV1 có tác dụng gì?
- **Trả lời 30 giây:** Để so sánh công bằng các bước tiền xử lý, `Exp0` và `Exp1` cùng chấm trên **đúng 193.399 xe sạch đã khóa** (nên trên các xe sạch này `year` và `odometer` gốc CSV khớp 100% với ABT, còn `posting_year = 2026` là hằng số nên `car_age = 2026 − year` chỉ là phép tịnh tiến — OLS bất biến về mặt đại số). Tác động thật của 41 bước làm sạch thể hiện ở 2 bằng chứng rõ ràng: **(1)** loại `102.052` dòng rác/trùng VIN (nếu để lại sẽ rò rỉ dữ liệu & làm lệch đường hồi quy), và **(2)** khi nâng cấp làm sạch từ **`v0.9` sang `V1.0`** (loại xe không phải ô tô, tin rác, cứu hãng `unknown` xuống `0,39%`), trên **chính xác cùng 28.999 xe test**, sai số RMSE giảm thực **`−137,4 USD`** (`6.512 → 6.375 USD`)!
- **Mở bằng chứng (3 giây):** Workbook `08_Experiment_Tracking` & `08c_Metrics_Explanation`; `BAO_CAO_V1_0_OFFICIAL.md` §2.

### Q19. Tại sao `Exp2_OLS` (biến đổi `log_price`) lại tệ đến mức `CV R² = −4,19` (`RMSE 27.740 USD`), rồi chỉ thêm `car_age²` lập tức tụt xuống `11.125 USD`?
- **Trả lời 30 giây:** `Exp2_OLS` chỉ có 5 biến số tuyến tính dự báo `log_price` mà **thiếu đường cong tuổi xe**. Với những chiếc xe mới `car_age = 1` chạy rất nhiều dặm (`miles_per_year` cực lớn, mang hệ số dương `+0,215`) hoặc xe cổ 50–70 năm, phương trình tuyến tính bị ngoại suy quá cao trên thang log; khi nghịch đảo bằng hàm mũ `exp()`, sai số bị phóng đại theo cấp số nhân gây nổ vài điểm đuôi làm `R²` âm. Chỉ cần bổ sung đúng 1 số hạng đa thức **`car_age²`** (Bài 05), đường hồi quy ôm đúng hình chữ U của tuổi xe và RMSE giảm ngay **`−16.614 USD`** xuống `11.125 USD` (`R² = 43,7%`)!
- **Mở bằng chứng (3 giây):** Hình `model_ablation_comparison.png` (chú thích đỏ `Exp2_OLS`); Workbook `08_Experiment_Tracking`.

### Q20. Mô hình chốt đạt `Test R² = 81,5%`, `MAE = 3.244 USD` nhưng sao `Test MAPE = 40,01%` cao thế?
- **Trả lời 30 giây:** Nhóm đã soi trực tiếp phân phối sai số theo dải giá trên 28.999 xe test và phát hiện **trung vị sai số phần trăm (`MdAPE`) thực ra chỉ `16,03%`** (riêng nửa thị trường xe phổ thông `10k–50k USD` chỉ lệch **`12,7%–12,8%`**). Nguyên nhân kéo `MAPE` trung bình lên `40%` nằm ở **chỉ `2,43%` tin (`704` xe) có giá `500–1.500 USD`** (gây ra tới **`37,3%` tổng MAPE**): soi 12 tin sai nặng nhất toàn là **đại lý đăng giá trả góp hàng tháng trên xe mới tinh** lọt qua sàn `500 USD` (vd `2026 Toyota 4Runner SR5` rao `516 USD`, `2026 Land Cruiser` rao `903 USD`, `2023 Porsche Taycan GTS` rao `1.078 USD`). Đây là bằng chứng rõ ràng về độ nhạy của MAPE với mẫu số nhỏ và là gợi ý lọc tin trả góp cho bản nâng cấp sau.
- **Mở bằng chứng (3 giây):** Hình `model_error_by_price_band.png`; bảng `m3_error_by_price_band.csv` & `m3_key_numbers.csv`.

### Q21. Giải thích thật dễ hiểu phương pháp sáng tạo `Exp5` (`WearAdjustedHierarchicalEncoder`) của TV3 làm gì và sao nó thắng áp đảo?
- **Trả lời 30 giây:** Cột tên dòng xe `model_clean` có tới **24.261 chuỗi lộn xộn trên toàn ABT** (`19.379` chuỗi riêng biệt trên `train`; riêng `Ford F-150` xuất hiện dưới `622` biến thể toàn ABT / `500` trên `train`), nên One-Hot truyền thống (`Exp4`) không học nổi dòng xe, còn Target Encoding phẳng (`FlatOOF`) dễ nhầm xe cổ đắt tiền là xe bình dân nếu chỉ lấy trung bình giá lẫn tuổi. **TV3 giải quyết 3 bước hoàn toàn trong từng fold `train` (`GroupKFold` → 0% rò rỉ):**
  1. Rút gọn chuỗi về gốc 1 từ (`f150`) & 2 từ (`silverado_hd` vs `silverado_lt`) + 6 cờ phiên bản (`AMG/GT`, tải nặng `HD`, `Limited`, `Hybrid/EV`...).
  2. **Khớp Ridge nền theo tuổi, số dặm và xi-lanh (Stage-1)** rồi lấy phần dư log giá so với dự báo nền. Tín hiệu phần dư phụ thuộc đặc tả và dữ liệu quan sát.
  3. **Co mượt Bayes phân cấp 5 tầng** (`Toàn tập → Hãng → Hãng|Kiểu → Hãng|Gốc1 → Hãng|Gốc2 → Hãng|Dòng` + nhánh theo đời xe `Hãng|Gốc1|Đời xe`): dòng xe lạ/ít tin tự lùi về tầng cha gần nhất.
  - **Kết quả:** trên cùng siêu tham số, nó đẩy mô hình tuyến tính **`Exp5_Ridge` từ `9.180 → 7.834 USD` (`R² 0,721`, thắng cả Decision Tree `8.818 USD`!)**, đẩy `LightGBM` từ `7.395 → 6.852 USD`, và chiếm **hạng `#1` đóng góp Gain (`33,3%`)** của toàn mô hình!
- **Mở bằng chứng (3 giây):** `src/models/domain_features.py`; hình `model_feature_importance.png` & `m3_intrinsic_model_ranking.csv`.

### Q22. Nếu gặp một dòng xe chưa từng xuất hiện trong tập `train` thì `Exp5` dự báo thế nào?
- **Trả lời 30 giây:** Nhờ cơ chế **lùi phân cấp 5 tầng (Hierarchical Backoff)**: nếu không thấy chính xác `Hãng|Dòng` (`porsche|911 gt3 touring`), bộ mã hóa tự lùi về `Hãng|Gốc2` (`porsche|911_gt3`) → `Hãng|Gốc1` (`porsche|911`) → `Hãng|Kiểu` (`porsche|coupe`) → `Hãng` (`porsche`) → trung bình toàn tập. Vì vậy một chiếc Porsche 911 phiên bản mới chưa gặp vẫn giữ đúng định giá cao của dòng 911 chứ không bị tụt về giá xe phổ thông như Target Encoding phẳng.
- **Mở bằng chứng (3 giây):** `tests/test_m3_domain_innovation.py::test_wear_adjusted_hierarchical_encoder_backoff_and_zero_group_leakage`.

### Q23. Tại sao phải dùng Duan Smearing phân vị (`Binned Duan`) và hàm mất mát `Huber` ở `Exp5`?
- **Trả lời 30 giây:**
  - **Duan Smearing:** Khi mô hình học kỳ vọng log giá, phép exp dự báo cần được xét cùng phân phối phần dư để ước lượng kỳ vọng USD. Binned Duan dùng trung bình exp(phần dư) theo tối đa 10 phân vị dự báo log giá. Khi chấm CV, phần dư lấy từ dự báo lại fold-train. Mô hình cuối học hệ số từ phần dư OOF toàn train rồi áp dụng cho val/test. Các bin ít mẫu dùng hệ số toàn cục.
  - **Huber loss (`alpha = 0,8`):** Giảm ảnh hưởng của các phần dư lớn trên thang log. Cấu hình `Huber_Reg` đồng thời đổi loss và siêu tham số điều chuẩn, đạt `CV RMSE 6.852 → 6.438 USD`, `Train−CV gap = +0,037`. Đối chứng hiện có đánh giá hiệu quả cả gói thay đổi.
- **Mở bằng chứng (3 giây):** `src/models/metrics.py` (`fit_binned_duan_smearing`); `tests/test_m3_domain_innovation.py::test_binned_duan_smearing_beats_global_under_heteroscedasticity`.

### Q24. Trên đồ thị đường cong `Ridge α` (`model_validation_curve_ridge.png`), sao `CV R²` (`0,7213`) lại hơi cao hơn `Train R²` (`0,7188`) khoảng `0,002`?
- **Trả lời 30 giây:** Vì để chống rò rỉ tuyệt đối, khi tạo đặc trưng phân cấp cho tập `train` trong `fit_transform`, mỗi dòng `train` phải dùng ánh xạ **Out-of-Fold từ 4/5 dữ liệu** (mẫu ít hơn nên phương sai ước lượng hơi cao hơn). Còn khi chấm fold kiểm định (`CV`), `transform` dùng bảng ánh xạ khớp từ **đủ 5/5 fold train** nên đặc trưng dòng xe mượt hơn một chút (~`0,2%` R²). Đồng thời đường `CV RMSE` vẫn tạo đáy chữ U rõ ràng quanh `α = 1–10` (`7.831–7.832 USD`).
- **Mở bằng chứng (3 giây):** Hình `model_validation_curve_ridge.png`; `src/models/interpretability.py` (`compute_ridge_validation_curve`).

### Q25. Giới hạn lớn nhất của cả đồ án là gì và mô hình dự báo kém nhất ở nhóm xe nào?
- **Trả lời 30 giây:** Có 4 giới hạn cần nêu rõ:
  1. **Dữ liệu cắt ngang giá rao (5 tuần năm 2026):** không phải giá giao dịch thực tế và không theo dõi cùng 1 chiếc xe qua nhiều năm → chỉ kết luận **liên hệ có kiểm soát**, không khẳng định nhân quả.
  2. **Thiếu thông tin vi mô:** dữ liệu thiếu lịch sử tai nạn, số chủ trước, gói option và tình trạng phục chế. Trên test, `Old/Mid` (2000–2016) có `MAE 2.188–2.240 USD`. Nhóm **`Classic` (`<2000`, `n=2.191`)** có RMSE cao nhất trong bốn đời xe (`MAE 6.351 USD`, `RMSE 12.069 USD`). Phục chế, độ hiếm và cơ cấu mẫu là các giả thuyết cần thông tin bổ sung để kiểm chứng.
  3. **Tin trả góp theo tháng ở dải `500–1.500 USD`** vẫn lọt qua ngưỡng lọc cứng `≥ 500 USD` và là hướng làm sạch ưu tiên cho phiên bản tương lai (ví dụ lọc kết hợp `price < 2.000` với xe đời mới `car_age ≤ 5` hoặc trích từ khóa `/mo`, `down` trong mô tả).
  4. **Lịch sử sử dụng test và EDA:** `28.999` ID test V1.0 đã xuất hiện trong test v0.9, kết quả test được tham khảo ở phiên bản trước và EDA dùng toàn ABT. Mô hình chốt V1.0 được lựa chọn bằng CV RMSE trên train. Kiểm chứng khả năng khái quát cần dữ liệu mới độc lập theo thời gian hoặc nguồn.
- **Mở bằng chứng (3 giây):** `m3_residual_segments.csv` & `m3_error_by_price_band.csv`; hình `model_residuals.png` & `model_error_by_price_band.png`.
