# Kiểm tra máy demo và phần người dùng cần thực hiện

Nội dung, số liệu và bằng chứng có thể chuẩn bị từ repo đã được M2 tập hợp.
Các mục dưới đây cần người có máy Power BI hoặc thành viên nhóm xác nhận.

## Trước khi trình bày

1. Mở PBIX mới nhất trong Drive `5/12/powerbi`. Đổi BiFolder tới thư mục BI V1.0
   đã giải nén rồi Refresh. Không dùng gói DEV 01/12.
2. Kiểm bốn quan hệ Dim–Fact là 1:* và Single; đối chiếu cả YearEra vì ảnh Model View
   trước đó che một đầu quan hệ. Hai bảng Ref giữ rời, không nối quan hệ.
3. Lưu trạng thái trang 1 All; trang 2 All với tuổi 1–20. Chọn Fit to page,
   đóng Start menu và các cửa sổ che dashboard.
4. Performance Analyzer: ghi thời gian cho ít nhất 3 lần lọc đại diện
   (private/dealer, JP, đổi khoảng tuổi); lưu kết quả và cấu hình máy.
   Ghi riêng lần đầu và các lần lặp. Mục tiêu theo kế hoạch là lọc <2 giây;
   chưa ghi PASS khi chưa có phép đo. Không dùng thời gian Refresh để thay thế.
5. Chạy lại parity query trên PBIX sẽ demo nếu có thay đổi measure/nguồn,
   xuất CSV để đối chiếu; không gõ số Python vào cột DAX.

| Ca demo | Thao tác sau khi bỏ các lọc khác | Kết quả kỳ vọng |
|---|---|---|
| Thị trường | Trang 1 All | n=193.399; trung vị 10.999 USD; đại lý 63,9% |
| Người bán private | Trang 1 chọn private | n=69.809; trung vị 7.500 USD; đại lý 0% |
| Người bán dealer | Trang 1 chọn dealer | n=123.590; trung vị 13.500 USD; đại lý 100% |
| Tuổi phân tích | Trang 2 All, tuổi 1–20 | n=159.740; mức biên khoảng −9,7%/năm |
| Phạm vi bảng tĩnh | Đổi slicer cụm hãng | Bảng tĩnh giữ số gốc, có chú thích không đổi theo slicer |

Các trung vị private/dealer được tính trên toàn V1.0 sau bộ lọc tương ứng.
Nếu có cross-highlight hoặc lọc từ visual, chọn vùng trống để xóa trước khi đối chiếu.

## Diễn tập

Tuấn tập slide 5–9 theo `M2_SLIDES_5_9_V1.md`, mục tiêu khoảng 4 phút 30 giây.
Người vận hành Power BI có thể bấm theo kịch bản 40 giây trong slide 9.
Chuẩn bị hai ảnh sau sửa làm dự phòng và trả lời đúng rằng đó là ảnh nếu không mở trực tiếp.

Tập năm câu: Pearson/Spearman khác nhau; tương quan không phải độ dốc; vì sao chọn
tuổi 1–20; bảng tĩnh khác hệ số động; vì sao Classic dương chưa chứng minh sưu tầm.
Câu trả lời chi tiết có ở `src/analysis/M2_DEFENSE_QA.md`.

## Việc chốt chung và nộp

- Nhóm xác nhận kế hoạch/phạm vi M2 và cập nhật trạng thái nghiệm thu trên bảng công việc;
  agent chưa tự điền cột xác nhận thay thành viên.
- Ghép chương M2 và 5 slide vào báo cáo/deck chung, thống nhất đánh số chương,
  hình, kiểu trích dẫn và thời lượng. Chương 3 là vị trí đề nghị vì phần M3 hiện là Chương 4.
- Gate 3 ngày 11/12: nhóm đối chiếu số giữa báo cáo, slide, Workbook cuối và dashboard,
  rồi xác nhận khóa số. Không gọi bản riêng M2 là đã khóa Gate 3 chung.
- Mốc theo kế hoạch: kiểm demo trước 15/12, diễn tập nhóm 17/12, đóng gói và nộp 20/12.
- Nộp gói cuối qua tài khoản/kênh môn học, kiểm đủ PBIX, báo cáo, slide, mã nguồn,
  dữ liệu/gói bàn giao và liên kết theo yêu cầu giảng viên. Trang 3 dự báo là tùy chọn.

