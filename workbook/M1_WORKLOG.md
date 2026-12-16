# Nhật ký làm việc M1 · Dữ liệu & Workbook

Mục đích: lưu **quyết định – lý do – số liệu thật** theo thời gian để viết báo cáo, slide
và trả lời vấn đáp. Mỗi lần làm việc thêm một mục mới ở cuối; không xóa mục cũ.
Số liệu lấy từ `data/processed/m1_transform_log.csv` và `workbook/01_Raw_Profile.csv`.

---

## 23/11/2026 · Ngày 1 — Khởi động

- Đọc bảng theo dõi DS111: M1 phụ trách 18 việc (M1-01 → M1-18), hai mốc then chốt:
  bàn giao H02 ngày 29/11 và V1.0 + Gate 2 ngày 05/12.
- Dựng khung thư mục ban đầu (sau đó thay bằng cấu trúc repo của nhóm, xem 24/11).

## 24/11/2026 · Ngày 2 — Nối repo, khung pipeline, kiểm kê dữ liệu thật

### Repo và phân nhánh
- Repo nhóm đã có `main` (cấu hình, DATA_CONTRACT) và `feature/m3-models` (FormulaStore,
  bộ kiểm định bàn giao, mô hình). Tạo nhánh **`feature/m1-data-workbook`** từ nhánh M3.
- Khác biệt kế hoạch ↔ repo (đã báo M3): FormulaStore do M3 viết (M1-03 dùng lại);
  mã hóa (M1-08) chuyển sang M3 trong từng fold; M1 chỉ bàn giao **1 file**
  `used_cars_clean_v1.parquet` (22 cột) + `formula_store_v1.joblib`.

### Khung `src/data` (commit `933180b`)
| Module | Mã việc | Sheet |
|---|---|---|
| `raw_profile.py` | M1-02 | 01 |
| `missing_handler.py` | M1-04 | 02 |
| `formatter.py` | M1-05 | 03 |
| `feature_engineer.py` | M1-07 | 04 |
| `selector.py` | M1-10 | 06 |
| `pipeline_m1.py`, `transform_log.py` | — | 00 |

### Kiểm kê dữ liệu thật (M1-02) — phát hiện chính
- Dữ liệu **không phải bản Kaggle 2021** như kế hoạch giả định: **295.451 dòng × 41 cột**,
  tin đăng **30/09 → 03/11/2026**.
- Quyết định cột: 16 giữ · 6 giữ phụ trợ làm sạch (VIN, title, seller_type,
  address_country, odometer_broken, odometer_rolled_over) · 19 bỏ. Lý do từng cột ở Sheet 01.
- Vấn đề chất lượng (số liệu để đưa lên slide):

| Vấn đề | Số lượng |
|---|---|
| price = 0 / < 500 USD | 10.288 (3,5%) / 12.653 (4,3%) |
| Xe đời 2023–2027 (vượt `max_year=2022` của hợp đồng) | 33.896 (11,5%) |
| condition thiếu | 135.490 (45,9%) |
| cylinders thiếu | 80.167 (27,1%) |
| manufacturer thiếu | 10.792 (3,65%) |
| Đồng hồ hỏng / quay vòng | 2.044 / 2.293 |
| Tin ở Canada (giá có thể CAD) | 535 |
| size, county | trống 100% |

- **Manufacturer thiếu không ngẫu nhiên:** Craigslist chỉ cho chọn 42 hãng; hãng ngoài
  danh sách bị để trống (tìm trong title: Isuzu ~779, Maserati ~370, Hummer ~342,
  Scion ~251, Bentley ~173, Lamborghini ~113, Rolls-Royce ~78…). Nếu gán `unknown` sẽ trộn
  xe siêu sang với xe phổ thông.
- Quyết định: giữ `manufacturer_clean` ở **cấp hãng**, không gộp lên tập đoàn
  (Porsche và VW cùng tập đoàn nhưng giá/khấu hao khác hẳn). Đề xuất bảng tra phụ
  `brand_origin / brand_group / brand_tier` cho M2 (ANOVA theo xuất xứ) — chưa làm.

### Đối chiếu phạm vi môn học (slide Bài 1–5)
- Phần M1 nằm trong Bài 1 (CRISP-DM, ABT, hiểu dữ liệu), Bài 2 (xử lý khuyết, định dạng,
  tạo/biến đổi đặc trưng, loại đặc trưng), Bài 4 (IQR/boxplot, tương quan).
- Điều chỉnh để bám slide: lọc giá tầng 2 dùng **IQR** (Bài 4) thay phân vị;
  condition thiếu → nhãn cố định `unknown` (Bài 2); Missingness Indicator =
  `condition_clean == "unknown"` (không cần thêm cột).
- Ngoài phạm vi (cần giải thích nếu giữ): VIF (slide dạy tương quan/heatmap),
  FormulaStore/validator (công cụ nhóm), Target Encoding OOF, Duan Smearing, MAPE (phần M3).
- Trình bày báo cáo theo CRISP-DM: Sheet 01 = Data Understanding; Sheet 02–06 =
  Data Preparation; file parquet bàn giao = **ABT**.

### Cập nhật pipeline theo dữ liệu thật (việc 2)
| Thay đổi | Module | Căn cứ slide |
|---|---|---|
| Cứu manufacturer từ `title` ("2019 Maserati Ghibli" → maserati), có 19 hãng ngoài danh sách; chỉ tin tiêu đề mở đầu bằng năm | missing_handler | Bài 2 · tạo đặc trưng từ chuỗi |
| Loại `odometer_broken` / `odometer_rolled_over` = 1 | missing_handler | Bài 1/4 · giá trị không hợp lệ |
| Loại tin Canada | formatter | Bài 1 · tính nhất quán đơn vị |
| Gộp alias hãng: rover → land rover; giữ `alfa-romeo`, `aston-martin` | formatter | Bài 2 · định dạng bằng replace |
| Lọc giá tầng 2: IQR (k=1,5) trên log(price) theo hãng, hãng < 30 tin không lọc — **tắt mặc định** (`--price-group-filter`) | formatter | Bài 4 · boxplot/IQR |
| Bỏ trùng VIN, giữ tin mới nhất — **tắt mặc định** (`--dedup-vin`) | formatter | Bài 2/3 · loại trùng lặp |

Test bắt được 2 lỗi trong lúc làm (ghi lại cho phần "kiểm thử" của báo cáo):
tiêu đề "Land Rover…" không khớp khi dữ liệu chưa có nhãn `land rover`; và
"Smart key remote…" bị nhận nhầm là hãng `smart` → thêm điều kiện tiêu đề mở đầu bằng năm.

### Kết quả chạy trên dữ liệu thật (cấu hình hiện tại: max_year = 2022)
| Bước | Dòng bị loại / sửa |
|---|---|
| Thiếu year | −26 |
| Cứu manufacturer từ title | **4.050 / 10.792** dòng thiếu được cứu |
| Thiếu odometer | −4.023 |
| odometer_broken / rolled_over | −2.023 / −2.170 |
| Tin Canada | −535 |
| price ngoài 500–150.000 | −12.825 |
| year ngoài 1950–2022 | **−29.835** (xe đời mới) |
| odometer > 500.000 | −547 |
| cylinders điền median nhóm | 63.703 ô |
| **Còn lại** | **243.467 / 295.451 (82,4%)** |

- Bộ kiểm định của M3: **33/33 PASS — READY FOR HOT-SWAP**; 5 công thức trong FormulaStore.
- Hệ quả của `max_year = 2022`: `car_age` nhỏ nhất = 4 (không có xe dưới 4 tuổi) —
  bằng chứng cần đổi lên 2027.
- So sánh các cờ (bảng đối chứng cho Sheet 03 / rủi ro R1):

| Cấu hình | Số dòng | % giữ | Giá trung vị |
|---|---|---|---|
| Mặc định | 243.467 | 82,4% | 11.749 |
| + IQR theo hãng | 239.201 | 81,0% | 11.900 |
| + Bỏ trùng VIN | 177.191 | 60,0% | 9.999 |
| + Cả hai | 174.189 | 59,0% | 10.000 |

(Số đã cập nhật sau lượt rà soát bên dưới.)

- **Tin trùng VIN** là đại lý đăng chéo: 29.690 xe xuất hiện trong 112.831 tin
  (trung vị 3 tin/xe, tối đa 167); 97,8% do đại lý; 83,6% nhóm cùng giá; 39,2% đăng
  ở nhiều vùng. → Lập luận mạnh để bỏ trùng (tránh cùng xe ở cả train và test),
  nhưng tụt dưới mốc 200.000 dòng khi còn `max_year = 2022`.

### Câu hỏi mở với M3 (đã gửi)
1. Đổi `max_year` 2022 → 2027.
2. Bật bỏ trùng VIN? (−81.671 dòng; cân nhắc cùng mốc 200.000 dòng).
3. `split_set` dùng `assign_production_splits`; `cylinders_num` điền median theo nhóm.
4. Thêm `seller_type` vào hợp đồng?
5. Phần ngoài phạm vi môn học của M3 (Target Encoding, Duan Smearing, MAPE).

### Ý tưởng cho slide
- 1 slide "Dữ liệu thật khác giả định": 2021 → 2026, 26 → 41 cột, 426k → 295k dòng.
- 1 slide phễu làm sạch (waterfall/funnel) từ bảng "Kết quả chạy" ở trên.
- 1 slide "Thiếu dữ liệu không ngẫu nhiên": hãng ngoài danh sách Craigslist.
- 1 slide "Tin đăng lại": 97,8% đại lý, ví dụ 1 VIN đăng 167 lần.

### Rà soát trước khi push — 4 lỗi đã sửa
| # | Vấn đề | Sửa | Ảnh hưởng |
|---|---|---|---|
| 1 | `01_Raw_Profile.csv` (đưa lên Git) chứa **SĐT thật** lấy từ `description` trong cột ví dụ | Ẩn ví dụ của 11 cột nhạy cảm (description, VIN, url, địa chỉ, tọa độ…); test kiểm tra | 0 SĐT còn sót |
| 2 | Bỏ trùng VIN chạy **trước** lọc giá: nếu tin mới nhất có giá 0 thì mất luôn cả chiếc xe | Chuyển bước bỏ trùng ra **sau** lọc miền giá/năm/số dặm; thêm test | Giữ thêm 72 xe (177.119 → 177.191) |
| 3 | Sắp xếp theo ngày đăng không ổn định khi trùng giờ → chạy lại có thể giữ tin khác | Sắp xếp ổn định theo (ngày đăng, id) | Kết quả tái lập được |
| 4 | IQR lọc cả nhóm `unknown` (trộn nhiều hãng) → "lệch so với cùng hãng" vô nghĩa | Không lọc nhóm `unknown` | IQR loại 4.266 thay vì 4.357 |
| — | Cảnh báo số dòng dùng ngưỡng 5.000 (mẫu mồi) | Đổi sang mục tiêu 200.000 (R1) | Chỉ là thông báo |

Kiểm thử: 6/6 test pass; dữ liệu thật vẫn 243.467 dòng, kiểm định 33/33 PASS.
Bài học cho báo cáo: thứ tự các bước làm sạch ảnh hưởng kết quả (lọc trước, bỏ trùng sau).

## 24/11/2026 · Ngày 2 (tiếp) — M1-01 Workbook 9 sheet + exporter (phần đầu M1-14)

- Viết `src/data/workbook_exporter.py`: `python -X utf8 -m src.data.workbook_exporter`
  tạo `workbook/Project_Workbook.xlsx` (file .xlsx không lên Git → chia sẻ qua Drive).
- **Chỉ thay sheet 00–07**, giữ nguyên các sheet 08* do M3 ghi vào cùng file
  (`src.models.workbook_sync` cũng mở file có sẵn và chỉ thay sheet của M3). Có test kiểm tra.

| Sheet | Nội dung | Căn cứ |
|---|---|---|
| 00_Log | Thông tin phiên bản + toàn bộ log biến đổi | CRISP-DM (Bài 1) |
| 01_Raw_Profile | Hồ sơ 41 cột + giữ/bỏ + lý do | Bài 1 · Hiểu dữ liệu |
| 02_Missing | Bảng cách xử lý khuyết theo cột + log | Bài 2 |
| 03_Format | Log chuẩn hóa / lọc miền / lọc ngoại lệ | Bài 2, Bài 4 |
| 04_Features | Công thức FormulaStore, thống kê trước/sau (mean, std, skewness) | Bài 2 |
| 05_Encoding | Kế hoạch mã hóa từng cột (M3 thực hiện trong fold) | Bài 2 |
| 06_Selection | Từ điển 22 cột; tương quan Pearson/Spearman với log_price kèm p-value; ma trận tương quan tô màu như heatmap; VIF | Bài 2, Bài 4 |
| 07_Sample_Comparison | 300 listing_id cố định (seed 42), gốc ↔ sạch, cột "Trường đã thay đổi" | M1-13 |
| 08_Experiment_Tracking | Chỗ trống cho M3 | — |

### Phát hiện từ Sheet 06 (đưa vào báo cáo/slide)
- **year và car_age tương quan r = −1 tuyệt đối, VIF = ∞**: mọi tin đăng trong năm 2026
  nên car_age = 2026 − year. Hai biến mang cùng một thông tin → mô hình tuyến tính
  chỉ dùng **một** (đề xuất car_age). Báo M3.
- car_age – log_price: Pearson chỉ **−0,185** nhưng Spearman **−0,448**. Quan hệ đơn điệu
  nhưng không tuyến tính: xe cổ (đời cũ) lại đắt, và `max_year = 2022` đã cắt hết xe mới.
  → Lý do dùng Spearman (Bài 4) và thử car_age² (Bài 5 · hồi quy đa thức).
- odometer – log_price: Pearson −0,446, Spearman −0,491 (yếu tố mạnh nhất trong nhóm số).
- miles_per_year gần như không tương quan với giá (r = 0,045).
- p-value ≈ 0 với mọi cặp vì n = 243.467 (Bài 4: mẫu lớn → r nhỏ vẫn có ý nghĩa thống kê;
  cần đọc độ lớn r chứ không chỉ p).

### Sheet 07 (300 mẫu)
- Không đổi: 120 dòng; condition khuyết → unknown: 134; cylinders điền: 68; drive: 63;
  manufacturer: 15 (ví dụ: khuyết → maserati từ title; rover → land rover).
- Sửa trong lúc làm: cylinders ban đầu bị đánh dấu "đổi" ở cả 300 dòng chỉ vì định dạng
  ('6 cylinders' → 6) → so sánh sau khi tách số.

