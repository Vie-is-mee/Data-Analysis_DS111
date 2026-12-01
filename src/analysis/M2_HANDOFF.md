# Bàn giao M2 — phân tích Python và phần người dùng làm trong Power BI

Cập nhật 01/12/2026. Mã dựa trên `main@3e89a68`; kết quả chạy thử là **dev**,
không chứng nhận ABT V1.0, Gate 2 hoặc Gate 3. Người dùng phụ trách Power BI Desktop.

## Đầu ra đã chuẩn bị

- Tương quan riêng phần phát hiện phần dư bằng 0 trong sai số số học, trả NaN và
  lý do; không đọc sai số làm tròn thành hệ số lớn.
- Ranking OLS/Ridge và liên hệ biên dùng cùng train, bỏ xi-lanh đã điền theo cờ
  `cylinders_was_missing`, khớp cách chạy production của TV3.
- Bảng tra 115 nhãn hãng, bao phủ các nhãn chuẩn bổ sung của M1. Các hãng mới chưa
  xác minh xuất xứ có `origin = unknown`. `commercial` là phân nhóm mô tả theo
  bảng hãng thương mại của M1, không phải mức giá. Không mở rộng bảy hãng trọng tâm.
- Hình Pearson–Spearman đã có Pearson với `price`, Pearson với `log_price` và
  Spearman (bất biến qua log giá dương trên cùng tập dòng).
- `run_m2 --drafts` sinh báo cáo nháp và nội dung năm trang slide từ đúng các bảng
  của lần chạy, kèm dataset version và SHA-256 ABT. Xem số trong `m2_key_numbers.csv`.
- Sổ tay [M2_DEFENSE_QA.md](M2_DEFENSE_QA.md) có 12 câu hỏi, câu trả lời ngắn và
  nơi mở bằng chứng. Nội dung slide ghép vào mẫu chung của M3, không cố định số trang.

## Chạy sau khi nhận ABT được M1/M3 xác nhận

Từ gốc repo, dùng môi trường đã cài `requirements.txt`. Ví dụ dưới đây dành cho
ABT thật sự được nhóm gắn phiên bản `v1.0`; thay nhãn nếu tên phiên bản bàn giao khác.
Lưu đầu ra mỗi phiên bản ở thư mục riêng để còn so sánh, không ghi đè số dev.

```powershell
python -X utf8 -m src.core.bootstrap_and_validate validate --parquet data/processed/used_cars_clean_v1.parquet --formula-store data/processed/formula_store_v1.joblib
python -X utf8 -m src.analysis.run_m2 --abt data/processed/used_cars_clean_v1.parquet --dataset-version v1.0 --transform-log data/processed/m1_transform_log.csv --out outputs/reports/m2_v1 --bi --drafts
python -X utf8 -m src.analysis.key_numbers compare --old outputs/reports/m2_dev/m2_key_numbers.csv --new outputs/reports/m2_v1/m2_key_numbers.csv --out outputs/reports/m2_v1/version_comparison.csv
```

Đường dẫn bản cũ trong lệnh so sánh là ví dụ; dùng đúng bản dev đã lưu. Chỉ chạy
phân tích sau khi validator PASS. Kiểm tra `run_manifest.json`: không có FAIL;
mọi SKIP/WARN được giải thích; `uncovered_brands` rỗng hoặc bảng tra được cập nhật.
Validator PASS là điều kiện kỹ thuật, chưa tự động biến ABT thành bản chính thức.

Kiểm tra log làm sạch kết thúc ở số dòng ABT; phiên bản, SHA và số dòng trong
manifest khớp dữ liệu bàn giao. Ranking đối chiếu Sheet 08b của TV3 khi cùng ABT,
manifest, train và bộ biến; mô tả toàn ABT không dùng làm số ranking train.

## Những file đưa sang Power BI

Trong thư mục đầu ra đã chọn:

