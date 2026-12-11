# Bàn giao M2 — phân tích Python và phần người dùng làm trong Power BI

Cập nhật 06/12/2026. Đã nhận gói M3, kiểm manifest và đồng bộ ranking sang
`odometer`; khớp CSV M3 và Sheet 08b. Xem [M2_M3_SYNC_20261205.md](M2_M3_SYNC_20261205.md).
**Đã tiếp nhận và chạy lại trên ABT V1.0 của M1** từ thư mục
Drive `4/12`, commit nguồn `ce4ce35`. Năm file khớp MD5 M1 công bố; validator 36/36;
đối chiếu Workbook 15/15. Chi tiết ở [M2_V1_RESULTS_20261204.md](M2_V1_RESULTS_20261204.md).
Đối chiếu DAX Gate 2 ngày 05/12: **30/30 PASS**, đã kiểm lại tham chiếu từ ABT V1.0.
KPI bổ sung `% đại lý` đã có bằng chứng sau sửa, 10/10 ngữ cảnh khớp Python.
Còn kiểm tương tác/hiệu năng trên máy demo; Gate 3 chưa khóa.
Xem [bổ sung nghiệm thu](../../dashboard/GATE2_FOLLOWUP_20261206.md).
Người dùng/người dựng phụ trách thao tác Power BI Desktop.

## Nội dung hoàn thiện ngày 06/12

- [Chương báo cáo M2](../../docs/M2_REPORT_V1.md), có bảng số và bốn hình.
- [Nội dung và lời nói slide 5–9](../../docs/M2_SLIDES_5_9_V1.md), theo khung nhóm mới.
- [132 số V1.0](../../docs/M2_CONTENT_NUMBERS_V1.csv) và
  [phiếu kiểm](../../docs/M2_CONTENT_AUDIT_V1.json), gồm 28 kiểm độc lập từ ABT/nguồn.
- [20 câu vấn đáp](M2_DEFENSE_QA.md), [kịch bản máy demo](../../docs/M2_DEMO_CHECKLIST_V1.md).
- Bản `.pbix` chốt `09/12` kèm ảnh sạch và log đo Performance Analyzer (`0,20–0,24s < 2s`) lưu tại Drive `hoan_thien_09-12` và đồng bộ ảnh/bảng tóm tắt vào `docs/assets/m2_v1/` và `dashboard/performance_analyzer_0912_tom_tat.csv`.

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
- Sổ tay [M2_DEFENSE_QA.md](M2_DEFENSE_QA.md) có 20 câu hỏi, câu trả lời ngắn và
  nơi mở bằng chứng. Nội dung slide ghép vào mẫu chung của M3, không cố định số trang.

## Chạy với gói V1.0 đã nhận

Từ gốc repo, dùng môi trường đã cài `requirements.txt`. Ví dụ dưới đây dành cho
ABT được M1 gắn phiên bản `v1.0`; thay nhãn và đặc tả kiểm nhận nếu bản bàn giao đổi.
Lưu đầu ra mỗi phiên bản ở thư mục riêng để còn so sánh, không ghi đè số dev.

```powershell
python -X utf8 -m src.analysis.handoff --input-dir data/interim/m1_handoff_20261204 --out data/processed/m1_handoff_receipt.json
python -X utf8 -m src.core.bootstrap_and_validate validate --parquet data/processed/used_cars_clean_v1.parquet --formula-store data/processed/formula_store_v1.joblib
python -X utf8 -m src.analysis.run_m2 --abt data/processed/used_cars_clean_v1.parquet --dataset-version v1.0 --transform-log data/processed/m1_transform_log.csv --handoff-receipt data/processed/m1_handoff_receipt.json --out outputs/reports/m2_v1_20261204 --bi --drafts
python -X utf8 -m src.analysis.key_numbers compare --old outputs/reports/m2_validation_20261201/m2_dev/m2_key_numbers.csv --new outputs/reports/m2_v1_20261204/m2_key_numbers.csv --out outputs/reports/m2_v1_20261204/dev_to_v1_comparison.csv
```

Đặc tả mã băm ở `M1_V1_HANDOFF_20261204.json`; gói nguồn đủ năm file được giữ trong
`data/interim/m1_handoff_20261204/`. ABT/log/FormulaStore đã đặt ở `data/processed/`.
`handoff` kiểm cả mã băm, kích thước và chuỗi dòng/cột trong nhật ký. `run_m2`
kiểm lại SHA-256 ABT/log, yêu cầu đúng phiên bản và giữ phiếu nhận trong manifest.
Chỉ chạy
phân tích sau khi validator PASS. Kiểm tra `run_manifest.json`: không có FAIL;
mọi SKIP/WARN được giải thích; `uncovered_brands` rỗng hoặc bảng tra được cập nhật.
Validator PASS là điều kiện kỹ thuật, chưa tự động biến ABT thành bản chính thức.

Gói hiện tại có 41 bước, 295.451 → 193.399 dòng × 29 cột. Nhãn chia tập lấy nguyên
từ ABT M1. **Không dùng lại manifest dev**: so với lần 01/12, 89.389 tin đổi nhãn
chia tập dù tập ID và số dòng bằng nhau. Ranking V1.0 có 100.667 dòng train quan sát.
Manifest TV3 đã được nhận và kiểm độc lập ngày 05/12, khớp ID và split_set của ABT,
không có nhóm xe giao nhiều tập. Phiếu nhận bổ sung ở `data/processed/m1_m3_handoff_receipt.json`.
Ranking đã đối chiếu Sheet 08b của TV3 với cùng ABT,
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
python -X utf8 -m src.analysis.parity_check --csv dashboard/dax_parity_check.csv --out outputs/reports/m2_v1_20261204/dax_parity_result.csv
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
| M2-04/05/06/07/18/19/20 | Đã chạy trên ABT V1.0; ranking đã khớp M3/08b; còn biên tập diễn giải |
| M2-02/08/09 | DAX 30/30, KPI sau sửa khớp 10/10; đã kiểm 4 quan hệ `*:1` và đo Performance Analyzer `0,20–0,24s < 2s` (09/12) |
| M2-10 | Hai trang hoàn thiện `09/12` (nhãn tiếng Việt, tooltip `n`, ảnh sạch + bản mở `Classic 0–80`) |
| M2-11 | Tùy chọn; đã nhận và kiểm 28.999 dự báo test V1.0 cùng bảy hình M3 (kèm biểu đồ sai số theo dải giá `MdAPE 16,03%`) |
| M2-12/13/21 | Tài liệu đã điền số, 12 hình (đồng bộ code `figures.py`) và 132 key numbers V1.0; khóa Gate 3 `11/12` |
| M2-22 | Đã hoàn thiện chương M2 (Chương 3), 5 slide và lời nói, 20 câu vấn đáp; sẵn sàng ghép bản chung |
| M2-14/15/16 | Đã đạt hiệu năng Power BI (`0,20–0,24s`); còn diễn tập nhóm và đóng gói nộp cuối 20/12 |

M2-17…M2-22 là mã bổ sung trong kế hoạch, chưa được thêm vào bảng 16 việc hiện tại.
Không quy đổi “có mã” thành 100% cho các việc còn nghiệm thu, BI hoặc dữ liệu thật.
Đã nhận V1.0 ngày 04/12. Kế hoạch còn lại: đối chiếu DAX trước 07/12, khóa số 11/12,
kiểm tra demo 15/12, diễn tập trước 19/12 và nộp 20/12.