Kiểm thử: 8/8 test M1 pass (thêm 2 test exporter: giữ sheet M3, mẫu Sheet 07 cố định).

## 24/11/2026 · Ngày 2 (tiếp) — Làm theo phản hồi của M3

M3 trả lời (một phần): M1-08 → TV1 chuẩn hóa nhãn + giải thích ma trận mã hóa, **TV3 fit encoder**
(Exp3A/3B); M1-11 vẫn là ABT sạch của TV1. Đồng ý thêm `condition_missing`; cứu hãng từ title
được nếu **lưu nguồn suy diễn và kiểm tra mâu thuẫn**; IQR theo hãng **chỉ gắn cờ rồi kiểm tra**,
ngưỡng học trên train, giữ nguyên test; trình bày chính bám slide (OLS/Ridge, One-Hot hãng,
Ordinal condition, Label Encoding làm đối chứng, MSE/RMSE/R² trên USD); VIF, Target Encoding,
Duan, MAPE, Adj-R², LightGBM để phần mở rộng; giữ 70/15/15.

### Thay đổi
- Parquet bàn giao có **22 cột hợp đồng + 4 cột cờ** (validator cho phép cột thừa):

| Cột | Ý nghĩa | Số liệu thật (243.467 dòng) |
|---|---|---|
| `condition_missing` | 1 = condition gốc rỗng, trước khi điền 'unknown' | 106.477 (43,7%) |
| `manufacturer_source` | original / title / none | 235.423 / 3.267 / 4.777 |
| `manufacturer_title_conflict` | 1 = hãng gốc ≠ hãng đọc được từ title | 504 |
| `price_outlier_iqr` | 1 = ngoài 1,5·IQR của log(price) cùng hãng | 4.553 (1,87%) |

- **IQR: bỏ lọc, đổi thành gắn cờ** (`formatter.flag_price_outliers`), chạy sau khi có `split_set`.
  Q1/Q3 chỉ tính trên dòng train; hãng có < 30 dòng train hoặc 'unknown' dùng ngưỡng chung của
  toàn train (fallback, 4.961 dòng). Bỏ tùy chọn `--price-group-filter`. Số dòng không đổi.
  Tỉ lệ cờ đều giữa các tập (train 1,87% / val 1,92% / test 1,83%); 3.825 ca giá thấp
  bất thường, 728 ca giá cao. Có test chứng minh đổi giá val/test không làm đổi cờ train.
- Sheet 05: hãng → One-Hot (nhánh chính), Label Encoding làm đối chứng, Target Encoding = mở rộng;
  condition → Ordinal + cờ. Sheet 06: VIF ghi rõ là phần mở rộng; từ điển có thêm 4 cột cờ.

### Phát hiện khi kiểm tra mâu thuẫn hãng (đưa vào báo cáo)
- Lần chạy đầu báo 4.613 ca "mâu thuẫn", nhưng xem cặp (hãng gốc, 2 từ đầu title) thì
  **3.824 ca là `ram` ↔ "Dodge Ram"** (Ram tách khỏi Dodge năm 2010, tin xe cũ vẫn ghi Dodge)
  và ~120 ca `toyota` ↔ "Scion" (thương hiệu con của Toyota). Đây không phải lỗi.
  → Thêm `BRAND_FAMILY` (dodge≈ram, scion≈toyota) khi so sánh → còn **504 ca** lệch thật
  (ví dụ người bán chọn "mini" cho xe Honda Odyssey — có lẽ nhầm với minivan).
- Chỉ gắn cờ, không sửa: không đủ căn cứ biết bên nào đúng.
- `condition_missing` trùng khớp hoàn toàn với `condition_clean == 'unknown'` trên dữ liệu thật
  (không có nhãn condition lạ), khác nhau chỉ ở dữ liệu giả lập test.

Kiểm thử: 23/23 test pass (thêm test cờ IQR, ngưỡng chỉ học từ train, condition_missing,
nguồn hãng, gia đình hãng). Validator 33/33 PASS; giữ 243.467/295.451 dòng như trước.

Còn chờ M3: max_year 2027, bật dedup VIN, cách điền cylinders, seller_type. Cần M3 ghi
4 cột cờ mới vào DATA_CONTRACT (vùng `docs/` của M3, M1 không tự sửa).

## 24/11/2026 · Ngày 2 (tối) — Khớp DATA_CONTRACT 1.1 của M3 (nhánh `feature/m3-data-2026`)

Đọc bảng theo dõi (Drive, M3 sửa 24/11) + nhánh mới của M3. M3 đã chốt: **năm model tới 2027**
và `year ≤ posting_year + 1`; cờ `condition_missing`, `cylinders_was_missing` dạng **boolean**;
`seller_type` (private/dealer/unknown, `owner` → `private`); xử lý VIN bằng **chữ số kiểm tra
49 CFR 565.15** (`src/core/vin_reposts.py`) và chia tập theo **nhóm xe** (`split_manifest.py`);
One-Hot cho cả `manufacturer_clean` và `state`. M1-07 có thêm "tuổi xe bậc 2".

### Đã làm
- Đổi 4 cờ sang `bool` (trước là int8, validator mới của M3 sẽ FAIL).
- Thêm `cylinders_was_missing` (ghi sau khi tách số và quy xe điện = 0, trước khi điền median)
  để TV3 điền lại trong từng fold: 63.703 dòng.
- Thêm `seller_type`: dealer 174.510 / private 68.957. Giá trung vị dealer 13.495 vs private 7.500.
- Thêm quy tắc `year ≤ posting_year + 1` (hiện chưa loại dòng nào vì max_year vẫn 2022 trên nhánh M1).
- **M1-07**: thêm `car_age_squared` vào FormulaStore (6 công thức), đặt đúng tên M3 dùng trong
  ablation → không lệch. Hồi quy log_price ~ car_age: R² = 0,034; thêm car_age²: **R² = 0,192**
  (đỉnh parabol ≈ 32 năm: xe trên ~32 tuổi lại tăng giá — xe cổ). Đưa vào slide Bài 5.
- Validator: bản hiện tại 33/33 PASS; **bản 1.1 của M3 (chạy trong worktree tạm) 36/36 PASS**.

### Ước lượng khi chuyển max_year = 2027 (chạy thử, chưa đổi config — config là vùng M3)
| | max_year 2022 | max_year 2027 |
|---|---|---|
| Số dòng | 243.467 | **272.563** (+29.096) |
| Giá trung vị | 11.749 | 12.995 |
| car_age min | 4 | 0 |
Xe đời 2023–2027: 9.587 / 8.388 / 6.807 / 3.985 / 329. Không dòng nào vi phạm `year ≤ posting_year + 1`.

### Còn lại (cần M1 làm tiếp)
1. Gộp nhánh M3 (`feature/m3-data-2026`) vào nhánh M1 để có max_year 2027 + validator/manifest mới.
2. Xuất `data/processed/vin_candidates_local.parquet` (listing_id, VIN, posting_date sau lọc nghiệp
   vụ, trước gộp tin) — chỉ lưu nội bộ, không lên Git. M3 tạo manifest; M1 lọc ABT theo ID được giữ
   và lấy `split_set` từ manifest (thay `assign_production_splits` + bỏ `dedup_by_vin` của M1).
3. Báo số dòng + giá trung vị trước/sau gộp VIN **theo seller_type** (yêu cầu M1-11 / hợp đồng).

## 24/11/2026 · Ngày 2 (khuya) — Gộp nhánh M3, năm 2027, luồng manifest VIN

- Gộp `origin/feature/m3-data-2026` vào nhánh M1 (commit `d31f647`, không xung đột).
  Có `max_year = 2027`, validator 1.1, `vin_reposts.py`, `split_manifest.py`.
  PR #1 đã được gộp vào `feature/m3-models` (`228c7b8`).
- **Bỏ cách gộp VIN riêng của M1** (`dedup_by_vin`, `--dedup-vin`): theo hợp đồng 1.1, M3 quyết định
  bằng chữ số kiểm tra VIN. Pipeline chạy 2 lượt:
  1. `pipeline_m1` → ABT phát triển + `vin_candidates_local.parquet` (listing_id, VIN, posting_date
     sau lọc nghiệp vụ, trước gộp; trong `data/processed/` đã gitignore).
  2. M3: `split_manifest --vin-listings ...` → manifest.
  3. `pipeline_m1 --split-manifest <file>` → chỉ giữ ID trong manifest, `split_set` lấy từ manifest;
     manifest cũ (có ID không còn trong ABT) bị từ chối.
- Sheet 03 có bảng trước/sau gộp VIN theo `seller_type` (`m1_vin_report.csv`).

### Số liệu thật (manifest chạy thử bằng code của M3, chưa phải manifest chính thức)
| | Trước gộp | Sau gộp |
|---|---|---|
| Số dòng (2027) | 272.563 | **194.083** (65,7% dữ liệu gốc) |
| Giá trung vị | 12.995 | 10.999 |

| seller_type | Trước | Sau | Bị gộp | % | Trung vị trước → sau |
|---|---|---|---|---|---|
| dealer | 201.081 | 124.027 | 77.054 | **38,3%** | 14.999 → 13.500 |
| private | 71.482 | 70.056 | 1.426 | 2,0% | 7.600 → 7.500 |

Trạng thái VIN: qua chữ số kiểm tra 160.938; thiếu 109.455; sai dạng 1.594; không qua kiểm tra 571;
giữ chỗ 5. Split theo nhóm: 135.842 / 29.136 / 29.105. Validator 1.1: 36/36 PASS.

**Ý nghĩa cho báo cáo:** đại lý đăng lại cùng một xe rất nhiều lần (38% tin đại lý là tin lặp). Không gộp
thì cùng một xe nằm ở cả train và test → R² ảo. Sau gộp còn 194.083 dòng: dưới mốc 200k M1 tự đặt
nhưng trên ngưỡng R1 của nhóm (100k). Giá trung vị giảm vì tin lặp chủ yếu là xe đại lý giá cao.

### Lỗi phát hiện khi rà soát
- **2 VIN thật từ dữ liệu nằm trong `tests/test_m1_pipeline_smoke.py`** (từ commit `1f2c9f7`, đã lên
  GitHub qua PR #1). Đã thay bằng VIN mẫu công khai (qua chữ số kiểm tra, kiểm tra không có trong
  dữ liệu). Lịch sử Git cũ vẫn còn → báo M3 quyết định có cần viết lại lịch sử không.
  Bài học: quét cả chuỗi 17 ký tự giống VIN khi rà diff, không chỉ SĐT/URL.

Kiểm thử: 32/32 (cả test M3), thêm test manifest đặt split_set, báo cáo VIN theo người bán,
từ chối manifest cũ.

## 25/11/2026 — Quyết định của M3 về dữ liệu thật trong lịch sử Git

