# Nội dung thuyết trình TV1 cho slide 2 đến 4

Phiên bản V1.0, nháp ngày 06/12/2026. Khớp khung nhóm `docs/TEAM_SLIDE_BLUEPRINT_V1.md` (slide 2–4 của TV1).
Thời lượng nói mục tiêu khoảng 2 phút 40 giây. Mọi số lấy từ lần chạy 11 (ABT V1.0, md5 `7d728efc…`),
bảng đối chiếu nguồn ở cuối file. Hình 300 DPI trong `workbook/slides_m1/`, vẽ lại bằng `ve_hinh_slide.py`.

## Slide 2 Dữ liệu thô rất nhiễu: 41 bước làm sạch giữ lại 65,5% tin

Nội dung hiển thị:

- 295.451 tin × 41 cột (đăng 30/09–03/11/2026) → **193.399 tin × 29 cột** (ABT V1.0).
- Gộp tin đăng lại cùng VIN: **−78.413 tin**. Đại lý −38,4%, chính chủ chỉ −2,0%.
- Lọc miền giá/năm/số dặm và tin rác −15.397; thiếu năm, số dặm hoặc số dặm lỗi −8.242.
- Hãng `unknown` chỉ còn **0,39%** nhờ khôi phục hãng từ tiêu đề và tên mẫu xe.

Hình: [phễu làm sạch](slides_m1/slide2_pheu_lam_sach.png).
Chú thích: 3 nhóm bước gộp từ 41 dòng nhật ký làm sạch; cột phải là số tin bị loại ở từng nhóm.

Lời nói khoảng 55 giây:

"Dữ liệu gốc có 295.451 tin rao trên Craigslist từ cuối tháng 9 đến đầu tháng 11 năm 2026.
Qua 41 bước làm sạch, mỗi bước đều ghi lý do và số dòng vào nhật ký, nhóm giữ lại 193.399 tin,
tức 65,5%. Phần bị loại lớn nhất không phải giá ảo mà là tin đăng lại: 78.413 tin trùng VIN.
Đại lý đăng lại tới 38,4% số tin, chính chủ chỉ 2%. Nếu giữ nguyên, cùng một chiếc xe sẽ nằm
ở cả tập train lẫn tập test và R² sẽ cao ảo. Sau khi gộp, giá trung vị giảm từ 12.995 xuống
10.999 USD, vì xe đại lý đăng lại thường là xe đắt. Ngoài ra, nhóm lọc các tin giá ngoài
500 đến 150.000 USD, tin giá giữ chỗ và tin quảng cáo chung, rồi khôi phục hãng xe từ tiêu đề,
nên chỉ còn 0,39% tin không rõ hãng."

Nguồn: `m1_transform_log.csv`; `m1_vin_report.csv`; ABT V1.0, cột `manufacturer_source`.

Nếu bị hỏi:
- *Vì sao không gộp VIN trước khi chia tập?* Gộp theo manifest của TV3, chia tập theo nhóm xe, nên một xe chỉ thuộc một tập.
- *12.825 tin giá ngoài [500; 150.000] có phải xe thật không?* Đây là giá ảo hoặc giá giữ chỗ (nhật ký ghi lý do này), chiếm 4,5% số tin ở bước lọc. Bước lọc riêng giá 123456 và tin có giá bằng số dặm bắt thêm 146 tin.
- *Vì sao bỏ dòng thiếu số dặm mà không điền?* Điền theo nhóm trước khi chia tập sẽ rò rỉ thông tin test; chỉ mất 4.023 dòng (1,4%).

## Slide 3 Chống rò rỉ và tái lập: FormulaStore, cờ khuyết, một lệnh chạy lại

Nội dung hiển thị:

- **FormulaStore** lưu 6 công thức (`car_age`, `car_age²`, `log_price`, `log_odometer`, `miles_per_year`, `year_era`), tách giá trị và metadata để TV3 dùng lại đúng công thức.
- **Gắn cờ thay vì đoán:** `cylinders_was_missing` 25,6% để TV3 điền lại trong từng fold; `condition_missing` 37,7%; ngưỡng cờ IQR giá chỉ học trên train.
- **Một lệnh `main_pipeline.py`:** kiểm định bàn giao **36/36**; chạy lại từ bản sạch trong **45 giây**, khớp lần chạy chốt **18/18** hạng mục.

Hình: sơ đồ 3 khối vẽ trực tiếp trên slide, kèm ảnh chụp Sheet 04 và Sheet 07.
- Khối 1: `vehicles.csv` → làm sạch 41 bước (nhật ký, Sheet 00–03).
- Khối 2: FormulaStore 6 công thức + cờ khuyết (Sheet 04) → ABT V1.0 193.399 × 29.
- Khối 3: kiểm định 36/36 → Workbook 12 sheet + mã băm, chạy lại đối chiếu 18/18.
- Ảnh Sheet 07: 300 tin cố định (seed 42), so từng trường giá trị gốc ↔ giá trị sạch.

Lời nói khoảng 50 giây:

"Làm sạch xong chưa đủ, dữ liệu còn phải không rò rỉ và chạy lại được. Thứ nhất, sáu đặc trưng
như tuổi xe, tuổi xe bình phương hay số dặm mỗi năm đều được lưu trong FormulaStore cùng công thức
và metadata, để TV3 gọi lại đúng công thức thay vì tính lại bằng tay. Thứ hai, chỗ nào phải đoán
từ toàn bộ dữ liệu thì em chỉ gắn cờ: 25,6% tin thiếu số xi-lanh được đánh dấu để TV3 điền lại
bên trong từng fold train, ngưỡng cờ giá bất thường cũng chỉ học trên tập train. Thứ ba, toàn bộ
quy trình chạy bằng một lệnh: bộ kiểm định bàn giao đạt 36 trên 36, và khi chạy lại từ một bản
sạch với môi trường mới, kết quả khớp bản chốt ở cả 18 hạng mục, ABT trùng từng byte."

