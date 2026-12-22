# Nội dung thuyết trình M2 cho slide 5 đến 9

Phiên bản V1.0, rà ngày 06/12/2026. Dùng cùng [chương báo cáo M2](M2_REPORT_V1.md).
Thời lượng nói mục tiêu khoảng 4 phút 30 giây, gồm demo ngắn. Giữ năm slide để
ghép đúng vị trí 5–9 trong khung nhóm. Số làm tròn từ nguồn trong [bảng đối chiếu](M2_CONTENT_NUMBERS_V1.csv).

## Slide 5 Giá rao tập trung trong khoảng 6–20 nghìn USD

Nội dung hiển thị:

- 193.399 tin sạch, giá trung vị 10.999 USD.
- 50% tin nằm trong khoảng 5.995–19.900 USD.
- Log giảm độ lệch phân phối, không chứng minh phân phối chuẩn.

Hình: [phân phối giá](assets/m2_v1/eda_Q1_price_distribution.png).
Chú thích: biểu đồ bên trái giới hạn đến P99 để nhìn rõ phần chính; các số tóm tắt dùng toàn ABT.

Lời nói khoảng 45 giây:

“Sau phần làm sạch, em phân tích 193.399 tin V1.0. Giá rao có đuôi phải dài:
trung vị là 10.999 USD, một nửa số tin nằm trong khoảng gần 6 đến 20 nghìn USD.
Vì vậy, chỉ nhìn giá trung bình sẽ khó mô tả chiếc xe điển hình. Sau log tự nhiên,
độ lệch tuyệt đối giảm rõ, nhưng em không xem đây là bằng chứng phân phối chuẩn.
Các kết quả tiếp theo là liên hệ với giá rao trên dữ liệu cắt ngang, không phải
giá giao dịch hay diễn biến giá của cùng một chiếc xe qua thời gian.”

Nguồn: eda_numeric.csv; m2_key_numbers.csv, các khóa n_listings, price_median, price_q1, price_q3.

## Slide 6 Tuổi và số dặm liên hệ với giá theo cách khác nhau

Nội dung hiển thị:

- Tuổi–log giá: Pearson −0,247, Spearman −0,535.
- Số dặm–log giá: Pearson −0,505.
- Thiếu tình trạng: đại lý 50,57%, chính chủ 14,95%.

Hình: [Pearson và Spearman](assets/m2_v1/eda_Q1_pearson_vs_spearman.png).
Chú thích: xi-lanh chỉ dùng 143.879 giá trị quan sát, các cặp còn lại dùng 193.399 tin.

Lời nói khoảng 55 giây:

“Pearson đo liên hệ tuyến tính, còn Spearman đo liên hệ thứ hạng. Với tuổi xe,
hai hệ số là âm 0,247 và âm 0,535: thứ hạng giá giảm theo tuổi rõ hơn mức mà một
đường thẳng chung mô tả được. Số dặm gốc có Pearson khoảng âm 0,505, mạnh hơn
log số dặm trong mẫu này. Điều đó cho thấy không nên lấy log mọi biến theo thói quen.
Em cũng kiểm tra dữ liệu thiếu: đại lý không khai tình trạng ở khoảng 50,57% tin,
so với 14,95% ở chính chủ. Vì vậy unknown là thiếu thông tin, không phải một mức
chất lượng xe. Với mẫu lớn, em đọc hệ số và khoảng tin cậy, không chỉ đọc p-value.”

Nguồn: correlation_results.csv, confounding_condition_missing.csv.
Nếu bị hỏi log số dặm: trên 190.360 tin có số dặm ≥1.000, Pearson số dặm gốc −0,520
và log số dặm −0,501; hai giá trị gần nhau hơn. Spearman không đổi qua log trên cùng dòng.

## Slide 7 JP có độ dốc tuổi âm nhẹ nhất trong ba cụm khảo sát

Nội dung hiển thị:

- Tuổi 1–20, OLS log giá, kiểm soát số dặm và loại xe, sai số HC3.
- JP −6,54%, US −7,04%, DE −7,39% cho mỗi năm tuổi.
- Bảy hãng trọng tâm, kết quả mô tả liên hệ cắt ngang.

Hình: [độ dốc cụm hãng](assets/m2_v1/eda_Q2_depreciation_by_cluster.png).
Hiển thị n và KTC 95% trên hình. JP = Toyota/Honda; US = Ford/Chevrolet;
DE = BMW/Mercedes-Benz/Audi.

Lời nói khoảng 55 giây:

“Nhóm phân biệt độ lớn tương quan với độ dốc giá theo tuổi. Để ước lượng độ dốc,
em hồi quy log giá theo tuổi, kiểm soát số dặm và loại xe, giới hạn tuổi từ 1 đến 20.
Sau quy đổi từ hệ số log, độ dốc tuổi của JP là âm 6,54%, US âm 7,04% và DE âm
7,39% mỗi năm tuổi. JP có ước lượng âm nhẹ nhất trong ba cụm trọng tâm. Hình kèm
khoảng tin cậy HC3 và số mẫu thực sự ước lượng. Tuy nhiên, mỗi cụm chỉ gồm các hãng
đã chọn; kết quả không đại diện mọi xe cùng quốc gia và chưa phải phép kiểm định
mọi chênh lệch cặp cụm. Các hệ số mô tả liên hệ cắt ngang giữa những xe khác nhau.”

