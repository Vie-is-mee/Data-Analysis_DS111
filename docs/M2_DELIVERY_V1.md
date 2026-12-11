# Gói nội dung M2 V1.0 ngày 06/12/2026

## Các file đã chuẩn bị

| Nội dung | Nguồn trên repo |
|---|---|
| Chương phân tích Q1, Q1b, Q2, Q3, ranking và dashboard | [M2_REPORT_V1.md](M2_REPORT_V1.md) |
| Năm slide 5–9 và lời nói, khoảng 4 phút 30 giây | [M2_SLIDES_5_9_V1.md](M2_SLIDES_5_9_V1.md) |
| Bốn ảnh Power BI sạch `09/12` (gồm cả `Classic 0–80` và `Manage relationships`) và bốn hình 300 DPI | [assets/m2_v1](assets/m2_v1) |
| 132 key numbers và phiếu kiểm số | [CSV](M2_CONTENT_NUMBERS_V1.csv), [phiếu kiểm](M2_CONTENT_AUDIT_V1.json) |
| 20 câu vấn đáp | [M2_DEFENSE_QA.md](../src/analysis/M2_DEFENSE_QA.md) |
| Checklist và kịch bản máy demo | [M2_DEMO_CHECKLIST_V1.md](M2_DEMO_CHECKLIST_V1.md) |
| Bằng chứng KPI & đo hiệu năng `< 2s` | [GATE2_FOLLOWUP_20261206.md](../dashboard/GATE2_FOLLOWUP_20261206.md), [performance_analyzer_0912_tom_tat.csv](../dashboard/performance_analyzer_0912_tom_tat.csv) |

Toàn bộ nội dung Markdown, bảng số liệu và hình 300 DPI trên repo là nguồn chuẩn thống nhất để ghép báo cáo Word và bộ slide trình chiếu chung của nhóm (bản `.pbix` đầy đủ lưu tại thư mục Drive `hoan_thien_09-12`).

## Kiểm tra đã làm

28 kiểm độc lập về các số được dùng, từ ABT và bảng nguồn; 132 key numbers cùng phiên bản.
Tám measure gốc giữ nguyên; đối chiếu DAX 30/30 PASS; KPI bổ sung 10/10 ngữ cảnh khớp Python.
Hai test parity hiện có đạt. Bản Word được render bằng Word, xem đủ 7 trang; deck được render
và xem đủ 5 trang. Các hình Python có 300 DPI; hai ảnh Power BI là ảnh chụp màn hình, không gọi là hình 300 DPI.

Khung nhóm được sửa ở nội dung M2: DE làm tròn đúng −7,39%/năm thay vì −7,40%;
giới hạn kết luận JP trong bảy hãng trọng tâm; log giảm độ lệch chứ không chứng minh chuẩn.
Các phần mô hình và lời nói M3 giữ nguyên.

## Cập nhật hoàn thiện ngày 09–11/12

- Power BI bản chốt `09/12` đã hoàn thiện nhãn trục/chú giải tiếng Việt, bổ sung `Số tin (n)` vào tooltip 3 biểu đồ giá trung vị, xác nhận 4 quan hệ `*:1` lọc một chiều (`anh_quan_he_4_dim.png`) và đo Performance Analyzer trên máy demo đạt **`0,20–0,24 giây/lần lọc`** (`0,36 giây` đổi trang — đạt chuẩn `< 2 giây`).
- Đồng bộ lại code vẽ hình xuất bản Q2 (`eda_Q2_depreciation_by_cluster.png`) và Q3 (`eda_Q3_rho_by_era.png`) vào `src/analysis/figures.py` để tái lập trực tiếp từ `run_m2`.

## Những phần còn lại trước khi nộp 20/12

- Nhóm ghép báo cáo tổng hợp 5 chương và bộ slide 15 trang, hoàn tất diễn tập thuyết trình/demo và đóng gói nộp cuối theo quy định môn học.
