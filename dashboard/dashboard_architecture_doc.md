# Dashboard Power BI V1.0 · Mục tiêu và kết quả

> Cập nhật 11/12/2026. Số đại diện lấy từ V1.0 đã đối chiếu; bản Power BI hoàn thiện `09/12` đạt đủ 4 quan hệ `*:1` (`Single`, `Active`), nhãn tiếng Việt, tooltip `Số tin (n)` và đo Performance Analyzer `0,20–0,24s/lần lọc` (`< 2s`).

Đã review ảnh hai trang, ảnh `Manage relationships` và kết quả Performance Analyzer (`performance_analyzer_0912_tom_tat.csv`); CSV DAX V1.0 đạt 30/30 PASS.
KPI bổ sung `% đại lý` khớp 10/10 ngữ cảnh sau sửa theo
[bổ sung nghiệm thu](GATE2_FOLLOWUP_20261206.md).

## 1. Mục tiêu và người dùng

- **Người dùng:** giảng viên khi chấm và vấn đáp; người mua/bán xe cũ muốn biết khoảng giá hợp lý theo phân khúc.
- **Mục tiêu:** trả lời Q1–Q3 trong [`src/analysis/M2_ANALYSIS_PLAN.md`](../src/analysis/M2_ANALYSIS_PLAN.md)
  bằng tương tác; mọi con số khớp với slide và báo cáo. Q4–Q5 thuộc TV3 (trang 3 tùy chọn).

## 2. Bố cục

| Trang | Câu hỏi | Visual | Bộ lọc |
|---|---|---|---|
| 1 · Thị trường và chất lượng dữ liệu | Q1, Q1b | Thẻ KPI (số tin, giá trung vị, tuổi trung vị, % đại lý); phễu làm sạch từ nhật ký TV1; phân phối giá; giá trung vị theo loại xe và tình trạng | Cụm hãng, loại người bán, bang |
| 2 · Khấu hao và tương quan | Q2, Q3 | Đường giá trung vị theo tuổi theo cụm hãng; bảng hãng (n, Pearson động, %/năm); Pearson theo đời xe; bảng tĩnh độ dốc có kiểm soát | Cụm hãng, loại xe, tuổi xe (mặc định 1–20) |
| 3 · Chẩn đoán dự báo (tùy chọn) | Q5 | Giá thật so với dự báo; % sai số tuyệt đối theo cụm hãng, đời xe | Mô hình, cụm hãng |

## 3. Triết lý thiết kế

- Mỗi visual trả lời một câu hỏi; tiêu đề là câu hỏi hoặc kết luận; luôn hiển thị n.
- Đi từ tổng quan đến chi tiết: KPI → phân phối → so sánh nhóm.
- Màu cố định theo cụm hãng (JP, US, DE), trùng với hình Python; tối đa 5 màu mỗi trang; không dùng 3D.
- Hệ số bị ẩn khi n < 100 để người xem không đọc hệ số của nhóm quá nhỏ.

## 4. Kỹ thuật

- Star Schema gọn: 1 Fact và 4 Dim với khóa tự nhiên, lọc một chiều. Với khoảng 200.000 dòng, lý do chính
  là lọc rõ ràng và thuộc tính mô tả nằm ở Dim, không phải hiệu năng.
- DAX hai lượt cho Pearson và độ dốc; bảng đối chiếu với Python (xem [`dax_measures.md`](dax_measures.md)).
- Tham số `BiFolder` để đổi nguồn dữ liệu từ bản dev sang V1.0 bằng một lần sửa.
- Hai bảng tham chiếu phễu làm sạch và độ dốc Python không nối quan hệ; ghi rõ
  toàn bộ ABT V1.0, không đổi theo slicer. Bảng độ dốc dùng `odometer_type`, tuổi 1–20.

## 5. Giới hạn

- Measure động là liên hệ biên trong bộ lọc, chưa kiểm soát số dặm hay loại xe; bảng độ dốc có kiểm soát lấy từ Python.
- Giá rao bán, dữ liệu cắt ngang 5 tuần, thông tin tự khai; mọi kết luận là liên hệ, không phải nhân quả.

## 6. Con số đại diện V1.0

| Khóa | Giá trị | Ý nghĩa |
|---|---|---|
| `price_median` | 10.999 USD | Giá trung vị toàn ABT |
| `rho_car_age_log_price` | −0,535 | Spearman tuổi–log giá toàn ABT, không phải độ dốc |
| `pct_per_10k_miles_cluster_de_odometer_type` | −6,42%/10.000 dặm | Cụm DE trọng tâm, tuổi 1–20, kiểm soát tuổi và loại xe |
| `pct_per_10k_miles_cluster_jp_odometer_type` | −3,82%/10.000 dặm | Cụm JP trọng tâm, cùng đặc tả |

Nguồn: [132 số V1.0](../docs/M2_CONTENT_NUMBERS_V1.csv).
Không đọc các độ dốc cắt ngang thành mức giảm giá chắc chắn của cùng một chiếc xe.
