# Nghiệm thu DAX Gate 2 và review ảnh Power BI — 05/12/2026

**Cập nhật 06/12:** đã nhận và kiểm bằng chứng sửa KPI 10/10 ngữ cảnh cùng ảnh mới.
Xem [bổ sung nghiệm thu](GATE2_FOLLOWUP_20261206.md); nội dung dưới là biên bản trước sửa.

## Kết luận

**Đối chiếu DAX Gate 2: 30/30 PASS**, mã thoát 0; không có FAIL/PENDING.
Sai lệch lớn nhất `1.545430450278218e-13` (dòng Modern, %/năm).
Đếm và trung vị khớp tuyệt đối. Đã tính lại 30 giá trị Python từ Fact và đối chiếu
Fact với ABT V1.0 theo listing_id; sai lệch tham chiếu tối đa `1.9895196601282805e-13`.

**Dashboard còn một lỗi measure bổ sung cần sửa trong Power BI:** `% đại lý`.
Không xem kết quả 30 ô này là nghiệm thu KPI mới, toàn bộ tương tác hay hiệu năng.
M2 chạy Python trên CSV thực nhận; không tự thực thi DAX trên máy này.
Ảnh chỉ xác nhận trạng thái được chụp, chưa xác nhận tương tác trực tiếp.

## Nguồn và tái lập

Nguồn: [Drive 5/12/powerbi](https://drive.google.com/drive/folders/1X3kgjOVbecpQKzsWQrF1grN3KgmTKHp9).
Đã đọc CSV, hướng dẫn dựng, query và bốn ảnh. Không sửa PBIX.

- [CSV đã điền](dax_parity_check.csv), nhận nguyên byte từ Drive:
  SHA-256 `2a13f4e769fcd8559a82dae782b6f65525089c14705b72de154984a4e263c13b`.
- [Query do người dựng cung cấp](parity_query.dax): gọi các measure thật, không gán số DAX cố định;
  %/năm nhân 100 theo đơn vị CSV. Query view xét từng filter riêng, không mang slicer mặc định trang 2.
- [Kết quả chạy lại](dax_parity_result.csv): 6 bộ lọc × 5 đại lượng.
- ABT: 193.399 dòng, SHA-256
  `b372a912a9be22feb330c251a0e380ec29d6603802893eb924a1d8b0168be067`.
- Fact bằng các cột tương ứng trong ABT theo ID; khóa của 4 Dim hợp lệ.
  Phiên bản, tên và đặc tả sáu bộ lọc CSV khớp `DEFAULT_PARITY_FILTERS`.
- Bằng chứng nhận cục bộ: `outputs/reports/m2_gate2_20261205/`.
  Kết quả gốc lưu đúng đường dẫn yêu cầu bên dưới; bản trong dashboard để review trên Git.

Chạy từ gốc repo với môi trường đã cài requirements:

```powershell
python -X utf8 -m src.analysis.parity_check --csv dashboard/dax_parity_check.csv --out outputs/reports/m2_v1_20261204/dax_parity_result.csv
```

## Review phần bổ sung

| Mục | Nhận xét |
|---|---|
| Khoảng giá | `INT(price / 5000) * 5` đúng cho bước 5 nghìn USD, giá dương V1.0. Đây là cận dưới: 0 = [0,5), 5 = [5,10), v.v. Giá đúng 150.000 thuộc nhóm 150. Giữ trục số/sắp tăng. |
| Phễu làm sạch | 295.451 → 193.399; 13 bước thay đổi số dòng trong nhật ký 41 bước khớp ảnh. Bảng không nối quan hệ là phù hợp. Thêm chú thích “Toàn bộ ABT V1.0; không đổi theo slicer”. |
| Độ dốc có kiểm soát | 10 dòng brand/cluster trong ảnh khớp `group_depreciation.csv` khi làm tròn 2 số; `controls=odometer_type`, tuổi 1–20, OLS HC3. Đã ghi bảng tĩnh và nguồn Python. Bổ sung “không đổi theo slicer”; không cộng tổng n/hệ số giữa brand và cluster. |
| Slicer tuổi | Ảnh trang 2 cho 1–20, n=159.740, mức biên −9,7%/năm, khớp CSV. |
| Màu cụm | Ảnh thể hiện JP xanh, US cam, DE tím; hợp quy ước Python. Mã cần giữ: JP #1b9e77, US #d95f02, DE #7570b3; ảnh không chứng minh được mã hex trong cấu hình. |
| Model View | Thấy 4 Dim nối Fact theo hướng một chiều và hai Ref rời. Một đầu quan hệ YearEra bị che; cần người dựng kiểm lại 1:* trong Manage relationships khi demo. |
| Bố cục | Hai trang đủ nội dung lõi. Phụ đề Pearson theo đời xe bị cắt cuối ở ảnh trang 2; rút ngắn hoặc bật xuống dòng. |

Tám measure gốc ở mục 3 của `dax_measures.md` giữ nguyên. Nội dung được người dựng
báo giữ nguyên và query/CSV khớp về số; chưa trích xuất toàn văn measure từ mô hình PBIX.

## Sửa KPI % đại lý

Công thức trong hướng dẫn nhận được:

```DAX
% đại lý = DIVIDE ( CALCULATE ( [Số tin], Fact_Listings[seller_type] = "dealer" ), [Số tin] )
```

`CALCULATE` thay bộ lọc trên cùng cột. Với slicer `Fact_Listings[seller_type]`
chọn private, tử số vẫn là dealer. Trên toàn V1.0 có 123.590 dealer và 69.809 private,
nên công thức cũ suy ra khoảng **177,04%** thay vì 0%.
Đây là phân tích ngữ nghĩa DAX và số đếm Python; chưa chạy ca này trong Power BI.
[Microsoft Learn: KEEPFILTERS](https://learn.microsoft.com/en-us/dax/keepfilters-function-dax)
giải thích cách giữ giao với bộ lọc đang có.

Công thức thay thế đã ghi ở mục 5 của [dax_measures.md](dax_measures.md):
dùng `KEEPFILTERS`, đổi tử số BLANK thành 0 bằng `COALESCE`, giữ mẫu số rỗng trả BLANK.
**Người dựng cần áp dụng vào PBIX và kiểm trực tiếp**:

| Chọn loại người bán, bỏ các lọc khác | Số tin | % đại lý kỳ vọng |
|---|---:|---:|
| All | 193.399 | 63,90415669% (hiển thị 63,9%) |
| private | 69.809 | 0% |
| dealer | 123.590 | 100% |

Sau đó thử thêm cụm hãng/bang và bộ lọc không có dòng: KPI không vượt 100%;
ngữ cảnh rỗng hiện BLANK. Gửi lại ảnh private, dealer và PBIX đã lưu.
Sửa KPI này không đổi tám measure gốc; vẫn nên chạy lại query parity sau khi lưu bản cuối.

## Phần còn lại

Người dựng sửa KPI, bổ sung chú thích bảng tĩnh, xử lý phụ đề bị cắt và kiểm
tương tác/refresh/hiệu năng trên máy demo. Gửi PBIX cùng ảnh sau sửa.
Gate 3 khóa số báo cáo/slide và buổi diễn tập vẫn chưa nghiệm thu.