Nguồn: `formula_store_v1.joblib`; `m1_run_history.csv` (lần chạy 11); `M1-16_doi_chieu_lan_chay.csv`.

Nếu bị hỏi:
- *"Khớp 18/18" so những gì?* ABT, danh sách và báo cáo VIN, nhật ký, FormulaStore, CSV Exp0 và từng sheet Workbook; chỉ bỏ qua cột thời điểm chạy.
- *Sheet 07 để làm gì?* Kiểm bằng mắt 300 tin cố định: mỗi tin ghi những trường đã đổi (ví dụ `condition, cylinders, drive`), kèm giá trị gốc và giá trị sạch cạnh nhau.

## Slide 4 Chọn biến trên tập train (Sheet 06): phát hiện điểm đòn bẩy của `log_odometer`

Nội dung hiển thị:

- Mọi căn cứ chọn biến chỉ tính trên **train 135.352 dòng**; có test chứng minh xáo giá val/test không làm đổi bảng quyết định.
- `odometer` gốc **r² = 25,6%**, mạnh hơn `log_odometer` (10,9%): 1,6% xe dưới 1.000 dặm là điểm đòn bẩy của log. CV của TV3: thêm `log_odometer` làm RMSE tăng 131 USD → Bỏ.
- `car_age²` nâng R² từ **6,2% lên 30,2%** (quan hệ cong: Spearman −0,54, Pearson −0,25).
- `year_era`: giữ cho OLS/Ridge, bỏ ở cây; `seller_type`: giữ cả hai nhánh; bỏ `year` (r = −1,000 với `car_age`).

Hình: [căn cứ chọn biến](slides_m1/slide4_chon_bien.png).
Chú thích: màu xanh là biến được giữ, màu xám là phương án bị loại.

Lời nói khoảng 55 giây:

"Bước cuối của em là đề xuất biến cho mô hình, và mọi con số ở đây chỉ tính trên tập train.
Phát hiện đáng chú ý nhất là số dặm. Theo thói quen, người ta hay lấy log số dặm, nhưng trên dữ
liệu này số dặm gốc giải thích 25,6% biến động log giá, còn log số dặm chỉ 10,9%. Nguyên nhân là
1,6% xe có dưới 1.000 dặm: lấy log kéo các xe này ra xa và biến chúng thành điểm đòn bẩy. TV3 kiểm
lại bằng CV: dùng thêm log số dặm còn làm sai số tăng 131 USD, nên nhóm bỏ biến này. Với tuổi xe,
quan hệ với giá là đường cong: thêm tuổi xe bình phương làm R² tăng từ 6,2% lên 30,2%. Biến nhóm
đời xe được giữ cho mô hình tuyến tính nhưng bỏ ở mô hình cây, vì cây tự chia được tuổi xe.
Các đề xuất này được TV3 xác nhận bằng CV trước khi chốt mô hình."

Nguồn: Sheet 06_Selection (lần chạy 11); CV của TV3 trên train V1.0 (04–05/12).

Nếu bị hỏi:
- *Bỏ năm sản xuất `year` có mất thông tin không?* Không: mọi tin đăng năm 2026 nên `car_age = 2026 − year`, r = −1,000, VIF hơn 123.000.
- *`car_age` và `car_age²` có VIF 17,9 / 13,8, có sao không?* Đó là cộng tuyến cấu trúc của đa thức; trừ trung bình trước khi bình phương thì còn 6,8 / 4,8. Không làm sai dự báo, Ridge của TV3 chịu được.
- *Vì sao bỏ `price_outlier_iqr`?* Cờ tính từ chính giá nên là rò rỉ mục tiêu.

## Bảng đối chiếu số

| Slide | Số trên slide | Giá trị gốc | Nguồn |
|---|---|---|---|
| 2 | 295.451 → 193.399, 41 bước, 65,5% | 295.451; 193.399; 41 dòng; 65,46% | `m1_transform_log.csv` |
| 2 | −78.413 VIN; đại lý −38,4%; chính chủ −2,0% | 76.988 + 1.425; 38,38%; 2,00% | `m1_vin_report.csv` |
| 2 | −15.397 lọc miền, tin rác; −8.242 thiếu | tổng 8 bước Sheet 03; 4 bước Sheet 02 | `m1_transform_log.csv` |
| 2 | Giá trung vị 12.995 → 10.999 USD | 12.995; 10.999 | `m1_vin_report.csv` |
| 2 | `unknown` 0,39% | 762 / 193.399 | ABT V1.0 |
| 3 | 6 công thức | 6 khóa `series_memory` | `formula_store_v1.joblib` |
| 3 | 25,6% / 37,7% cờ khuyết | 49.520 / 72.938 dòng | ABT V1.0 |
| 3 | 36/36; 45 giây; 18/18 | lần chạy 11; M1-16 | `m1_run_history.csv`, `M1-16_doi_chieu_lan_chay.csv` |
| 4 | train 135.352 | 135.352 | ABT V1.0, `split_set` |
| 4 | r² 25,6% / 10,9%; 1,6% dưới 1.000 dặm | 0,2564; 10,9%; 1,57% | Sheet 06 |
| 4 | R² 6,2% → 30,2%; ρ −0,54, r −0,25 | Sheet 06, dòng `car_age`, `car_age_squared` | Sheet 06 |
| 4 | +131 USD RMSE | CV của TV3 | Sheet 06, dòng `log_odometer` |