| File / thư mục | Dùng để làm gì |
|---|---|
| `bi/Fact_Listings.*` và bốn `Dim_*.*` | Nguồn cho mô hình hình sao |
| `bi/dax_parity_check.csv` | Sáu bộ lọc có số Python, cột DAX để trống cho người dùng điền |
| `group_depreciation.csv` | Bảng độ dốc có kiểm soát; DAX động chỉ là liên hệ biên |
| `figures/` | 12 hình 300 DPI cho slide/báo cáo |
| `m2_key_numbers.csv` | Nguồn các số cần đối chiếu ở Gate 3 |
| `m2_report_draft.md` | Phần báo cáo cần đọc và biên tập theo mẫu chung |
| `m2_slide_outline.md` | Nội dung slide; bổ sung ảnh dashboard thực tế |
| `run_manifest.json` | Phiên bản, SHA ABT, môi trường và danh sách đầu ra |

Theo [DAX và mô hình dữ liệu](../../dashboard/dax_measures.md), dựng hai trang lõi,
quan hệ 1–nhiều lọc một chiều và các measure. Trang dự báo tùy chọn lấy
`predictions_test.parquet` cùng phiên bản; có thể dùng hình phần dư của TV3.

Sau khi điền các cột DAX từ Power BI:

```powershell
python -X utf8 -m src.analysis.parity_check --csv dashboard/dax_parity_check.csv --out outputs/reports/m2_v1/dax_parity_result.csv
```

Mã thoát 0 = các ô đạt; 1 = sai số/đầu vào sai; 2 = còn ô DAX chưa điền. Không
đánh dấu Gate 2 nếu còn PENDING. `%/năm` trong CSV là **số phần trăm**: Power BI
hiện `-2,003%` thì nhập `-2.003`, không nhập tỷ lệ thô `-0.02003`. Hệ số Pearson
giữ nguyên. Đếm và trung vị phải khớp tuyệt đối; Pearson và %/năm lệch < 0,005
(với %/năm, đó là điểm phần trăm). Không giảm số lẻ trước khi đối chiếu.

Script này đối chiếu các ô do người dùng điền, không thực thi DAX hay xác nhận
rằng bộ lọc trong Power BI đã được áp dụng đúng. Người dùng kiểm tra bộ lọc,
Model View, tương tác và thời gian lọc trên máy demo; xuất ảnh sau khi hoàn thành.

## Trạng thái dùng để cập nhật bảng nhóm

| Mã việc | Trạng thái phù hợp với bằng chứng |
|---|---|
| M2-01 | Có kế hoạch; còn xác nhận của nhóm |
| M2-03 | Gate 1 đã đạt; đã bổ sung sửa phần dư suy biến |
| M2-04/05/06/07/18/19/20 | Có mã và kiểm thử; số dev; chạy lại và diễn giải trên ABT chốt |
| M2-02/08/09 | Dữ liệu/DAX/tài liệu sẵn; người dùng dựng và kiểm chứng Power BI |
| M2-10 | Chờ ABT chính thức rồi chạy lại theo lệnh trên |
| M2-11 | Tùy chọn, chờ dự báo test TV3; không chặn hai trang lõi |
| M2-12/13/21 | Có tài liệu, hình và key numbers dev; hoàn thiện theo số đã khóa |
| M2-22 | Có báo cáo/slide nháp tự sinh và 12 câu vấn đáp; còn biên tập/tích hợp |
| M2-14/15/16 | Chờ kiểm tra hiệu năng Power BI, diễn tập và đóng gói cuối |

M2-17…M2-22 là mã bổ sung trong kế hoạch, chưa được thêm vào bảng 16 việc hiện tại.
Không quy đổi “có mã” thành 100% cho các việc còn nghiệm thu, BI hoặc dữ liệu thật.
Kế hoạch: nhận V1.0 ngày 05/12, đối chiếu DAX trước 07/12, khóa số 11/12,
kiểm tra demo 15/12, diễn tập trước 19/12 và nộp 20/12.
