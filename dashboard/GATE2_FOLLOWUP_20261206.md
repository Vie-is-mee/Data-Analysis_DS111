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

## Phạm vi nghiệm thu

- Chấp nhận bằng chứng sửa KPI theo query, bảng xuất và ảnh.
- Đối chiếu gốc vẫn 30/30 PASS; người dựng báo đã chạy lại query sau sửa và kết quả không đổi.
- M2 không tự thực thi DAX, thao tác slicer hay đo hiệu năng trực tiếp trên máy này.
- Người dựng báo Refresh khoảng 12 giây. Đây không phải thời gian lọc visual,
  chưa chứng minh tiêu chí lọc <2 giây trên máy demo.
- Gate 3 chung, kiểm demo và nộp vẫn cần nhóm xác nhận.

Nguồn nhận cục bộ: `outputs/reports/m2_status_20261206/received/`.
Kết quả kiểm Python: `outputs/reports/m2_status_20261206/dealer_kpi_check_result.csv`.

