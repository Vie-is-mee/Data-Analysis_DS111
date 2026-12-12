# Chương 2 Dữ liệu, làm sạch và Workbook

Dữ liệu tin rao xe cũ Craigslist năm 2026 nhiễu hơn nhiều so với giả định ban đầu của kế hoạch: tin đăng lại, giá ảo, số dặm lỗi và nhãn tự do chiếm tỷ lệ lớn. Qua 41 bước làm sạch có ghi nhật ký, nhóm giữ lại 193.399 trong 295.451 tin (65,5%) làm bảng phân tích ABT V1.0. Bước ảnh hưởng lớn nhất là gộp tin đăng lại cùng VIN: 78.413 tin bị loại, chủ yếu ở đại lý. Mọi đặc trưng được lưu cùng công thức để tái tạo, mọi chỗ phải đoán từ toàn bộ dữ liệu chỉ được gắn cờ, và toàn bộ quy trình chạy lại từ bản sạch cho kết quả trùng khớp.

## 2.1 Nguồn dữ liệu và kiểm kê ban đầu

File gốc `vehicles.csv` có 295.451 tin × 41 cột, đăng từ 30/09 đến 03/11/2026. Đây không phải bản Kaggle 2021 như kế hoạch ban đầu giả định, nên mọi ngưỡng và quy tắc được đặt lại theo dữ liệu thật. Sheet 01 ghi quyết định cho từng cột: giữ 17 cột làm dữ liệu, 5 cột phụ trợ chỉ dùng trong lúc làm sạch và không bàn giao (ví dụ VIN, tiêu đề tin), bỏ 19 cột. Pipeline đọc 22 cột cần thiết và bàn giao 29 cột sau khi thêm đặc trưng và cờ.

Tám cột khuyết từ 30% trở lên: size và county (100%), other_attributes (98,7%), monthly_payment (98,0%), updated_date (60,8%), address_street (47,0%), condition (45,9%) và VIN (41,0%). Các cột có thể chứa dữ liệu cá nhân như url, địa chỉ hay VIN không xuất hiện trong ABT; ví dụ giá trị của chúng trong Workbook được ẩn. Dữ liệu chỉ trao đổi qua Drive riêng của nhóm, không đưa lên Git.

## 2.2 Quy trình làm sạch 41 bước

Mỗi bước ghi vào nhật ký `m1_transform_log.csv` gồm hành động, lý do, căn cứ, số dòng và số cột trước–sau. Sheet 00 trình bày nhật ký này cho người đọc. Bảng dưới gộp 41 bước thành ba nhóm.

| Nhóm bước | Sheet | Số tin bị loại | % tin gốc | Bước lớn nhất |
|---|---|---:|---:|---|
| Thiếu dữ liệu và số dặm lỗi | 02 | 8.242 | 2,8% | Thiếu odometer −4.023 |
| Lọc miền và tin rác | 03 | 15.397 | 5,2% | Giá ngoài [500; 150.000] USD −12.825 |
| Gộp tin đăng lại cùng VIN | 03 | 78.413 | 26,5% | — |
| **Tổng** | | **102.052** | **34,5%** | |

![Phễu làm sạch](slides_m1/slide2_pheu_lam_sach.png)

Hình 2.1 Phễu làm sạch từ 295.451 xuống 193.399 tin. Nguồn: `m1_transform_log.csv`, lần chạy 11.

**Thiếu dữ liệu (Sheet 02).** Tin thiếu năm (−26) hoặc thiếu số dặm (−4.023) bị loại thay vì điền. Điền số dặm theo nhóm trước khi chia tập sẽ đưa thông tin của tập test vào tập train, trong khi tỷ lệ mất chỉ 1,4%. Tin có cờ số dặm hỏng (−2.023) hoặc quay vòng (−2.170) cũng bị loại vì số dặm không còn phản ánh mức sử dụng.

**Lọc miền và tin rác (Sheet 03).**
- Loại 535 tin ngoài Mỹ.
- Giữ giá trong [500; 150.000] USD (−12.825), năm trong [1950; 2027] (−733), số dặm trong [0; 500.000] (−553).
- Loại thêm 751 tin rác: giá giữ chỗ 123456, giá trùng số dặm, tin quảng cáo chung và tin không phải ô tô.

Sau làm sạch còn 593 tin từ 100.000 USD trở lên (0,31%); các tin này được giữ vì là xe thật ở phân khúc cao.