Nguồn: group_depreciation.csv, group_type=cluster, controls=odometer_type, age_window=1-20.
Dự phòng: trong SUV, JP −5,81%, US −8,26%, DE −8,28%/năm khi kiểm soát số dặm.

## Slide 8 Liên hệ tuổi–giá dương trong nhóm Classic

Nội dung hiển thị:

- Classic trước năm 2000: Spearman +0,427.
- Modern: −0,526; Old gần 0.
- Không xác định một tuổi chuyển chiều chính xác từ bảng phân nhóm.

Hình: [hệ số theo đời xe](assets/m2_v1/eda_Q3_rho_by_era.png).
Chú thích: Classic quan sát 27–76 tuổi; các nhóm có miền năm khác nhau.

Lời nói khoảng 45 giây:

“Ở nhóm Classic trước năm 2000, liên hệ tuổi với log giá là dương 0,427,
trong khi Modern là âm 0,526 và Old gần 0. Một hệ số âm cho toàn mẫu vì thế có
thể che khuất sự khác nhau giữa các miền tuổi. Em không suy ra rằng mọi xe đều
tăng giá sau đúng 27 năm: đây là biên nhóm đã định nghĩa trước, không phải điểm
gãy được ước lượng. Giá trị sưu tầm và phục chế có thể là giải thích, nhưng dữ liệu
không đo trực tiếp các yếu tố này. Kết quả cung cấp lý do để M3 xem xét quan hệ
phi tuyến và kiểm chứng trên tập chia riêng.”

Nguồn: correlation_results.csv, scope=year_era, x=car_age, y=log_price; era_ranges.csv.

## Slide 9 Dashboard và đối chiếu số

Nội dung hiển thị:

- Một Fact và bốn Dim (`*:1`, lọc một chiều, đã kiểm *Manage relationships*), hai trang lõi trên V1.0.
- DAX/Python 30/30 PASS; KPI đại lý khớp 10/10 ngữ cảnh; Performance Analyzer lọc **`0,20–0,24 giây`** (`< 2 giây`).
- Hệ số động là liên hệ biên, bảng OLS có kiểm soát là bảng tĩnh.

Hình: [trang 1 hoàn thiện](assets/m2_v1/anh_trang1_tong_quan.png),
[trang 2 mặc định 1–20](assets/m2_v1/anh_trang2_tuong_quan_khau_hao.png) và ảnh dự phòng mở Classic [trang 2 tuổi 0–80](assets/m2_v1/anh_trang2_mo_classic_tuoi_0_80.png).

Lời nói khoảng 25 giây trước demo:

“Dashboard dùng một Fact và bốn Dim. Sáu bộ lọc trên năm đại lượng cho 30 trên
30 kết quả khớp Python, sai lệch lớn nhất khoảng 1,55 nhân 10 mũ âm 13.
KPI đại lý bổ sung cũng khớp ở 10 ngữ cảnh sau sửa. Các measure động chưa kiểm soát
số dặm và loại xe; bảng OLS bên cạnh là kết quả Python tĩnh và có ghi rõ phạm vi.
Em minh họa nhanh cách bộ lọc làm đổi số mẫu và KPI.”

Demo khoảng 40 giây: trang 1 private → 69.809 tin, 0%; dealer → 123.590 tin, 100%;
trang 2 giữ tuổi 1–20 → 159.740 tin, khoảng −9,7%/năm; sau đó kéo slicer tuổi lên 0–80
để mở đường chữ U và cột Classic dương (**Pearson +0,431** trên Power BI, khác nhẹ
Spearman +0,427 trên slide 8). Chỉ ra bảng tĩnh không đổi. Chuyển tiếp: “Phần M3 sẽ
kiểm chứng các lựa chọn đặc trưng và đánh giá dự báo trên tập test đã khóa theo nhóm xe.”

Nếu không chạy được demo: dùng hai ảnh mới và bảng DAX, nói rõ đang minh họa bằng ảnh,
không nhận là tương tác trực tiếp. Checklist máy demo ở [M2_DEMO_CHECKLIST_V1.md](M2_DEMO_CHECKLIST_V1.md).

## Điều cần tránh khi nói

Không gọi −6,54% là mức giảm giá chắc chắn của cùng xe sau một năm.
Không dùng −9,68% biên thay cho −6,76% có kiểm soát.
Không gọi 30 ô đối chiếu là đã kiểm mọi tương tác/hiệu năng.
Không coi dấu dương của miles_per_year trong ranking là tác động nhân quả.
Không gọi mốc Classic là điểm gãy ước lượng.
Không đọc 50,57% và 14,95% thành tỷ trọng người bán: đó là tỷ lệ thiếu tình trạng trong từng nhóm.
