# Kiểm tra và kết quả phát triển M2 — 01/12/2026

**Trạng thái: DEV, chưa phải V1.0 của nhóm.** Nền mã M1/M3 là `main@3e89a68`
(đã có PR #8 ngày 28/11), kết hợp các sửa M2 trong PR này. Không sửa manifest
production hay huấn luyện lại mô hình của M3. Người dùng phụ trách Power BI.

## Bằng chứng kiểm thử

- Toàn repo: **95 passed, 7 warnings**, Python 3.12.16 CPU, 118,47 giây.
  Cảnh báo thuộc kiểm thử One-Hot gặp nhãn mới của TV3; không có test thất bại.
- Bộ kiểm tra tập trung vào tương quan, ranking, nhóm, parity và pipeline: **38 passed**;
  smoke test sau bổ sung diễn giải tự sinh: **3 passed**.
  XML toàn repo ở `outputs/reports/m2_pytest.xml`.
- Bộ hồi quy xác nhận: phần dư suy biến trả NaN; kết quả không phụ thuộc đơn vị;
  biến kiểm soát trùng không làm sai bậc tự do; ranking không chịu ảnh hưởng của
  giá trị xi-lanh đã điền và khớp hàm production TV3 trên mẫu quan sát chung.
- Kiểm tra bảng tra phủ các nhãn chuẩn bổ sung của M1; kiểm tra CSV DAX phân biệt
  PASS/FAIL/PENDING và phát hiện nhầm tỷ lệ với số phần trăm.

## Chạy trên dữ liệu gốc

Đọc các cột pipeline cần từ `Used Cars.zip/vehicles.csv`, tái sử dụng nguyên mã
M1 để làm sạch và mã TV3 để giải quyết tin đăng lại/chia nhóm. Tạo manifest dev
riêng; không thay bản chia tập đã khóa của nhóm. Không xuất VIN thô ra gói báo cáo.

| Mốc | Số dòng |
|---|---:|
| CSV gốc | 295.451 |
| ABT trước gộp tin đăng lại | 271.812 |
| ABT dev sau gộp | 193.399 |
| Train có xi-lanh quan sát dùng ranking | 100.796 |

- Validator: **36/36 PASS**, `READY FOR HOT-SWAP` về mặt kỹ thuật.
- `run_m2 --bi --drafts`: **0 FAIL, 0 SKIP, 0 WARN**, 12 hình 300 DPI,
  21 bảng CSV (gồm key numbers), 1 Fact + 4 Dim và hai tài liệu nháp có số.
- `uncovered_brands = []` với bảng tra 115 nhãn.
- Dataset: `dev-local-main@3e89a68-m2-finalize`.
- SHA-256 ABT: `6995384fa3ba543d83d97ff103c77132715c0650cb2c438db99a70f77bb0da71`.
- Môi trường: pandas 2.3.3, NumPy 2.5.5, SciPy 1.18.1, statsmodels 0.15.0,
  matplotlib 3.11.2. Các phiên bản này nằm trong miền `requirements.txt`.

Kết quả lưu cục bộ ở `outputs/reports/m2_validation_20261201/`: `m2_dev/`,
`m2_nodedup/`, bảng so độ nhạy `m2_dedup_sensitivity.csv` và log validator.
Các file dữ liệu và hình được Git bỏ qua theo quy tắc repo; PR chứa mã, kiểm thử
và tài liệu tổng hợp. Đầu vào dev/manifest nội bộ nằm trong `data/interim/`.

## Một số kết quả để đọc và chuẩn bị trình bày

| Chỉ số | Giá trị dev |
|---|---:|
| Giá trung vị | 10.999 USD |
| IQR giá (Q1–Q3) | 5.995–19.900 USD |
| Skew giá → log giá | 2,838 → −0,290 |
| Spearman tuổi–log giá, toàn ABT | −0,535 |
| Pearson số dặm–log giá | −0,505 |
| Pearson log số dặm–log giá | −0,328 |
| Thiếu tình trạng: đại lý / chính chủ | 50,57% / 14,95% |
| Spearman tuổi–log giá, Classic | +0,427 |
| Độ dốc JP / US / DE, có số dặm + loại xe, tuổi 1–20 | −6,54 / −7,04 / −7,38 %/năm |

Nguồn là `m2_dev/m2_key_numbers.csv` và các bảng liên kết trong báo cáo tự sinh.
Các số đã làm tròn ở bảng này chỉ phục vụ đọc nhanh; đối chiếu bằng số gốc CSV.
Kết quả không chứng minh log mọi biến đều tốt hơn hay chứng minh quan hệ nhân quả.
Độ dốc ở đây mô tả dữ liệu cắt ngang, không theo dõi cùng chiếc xe theo thời gian.

## Phần còn phải làm sau bàn giao

Sáu tổ hợp lọc DAX hiện **PENDING**, chưa có kết quả thực thi Power BI. Không có
`.pbix` được tạo hay chứng nhận Gate 2. Khi nhóm bàn giao ABT chính thức, chạy lại
theo [M2_HANDOFF.md](M2_HANDOFF.md), đối chiếu Workbook/BI/slide rồi mới khóa Gate 3.
Đọc, biên tập báo cáo nháp và ghép slide theo mẫu chung; diễn tập và đóng gói cuối
vẫn cần các thành viên thực hiện.