**Gộp tin đăng lại.** Đại lý thường đăng lại cùng một chiếc xe nhiều lần. Nếu giữ nguyên, cùng một xe có thể nằm ở cả tập train lẫn tập test và làm sai số mô hình thấp giả tạo. Nhóm gộp theo manifest VIN của TV3:
- VIN hợp lệ và qua kiểm tra số kiểm tra: chỉ giữ tin mới nhất.
- VIN có dạng hợp lệ nhưng không qua số kiểm tra: xếp chung nhóm để chia tập, giữ mọi tin.
- VIN thiếu hoặc là giá trị giữ chỗ: mỗi tin là một nhóm riêng.

| Người bán | Trước gộp | Sau gộp | Thay đổi | Giá trung vị trước → sau (USD) |
|---|---:|---:|---:|---|
| Đại lý | 200.578 | 123.590 | −38,38% | 14.999 → 13.500 |
| Chính chủ | 71.234 | 69.809 | −2,00% | 7.592,5 → 7.500 |
| Tổng | 271.812 | 193.399 | −28,85% | 12.995 → 10.999 |

Giá trung vị chung giảm 15,4% sau gộp, nhưng một phần là do cơ cấu: tỷ trọng tin đại lý giảm từ 73,8% xuống 63,9%. Trong từng nhóm người bán, trung vị chỉ giảm 10,0% (đại lý) và 1,2% (chính chủ).

## 2.3 Chuẩn hóa nhãn và giá trị thiếu còn lại

**Hãng xe.** 96,3% tin có sẵn tên hãng. Pipeline khôi phục thêm 6.316 tin từ tiêu đề và tên mẫu xe, theo bảng gộp cách viết (chevy/chev → chevrolet, vw → volkswagen…). Chỉ còn 762 tin không rõ hãng (0,39%). Cột `manufacturer_source` ghi nguồn của từng giá trị để kiểm lại được.

**Tình trạng xe.** 37,7% tin không khai tình trạng. Các tin này mang nhãn `unknown`, không được xem là một mức chất lượng. Cờ `condition_missing` tách riêng phần thiếu gốc; TV3 kiểm chứng cờ này trùng hoàn toàn với nhãn `unknown` nên không cần đưa thêm vào mô hình.

**Số xi-lanh.** 25,6% giá trị được điền bằng trung vị theo (hãng, dòng xe) để thống kê mô tả không bị khuyết. Cờ `cylinders_was_missing` đánh dấu các ô này; khi huấn luyện, TV3 khôi phục ô trống và điền lại chỉ bằng thông tin trong từng fold train.

**Hệ dẫn động.** 24,7% tin không rõ, được mã hóa thành một nhãn riêng thay vì loại dòng.

Sheet 05 liệt kê miền giá trị sau chuẩn hóa của từng cột phân loại: tình trạng 7 nhãn (có thứ bậc), tình trạng giấy tờ 7 nhãn, hệ dẫn động 4 nhãn, hãng 111 nhãn (69 nhãn chiếm dưới 0,1%). Mã hóa thực tế (One-Hot, thứ bậc) do TV3 thực hiện trong từng fold.

## 2.4 Đặc trưng và FormulaStore

Sáu đặc trưng được tạo theo công thức cố định (Sheet 04):

| Đặc trưng | Công thức | Ghi chú |
|---|---|---|
| `car_age` | max(posting_year − year, 0) | Mọi tin đăng năm 2026 nên bằng 2026 − year |
| `car_age_squared` | car_age² | Bắt quan hệ cong giữa tuổi và giá |
| `log_price` | ln(price) | Độ lệch giảm từ 2,84 xuống −0,29 |
| `log_odometer` | ln(1 + odometer) | Độ lệch thành −4,77 do xe gần 0 dặm |
| `miles_per_year` | odometer / max(car_age, 1) | Mức sử dụng hằng năm |
| `year_era` | Classic < 2000, Old 2000–2010, Mid 2011–2016, Modern ≥ 2017 | Tỷ trọng 7,5% / 22,3% / 33,1% / 37,1% |

Công thức, lý do, cột đầu vào và thống kê trước–sau của từng đặc trưng được lưu trong FormulaStore (`formula_store_v1.joblib`). Nhờ vậy TV3 tái tạo đặc trưng trên dữ liệu mới bằng đúng công thức đã dùng, không phải viết lại.

## 2.5 Chống rò rỉ thông tin

Nguyên tắc chung: bước nào phải học từ dữ liệu thì chỉ học trên tập train; bước nào phải đoán từ toàn bộ dữ liệu thì chỉ gắn cờ để người dùng sau xử lý lại trong fold.

