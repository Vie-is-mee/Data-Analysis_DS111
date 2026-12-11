# Kiểm tra máy demo và phần người dùng cần thực hiện

Nội dung, số liệu và bằng chứng có thể chuẩn bị từ repo đã được M2 tập hợp.
Các mục dưới đây cần người có máy Power BI hoặc thành viên nhóm xác nhận.

## Trước khi trình bày

1. Mở PBIX bản chốt `09/12` trong Drive `hoan_thien_09-12` (`UsedCars_Analytics.pbix`). Nếu đổi máy, cập nhật tham số `BiFolder` tới thư mục BI V1.0 rồi Refresh. Không dùng gói DEV 01/12.
2. Bốn quan hệ Dim–Fact (`Dim_Manufacturer`, `Dim_State`, `Dim_Condition`, `Dim_YearEra`) đã được kiểm chứng đều là `*:1`, lọc một chiều (`Single`), trạng thái `Active` (xem ảnh `docs/assets/m2_v1/anh_quan_he_4_dim.png`). Hai bảng `Ref_*` giữ rời, không nối quan hệ.
3. Lưu trạng thái trang 1 All; trang 2 All với tuổi 1–20. Chọn Fit to page, đóng Start menu và các cửa sổ che dashboard. Nhãn trục/chú giải đã sang tiếng Việt và tooltip 3 biểu đồ giá trung vị đã hiển thị `Số tin (n)`.
4. **Performance Analyzer — ĐÃ ĐO & ĐẠT (`< 2 giây`):** đo 8 thao tác trên máy demo ngày `09/12/2026` (bảng tổng hợp ở `dashboard/performance_analyzer_0912_tom_tat.csv`): mỗi lần đổi slicer vẽ xong trong **205–244 ms (`0,20–0,24 giây`)**, Refresh trang 2 hết **357 ms**, chuyển trang hết **359 ms**, truy vấn DAX lâu nhất **221 ms** (bảng hãng với Pearson hai lượt).
5. **Lưu ý demo `Classic` (Q3):** nhóm `Classic` có tuổi quan sát `27–76` nên ở trạng thái mặc định `1–20` trên trang 2 sẽ bị slicer lọc ẩn. Khi demo Q3, kéo slicer tuổi lên `0–80` (hoặc ít nhất `≥ 27`) để mở cột `Classic` và đường cong chữ U (xem ảnh dự phòng `docs/assets/m2_v1/anh_trang2_mo_classic_tuoi_0_80.png`). Cần phân biệt rõ: cột `Classic` trong Power BI là **Pearson `+0,431`**, còn **`+0,427`** trên Slide 8 là **Spearman** (tính bằng Python trên cùng `14.579` tin).

| Ca demo | Thao tác sau khi bỏ các lọc khác | Kết quả kỳ vọng |
|---|---|---|
| Thị trường | Trang 1 All | n=193.399; trung vị 10.999 USD; đại lý 63,9% |
| Người bán private | Trang 1 chọn private | n=69.809; trung vị 7.500 USD; đại lý 0% |
| Người bán dealer | Trang 1 chọn dealer | n=123.590; trung vị 13.500 USD; đại lý 100% |
| Tuổi phân tích | Trang 2 All, tuổi 1–20 | n=159.740; mức biên khoảng −9,7%/năm |
| Mở xe cổ Classic (Q3) | Trang 2 kéo slicer tuổi 0–80 | n=193.399; cột Classic hiện dương **Pearson +0,431** (slide Python: Spearman +0,427) |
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

- Nhóm xác nhận kế hoạch/phạm vi M2 và cập nhật trạng thái nghiệm thu Gate 3 trên bảng theo dõi chung.
- Ghép chương M1 (Chương 2), chương M2 (Chương 3) và chương M3 (Chương 4) cùng bộ 15 slide vào sản phẩm chung, thống nhất đánh số chương, hình, kiểu trích dẫn và thời lượng.
- Gate 3 ngày 11/12: nhóm đối chiếu số giữa báo cáo, slide, Workbook 12 sheet bản chốt (`46693a0a...`) và dashboard `09/12`, rồi xác nhận khóa số.
- Mốc theo kế hoạch: kiểm demo trước 15/12, diễn tập nhóm 17/12, đóng gói và nộp 20/12.
- Nộp gói cuối qua tài khoản/kênh môn học, kiểm đủ PBIX, báo cáo, slide, mã nguồn,
  dữ liệu/gói bàn giao và liên kết theo yêu cầu giảng viên. Trang 3 dự báo là tùy chọn.