- M3: M1 đẩy bản đã thay dữ liệu mẫu lên nhánh M1; M3 kiểm tra để bản mới nhất của hai nhánh
  (`feature/m3-models`, `feature/m1-data-workbook`) sạch, chạy test rồi **squash vào `main`**.
  Dữ liệu thật trong lịch sử PR #1 được ghi nhận riêng, thống nhất sau nếu cần xóa.
  (Lúc kiểm tra 25/11: `main` và `feature/m3-data-2026` sạch; M3 đã gộp PR #3 vào `main`.)
- Quét lại TOÀN BỘ file theo dõi bởi Git (không chỉ diff) với danh sách VIN của dữ liệu gốc →
  phát hiện thêm **số điện thoại thật** (xuất hiện trong 284 tin, có lẽ của một đại lý) trong
  test ẩn dữ liệu cá nhân của `tests/test_m1_pipeline_smoke.py` (cũng từ commit `1f2c9f7`).
  Đã thay bằng số hư cấu dải 555-01xx. Chuỗi `12345678901234567` trong code M3 là VIN giữ chỗ,
  không phải dữ liệu cá nhân.
- Ghi nhận cho M3: commit `1f2c9f7` chứa 2 VIN thật + 1 số điện thoại thật.

## 26/11 — Gửi danh sách VIN cho TV3 để khóa manifest v0.9
- Bản `vin_candidates_local.parquet` cũ chỉ còn 769 dòng VIN rỗng do một lần chạy test ghi đè, nên phải chạy lại lượt 1 trên dữ liệu thật.
- Bản mới có 272.563 dòng, 163.108 dòng có VIN, `listing_id` không trùng, gồm 3 cột listing_id/VIN/posting_date.
- Chạy thử bằng code TV3 ra 194.083 dòng (train 135.842, val 29.136, test 29.105), khớp lần đo 25/11.
- File được gửi riêng qua Drive, không đưa lên Git vì có VIN. Mỗi khi đổi luật làm sạch trước bước VIN thì phải xuất lại file này.
- Bài học: chạy test có thể ghi đè file trong `data/processed/`. Kiểm tra số dòng trước khi gửi file cho người khác.

## 26/11 — ABT v0.9 cho H02 (dùng manifest TV3 đã khóa)
- TV3 gửi `split_manifest_v0_9.parquet`: 194.083 dòng, `listing_id` không trùng, mọi ID đều có trong danh sách VIN của M1.
- Lượt 2: `pipeline_m1 --split-manifest ... --out used_cars_clean_v0_9.parquet --store formula_store_v0_9.joblib`.
  - ABT có 194.083 dòng × 29 cột, không còn cột VIN, split khớp manifest 100%.
  - Chia: train 135.842 / val 29.136 / test 29.105.
- Gộp tin theo người bán:
  - dealer: 201.081 → 124.027 (gộp 38,3%), giá trung vị 14.999 → 13.500.
  - private: 71.482 → 70.056 (gộp 2,0%), giá trung vị 7.600 → 7.500.
  - Tổng: 272.563 → 194.083 (gộp 28,8%), giá trung vị 12.995 → 10.999.
  - Ý cho báo cáo: đại lý đăng lại cùng một xe rất nhiều lần, nên nếu không gộp thì mô hình bị lệch về xe đại lý giá cao.
- Validator: 36/36 PASS, READY FOR HOT-SWAP. Workbook xuất lại có bảng VIN theo người bán ở Sheet 03.
- **Đã tìm ra nguyên nhân file VIN bị hỏng:** `test_m1_pipeline_passes_handoff_validation` gọi `main()` mà không truyền `--vin-out`/`--vin-report`, nên mỗi lần chạy test lại ghi đè file VIN thật và xóa báo cáo VIN thật.
  - Sửa: test truyền đường dẫn trong `tmp_path`.
  - Kiểm tra bằng md5 trước/sau khi chạy pytest: file thật không đổi. 32/32 test PASS.

## 26/11 — Báo cáo gộp VIN: thêm năm model và odometer theo người bán
- `vin_report` có thêm năm trung vị và odometer trung vị trước/sau gộp. Phần này nằm ngoài yêu cầu hợp đồng 1.1, vốn chỉ đòi số dòng và giá.
- Kết quả trên ABT v0.9:

| Người bán | Năm (trước → sau) | Odometer (trước → sau) | Giá (trước → sau) |
|---|---|---|---|
| dealer | 2016 → 2016 | 104.044 → 106.712 | 14.999 → 13.500 |
| private | 2011 → 2011 | 128.000 → 128.000 | 7.600 → 7.500 |
| Tổng | 2015 → 2015 | 109.131 → 113.430 | 12.995 → 10.999 |

- **Ý cho báo cáo (hiệu ứng cơ cấu):**
  - Trong từng nhóm, giá chỉ giảm nhẹ: dealer −10%, private −1%. Nhưng giá trung vị toàn bộ giảm tới 15%.
  - Lý do: tỷ trọng tin dealer giảm từ 73,8% xuống 63,9%. Dealer có giá cao hơn nên khi tỷ trọng giảm, giá chung kéo xuống.
  - Tin dealer bị đăng lại thường là xe giá cao hơn và đi ít hơn một chút. Năm model không đổi.
  - Kết luận: không gộp thì mẫu bị lệch về phía tin đại lý.
- Kiểm tra: 32/32 test PASS, validator 36/36 PASS. ABT v0.9 không đổi, chỉ `m1_vin_report.csv` có thêm cột. Workbook Sheet 03 đã xuất lại.

## 27/11 — M1-08: Bảng nhãn chuẩn ở Sheet 05
- `build_label_table` liệt kê cho từng cột phân loại: mỗi nhãn sau chuẩn hóa, mã Ordinal (nếu có), số dòng, % dòng, số dòng train và các nhãn gốc đã gộp vào.
  - Các cột: condition, title_status, year_era, fuel, transmission, drive, type, seller_type, manufacturer.
  - Nhãn gốc được lấy thẳng từ luật trong code (`MANUFACTURER_ALIASES`, owner → private), nên bảng không lệch khỏi code.
- Trên ABT v0.9 bảng có 108 dòng nhãn. Những điểm đáng đưa vào báo cáo:
  - **condition:** `unknown` chiếm 37,7%, là nhãn lớn nhất. Nhãn này không có mã thứ tự và được mã hóa riêng bằng cờ `condition_missing`.
  - **title_status:** `clean` chiếm 92,3%. `parts only` chỉ có 89 tin (0,05%) → nhãn hiếm. Mã thứ tự chỉ là thực nghiệm, Exp 3 sẽ đối chứng với One-Hot.
  - **drive:** `unknown` chiếm 24,9%, còn nhiều hơn rwd (14,6%).
  - **manufacturer:** 60 hãng. Có 4 nhóm cách viết được gộp: chevy/chev → chevrolet; benz/mercedes → mercedes-benz; vw/volkswagon → volkswagen; rover/landrover → land rover. Lamborghini chỉ có 3 tin (2 tin ở train) → TV3 cần xử lý nhãn hiếm hoặc chưa từng gặp khi One-Hot.
  - **seller_type:** chỉ còn dealer và private (nhãn owner đã gộp vào private).
- `state` (51 bang) không đưa vào bảng vì chỉ chuyển về chữ thường.
- Kiểm tra: thêm test mỗi cột đủ nhãn và tổng số dòng đúng, mã condition tăng dần, `unknown` không có mã, chevy được gộp vào chevrolet. 71/71 test PASS. Đã xuất lại Workbook từ ABT v0.9.

## 28/11 — Làm theo yêu cầu TV3 sau khi xem phần dư H02 (chuẩn bị ABT v1.0)
**1. Lọc tin giá ảo, tin rác (tầng 1b, `formatter.filter_fake_listings`).** Bước này chạy TRƯỚC khi xuất VIN.

| Luật | Số dòng bị loại (trước gộp VIN) |
|---|---|
| Giá giữ chỗ 123456 | 12 |
| price == odometer (ví dụ 143.412) | 134 |
| model là quảng cáo chung ('all makes and models', 'any make', 'all types', 'cars for sale', 'public auto auction') | 238 |

- Tổng: 272.563 → 272.179 dòng (−384).
- Đuôi giá ≥ 100k chỉ giảm 1.005 → 989. Phần lớn đuôi cao là giá đại lý thật (139.997, 134.997...). Vì vậy tỷ trọng MSE của đuôi có thể giảm ít, cần TV3 đo lại.
- Tin model rác thực ra là tin **giá thấp** (trung vị 500–3.000), không nằm ở đuôi cao. Vẫn loại vì chúng không mô tả một chiếc xe cụ thể.
- Chưa lọc giá 12345 (64 tin, 29 tin là cùng một chiếc SL600 đời 1995). Giá này hợp lý cho xe đó nên cần TV3 quyết thêm. Các giá lặp chữ số như 22222 hay 33333 cũng chưa lọc.
- Hạn chế: vài tin price == odometer là số tròn (ví dụ 10.000/10.000) và có thể trùng thật. Ảnh hưởng chỉ 0,05% số dòng.

**2. Cứu thêm hãng xe tải thương mại.**
- Thêm freightliner (gồm frht), international (gồm intl, navistar), kenworth, peterbilt, hino, cùng mack, western star, sterling cho đủ nhóm.
- Cứu thêm từ đầu cột model khi title không có năm, ví dụ '*kenworth* t680'. `manufacturer_source` có thêm giá trị 'model'.
- Trên file gốc: số dòng còn thiếu hãng giảm 6.742 → 3.990 (−41%). Cứu từ title 5.597 dòng (trước là 4.050), cứu từ model 1.205 dòng.
- Trong ABT trước gộp VIN: freightliner 536, international 676, hino 151, peterbilt 120, kenworth 100, sterling 30, mack 24, western star 9. Giá trung vị 25–49 nghìn USD, không nằm ở đuôi cao.

**3. Ba lỗi nhỏ.**
- `feature_engineer`: LaTeX của car_age² bị một ký tự TAB thay cho `\t`, do bản vá trước dùng chuỗi thường. Đã sửa và thêm test để không công thức nào chứa ký tự điều khiển.
  - Lý do của car_age² bỏ số cứng −0,45/−0,19 vì đã cũ. Số mới trước gộp VIN: Spearman −0,55, Pearson −0,30; trên v0.9: −0,53 và −0,24.
- Sheet 06 bỏ `.corr()` và scipy, chuyển sang dùng `correlate_pairs` của TV2.
  - Số liệu khớp scipy đến 1e-12.
  - Bảng có thêm KTC 95% của Pearson và phương pháp TV2 đề xuất.
- Pipeline xuất thêm `vehicles_exp0_thin.csv`: 3 cột id/year/odometer nguyên văn, 295.451 dòng, id duy nhất, 6,9 MB.
  - TV3 truyền file này vào `--raw-csv` để Exp0 chạy bằng dữ liệu gốc thật thay cho proxy.
  - Đã thử `read_raw_exp0_features`: ghép đủ 272.179/272.179 id.

**Kiểm tra.**
- 73/73 test PASS. Test không chạm vào `data/processed` (kiểm bằng md5).
- Validator 36/36 PASS trên ABT trước gộp VIN.
- Danh sách VIN mới có 272.179 dòng (163.086 dòng có VIN); manifest thử ra 193.707 dòng.
- Gửi TV3 `vin_candidates_local.parquet` và `vehicles_exp0_thin.csv` để khóa `split_manifest_v1.parquet`.

## 28/11 (chiều) — Làm theo 6 mục TV3 chốt cho nhóm hãng 'unknown' (chuẩn bị ABT v1.0)
Đầu vào: 2.722 dòng `unknown` trong ABT trước gộp VIN, chia 5 nhóm (xem mục 28/11 sáng). TV3 chốt cả 5 nhóm, và giá 12345 thì **giữ, không lọc**: giá này nằm sát trung vị thị trường, lọc cứng dễ xóa oan. Chỉ lọc các ca chắc chắn giả (123456, price == odometer, model rác).

**Cách khớp vẫn giữ như cũ:** chỉ so ở **đầu** title (sau năm) hoặc **đầu** cột model. Khi phân tích, gần như toàn bộ từ khóa của các nhóm đều nằm ở hai vị trí này (ví dụ nhóm 1: 158/170 dòng, nhóm 2: 128/131 dòng). Khớp ở giữa chuỗi dễ nhầm, ví dụ 'holiday rambler' là RV chứ không phải hãng Rambler.

**Nhóm 1 · Hãng xe tải/van/bus thương mại → hãng riêng (`OTHER_COMMERCIAL_BRANDS`).** 207 dòng, giá trung vị 26.883.
- brightdrop, autocar, workhorse, blue bird/bluebird, am general, thomas built, ic bus, mci, ud trucks, grumman, vpg, e-one, seagrave, stewart-stevenson.
- kw → kenworth (thêm vào bảng xe tải của buổi sáng).
- Chữ 'military' không phải tên hãng nên giữ `unknown`. Riêng hmmwv/humvee suy ra am general (nhóm 4).

**Nhóm 2 · Lỗi chính tả → hãng chuẩn (`MISSPELLED_BRANDS`).** Chỉ đưa vào các cách viết đếm thấy thật trong dữ liệu:
- volkswagon/volkwagen/wolkswagen;
- hyundia/hyndai/hyyundai/hyunday;
- izuzu, cheverolet/chevorlet/cheverlot, nissian/nisson, mercedez/mercadez, infinti/infinite, porche, chrystler, cadilac, lincon/lincold, lexis, mazada/mazdo, suburu, studabaker, ponitac.
- Thêm viết tắt mb/mbz → mercedes-benz, chev → chevrolet.
- Cột model bỏ năm 2 hoặc 4 chữ số ở đầu ('86 chevorlet c10' → chevrolet).
- Bảng nhãn chuẩn Sheet 05 tự ghi các cách viết đã gộp này.

**Nhóm 3 · Hãng cổ hoặc đã ngừng → hãng riêng (`CLASSIC_BRANDS`).** 518 dòng, giá trung vị 11.450.
- Lớn nhất: mg 135, triumph 92, studebaker 45, austin-healey 26, daihatsu 26, amc 22.
- shelby 20 dòng, giá trung vị 69.500. Đúng điều TV3 lo: tách ra để `unknown` không lẫn xe cổ đắt tiền.
- austin-healey tách riêng khỏi austin vì là hai thương hiệu khác nhau.
- Thêm ineos (Grenadier, 9 dòng, trung vị 79.700). Đây là hãng mới, không có trong danh sách 42 hãng của Craigslist.
- Hạn chế: Triumph cũng sản xuất xe máy, có 1 tin 'street triple' bị tính vào hãng triumph.

**Nhóm 4 · Suy hãng từ tên dòng xe 1-1 (`MODEL_NAME_BRANDS`).** Nguồn ghi riêng là `manufacturer_source = 'model_name'`.
- Chỉ đưa vào tên thuộc duy nhất một hãng: corvette/camaro/silverado → chevrolet; mustang/f150/super duty → ford; camry/tacoma → toyota; wrangler → jeep...
- Giữ `unknown` cho tên dùng chung: sprinter (Mercedes/Dodge/Freightliner), 1500/2500/3500, e350 (Ford hay Mercedes), ranger (Ford/Polaris).
- Cũng giữ `unknown` cho tên trùng RV: sierra, outback, forester.
- Có test bảo đảm không tên nào thuộc 2 hãng.
- Thứ tự cứu: tên hãng ở title → tên hãng ở model → tên dòng xe ở model → tên dòng xe ở title.
- Kết quả: 509 dòng trong ABT (ford 200, chevrolet 147, toyota 37, jeep 27, mazda 26...).

**Nhóm 5 · Loại xe không phải ô tô (`formatter.filter_non_car`).** Sheet 03 ghi dòng log "Loại ngoài phạm vi định giá ô tô".
- Từ khóa gồm:
  - hãng RV (keystone, winnebago, jayco, forest river, thor, fleetwood...) và chữ rv/camper/motorhome;
  - rơ-moóc, kể cả rơ-moóc sơ-mi (wabash, great dane, dry van);
  - xe máy/ATV (yamaha, polaris, kawasaki, can am, ducati, ktm);
  - xe golf (golf cart, club car, ezgo, cushman), food truck, thuyền, máy công trình/nông nghiệp (kubota, forklift, kalmar).
- **Chỉ xét dòng chưa rõ hãng (`none`) hoặc hãng chỉ suy từ tên model (`model_name`).** Ô tô có hãng rõ mà ghi 'with camper shell' thì không bị loại. Lý do xét cả `model_name`: 'charger bass boat' (thuyền), 'cherokee by forest river' (RV) và 'avenger primtime trailer' (rơ-moóc) bị nhóm 4 suy nhầm thành dodge/jeep, nhưng vẫn bị loại đúng.
- Bỏ cụm 'trade for …' và 'with/and trailer' trước khi so khớp. Có 6 tin được giữ đúng nhờ vậy, ví dụ 'f150 … trade for motorhome', 'f650 … with available trailers'.
- Bị loại 367 dòng (356 `none` + 11 `model_name`), giá trung vị 12.900. Đã đọc toàn bộ danh sách, không thấy ô tô bị loại nhầm.
- Bước này chạy TRƯỚC khi xuất VIN.

**Kết quả lượt 1 (trước gộp VIN).**
- Số dòng: 272.179 → 271.812 dòng (−367).
- `unknown`: 2.722 → **901 dòng (−67%)**, còn 0,33% số dòng, giá trung vị 8.500.
- Số hãng: 111.
- Nguồn hãng: original 263.550 · title 5.596 · model 1.256 · model_name 509 · none 901.
- Trên file gốc: cứu từ title 6.428 dòng (sáng nay 5.597), từ model 1.578 (sáng nay 1.205), suy từ tên dòng xe 612.
- Phần `unknown` còn lại chủ yếu là:
  - tin không ghi hãng ('wheelchair handicap van', 'cargo van');
  - tin rao mua xe;
  - xe quân sự;
  - tin có title mở đầu bằng tên hãng nhưng không có năm (151 dòng, ví dụ 'mercedes benz sprinter 2004'). Luật 24/11 chỉ tin title có năm ở đầu nên chưa cứu nhóm này. Nếu TV3 muốn cứu, việc này không làm đổi tập dòng, nên không cần khóa lại manifest.

**Kiểm tra.**
- 75/75 test PASS. Test mới: `test_brand_groups_model_name_and_non_car_filter` (12 ca của 5 nhóm) và `test_model_name_table_is_one_to_one`. md5 cho thấy test không ghi vào `data/processed`.
- Sửa `test_m1_new_cleaning_rules`: dòng 'Smart key remote' vốn có model ngẫu nhiên 'camry' nên nay suy ra toyota. Đặt model rỗng để test vẫn kiểm đúng điều cần kiểm.
- Validator 36/36 PASS, READY FOR HOT-SWAP.
- File gửi TV3, đều không rỗng:
  - `vin_candidates_local.parquet`: 5,3 MB, 271.812 dòng, 162.924 dòng có VIN, khớp đủ listing_id của ABT.
  - `vehicles_exp0_thin.csv`: 6,9 MB, 295.451 dòng, id duy nhất. `read_raw_exp0_features` ghép đủ 271.812/271.812 id.
- Workbook xuất lại: Sheet 03 có dòng loại ngoài phạm vi, Sheet 05 có 182 dòng.

## 28/11 (tối) — M1-10 · Chọn biến: diễn giải Sheet 06, VIF, lý do định lượng
Yêu cầu (bảng theo dõi): "Loại cột không có ý nghĩa, phân tích VIF và biến cộng tuyến". Tiêu chí đạt: có lý do định lượng, VIF được báo cáo và giải thích.

**Cách làm (`selector.selection_evidence`, Sheet 06).**
- Mỗi cột của ABT (29 cột) có đúng một dòng gồm: thước đo, số liệu, bằng chứng, và đề xuất riêng cho OLS/Ridge và cho cây (Giữ / Bỏ / Thử / Mục tiêu). "Thử" nghĩa là TV3 quyết bằng CV.
- Mọi số tính trên **tập train** (190.268 dòng), vì chọn biến cho mô hình không được dùng thông tin val/test (cùng quy ước với TV2). Có test chứng minh: xáo giá ở val/test thì bảng không đổi.
- Thước đo đặt trên cùng thang "tỷ lệ phương sai log_price giải thích được":
  - biến số: r²;
  - biến phân loại: ω² (η² hiệu chỉnh theo số nhãn), lấy từ bộ máy `association` của TV2;
  - đóng góp của một biến: R² OLS tăng thêm khi thêm biến đó (Bài 5).
- Câu diễn giải sinh từ số liệu, không ghi cứng, nên khi xuất lại trên ABT V1.0 chữ vẫn khớp số.
- Dùng lại hàm của nhóm: `correlate_pairs` (TV2), `categorical_association_table`/`eta_squared` (TV2), `compute_vif_table` (TV3), `vn_number` (TV2).
- Sheet 06 xếp lại theo thứ tự: từ điển cột → **quyết định chọn biến** → VIF theo bộ biến kèm diễn giải → tương quan với log_price kèm ghi chú p-value → ma trận.

**Phát hiện chính (ABT trước gộp VIN, tập train). Nên đưa vào báo cáo/slide.**

| Phát hiện | Số liệu | Đề xuất |
|---|---|---|
| year trùng car_age | r = −1,000; VIF ≈ 86.000, vì mọi tin đăng năm 2026 nên car_age = 2026 − year | Bỏ year và posting_year (posting_year chỉ có 1 giá trị) |
| Tuổi xe tác động theo đường cong | Spearman −0,55 so với Pearson −0,30. R² chỉ car_age = 9,2% → thêm car_age² = **29,8%** | Giữ car_age² cho OLS/Ridge (Bài 5 · đa thức). Cây không cần |
| car_age và car_age² cộng tuyến | VIF 16,2 / 12,0; trừ trung bình car_age trước khi bình phương thì còn 6,5 / 4,4 | Đây là cộng tuyến cấu trúc của đa thức, không phải trùng thông tin → vẫn giữ |
| **odometer mạnh hơn log_odometer** | r² 28,6% so với 13,2%; thêm log vào bộ đã có odometer chỉ tăng R² 0,02 điểm | Nhánh tuyến tính dùng odometer; log_odometer để "Thử". TV3 đang dùng log_odometer trong `LINEARIZED_NUMERIC` → báo TV3 |
| Vì sao log_odometer yếu | 1,5% dòng có odometer < 1.000 (giá trung vị 29.600 USD, phần lớn là xe mới) là điểm đòn bẩy của log; bỏ các dòng này thì r = −0,52 | Khớp với nhận xét độ nhạy của TV2 |
| miles_per_year đóng góp nhỏ | r² riêng 1,0%; thêm vào bộ số chỉ tăng R² 48,07% → 48,22% | Thử, ưu tiên thấp |
| model_clean quá nhiều nhãn | ω² 46,4% nhưng 20.496 nhãn, trong đó 18.052 nhãn có < 10 dòng train | Bỏ ở nhánh chính. Mã hóa theo mục tiêu là phần mở rộng |
| region lồng trong state | 387/398 vùng nằm gọn trong 1 bang; ω² 8,1% so với state 5,4% | Thử thay state, không dùng cả hai |
| year_era trùng một phần tuổi xe | Thêm vào car_age + car_age²: R² 29,8% → 32,6% | Thử cho OLS/Ridge. Cây thì thừa |
| transmission yếu | ω² 0,2% (91,6% xe số tự động) | Thử |
| seller_type có tín hiệu | ω² 9,2%, TV3 chưa thử | Thử |
| price_outlier_iqr là rò rỉ | η² 6,5% vì cờ tính từ price | Bỏ, chỉ dùng để thử lọc train |
| split_set không phụ thuộc giá | η² = 0,0002% | Kiểm tra chéo: chia tập không rò rỉ |

**Kiểm tra.**
- 76/76 test PASS. Test mới `test_selection_table_covers_every_column_with_train_only_evidence` kiểm 3 điều: phủ đủ 29 cột, quyết định thuộc miền cố định, và chỉ dùng train. md5 cho thấy test không ghi vào `data/processed`.
- Workbook xuất lại từ ABT trước gộp VIN: Sheet 06 có 115 dòng, cột bằng chứng được bật xuống dòng.
- Khi có ABT V1.0 (sau manifest) chỉ cần xuất lại, số và câu diễn giải tự cập nhật.
- Hạn chế:
  - R² ở đây là R² OLS **trên train**, chưa phải CV, nên chỉ là căn cứ ban đầu. Kết luận cuối cùng là thí nghiệm của TV3 (Exp 1–4).
  - Ngưỡng 0,99 / 1% / 0,5 điểm / 1.000 nhãn là ngưỡng kinh nghiệm và được ghi ngay dưới bảng.

## 29/11 — M1-12 · Diễn giải Sheet 00–05: mỗi xử lý có hành động, cơ sở và tác động
Tiêu chí (bảng theo dõi): "Mỗi xử lý có hành động, cơ sở và tác động số dòng/cột".

**1. Log không còn bước ẩn.**
- Trước đây, bước tạo 6 đặc trưng và bước gán `split_set` không ghi log, nên số cột nhảy 33 → 40 mà không có dòng nào giải thích. Nay:
  - `feature_engineer.run` ghi một dòng cho mỗi công thức (+1 cột), lý do lấy từ FormulaStore;
  - pipeline ghi thêm dòng "Gán split_set train/val/test" kèm tỷ lệ và nguồn chia tập (manifest hoặc theo ID).
- Sửa `parse_dates`: dòng log ghi 31 → 31 cột, nay đúng là 30 → 31.
- Test `test_log_chain_has_no_hidden_steps_and_every_step_has_basis` kiểm trên cả 2 lượt:
  - dòng/cột "trước" của mỗi bước bằng dòng/cột "sau" của bước trước;
  - bước cuối khớp kích thước ABT;
  - bước nào cũng có căn cứ.
- Log thật: 39 bước, nối liền 295.451 × 22 → 271.812 × 29.

**2. Sheet 00 có nhật ký đọc được (`workbook_notes.readable_log`).**
- Các cột: Hành động | Cơ sở (lý do) | **Căn cứ** (slide hoặc hợp đồng, khớp theo loại thao tác) | dòng/cột trước–sau | **Tác động**. Ví dụ tác động: "−12.825 dòng (4,47%)", "+1 cột", "sửa/gắn 6.428 dòng".
- Sheet 02, 03, 04 dùng cùng bảng này, lọc theo sheet. Sheet 04 có thêm nhật ký tạo đặc trưng.

**3. Câu diễn giải tự sinh ở đầu Sheet 00, 02, 03, 04, 05 và cuối Sheet 01.** Không ghi cứng con số, nên xuất lại trên V1.0 tự đúng. Có thể dùng thẳng cho báo cáo:
- **Sheet 00:** 295.451 → 271.812 tin (92,0%); 22 → 29 cột. Sheet 02 bỏ 8.242 tin (2,8%), Sheet 03 bỏ 15.397 tin (5,2%). Ba bước bỏ nhiều nhất: lọc miền giá (−12.825), thiếu odometer (−4.023), odometer quay vòng (−2.170).
- **Sheet 01:** 41 cột gốc, giữ 16, bỏ 25. Liệt kê các cột khuyết ≥ 30% (size, county 100%; condition 45,9%; VIN 41,0%...).
- **Sheet 02:**
  - Hãng: 97,0% có sẵn, cứu được 7.361 tin (title 5.596, model 1.256, model_name 509), còn 901 tin `unknown` (0,33%).
  - condition: thiếu 45,9%.
  - cylinders: 26,8% giá trị đã điền.
  - drive: `unknown` 22,5%.
- **Sheet 03:** lọc tin giả hoặc ngoài phạm vi −751. Giá trung vị 12.995 USD. Cờ IQR 1,64%, đều giữa các tập (train 1,60% / val 1,72% / test 1,72%).
  - Khi có manifest, Sheet 03 tự thêm câu về gộp VIN theo loại người bán: số dòng, giá trung vị, tỷ trọng tin đại lý.
  - Câu về hiệu ứng cơ cấu chỉ hiện khi tỷ trọng tin đại lý đổi ≥ 1 điểm.
- **Sheet 04:**
  - log_price: skew 2,54 → −0,32.
  - **log_odometer: skew 0,58 → −4,56**, log làm lệch trái mạnh vì các xe có odometer gần 0. Khớp với phát hiện của Sheet 06.
  - Phân bố year_era: Classic 6,1%, Old 20,6%, Mid 31,9%, Modern 41,4%.
- **Sheet 05:** condition `unknown` 45,9%; 70/111 hãng là nhãn hiếm (< 0,1%). Nhắc TV3 kiểm nhãn chưa gặp ở val/test.

**Kiểm tra.**
- 84/84 test PASS. Số test tăng vì đã gộp `main` có test của TV3. Có thêm test Sheet 00–05 phải có câu diễn giải và có cột Căn cứ/Tác động. md5 cho thấy test không ghi vào `data/processed`.
- Chạy lại lượt 1: `vin_candidates_local.parquet` và `vehicles_exp0_thin.csv` **giống hệt từng byte** bản đã gửi TV3 (cùng md5), nên không cần gửi lại. Validator 36/36.
- Workbook xuất lại, đủ 9 sheet.
- Còn lại của M1-12: khi có ABT V1.0 thì xuất lại và đọc soát câu chữ một lần nữa.

## 29/11 — M1-14 · `main_pipeline.py`: một lệnh chạy từ đầu đến cuối, tự ghi lịch sử
Tiêu chí (bảng theo dõi): "Chạy từ đầu đến cuối, tự ghi bảng lịch sử biến đổi".

**Lệnh** (từ gốc repo):
- `python -X utf8 main_pipeline.py`: tự dùng `data/processed/split_manifest_v1.parquet` nếu đã có; chưa có thì chạy bản phát triển.
- Thêm `--split-manifest <file>` để chỉ định manifest, `--no-manifest` để ép bản phát triển, `--profile` để chạy lại hồ sơ cột gốc (Sheet 01).

**Năm bước** (`src/data/main_pipeline.py`; `main_pipeline.py` ở gốc chỉ gọi vào đây):
1. Hồ sơ cột gốc. Tùy chọn, vì `workbook/01_Raw_Profile.csv` có trên Git, mặc định không ghi đè.
2. Làm sạch (`pipeline_m1`): bản chính thức nếu có manifest, bản phát triển nếu chưa.
3. Kiểm định bàn giao của TV3. **Lỗi thì dừng**, không xuất Workbook.
4. Xuất Workbook Sheet 00–07, giữ nguyên sheet 08 của TV3.
5. **Kiểm mọi file đầu ra tồn tại và không rỗng** (0 byte hoặc Parquet 0 dòng đều báo lỗi). Bước này rút từ lần test ghi đè file thật ngày 26/11.

**Lịch sử chạy** `data/processed/m1_run_history.csv` (cục bộ, không lên Git):
- Mỗi lần chạy thêm một dòng: thời điểm, commit, có sửa chưa commit hay không, chế độ, manifest kèm md5, số dòng gốc/ABT, số cột, số công thức, kết quả kiểm định, md5 của ABT/FormulaStore/VIN/Exp0/Workbook, thời gian, trạng thái.
- Sheet 00 hiển thị 20 lần chạy gần nhất. Bảng này dùng để đối chiếu phiên bản ở M1-16.
- Lần chạy lỗi cũng được ghi lại: "LỖI làm sạch" (ví dụ manifest cũ), "LỖI kiểm định", "LỖI file rỗng".
- Không chứa dữ liệu xe hay VIN, chỉ có đường dẫn tương đối và mã băm.

**Chạy thật (29/11):**
- Bản phát triển, 31 giây; 295.451 → 271.812 dòng × 29 cột; 6 công thức; kiểm định 36/36; trạng thái OK.
- md5 của file VIN và Exp0 trùng bản đã gửi TV3.
- Khi có manifest v1 chỉ cần chạy lại đúng lệnh trên là ra ABT V1.0 (M1-11).

**Kiểm tra.**
- `tests/test_m1_main_pipeline.py` có 3 test, mọi đầu ra đều trỏ vào tmp:
  - chạy phát triển rồi chính thức: lịch sử 2 dòng, md5 khớp file, Sheet 00 có bảng lịch sử;
  - manifest cũ: dừng với mã 2, có ghi lịch sử, không tạo Workbook;
  - file rỗng hoặc Parquet 0 dòng bị từ chối.
- 87/87 test PASS (chạy với `-W error::FutureWarning`). md5 cho thấy test không đụng `data/processed` và `workbook/`.

## 01/12 — Sửa PR #9 theo review TV3; cứu 118 tin có title không năm; TV3 khóa manifest V1.0
**Phản hồi của TV3 (01/12):**
- Đã khóa manifest V1.0: 193.399 tin, khớp từng byte với bản TV3 tạo lại từ file VIN gửi ngày 28/11.
- Sheet 06 (M1-10) được duyệt. Kết quả CV ủng hộ dùng **odometer + year_era + seller_type** cho nhánh tuyến tính, TV3 sẽ xác nhận lại trên tập train của V1.0.
- Đồng ý cứu ~151 tin có title không năm, với điều kiện chỉ điền hãng đang `unknown` và ID, VIN, ngày đăng, split giữ nguyên.
- PR #9: **yêu cầu sửa** (request changes) 2 điểm, xem dưới.

**1. PR #9 · Lỗi ghi đè V1.0 (TV3 tái hiện được).**
- Lỗi: chạy `main_pipeline.py --no-manifest` sau khi đã có V1.0 thì cả hai lần đều trả 0, nhưng ABT và Workbook V1.0 bị ghi đè, báo cáo gộp VIN bị xóa. Nguyên nhân: hai chế độ dùng chung đường dẫn đầu ra mặc định.
- Sửa: đường dẫn mặc định tách theo chế độ.
  - Bản chính thức ghi vào đường dẫn V1.0.
  - Bản phát triển ghi vào `data/processed/dev/` và `workbook/Project_Workbook_dev.xlsx`.
  - Nếu truyền tay đường dẫn V1.0 ở chế độ phát triển, lệnh bị từ chối với mã 4 và không ghi gì.
- Test hồi quy `test_dev_run_after_v1_never_overwrites_v1_outputs`, dùng đúng đường dẫn mặc định nhưng trỏ vào thư mục tạm:
  - chạy V1.0 (tự nhận manifest), rồi chạy `--no-manifest`: md5 của cả 7 file V1.0 giữ nguyên, báo cáo VIN vẫn còn;
  - truyền `--out` V1.0 ở chế độ phát triển: trả mã 4, ABT không đổi.

**2. PR #9 · Trạng thái trong Sheet 00.**
- Trước đây Workbook ghi trạng thái lần chạy hiện tại là "đang xuất Workbook", trong khi CSV ghi "OK".
- Nay ghi "OK" trước khi xuất, vì mọi kiểm tra trước đó đã đạt. Ô md5 Workbook ghi "xem m1_run_history.csv", vì một file không chứa được mã băm của chính nó.
- Nếu bước kiểm file sau khi xuất phát hiện lỗi, CSV được ghi lại thành "LỖI file rỗng".
- Dưới bảng lịch sử ở Sheet 00 có thêm một câu nói rõ CSV là bản cuối.

**3. Cứu hãng từ title không có năm** (bước cuối của `rescue_manufacturer`, nguồn riêng `title_no_year`).
- Chỉ điền hãng còn thiếu, khớp tên hãng ở đầu title đã làm sạch.
- Bỏ các tên mơ hồ: smart (smart key), mini (mini bike), mercury (động cơ thuyền), austin (thành phố), ram, international, workhorse... Bỏ thêm các khóa ngắn dưới 4 ký tự (mg, ud, kw, mb, geo...).
- **Giữ nguyên tập dòng ngay trong code:** `title_no_year` vẫn thuộc phạm vi bộ lọc "không phải ô tô" như khi còn là `none`. Kiểm trên dữ liệu thật: `vin_candidates` **giống hệt** bản đã gửi TV3 (271.812 dòng), nên manifest V1.0 vẫn khớp.
- Kết quả: cứu **118 tin**, chủ yếu mercedes-benz 26, chevrolet 14, ford 13, toyota 8. `unknown` giảm 901 → **783** (0,29%). Ước tính 151 tin ban đầu tính cả các tên mơ hồ, giờ bị loại có chủ đích.
- Hạn chế: "honda ct90" là xe máy nhưng được gán honda, và một tin quảng cáo liệt kê nhiều hãng được gán jeep. Cả hai không chứa từ khóa phi ô tô nên trước đây cũng không bị loại; tập dòng không đổi.
- Test thêm 3 ca: title không năm được cứu; title không năm nhưng là RV vẫn bị loại; tên mơ hồ "smart" không được cứu.

**Kiểm tra.**
- 88/88 test PASS với `-W error::FutureWarning`. md5 cho thấy test không đụng `data/processed` và `workbook/`.

**Việc tiếp:** nhận file `split_manifest_v1.parquet` của TV3, đặt vào `data/processed/`, chạy `python -X utf8 main_pipeline.py` để ra ABT V1.0 (M1-11). Kiểm 193.399 dòng, validator, báo cáo gộp VIN, rồi gửi TV2/TV3.

## 01/12 (chiều) — M1-11: xuất ABT V1.0 với manifest của TV3
- Nhận `split_manifest_v1.parquet` (md5 `da16316d…`): 193.399 tin, 3 cột (`listing_id`, `vehicle_group_id`, `split_set`), không trùng ID, tỉ lệ 70,0/15,0/15,0. Mọi ID đều có trong `vin_candidates`; 78.413 ID của `vin_candidates` không có trong manifest (là các tin bị gộp theo VIN).
- Chạy `python -X utf8 main_pipeline.py --profile` (chế độ chính thức, tự nhận manifest): thoát mã 0, 41,8 giây, lịch sử chạy dòng 2 ghi "OK".
- **Kết quả kiểm tra:**
  - ABT `used_cars_clean_v1.parquet`: **193.399 × 29**. Khớp 1–1 với manifest: không thừa, không thiếu ID, `split_set` trùng manifest ở mọi dòng (train 135.352 · val 29.048 · test 28.999). Không có cột VIN.
  - Validator 36/36, READY FOR HOT-SWAP.
  - `vin_candidates_local.parquet` và `vehicles_exp0_thin.csv` giống hệt bản gửi 28/11 (md5 `4ab19ef5…`, `d75efa10…`), nên tập dòng trước khi gộp không đổi.
  - Báo cáo gộp VIN `m1_vin_report.csv`: dealer 200.578 → 123.590 (−38,4%), private 71.234 → 69.809 (−2,0%), tổng 271.812 → 193.399 (−28,85%). Giá trung vị tổng 12.995 → 10.999 USD: tin đăng lại phần lớn là xe dealer đắt hơn.
  - Hãng `unknown` còn 762 tin (0,39%). Nguồn hãng: original 186.321 · title 4.586 · model 1.106 · model_name 506 · title_no_year 118.
  - Mọi file đầu ra khác rỗng. Workbook có 9 sheet. Sheet 00 ghi "OK" kèm ghi chú md5. Sheet 03 có nhận xét gộp VIN theo loại người bán. Sheet 08 chỉ có tiêu đề, phần này của TV3.
- **Lưu ý truy vết:** lịch sử ghi commit `b9f748c` kèm "có sửa chưa commit", vì bản sửa PR #9 và bước cứu `title_no_year` chưa commit. Sau khi commit nên chạy lại một lần để dòng lịch sử V1.0 trỏ đúng commit sạch. ABT dự kiến không đổi md5.
- **Sự cố khi xuất (đã sửa):** chạy `--profile` ghi lại `workbook/01_Raw_Profile.csv` từ `profile_raw`, mà hàm này để trống hai cột `keep_drop` và `reason`. Kết quả là toàn bộ quyết định viết tay ở M1-02 (41 cột) bị xóa, Sheet 01 của Workbook mất cột lý do. Phát hiện qua `git status` khi rà diff trước commit.
  - Khôi phục file từ git.
  - Thêm `carry_decisions`/`write_profile` trong `raw_profile.py`: ô quyết định trống ở bản mới lấy lại giá trị của bản cũ theo tên cột gốc. Cột gốc mới xuất hiện vẫn để trống và được in cảnh báo. `main_pipeline --profile` và `python -m src.data.raw_profile` đều dùng hàm này.
  - Test hồi quy `test_profile_rerun_keeps_handwritten_decisions`. Kết quả 89/89 PASS, test không đụng file thật.
  - Chạy lại V1.0 (lịch sử dòng 3, OK):
    - `01_Raw_Profile.csv` giữ nguyên từng byte so với git;
    - Sheet 01 có đủ 41 quyết định;
    - md5 ABT (`7d728efc…`) và báo cáo VIN không đổi so với dòng 2, cho thấy pipeline tất định.
  - md5 của `formula_store_v1.joblib` khác giữa hai lần chạy dù nội dung không đổi, vì joblib/pickle không cho ra cùng byte. Khi đối chiếu phiên bản (M1-16) nên dựa vào md5 ABT, không dựa vào md5 FormulaStore.
- **Bản V1.0 chốt để bàn giao** (lịch sử chạy dòng 4, 01/12 17:19):
  - chạy trên commit sạch `d2207d0`, cột "có sửa chưa commit" ghi "không";
  - kiểm định 36/36; ABT 193.399 × 29, khớp manifest 1–1;
  - md5 ABT `7d728efc…` không đổi so với các lần chạy trước;
  - Sheet 01 đủ 41 quyết định giữ/bỏ; `01_Raw_Profile.csv` không đổi so với git.
  - Gửi TV2/TV3 qua Drive riêng: `used_cars_clean_v1.parquet`, `formula_store_v1.joblib`, `m1_vin_report.csv`, `Project_Workbook.xlsx`.

## 01/12 (tối) — M1-12: đọc soát Sheet 00–06 trên Workbook V1.0
Đọc toàn bộ chữ của 7 sheet trên Workbook V1.0. Số liệu chính khớp nhau giữa các sheet: 295.451 → 193.399, Sheet 02 bỏ 8.242 + Sheet 03 bỏ 93.810 = 102.052, gộp VIN −78.413, `unknown` 762. Các lỗi tìm thấy đều đã sửa ở phần code sinh câu chữ, không sửa tay trong Workbook:

| # | Sheet | Lỗi | Sửa |
|---|---|---|---|
| 1 | 01 | Câu "giữ 16 cột, bỏ 25 cột" **sai**: 6 cột "giữ (phụ trợ làm sạch)" bị đếm là bỏ | Câu mới: "giữ 17 cột làm dữ liệu, 5 cột phụ trợ làm sạch (không bàn giao), bỏ 19 cột"; liệt kê cột chưa có quyết định nếu có |
| 2 | 01 | Lý do `seller_type` đã cũ ("chưa có trong hợp đồng, đề xuất thêm") | "đã vào hợp đồng 1.1 (cột tùy chọn), owner → private". Quyết định đổi từ "giữ (phụ trợ làm sạch)" thành "giữ", vì seller_type có trong ABT bàn giao (phát hiện ở lần kiểm tra lại) |
| 3 | 00/02 | Lý do loại dòng thiếu odometer đã cũ ("chưa thống nhất với TV3") | Ghi đúng lý do: điền theo nhóm trước khi chia tập sẽ rò rỉ; tỷ lệ thiếu nhỏ |
| 4 | 00/03 | Nhãn miền lọc khó đọc: `[500.0, 150000.0]` | `[500; 150.000]`; số trong lý do có dấu chấm nghìn (6.428/10.766, 738/241.427, 1.486) |
| 5 | 00/03 | Bước bỏ 12 tin hiện "(0,00%)" | "(< 0,01%)" |
| 6 | 00 | "Tỷ lệ giữ 65.5%" dùng dấu chấm thập phân | 65,5% |
| 7 | 02 | Số cứu hãng (6.316, đếm trên ABT) không khớp nhật ký (8.763, đếm lúc cứu), không có lời giải thích | Ghi rõ "đếm trên ABT", nhật ký đếm trước các bước lọc và gộp VIN; condition/cylinders cũng ghi "trên ABT" để khỏi lẫn với % khuyết gốc |
| 8 | 02 | Dòng "fuel / transmission / drive / type" chỉ hiện % khuyết của fuel (0,38) | Hiện khoảng 0,38–23,82; cả cột ghi một kiểu số Việt Nam (45,86 thay vì 45.86) |
| 9 | 05 | seller_type ghi "3 nhãn" trong khi dữ liệu có 2; manufacturer_clean ghi "~60 hãng" trong khi có 111 nhãn | "ít nhãn" / "nhiều nhãn"; ghi chú hợp đồng cho phép private/dealer/unknown |
| 10 | 05/06 | seller_type ghi "TV3 chưa thử", vai trò "Mô tả (EDA)" | Thêm kết quả CV của TV3 (01/12) ủng hộ odometer + year_era + seller_type cho nhánh tuyến tính, chờ xác nhận trên V1.0; vai trò "Đặc trưng (thử qua CV)". Cột quyết định vẫn "Thử" cho tới khi TV3 xác nhận |
| 11 | 00/06 | "7 cột cờ bổ sung", nhưng seller_type và car_age_squared không phải cờ | "7 cột bổ sung" |

- Kiểm tra lại lần 2 (rà toàn bộ diff) tìm thêm 2 lỗi: seller_type bị xếp là phụ trợ (dòng 1–2), cột % khuyết trộn số và chữ (dòng 8). Đã sửa.
- Test mới `test_proofread_fixes_v1`. 90/90 test PASS với `-W error::FutureWarning`, test không đụng file thật.
- Xuất lại V1.0 (lịch sử dòng 7): kiểm định 36/36, md5 ABT `7d728efc…` **không đổi**, vì các sửa chỉ chạm vào chữ.
- **Việc tiếp:** sau khi commit, chạy lại một lần trên commit sạch rồi mới gửi Workbook. Khi TV3 xác nhận CV trên V1.0 thì đổi "Thử" → "Giữ" cho year_era và seller_type ở cột OLS/Ridge của Sheet 06.
- **Bản V1.0 chốt để bàn giao, thay bản 17:19** (lịch sử chạy dòng 8, 01/12 17:39):
  - chạy trên commit sạch `ce4ce35`, gồm cả phần đọc soát M1-12;
  - kiểm định 36/36; ABT 193.399 × 29, khớp manifest 1–1; md5 ABT `7d728efc…` không đổi;
  - md5 Workbook `049f3822…`; Sheet 01 đủ 41 quyết định.
  - Gửi TV2/TV3 bản này, không gửi bản 17:19.

## 04/12 — Gửi gói ABT V1.0 cho TV2
- TV2 xin gói V1.0 để chạy lại phân tích và Power BI: Parquet, transform log cùng lần chạy, FormulaStore, Workbook, kèm nhãn phiên bản, mã băm và xác nhận đã dùng manifest chính thức của TV3.
- Kiểm lại: cả 5 file đều từ lần chạy 8 (01/12 17:39, commit `ce4ce35`) và chưa đổi từ đó. Nhật ký 41 bước kết thúc ở 193.399 dòng, đúng bằng số dòng ABT, nên là cùng một lần chạy.
- Tạo `data/processed/ABT_V1.0_ma_bam.txt` (gitignored) ghi nhãn phiên bản, md5 manifest, số dòng theo split, md5 và kích thước từng file, để gửi kèm gói. Thêm `m1_transform_log.csv` (md5 `c253b53f…`) vào gói, vì trước đó chưa có trong danh sách gửi.

## 04/12 (chiều) — TV3 xác nhận CV trên V1.0, cập nhật Sheet 06
- TV3 chạy CV trên train V1.0 cho 3 đề xuất của TV1 ở Sheet 06:
  - `odometer` gốc: cả hai nhánh mô hình tốt lên; TV3 bỏ giả thuyết `log_odometer` (điểm đòn bẩy của 1,6% xe < 1.000 dặm), đúng như Sheet 06 đã chỉ ra;
  - `seller_type`: cả hai nhánh tốt lên rõ;
  - `year_era`: giảm mạnh sai số OLS/Ridge, cây không cần.
- Kết quả TV3 chốt trên test V1.0 (28.999 xe): R² = 81,5%, RMSE = 6.375 USD, MAE = 3.244 USD (tốt hơn bản cũ khoảng 137 USD).
- Sửa ở code sinh Sheet 06, không sửa tay trong Workbook:
  - `year_era`: OLS/Ridge "Thử" → "Giữ", cây vẫn "Bỏ";
  - `seller_type`: "Thử" → "Giữ" ở cả hai nhánh; vai trò "Đặc trưng (thử qua CV)" → "Đặc trưng";
  - `odometer` đã là "Giữ/Giữ" từ trước; `log_odometer` giữ "Thử/Bỏ" vì TV3 chưa yêu cầu đổi;
  - ghi chú Sheet 06 và Sheet 05 ghi kết quả CV ngày 04/12 thay cho câu "chờ xác nhận".
- Test `test_selection_table...` kiểm thêm quyết định của year_era và seller_type. 90/90 test PASS, test không đụng file thật.
- Kiểm trên ABT V1.0 thật: còn 5 dòng "Thử" ở OLS/Ridge và 4 dòng ở cây.
- TV3 nhờ đổi `RANKING_FEATURES` trong `src/analysis/ranking.py` từ `log_odometer` sang `odometer` cho khớp `LINEARIZED_NUMERIC` mới trên `main`. File này của TV2, nên làm sau khi gộp PR #9, trên nhánh riêng tạo từ `main`, và báo TV2.
- **Bản V1.0 chốt để bàn giao, thay bản lần chạy 8** (lịch sử chạy dòng 9, 04/12 19:48):
  - chạy trên commit sạch `a4a3474`; kiểm định 36/36; ABT 193.399 × 29, khớp manifest 1–1;
  - md5 ABT `7d728efc…` và báo cáo VIN `1c1b6240…` **không đổi**, vì lần sửa này chỉ chạm vào chữ ở Sheet 05/06;
  - md5 `m1_transform_log.csv` đổi (`c253b53f…` → `f394c7ee…`): đối chiếu từng ô thì chỉ cột `timestamp` khác;
  - md5 FormulaStore đổi (`b12a4e1c…` → `edd1a3d2…`): so nội dung thì chỉ khác `created_at`;
  - md5 Workbook `ca85ff06…`; Sheet 06 ra đúng year_era Giữ/Bỏ, seller_type Giữ/Giữ, odometer Giữ/Giữ;
  - cập nhật `data/processed/ABT_V1.0_ma_bam.txt` cho lần chạy 9.
  - Gửi lại TV2/TV3: Workbook, nhật ký, FormulaStore và file mã băm. Parquet và báo cáo VIN không cần gửi lại.
- Bài học: md5 nhật ký cũng đổi theo mỗi lần chạy (cột `timestamp`), không riêng FormulaStore, nên đối chiếu phiên bản chỉ dựa vào md5 ABT.

## 05/12 — TV3 duyệt PR #9; log_odometer "Bỏ" ở OLS/Ridge
- TV3 rà PR #9, gộp thử với `main` không xung đột, test của cả 3 thành viên đều PASS, đồng ý gộp.
- TV3 nhắn 3 việc:
  - `RANKING_FEATURES` trong `src/analysis/ranking.py`: TV3 nhờ TV2 tự sửa trong file của TV2, TV1 không đụng tới.
  - Đưa Workbook mới nhất lên Drive để TV3 ghép lại Sheet 08/08b/08c. Bản TV3 ghép hôm 04/12 lấy từ Workbook 01/12.
  - CV của TV3: dùng `log_odometer` cùng `odometer` gốc làm RMSE tăng 131 USD, nên đổi `log_odometer` ở cột OLS/Ridge từ "Thử" sang "Bỏ".
- Sửa `selector.py`:
  - biến số dặm yếu hơn (`log_odometer` trên V1.0) ghi "Bỏ" ở OLS/Ridge, bằng chứng ghi +131 USD RMSE;
  - không đưa biến này vào bộ VIF số 2 ("Đề xuất OLS/Ridge (Giữ + Thử)").
  - Trên ABT V1.0, VIF bộ 2: car_age 17,9; car_age² 13,8; odometer 2,4; miles_per_year 2,4; cylinders_num 1,1.
- Ghi chú Sheet 06 thêm câu về log_odometer. Test kiểm thêm quyết định này. 90/90 test PASS, test không đụng file thật.
- Bảng theo dõi, các việc M1 còn lại:
  - M1-15 V1.1 nếu họp #2 phát hiện lỗi (08–10/12);
  - M1-16 chạy lại toàn bộ quy trình, đối chiếu phiên bản (11–13/12, Gate 3 ngày 11/12: main_pipeline chạy lại từ đầu không lỗi);
  - M1-17 rà 9 sheet, số khớp Power BI và slide (14–16/12);
  - M1-18 đóng gói (19–20/12).

## 05/12 — Dựng Power BI cho TV2 trên dữ liệu BI V1.0, đối chiếu DAX
- TV2 nhờ dựng `UsedCars_Analytics.pbix` (1 Fact + 4 Dim, 2 trang lõi), điền `dax_parity_check.csv` trước 07/12. Chưa làm trang dự báo.
- Đọc `M2_HANDOFF.md`, `dax_measures.md`, `dashboard_architecture_doc.md` trên `origin/main` bằng `git show`, không checkout `main`.
- Giải nén `M2_BI_HANDOFF_V1_20261204.zip` vào thư mục tạm riêng, đọc bằng `python -I`, không chạy gì trong ZIP: 61 file, không có đường dẫn lạ; tài liệu trong ZIP trùng `origin/main` (chỉ khác CRLF). README ghi MD5 ABT `7d728efc…`, khớp V1.0.
- Kiểm dữ liệu `bi/`: Fact 193.399 dòng × 22 cột, không ô trống, `listing_id` duy nhất; khóa 4 Dim duy nhất, mọi khóa ở Fact đều có trong Dim.
- Dựng bằng dự án PBIP sinh từ script (model.bim + visual PBIR), mở trong Power BI Desktop 2.160:
  - tham số `BiFolder`, 5 bảng đọc Parquet; 4 quan hệ 1–nhiều lọc một chiều; tắt Auto date/time; sort `condition_clean`, `year_era` theo `sort_order`;
  - 8 measure nguyên văn `dax_measures.md` mục 3, thêm `% đại lý` cho thẻ KPI và cột tính toán `Khoảng giá (nghìn USD)` cho biểu đồ phân phối giá;
  - 2 bảng tham chiếu tĩnh không nối quan hệ: `Ref_CleaningFunnel` (phễu làm sạch 295.451 → 193.399) và `Ref_GroupDepreciation` (độ dốc có kiểm soát, OLS HC3 của TV2);
  - trang 1 tổng quan thị trường, giá, chất lượng dữ liệu; trang 2 tương quan và khấu hao theo hãng/tuổi, slicer tuổi mặc định 1–20, màu cụm JP/US/DE trùng hình Python.
- Số DAX lấy từ Power BI, không lấy từ Python: chạy `parity_query.dax` trong DAX query view, chép bảng kết quả qua clipboard rồi điền vào CSV bằng script. Kiểm chéo bằng slicer tuổi 1–20 trên trang 2: n = 159.740, −9,7%/năm, khớp dòng tương ứng.
- Tự chạy `parity_check.py` của TV2 (bản trên `origin/main`) trên CSV đã điền: 30/30 PASS, mã thoát 0, lệch lớn nhất 1,5e-13. TV2 vẫn cần tự chạy lại để nghiệm thu Gate 2.
- Đầu ra ở `outputs/reports/m1_powerbi_v1_20261205/` (git bỏ qua): `UsedCars_Analytics.pbix` (8,9 MB), `dax_parity_check.csv`, ảnh 2 trang, ảnh Model View, ảnh DAX query view, `HUONG_DAN_POWERBI.md`, `parity_query.dax`, thư mục `pbip/`. Gửi TV2 qua Drive, không đưa lên Git.
- Lưu ý gửi TV2: tham số `BiFolder` đang trỏ đường dẫn trên máy TV1, TV2 sửa một lần (Transform data → Manage Parameters) rồi Refresh.
- **Bản V1.0 chốt để bàn giao, thay lần chạy 9** (lịch sử chạy dòng 11, 05/12 13:02):
  - Lần chạy 10 (12:06) chạy khi commit chưa vào (lịch sử ghi "có sửa chưa commit"), không dùng. Bài học: kiểm `git status` sạch trước khi chạy chính thức.
  - Chạy trên commit sạch `d5c8d20`; kiểm định 36/36; ABT 193.399 × 29, khớp manifest 1–1.
  - md5 ABT `7d728efc…` và báo cáo VIN `1c1b6240…` không đổi. Nhật ký bỏ cột `timestamp` thì trùng lần chạy 8.
  - md5 Workbook `01162ce0…`. Sheet 06: odometer Giữ/Giữ, log_odometer Bỏ/Bỏ, year_era Giữ/Bỏ, seller_type Giữ/Giữ.
  - Cập nhật `ABT_V1.0_ma_bam.txt` cho lần chạy 11. Đưa Workbook lên Drive để TV3 ghép Sheet 08/08b/08c.
  - Đã đưa lên Drive chung (thư mục "5/12", cùng cấp với 1/12 và 4/12): `Project_Workbook.xlsx`, `ABT_V1.0_ma_bam.txt`, `m1_transform_log.csv`, `formula_store_v1.joblib` của lần chạy 11. Kích thước trên Drive khớp file trên máy. Parquet và báo cáo VIN không đổi nên không đưa lại.

## 05/12 (chiều) — Gộp PR #9 vào main
- PR #9 gộp vào `main` lúc 13:06 (merge commit `8639552`), gồm đủ commit M1 tới `16f4cfd`. Giữ nhánh `feature/m1-data-workbook` để làm tiếp.
- `main` cũng đã có PR #12 của TV2: `RANKING_FEATURES` dùng `odometer`, khớp Sheet 06 và 08b.
- Chạy toàn bộ test trên `main` sau gộp (worktree tạm): 107/107 PASS với `-W error::FutureWarning`.
- Mốc V1.0 + Gate 2 (05/12) đủ phần M1: ABT V1.0 lần chạy 11, Workbook trên Drive "5/12", code M1 đã vào `main`.

## 05/12 (chiều) — M1-16: chạy lại toàn bộ quy trình từ bản sạch, đối chiếu phiên bản
Mục tiêu (bảng theo dõi): chạy lại `main_pipeline.py`, đối chiếu dữ liệu, công thức, phiên bản; không lỗi công thức Excel hay vỡ liên kết dữ liệu. Đây cũng là điều kiện M1 của Gate 3 (11/12): "main_pipeline.py chạy lại từ đầu không lỗi".

**Cách làm**
- Clone repo mới ở merge commit `8639552` trên `main` vào thư mục tạm; `data/processed/` trống.
- Tạo venv mới, cài `requirements.txt`. So với venv đang dùng chỉ lệch 2 gói phụ của matplotlib (fonttools 4.68.0 → 4.69.1, narwhals 2.29.0 → 2.30.0). Các gói chính giống nhau: numpy 2.4.6, pandas 2.3.3, pyarrow 23.0.1, scikit-learn 1.9.1, scipy 1.17.1, statsmodels 0.15.0, openpyxl 3.1.5, joblib 1.6.0.
- Đầu vào chỉ có 2 file: `vehicles.csv` gốc và `split_manifest_v1.parquet` của TV3 (md5 `da16316d…`).
- Chạy `main_pipeline.py --profile` một lần, rồi so với lần chạy 11 bằng công cụ mới `src/data/compare_runs.py`.

**Kết quả**
- Chạy từ đầu không lỗi: 45 giây, kiểm định 36/36, ABT 193.399 × 29. `01_Raw_Profile.csv` sinh lại trùng bản trên git.
- Đối chiếu 18 hạng mục, **18/18 khớp** (bảng ở `workbook/M1-16_doi_chieu_lan_chay.csv`):
  - cùng md5 với lần chạy 11: ABT `7d728efc…`, danh sách VIN `4ab19ef5…`, báo cáo VIN `1c1b6240…`, CSV Exp0 `d75efa10…`;
  - nhật ký làm sạch: mọi ô trùng trừ cột `timestamp`;
  - FormulaStore: 6 công thức trùng cả Series lẫn metadata, chỉ khác `created_at`;
  - Workbook: Sheet 00–08 trùng từng ô, trừ ngày xuất, bảng lịch sử chạy và ô `created_at` ở Sheet 04;
  - không ô lỗi #REF!/#DIV/0!, không liên kết ra file ngoài, 0 ô công thức (mọi số do Python ghi sẵn).
- Test trên bản sạch với venv mới: 107/107 PASS.

**Công cụ `compare_runs.py`** (dùng lại cho V1.1 và Gate 3)
- Lệnh: `python -X utf8 -m src.data.compare_runs --a <thư mục A> --b <thư mục B> --workbook-a … --workbook-b … --out bảng.csv`. Mã thoát 0 khi mọi hạng mục khớp.
- Chỉ bỏ qua đúng các chỗ đổi theo thời điểm chạy, đã nêu ở trên. Kết quả chỉ chứa tên file, md5 và tọa độ ô, không có dữ liệu xe.
- Test `tests/test_m1_compare_runs.py`:
  - chạy 2 lần trên dữ liệu giả thì khớp;
  - sửa 1 ô ABT hoặc 1 ô Sheet 06 thì báo KHÁC đúng chỗ;
  - đổi ô `created_at` thì vẫn khớp;
  - ô `#REF!` và ô công thức bị phát hiện.
- 109/109 test PASS trên nhánh M1.
- Lần đối chiếu đầu tiên phát hiện Sheet 04 lệch 6 ô. Kiểm tra lại thì đó là cột `created_at` chép từ FormulaStore, nên công cụ được sửa để bỏ qua ô thời điểm dưới tiêu đề `created_at`/`timestamp`.

## 05/12 (tối) — Sửa Power BI theo biên bản Gate 2 của TV2
- TV2 nghiệm thu DAX Gate 2 (PR #13, `dashboard/GATE2_REVIEW_20261205.md`): 30/30 PASS, lệch lớn nhất 1,55e-13. Còn 3 việc trên PBIX: sửa KPI `% đại lý`, chú thích hai bảng tĩnh, phụ đề Pearson bị cắt.
- Lỗi KPI: công thức cũ dùng `CALCULATE ( [Số tin], seller_type = "dealer" )` nên ghi đè lựa chọn slicer. Chọn private thì tử số vẫn là dealer, ra khoảng 177%.
- Áp dụng nguyên văn công thức ở `dax_measures.md` mục 5 (`KEEPFILTERS`, `COALESCE`) vào `model.bim` của dự án PBIP. Tám measure gốc không đổi.
- Kiểm trong Power BI:
  - Slicer trang 1: All 63,9% (193.399 tin), private 0,0% (69.809), dealer 100,0% (123.590).
  - DAX query view (`kiem_kpi_dai_ly.dax`): All 0,639041566916065; JP 0,6372; JP + private 0; DE + dealer 1; bang CA 0,5528; CA + private 0; ngữ cảnh rỗng BLANK. Khớp số đếm tính bằng pandas trên Fact.
  - Chạy lại `parity_query.dax`: kết quả trùng từng ký tự với lần chạy trưa.
- Chú thích: bảng phễu và bảng độ dốc ghi "Bảng tĩnh, toàn bộ ABT V1.0; không đổi theo slicer". Phụ đề cột Pearson theo đời xe rút thành "Mỗi đời xe một hệ số khác nhau".
- Lưu đè `UsedCars_Analytics.pbix` (bản cũ giữ trong thư mục tạm). Refresh lại toàn bộ dữ liệu từ `BiFolder` mất khoảng 12 giây, số không đổi.
- Ảnh mới: `anh_trang1_tong_quan.png`, `anh_trang1_kpi_private.png`, `anh_trang1_kpi_dealer.png`, `anh_trang2_tuong_quan_khau_hao.png`, `anh_dax_kiem_kpi_dai_ly.png`. Kết quả thô ở `kiem_kpi_dai_ly_raw_powerbi.tsv`.
- Phần TV2 còn giữ lại cho buổi demo trên máy TV1: kiểm tương tác và hiệu năng; kiểm lại quan hệ YearEra 1:* trong Manage relationships.

## 06/12 — M1-17 (phần 1): rà Workbook V1.0 FINAL do TV3 ghép, đối chiếu Power BI
- TV3 ghép Sheet 08/08b/08c vào Workbook lần chạy 11, để trên Drive "5/12" với tên `Project_Workbook_V1_0_FINAL.xlsx`, không đè file gốc.
- Tải bản trên Drive về thư mục tạm (115.353 byte). md5 là `66765cfb…`, khác số TV3 báo (`bb827276…`). File trên Drive sửa lần cuối sau khi tạo khoảng 2 giờ 20 phút, có thể TV3 lưu lại sau khi tính md5. Đã hỏi TV3 bản nào là bản chốt.
- Có 12 sheet, không phải 11: thêm `08d_Full_Metrics` (17 mô hình × 121 cột chỉ số). Mọi cột trùng tên với Sheet 08 đều khớp từng ô, kể cả ghi chú.
- Dùng `compare_runs` để so với Workbook lần chạy 11 trên máy (`01162ce0…`):
  - Sheet 00–07 khớp từng ô (Sheet 00 trừ ngày xuất và lịch sử chạy, Sheet 04 trừ ô `created_at`);
  - 0 ô lỗi #REF!/#DIV/0!, 0 liên kết ngoài, 0 ô công thức.
- Quét dữ liệu cá nhân trên 4 sheet của TV3 (URL, email, chuỗi 17 ký tự giống VIN, số điện thoại): không có.
- Kiểm số trong Sheet 08c với ABT V1.0:
  - 102.052 tin bị loại = 295.451 − 193.399;
  - tập train 135.352 dòng, tập test 28.999 dòng;
  - giá ≤ 1.500 USD chiếm 2,43% tập test;
  - odometer < 1.000 dặm chiếm 1,57% train;
  - `condition_missing` trùng `condition_clean == 'unknown'` ở 0 dòng lệch;
  - `posting_year` hằng bằng 2026.
- Kiểm Sheet 08 với Sheet 06:
  - Ghi chú Exp4 nhánh tuyến tính (odometer gốc, car_age², year_era, seller_type) và nhánh cây (bỏ year_era và car_age², giữ seller_type) khớp quyết định Sheet 06.
  - Chỉ mô hình chốt có số test: R² 0,8153, RMSE 6.374,6 USD, MAE 3.244,4 USD.
- Ba điểm cần TV3 xem:
  1. Exp3B_OLS và Exp4_OLS có mọi chỉ số trùng nhau tới chữ số cuối, nhưng ghi chú Exp4 nói có thêm year_era và seller_type. Hoặc Exp3B đã có sẵn hai biến này (khi đó sửa ghi chú), hoặc Exp4_OLS chưa thêm.
  2. Exp2_OLS có R² âm theo USD (train −3,40, val −10,06, RMSE val 49.664) dù R² theo log là 0,41. Có thể do đổi ngược exp khi chưa có car_age² làm dự báo xe cổ vọt lên. Nên ghi lý do vào cột ghi chú trước khi đưa lên slide.
  3. Sheet 08b tính VIF trên 100.667 dòng: đúng bằng số dòng train có cylinders gốc, không tính dòng đã điền. Bộ biến cũng không có car_age², nên số khác Sheet 06 (n = 135.352): odometer 1,32 ở 08b so với 2,41 ở 06; year/car_age 128.944 so với 123.347. Không sai, nhưng cần một dòng ghi chú ở 08b. Slide chỉ nên trích một bảng.
- Đối chiếu Workbook với Power BI:
  - Fact_Listings của bản BI V1.0 trùng ABT V1.0 ở cả 193.399 `listing_id` và 22/22 cột.
  - Bảng phễu `cleaning_funnel.csv` mà Power BI đọc trùng nhật ký làm sạch lần chạy 11 ở 41/41 bước (số dòng, hành động, lý do).
  - Sheet 03 ghi dealer 123.590, private 69.809, 63,9% đại lý: khớp KPI Power BI đã sửa.
  - Giá trung vị toàn bộ 10.999 USD khớp parity DAX.
- Còn lại của M1-17: đối chiếu số trên slide khi TV3 ghép slide (08–11/12); rà lại nếu TV3 sửa 3 điểm trên.

## 06/12 (chiều) — Nháp slide 2–4 của TV1
- Pull `main` sau khi TV3 gộp PR #14, #15 và sửa ghi chú Sheet 08/08b/08c (`e3a22b2`). Chạy toàn bộ test trên `main` (thư mục tạm): 109/109 PASS.
- Khung slide nhóm `docs/TEAM_SLIDE_BLUEPRINT_V1.md` (TV3) giao TV1 slide 2–4. Kiểm mọi "số vàng" TV3 ghi cho 3 slide này với dữ liệu M1, tất cả đúng:
  - 41 bước, giữ 65,5%;
  - −78.413 tin trùng VIN, đại lý −38,4%, chính chủ −2,0%;
  - `unknown` 0,39%;
  - odometer r² 25,6% so với log_odometer 10,9%;
  - car_age² nâng R² từ 6,2% lên 30,2%.
- Viết `workbook/M1_SLIDES_2_4_V1.md`, theo cùng khuôn với nháp slide 5–9 của TV2. Mỗi slide có: nội dung hiển thị, hình, lời nói khoảng 50–55 giây, nguồn, câu trả lời dự phòng. Cuối file có bảng đối chiếu từng số với file nguồn.
- Hai hình 300 DPI trong `workbook/slides_m1/`, vẽ bằng `ve_hinh_slide.py`. Số đọc thẳng từ nhật ký làm sạch và Sheet 06, không gõ tay.
  - `slide2_pheu_lam_sach.png`: phễu 4 mức. Thiếu dữ liệu −8.242, lọc miền và tin rác −15.397, gộp VIN −78.413.
  - `slide4_chon_bien.png`: r² odometer so với log_odometer; R² car_age so với car_age + car_age².
- Số mới đưa vào slide, đã kiểm:
  - giá trung vị 12.995 → 10.999 USD sau gộp VIN;
  - cờ `cylinders_was_missing` 25,6% (49.520 dòng), `condition_missing` 37,7% (72.938 dòng);
  - 762 tin `unknown` = 0,39%;
  - lọc giá ngoài [500; 150.000] loại 12.825 tin, tức 4,5% số tin ở bước đó;
  - bỏ 4.023 dòng thiếu odometer (1,4%).
- Slide 3 không có hình sẵn: ghi sơ đồ 3 khối để vẽ trực tiếp trên slide, kèm ảnh chụp Sheet 04 và Sheet 07.

## 09/12 — Chương M1 cho báo cáo; xác nhận Workbook FINAL mới nhất
- TV2 nhắn: đã gộp phần M2; nhờ TV1 gộp slide 2–4 lên `main` (PR #16 đang mở), chuẩn bị chương báo cáo M1 để ghép, xác nhận dùng `Project_Workbook_V1_0_FINAL.xlsx` mới nhất trên Drive.
- Workbook FINAL trên Drive: có 2 bản (thư mục "5/12" và thư mục của TV3), cùng 116.669 byte, cùng md5 `46693a0ae10a51b694913182653ce620`, sửa lần cuối 06/12 chiều.
  - So với Workbook lần chạy 11: Sheet 00–07 trùng từng ô; 0 lỗi công thức, 0 liên kết ngoài, 0 ô công thức.
  - So với bản sáng 06/12 (`66765cfb…`): chỉ đổi chữ ở Sheet 08, 08b, 08c, 08d, không đổi số nào. Đủ 3 điểm TV1 góp ý:
    1. ghi chú lý do Exp2_OLS có R² USD âm;
    2. ghi chú Exp3B_OLS và Exp4_OLS cùng bộ biến;
    3. thêm cột `dataset_version` và ghi chú phạm vi mẫu n = 100.667 ở Sheet 08b, so sánh với Sheet 06.
  - Kết luận: xác nhận bản `46693a0a…` là bản chốt V1.0.
- Viết `workbook/M1_REPORT_V1.md` (Chương 2), theo khuôn chương 3 của TV2. Gồm 8 mục: nguồn dữ liệu; 41 bước làm sạch; chuẩn hóa nhãn; đặc trưng và FormulaStore; chống rò rỉ; chọn biến; kiểm định, tái lập và Workbook; giới hạn. Cuối chương có bảng nguồn kết quả.
- Số trong chương lấy từ câu diễn giải sinh tự động của Sheet 00–06, nhật ký, báo cáo VIN, FormulaStore và kết quả M1-16. Đã kiểm thêm:
  - công thức thật trong FormulaStore: `car_age = max(posting_year − year, 0)`, `miles_per_year = odometer / max(car_age, 1)`;
  - danh sách điều kiện của bộ kiểm định 36/36 (`src/core/bootstrap_and_validate.py`);
  - cách gộp VIN của TV3 (`src/core/vin_reposts.py`): VIN qua số kiểm tra giữ tin mới nhất; VIN hợp lệ nhưng sai số kiểm tra chung nhóm và giữ mọi tin; VIN thiếu hoặc giữ chỗ thành nhóm riêng của từng tin.
- Giới hạn ghi trong chương:
  - giá rao không phải giá giao dịch;
  - 41% tin thiếu VIN nên tin đăng lại không có VIN có thể còn trùng;
  - ngưỡng lọc miền là lựa chọn có lý do, không phải ngưỡng tối ưu;
  - dữ liệu chỉ khoảng năm tuần;
  - điền xi-lanh bằng trung vị chỉ phục vụ mô tả.

## 09/12 — Hoàn thiện Power BI theo góp ý thứ hai của TV2
- TV2 xác nhận DAX 30/30 và KPI `% đại lý` sau sửa khớp 10/10. Nhờ thêm: nhãn tiếng Việt, số tin n trong tooltip, kiểm quan hệ YearEra, đo thời gian lọc trên máy demo.
- Nhãn trục/chú giải: đặt tên hiển thị trên visual (Loại xe, Tình trạng xe, Tuổi xe (năm), Đời xe, Cụm hãng, Giá trung vị (USD)). Không đổi tên cột trong mô hình nên DAX và parity không bị ảnh hưởng.
- Tooltip 3 biểu đồ giá trung vị thêm `Số tin (n)`. Đối chiếu pandas: truck n = 11.640; tuổi 3 DE/JP/US = 475/714/1.528, khớp.
- Manage relationships: 4 quan hệ Fact → Dim đều *:1, lọc Single, Active; YearEra mở Edit để chụp.
- Performance Analyzer trên máy TV1 (máy demo), 8 thao tác trên 2 trang: mỗi lần lọc vẽ xong sau 205–244 ms, Refresh trang 2 357 ms, chuyển trang 359 ms; DAX lâu nhất 221 ms (bảng hãng, Pearson hai lượt).
- Ghi chú demo: Classic có tuổi 27–76 nên slicer mặc định 1–20 loại hết Classic. Pearson Classic trong Power BI 0,431, còn +0,427 trên slide là Spearman (pandas 0,4308 và 0,4273).
- Lưu đè `UsedCars_Analytics.pbix`; chụp lại ảnh sạch hai trang ở trạng thái mặc định. Bản 05/12 giữ trong thư mục tạm.

## 09/12 — Rà toàn bộ sau khi gộp PR #16
- PR #16 đã gộp vào `main` (commit gộp `6236d1b`); `main` trùng nhánh `feature/m1-data-workbook`, 109/109 test đạt, `compileall` không lỗi. 7 cảnh báo khi test đều là UserWarning của sklearn trong test M3 (nhãn lạ khi One-Hot), không phải lỗi.
- Tính lại từ ABT, nhật ký, báo cáo VIN, Sheet 01 và Sheet 06 mọi số trong `M1_REPORT_V1.md` và `M1_SLIDES_2_4_V1.md`: tất cả khớp. Cụ thể:
  - phễu 8.242 / 15.397 / 78.413, tổng 102.052 (34,5%);
  - cứu hãng 4.586 + 1.106 + 506 + 118 = 6.316; unknown 762 (0,39%);
  - tình trạng unknown 37,71%; xi-lanh điền 25,61% (49.520); dẫn động unknown 24,69%;
  - 111 nhãn hãng, 69 nhãn < 0,1%; tỷ trọng year_era 7,5 / 22,3 / 33,1 / 37,1%; độ lệch 2,84 → −0,29 và −4,77;
  - cờ IQR theo tập 1,61 / 1,79 / 1,82%; tỷ trọng đại lý 73,8% → 63,9%.
- Đường dẫn hình trong hai file đều đúng. Quét dữ liệu cá nhân toàn bộ file trên git: không có (chỉ VIN mẫu công khai và số hư cấu trong test). Không có file dữ liệu nào bị đưa lên git.
- Dữ liệu ở máy: md5 ABT `7d728efc…`, manifest `da16316d…`, Workbook `01162ce0…` đúng như bàn giao. ABT khớp 1–1 với manifest (193.399 dòng, cùng nhãn chia tập), không có cột VIN.
- Workbook FINAL trên Drive: cả 2 bản vẫn 116.669 byte, sửa lần cuối 06/12, chưa ai sửa sau lần xác nhận.
- Hai chỗ nhỏ trong chương M1:
  - bảng VIN ghi trung vị chính chủ trước gộp là 7.592; số gốc 7.592,5;
  - câu "Mọi căn cứ ở Sheet 06 chỉ tính trên tập train" chưa chính xác, vì Sheet 06 còn có bảng tương quan mô tả tính trên toàn ABT (n = 193.399). Các quyết định chọn biến thì đúng là tính trên train: Spearman/Pearson của `car_age` trên train là −0,536 / −0,249.
- Ba số lệch trong `docs/Defense_QA_Playbook.md` (file của TV3):
  - Q7 ghi tỷ trọng đại lý 74,3% → 63,9%. Số đúng là 73,8% trước gộp; 73,9% ở dữ liệu gốc.
  - Q9 ghi "448 xe ghi 1 dặm". Đây là số train của v0.9. Ở V1.0: train 376, toàn ABT 558.
  - Q21 ghi `model_clean` 20.200 chuỗi. Ở V1.0: train 19.379, toàn ABT 24.261 (Sheet 06). Cần TV3 cho biết nguồn.

## 12/12 — Kiểm repo mới nhất; sửa 2 chỗ nhỏ trong chương M1
- `main` có thêm 3 commit của TV3 (11–12/12), không đụng file của M1:
  - `51bf623`: Q7 sửa tỷ trọng đại lý thành 73,8% → 63,9%; thêm r² toàn ABT 25,53% / 10,74% (khớp);
  - `673f392`: tài sản Power BI 09/12, `figures.py`, tài liệu M2;
  - `2a99c33`: xe 1 dặm 376 train / 558 ABT; `model_clean` 19.379 train / 24.261 ABT; độ phủ `model_stem` 96,7% / 97,4%. Đã chạy lại bằng `extract_model_stem` trên `main`: khớp.
- Còn số "Ford F-150 có 622 / 500 biến thể" chưa ra đúng: đếm theo gốc `f150` của Ford được 603 / 484, đếm theo chuỗi chứa f150/f-150 được 631 / 508. Cùng cỡ, không sai về ý.
- 109/109 test trên `main` `673f392`, chạy trong thư mục tạm. `2a99c33` chỉ sửa tài liệu.
- Nhánh M1 đã cập nhật theo `main` (fast-forward, 0 lệch).
- Sửa chương M1 và slide 4:
  - bảng gộp VIN: trung vị chính chủ trước gộp ghi đúng 7.592,5;
  - mục 2.6: "Mọi căn cứ cho quyết định chọn biến" tính trên train; ghi rõ 2 chỗ tính trên toàn ABT không dùng để chọn biến (bảng tương quan mô tả, dòng `split_set`). Câu này khớp test `test_m1_workbook_exporter.py`, test bỏ qua đúng dòng `split_set`;
  - slide 4: đổi thành "Mọi căn cứ chọn biến … không làm đổi bảng quyết định".

## 13/12 — Bản nháp báo cáo nhóm theo template của môn
- Soạn trước toàn bộ báo cáo từ nội dung trên repo; TV3 sẽ tổng hợp nội dung sau. Bám template `Template_DS111.docx` (bản rút gọn): giữ nguyên bìa, header/footer, 3 section, style đề mục, thân bài, tài liệu tham khảo và kiểu bảng của template.
- Nơi lưu: `outputs/reports/bao_cao_v1/`, git bỏ qua vì có họ tên và MSSV. Gồm file báo cáo `.docx`, bản PDF để xem và thư mục `scripts/`:
  - `noi_dung.py`: toàn bộ chữ, bảng, tài liệu tham khảo, bảng phân công;
  - `build_bao_cao.py`: ghép nội dung vào template, chỉ dùng thư viện chuẩn của Python;
  - `ve_hinh_bao_cao.py`: vẽ Hình 1 (quy trình) và Hình 7 (sai số theo dải giá, số chép từ mục 4.4.2 của `docs/M3_REPORT_DRAFT_V1.md`);
  - `xuat_pdf.ps1`, `pdf_sang_anh.ps1`: xuất PDF bằng Word, ghi trang của từng đề mục, đổi trang thành ảnh để rà.
- Cấu trúc: 1 Giới thiệu; 2 Mô tả bộ dữ liệu (Bảng 1 gồm 22 cột được dùng); 3 Quy trình và phương pháp; 4 Phân tích thăm dò Q1–Q3 và Power BI; 5 Kết quả Q4–Q5; 6 Kết luận; 11 tài liệu tham khảo; phụ lục phân công. Có 7 hình, 5 bảng, không có mã nguồn trong thân bài.
- Số liệu lấy từ `M1_REPORT_V1.md`, `docs/M2_REPORT_V1.md`, `docs/M3_REPORT_DRAFT_V1.md` và `01_Raw_Profile.csv`, không tính mới.
- Tổng 13 trang; Giới thiệu → Kết luận đúng 10 trang (template cho 5–10). Đã sửa khi rà ảnh từng trang:
  - hàng Bảng 1 và Bảng 5 còn một dòng;
  - thu nhỏ hình; đặt Hình 7 giữa mục 5.4 để không trống nửa trang;
  - bảng phân công gọn một trang, hết trang trắng cuối;
  - bỏ tên người tạo template và chữ "Bản nháp" trong thuộc tính tệp.
- Đã điền theo thông tin nhóm. Họ tên và MSSV chỉ có trong file báo cáo ở máy, không đưa lên git. Tên file đổi theo quy định `Nhom<số>_Bao_cao.docx`.
  - Header đổi mã môn từ IE313 (của template) sang DS111.
  - Khai báo công cụ AI: Codex và Claude Code. Đề tài và bộ dữ liệu chưa từng dùng cho môn khác.
  - Thứ tự thành viên ở bìa, footer và phụ lục theo TV1–TV3.
  - Footer ghi tắt họ tên theo hướng dẫn của template (giữ họ và tên, viết tắt tên đệm): ghi đủ 3 họ tên dài 12,7 cm, vượt điểm dừng tab giữa ở 11,5 cm.
  - Bảng thành viên ở bìa: cột Họ tên chỉ có 3,9 cm chỗ chữ, họ tên dài nhất 4,5 cm. Nới cột này, lấy bớt từ cột Ngành (ngành ghi tắt như mẫu); tổng bề rộng bảng giữ nguyên.
- Đối chiếu với bản tổng hợp và nội dung báo cáo của TV3, sửa sau khi được duyệt:
  - Tên đề tài và tên các mục lấy theo bản của TV3.
  - Bỏ các câu khẳng định quá mức: "không rò rỉ" ở Kết luận đổi thành "các nhóm xe nhận diện qua VIN không chồng lấn giữa train và test"; bỏ phần so sánh test với CV và so với bản v0.9; ghi rõ Exp0 và Exp1 chạy trên cùng tập tin sạch.
  - Mục 5.2: WearAdjHier kèm hiệu chỉnh Duan theo phân vị giảm CV RMSE 1.346 USD (Ridge) và 543 USD (LightGBM); Huber_Reg giảm thêm 414 USD nhưng đổi cùng lúc hàm mất mát và siêu tham số, nên chỉ khẳng định hiệu quả của cả gói.
  - Mục 5.3: ghi rõ hệ số lấy từ mô hình Ridge diễn giải, là liên hệ chứ không phải quan hệ nhân quả.
  - Mục 5.4: thêm đoạn hạn chế. Thăm dò chạy trên toàn ABT, test V1.0 dùng chung 28.999 mã tin với v0.9, và việc không chồng nhóm chỉ đúng với xe có VIN, nên test chưa phải kiểm chứng hoàn toàn độc lập.
  - Thêm: đầu vào/đầu ra của mô hình khi dự báo xe mới; câu "mô hình chỉ ước lượng giá rao tham khảo"; Spearman riêng phần (−0,403 tuổi, −0,440 số dặm); xếp hạng hệ số chuẩn hóa (β số dặm −0,544, n = 100.667); "giảm 49,94% CV RMSE so với Exp0" ở 5.2 và Kết luận.
  - Thêm tài liệu [2] là bài giảng môn (để trống tác giả, tên bài, năm); các số trích dẫn sau dời lên 1, nay đủ 12 tài liệu, trích theo đúng thứ tự xuất hiện. Thêm số trang cho bài của Duan (605–610) và Huber (73–101).
  - Ảnh dashboard chuyển xuống phụ lục; Hình 7 cũ thành Hình 6.
  - Thêm "PHỤ LỤC KẾT QUẢ CHI TIẾT" (trang mới sau bảng phân công): Bảng PL1 đủ 17 cấu hình, PL2 sai số theo dải giá, PL3 theo đời xe và loại người bán, PL4 tác động gộp VIN, PL5 12 sheet Workbook; Hình PL1–PL2 là hai trang dashboard.
- Sửa bảng phân công cho đúng người làm (kiểm bằng `git log`): FormulaStore, bộ kiểm định 36 điều kiện, xác định tin đăng lại theo VIN (`vin_reposts.py`) và manifest chia tập (`split_manifest.py`) là của TV3. Phần TV1 ghi: tạo 6 đặc trưng bằng FormulaStore của TV3, áp dụng manifest VIN để gộp tin đăng lại.
- Kiểm cột `posting_date` trên `vehicles.csv`: 295.451 dòng, không thiếu, không lỗi định dạng, có múi giờ (−0400 đến −0800). Theo UTC từ 30/09 đến 03/11/2026; theo giờ địa phương trong tin từ 29/09 đến 02/11. Mục 2 ghi cả hai, Bảng 1 thêm "(UTC)".
- Để vẫn đúng 10 trang nội dung: rút gọn câu chữ ở 5.1, 5.4, 4.5, Kết luận; thu nhỏ Hình 6; phần hạn chế đưa "cần tập dữ liệu mới theo thời gian" vào hướng phát triển. Không bỏ số liệu nào. Các bảng phụ lục nhỏ đặt không tách trang.
- Bản hiện tại 16 trang: bìa, 10 trang nội dung, 1 trang tài liệu tham khảo, 1 trang phân công, 3 trang phụ lục kết quả.
- Còn để trống (tô vàng): nguồn bộ dữ liệu [1]; thông tin bài giảng [2]; ngày truy cập trang eCFR [7]. Còn chờ nhóm chốt: có ghi thêm ChatGPT trong phần khai báo AI không; có thay Hình 6 bằng hình gốc của TV3 trên Drive không.

## 16/12 — Sắp lại bố cục Power BI theo góp ý thứ ba của TV2
- Giữ 2 trang, khổ 16:9, nền sáng, không thanh cuộn; thêm 3 trang tooltip ẩn. Bố cục sinh bằng script trên bản PBIP, chi tiết ở mục 8 của `HUONG_DAN_POWERBI.md` (thư mục `outputs/reports/m1_powerbi_v1_20261205/`, git bỏ qua).
- Trang 1:
  - Tách hàng bộ lọc (3 slicer và nút Xóa bộ lọc) khỏi 4 thẻ KPI bằng nhau.
  - Histogram giá đủ 0–150 nghìn USD; giá theo loại xe đủ 14 loại, không cuộn.
  - Tình trạng xe dạng thanh ngang, nhãn tiếng Việt, xếp từ tốt nhất xuống; unknown thành "Không khai báo", màu xám, đứng riêng cuối.
  - Bảng 13 bước làm sạch thay bằng phễu 4 mốc 295.451 → 287.209 → 271.812 → 193.399. Rê chuột vào mốc để xem các bước trong mốc; ghi rõ số tĩnh, không đổi theo bộ lọc.
- Trang 2:
  - Khối Q2: cụm JP/US/DE, tuổi mặc định 1–20, thẻ % ghi "liên hệ biên". Dot plot 3 cụm kèm KTC 95% (ảnh tĩnh từ `group_depreciation.csv`); bảng 7 hãng và bảng hãng động chuyển vào tooltip.
  - Khối Q3: Pearson theo 4 đời xe, có năm sản xuất. Slicer tuổi không lọc khối Q3 (Edit interactions = None), nên Classic luôn hiện. Tên measure Pearson giữ nguyên; ghi chú Pearson (BI) khác Spearman (slide).
- Sửa phát hiện khi kiểm: thẻ n của Q2 ban đầu đếm cả cụm other (159.740), trong khi đường giá chỉ có JP/US/DE. Đã cho thẻ n và thẻ % dùng cùng bộ lọc cụm với đường giá. Kết quả 80.594 tin và −9,8%/năm, khớp pandas (−9,755%).
- Kiểm lại vì có thêm quan hệ và đổi tương tác lọc:
  - parity và KPI `% đại lý` 10 ngữ cảnh chạy lại trong DAX query view, trùng từng ký tự với kết quả cũ;
  - tuổi 1–5: Q2 n = 13.269, Q3 vẫn 193.399; Classic n = 14.579, Pearson 0,431;
  - nút Xóa bộ lọc: từ dealer (123.590 tin, 100%) về 193.399 tin, 63,9%.
- Lưu đè `UsedCars_Analytics.pbix`; ảnh `anh_v3_*.png` (2 trang mặc định, Q3 có Classic, 2 tooltip). Bản 09/12 giữ trong thư mục tạm.
- Còn chờ file logo và mã màu đỏ nâu của slide; hiện dùng màu tạm `#9C3B2B`, chưa có logo.