- Chia tập theo nhóm xe (TV3, 70/15/15): mỗi nhóm VIN chỉ thuộc một tập.
- Ngưỡng cờ giá bất thường `price_outlier_iqr` học trên train rồi áp cho cả ba tập. Tỷ lệ cờ đều giữa các tập (train 1,61%, val 1,79%, test 1,82%), cho thấy ngưỡng không lệch về tập nào. Cờ này không dùng để lọc dữ liệu.
- Số xi-lanh và tình trạng xe có cờ thiếu như mục 2.3.
- Dòng thiếu số dặm bị loại thay vì điền theo nhóm.

## 2.6 Đề xuất chọn biến (Sheet 06)

Mọi căn cứ cho quyết định chọn biến ở Sheet 06 chỉ tính trên tập train (135.352 dòng). Một test tự động xáo giá ở val và test rồi kiểm rằng bảng quyết định không đổi. Hai chỗ tính trên toàn ABT (193.399 dòng) không dùng để chọn biến: bảng tương quan mô tả, và dòng `split_set` (η² ≈ 0, kiểm rằng việc chia tập không phụ thuộc giá). Mỗi cột của ABT có một quyết định cho nhánh tuyến tính (OLS/Ridge) và một cho nhánh cây, kèm bằng chứng định lượng. Các đề xuất được TV3 kiểm lại bằng CV trên train V1.0 trước khi chốt.

![Căn cứ chọn biến](slides_m1/slide4_chon_bien.png)

Hình 2.2 Căn cứ chọn biến số dặm và tuổi xe. Nguồn: Sheet 06, tập train V1.0.

| Biến | OLS/Ridge | Cây | Căn cứ chính |
|---|---|---|---|
| `odometer` | Giữ | Giữ | r² = 25,6% với log giá |
| `log_odometer` | Bỏ | Bỏ | r² = 10,9%; 1,6% xe dưới 1.000 dặm là điểm đòn bẩy; CV: thêm vào làm RMSE tăng 131 USD |
| `car_age` + `car_age²` | Giữ | Giữ `car_age` | R² tăng từ 6,2% lên 30,2%; quan hệ cong (Spearman −0,54, Pearson −0,25) |
| `year_era` | Giữ | Bỏ | ω² = 26,5%; R² 30,2% → 32,8%; cây tự chia được tuổi |
| `seller_type` | Giữ | Giữ | ω² = 6,9%; CV: cả hai nhánh tốt lên |
| `year` | Bỏ | Bỏ | r = −1,000 với `car_age` |
| `price_outlier_iqr` | Bỏ | Bỏ | Tính từ chính giá: rò rỉ mục tiêu |

Phát hiện đáng chú ý nhất là số dặm. Lấy log là thói quen phổ biến, nhưng trên dữ liệu này log làm phân phối lệch trái mạnh và biến số ít xe gần 0 dặm (giá trung vị 21.999 USD) thành điểm đòn bẩy. TV2 cũng ghi nhận cùng hiện tượng: chỉ xét tin có từ 1.000 dặm trở lên thì khoảng cách giữa hai biến thu hẹp mạnh.

Về đa cộng tuyến:
- `car_age` và `car_age²` có VIF 17,9 và 13,8. Trừ trung bình tuổi trước khi bình phương thì còn 6,8 và 4,8: đây là cộng tuyến cấu trúc của đa thức, không làm sai dự báo.
- Các biến số còn lại có VIF ≤ 2,4.
- Sheet 08b của TV3 tính VIF trên 100.667 dòng có số xi-lanh quan sát thực và không có `car_age²`, nên số khác Sheet 06; cả hai cùng kết luận bỏ `year`.

## 2.7 Kiểm định, tái lập và Workbook

**Kiểm định bàn giao.** Bộ kiểm định của TV3 chạy trên ABT trước mỗi lần bàn giao. Lần chạy chốt V1.0 đạt 36/36 điều kiện, gồm:
- đủ 22 cột theo hợp đồng dữ liệu, kiểu dữ liệu đúng, không khuyết, không trùng `listing_id`;
- miền giá, năm và số dặm hợp lệ;
- nhãn chuẩn hóa thuộc miền cho phép, đặc trưng khớp công thức trong FormulaStore.

Pipeline kiểm thêm ABT khớp 1–1 với manifest chia tập và không còn cột VIN.

