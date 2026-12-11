# Bổ sung nghiệm thu Power BI ngày 06/12/2026

Bản này cập nhật [biên bản ngày 05/12](GATE2_REVIEW_20261205.md).
KPI `% đại lý` đã có bằng chứng sau sửa, thay cho trạng thái chờ của biên bản trước.

## Bằng chứng và kết quả

Nguồn: [sua_gate2_05-12_toi trên Drive](https://drive.google.com/drive/folders/1igWsAgSgUiyTBIu6XGSeiQVVH-IrLZC4).
Đã đọc hướng dẫn, query `kiem_kpi_dai_ly.dax`, TSV kết quả thô và bốn ảnh sau sửa.
PBIX ở thư mục cha được cập nhật 06/12/2026; chưa mở hay trích xuất mô hình PBIX trên máy M2.

Công thức trong hướng dẫn trùng bản đề nghị KEEPFILTERS + COALESCE.
Query gọi measure đang có `[% đại lý]`, không định nghĩa lại measure bằng số Python.
Số đếm và tỷ lệ DAX được đối chiếu với Fact và Dim V1.0 theo từng bộ lọc:
**10/10 ngữ cảnh khớp**, sai lệch tỷ lệ < 1e-12; ngữ cảnh rỗng trả BLANK.

| Ngữ cảnh | Số tin DAX | Tỷ lệ đại lý DAX |
|---|---:|---:|
| All | 193.399 | 0,639041566916065 |
| private | 69.809 | 0 |
| dealer | 123.590 | 1 |
| dealer + private | 193.399 | 0,639041566916065 |
| JP | 29.129 | 0,637234371245151 |
| JP + private | 10.567 | 0 |
| DE + dealer | 10.040 | 1 |
| California | 38.226 | 0,552843614293936 |
| California + private | 17.093 | 0 |
| Không có tin | BLANK | BLANK |

Ảnh private và dealer thể hiện lần lượt 0,0% và 100,0%.
Hai bảng tĩnh nay ghi rõ không đổi theo slicer; phụ đề Pearson theo đời xe đã rút ngắn.
Ảnh dealer có Windows Start che một phần dưới nên dùng ảnh All sạch khi ghép báo cáo/slide.
Hai ảnh All và trang 2 nằm trong `docs/assets/m2_v1/`.

## Cập nhật hoàn thiện 09/12/2026 (đóng nốt tiêu chí demo)

- Nguồn: thư mục `hoan_thien_09-12` trên Drive (`UsedCars_Analytics.pbix` bản chốt, 8 ảnh và bảng đo hiệu năng).
- Nhãn trục và chú giải toàn bộ hai trang đã đổi sang tên hiển thị tiếng Việt (giữ nguyên tên cột mô hình nên DAX và parity 30/30 + 10/10 không đổi); tooltip ba biểu đồ giá trung vị đã hiển thị `Số tin (n)`.
- Ảnh *Manage relationships* (`docs/assets/m2_v1/anh_quan_he_4_dim.png`) xác nhận 4/4 quan hệ Dim–Fact đều là `*:1`, lọc một chiều (`Single`), `Active` (kể cả `Dim_YearEra`).
- **Performance Analyzer (`dashboard/performance_analyzer_0912_tom_tat.csv`):** đo 8 thao tác thực tế trên máy demo — mỗi lần đổi slicer hoàn tất trong **205–244 ms (`0,20–0,24 giây`)**, Refresh trang 2 hết **357 ms**, chuyển trang hết **359 ms**, truy vấn DAX lâu nhất **221 ms** → **ĐẠT tiêu chí lọc `< 2 giây`**.
- **Lưu ý trình bày `Classic`:** ở slicer mặc định `1–20` trên trang 2, nhóm `Classic` (tuổi `27–76`) bị ẩn; khi kéo slicer tuổi lên `0–80`, cột `Classic` hiện **Pearson `+0,431`** (khác nhẹ Spearman `+0,427` từ Python; xem ảnh `docs/assets/m2_v1/anh_trang2_mo_classic_tuoi_0_80.png`).

Nguồn nhận cục bộ: `outputs/reports/m2_status_20261206/received/`.
Kết quả kiểm Python: `outputs/reports/m2_status_20261206/dealer_kpi_check_result.csv`.
Kết quả đo Performance Analyzer: `dashboard/performance_analyzer_0912_tom_tat.csv`.