**Tái lập.** Toàn bộ quy trình chạy bằng một lệnh `python main_pipeline.py`. Mỗi lần chạy ghi lịch sử gồm commit, mã băm đầu vào và đầu ra. Để kiểm tái lập, nhóm làm như sau:
- clone sạch nhánh `main` vào một thư mục mới, tạo môi trường Python mới từ `requirements.txt`;
- chạy lại từ `vehicles.csv` gốc: mất 45 giây;
- so với lần chạy chốt bằng công cụ `compare_runs.py`: khớp 18/18 hạng mục, ABT trùng từng byte (md5 `7d728efc…`), Workbook trùng từng ô trừ thời điểm chạy.

**Workbook.** `Project_Workbook_V1_0_FINAL.xlsx` gồm 12 sheet; M1 xuất Sheet 00–07, TV3 ghép Sheet 08–08d.

| Sheet | Nội dung |
|---|---|
| 00_Log | Nhật ký 41 bước: hành động, cơ sở, căn cứ, tác động; lịch sử chạy |
| 01_Raw_Profile | Hồ sơ 41 cột gốc và quyết định giữ/bỏ |
| 02_Missing | Xử lý thiếu dữ liệu, cứu hãng, cờ khuyết |
| 03_Format | Lọc miền, tin rác, gộp VIN theo người bán |
| 04_Features | 6 đặc trưng và thống kê trước–sau |
| 05_Encoding | Kế hoạch mã hóa và bảng nhãn chuẩn |
| 06_Selection | Đề xuất chọn biến và VIF |
| 07_Sample_Comparison | 300 tin cố định (seed 42), so giá trị gốc ↔ sạch |
| 08–08d | Theo dõi thí nghiệm, VIF/ranking, giải thích chỉ số, chỉ số đầy đủ (TV3) |

Workbook không có ô lỗi #REF! hay #DIV/0!, không có liên kết ra file khác, và không có ô công thức: mọi số do Python ghi sẵn, nên mở ở máy nào cũng ra cùng kết quả. Bảng Fact của dashboard Power BI trùng ABT V1.0 ở cả 193.399 tin và 22/22 cột; bảng phễu trên dashboard trùng nhật ký 41/41 bước.

## 2.8 Giới hạn

- Giá là giá rao, không phải giá giao dịch. Một số đại lý rao giá trả góp hằng tháng thay vì giá xe; bước lọc miền chỉ bắt được giá dưới 500 USD (TV3 phân tích phần còn lại ở chương 4).
- Chỉ gộp được tin đăng lại khi có VIN hợp lệ. 41% tin gốc thiếu VIN; nếu tin không có VIN được đăng lại thì vẫn có thể còn trùng.
- Ngưỡng lọc miền (giá, năm, số dặm) là lựa chọn có lý do ghi trong nhật ký, không phải ngưỡng tối ưu thống kê.
- Dữ liệu chỉ gồm khoảng năm tuần tin đăng năm 2026, nên `car_age` trùng thông tin với năm sản xuất và không đo được biến động giá theo thời gian.
- Phần điền số xi-lanh bằng trung vị chỉ phục vụ thống kê mô tả; các kết quả mô hình dùng phần điền lại trong fold của TV3.

## Nguồn kết quả và khả năng tái lập

| Thành phần | Tệp | Ghi chú |
|---|---|---|
| ABT V1.0 | `data/processed/used_cars_clean_v1.parquet` | 193.399 × 29, md5 `7d728efc010e83386da6f2f4b555188b` (Drive) |
| Manifest chia tập | `data/processed/split_manifest_v1.parquet` | Của TV3, md5 `da16316ded4e510f7f3e8f761af75bec`; train 135.352 / val 29.048 / test 28.999 |
| Nhật ký làm sạch | `data/processed/m1_transform_log.csv` | 41 bước |
| FormulaStore | `data/processed/formula_store_v1.joblib` | 6 công thức |
| Báo cáo gộp VIN | `data/processed/m1_vin_report.csv` | Theo người bán |
| Lịch sử chạy | `data/processed/m1_run_history.csv` | Lần chạy 11, commit `d5c8d20` |
| Đối chiếu chạy lại | `workbook/M1-16_doi_chieu_lan_chay.csv` | 18/18 khớp |
| Workbook | `Project_Workbook_V1_0_FINAL.xlsx` (Drive) | 12 sheet, md5 `46693a0ae10a51b694913182653ce620` |
| Mã nguồn | `src/data/`, `main_pipeline.py` | Lệnh: `python -X utf8 main_pipeline.py` |
