# Chương 3 Phân tích khám phá và dashboard thị trường xe cũ

Phân tích trên 193.399 tin sạch V1.0 cho thấy giá rao tập trung ở phân khúc phổ thông nhưng có đuôi phải dài. Tuổi xe và số dặm đều liên hệ âm với log giá; chiều và độ lớn của liên hệ tuổi–giá thay đổi theo đời xe. Trong cửa sổ tuổi 1–20, ba cụm hãng trọng tâm có độ dốc âm khác nhau sau khi kiểm soát số dặm và loại xe. Dashboard hai trang giúp xem các kết quả theo bộ lọc, đồng thời tách rõ hệ số động chưa kiểm soát và kết quả OLS có kiểm soát từ Python.

## 3.1 Dữ liệu và phạm vi phân tích

Đầu vào là ABT V1.0 do M1 bàn giao, gồm 193.399 dòng và 29 cột sau chuỗi 41 bước làm sạch, từ 295.451 tin ban đầu. Đơn vị phân tích là một tin còn lại sau các quy tắc lọc và gộp tin đăng lại. Giá được tính bằng USD và là giá rao, không phải giá giao dịch thực tế.

Thống kê mô tả và dashboard sử dụng toàn bộ ABT. Phân tích hỗ trợ xếp hạng biến cho mô hình chỉ dùng tập train, giữ nhãn chia tập của nhóm và loại các dòng có xi-lanh đã điền. Vì vậy, số mẫu của bảng ranking là 100.667, khác số mẫu toàn ABT. Việc nhận dữ liệu được kiểm bằng mã băm; manifest chia tập và dự báo test của M3 đã được đối chiếu theo listing_id.

Ba cụm hãng là các nhóm trọng tâm đã định nghĩa trước phân tích: JP gồm Toyota và Honda; US gồm Ford và Chevrolet; DE gồm BMW, Mercedes-Benz và Audi. Các nhóm này không bao phủ toàn bộ xe của Nhật, Mỹ hoặc Đức. Bốn nhóm đời xe thống nhất với Workbook: Classic trước năm 2000, Old từ 2000–2010, Mid từ 2011–2016 và Modern từ 2017.

## 3.2 Phương pháp và cách đọc kết quả

Pearson đo liên hệ tuyến tính; Spearman đo liên hệ giữa thứ hạng. Bộ máy tương quan tính từng cặp pandas.Series, ghép theo chỉ mục và loại cặp không hữu hạn, rồi báo hệ số, số cặp và khoảng tin cậy 95%. Phân tích liên hệ xi-lanh chỉ dùng các giá trị quan sát theo cờ cylinders_was_missing.

Khoảng tin cậy Pearson dùng biến đổi Fisher z; Spearman dùng xấp xỉ Bonett–Wright được triển khai trong mã nguồn. Với mẫu lớn, p-value có thể rất nhỏ ngay cả khi hệ số gần 0; phần diễn giải vì vậy ưu tiên độ lớn, khoảng tin cậy và ý nghĩa thực tế. Các khoảng này chưa điều chỉnh mọi phụ thuộc còn lại giữa tin của cùng người bán.

Đối với biến phân loại và log giá, phân tích dùng η², bổ sung ε² từ Kruskal–Wallis. Bảng so sánh cùng thang sử dụng r² cho biến số và η² cho biến phân loại trên cùng tập dòng. Đây là tỷ lệ biến thiên liên hệ trong mẫu của từng biến xét riêng; không cộng các tỷ lệ lại và không diễn giải như mức cải thiện R² ngoài mẫu.

Độ dốc có kiểm soát được ước lượng bằng OLS trên ln(giá), với tuổi, số dặm theo đơn vị 10.000 dặm và biến giả loại xe. Cửa sổ tuổi là 1–20; sai số chuẩn dùng HC3. Hệ số tuổi b được đổi thành 100 × (exp(b) − 1)% cho mỗi năm tuổi tăng thêm. Trong từng nhóm, loại xe có ít hơn 30 tin được loại khỏi cấu hình kiểm soát loại xe nhằm tránh ước lượng thiếu ổn định. Số mẫu ở bảng kết quả là số thực sự dùng khi ước lượng.

## 3.3 Q1 Phân phối giá và liên hệ với các đặc trưng

Giá trung vị là 10.999 USD; tứ phân vị thứ nhất và thứ ba là 5.995 và 19.900 USD. Như vậy, 50% tin nằm trong khoảng xấp xỉ 6–20 nghìn USD. Hệ số lệch của giá là 2,838, giảm về −0,290 sau log tự nhiên. Log giúp giảm độ lệch tuyệt đối trong mẫu này, nhưng không chứng minh giá sau log có phân phối chuẩn.

![Phân phối giá gốc và log giá](assets/m2_v1/eda_Q1_price_distribution.png)

Hình 3.1 Phân phối giá gốc và log giá trên toàn bộ ABT V1.0. Nguồn: eda_numeric.csv và hình Python cùng phiên bản.

| Biến so với log giá | n | Pearson r | Spearman ρ | KTC 95% của ρ |
|---|---:|---:|---:|---|
| Tuổi xe | 193.399 | −0,247 | −0,535 | [−0,538; −0,531] |
| Số dặm | 193.399 | −0,505 | −0,559 | [−0,562; −0,556] |
| Log số dặm | 193.399 | −0,328 | −0,559 | [−0,562; −0,556] |
| Xi-lanh quan sát | 143.879 | +0,137 | +0,169 | [+0,164; +0,174] |

Tuổi có Spearman âm rõ hơn Pearson, phù hợp với việc quan hệ tuổi–giá không được mô tả đầy đủ bởi một đường thẳng trên toàn miền tuổi. Số dặm gốc có |Pearson| lớn hơn log số dặm trong mẫu này. Spearman của hai biến số dặm giống nhau vì phép log tăng nghiêm ngặt trên miền dương và giữ nguyên thứ hạng.

![Pearson và Spearman trên hai thang giá](assets/m2_v1/eda_Q1_pearson_vs_spearman.png)

Hình 3.2 Pearson và Spearman trên giá gốc và log giá. Mỗi hệ số được tính từ các cặp dữ liệu cấp tin, không phải từ các điểm trung vị.

Kiểm tra độ nhạy ở các tin có số dặm từ 1.000 trở lên còn 190.360 dòng: Pearson số dặm–log giá là −0,520, còn Pearson log số dặm–log giá là −0,501. Khoảng cách thu hẹp mạnh so với toàn mẫu, cho thấy các giá trị số dặm rất nhỏ ảnh hưởng đáng kể đến biến log. Kết quả này không phải lý do tự động loại mọi tin có số dặm thấp; cần phân biệt xe mới, sai số khai báo và mục tiêu của từng phân tích.

| Biến | Thước đo liên hệ với log giá | Tỷ lệ trong mẫu | n |
|---|---|---:|---:|
| Nhóm đời xe | η² | 26,47% | 193.399 |
| Số dặm | r² | 25,53% | 193.399 |
| Tình trạng xe | η² | 12,00% | 193.399 |
| Log số dặm | r² | 10,74% | 193.399 |
| Loại xe | η² | 10,35% | 193.399 |

Nhóm đời xe và số dặm có liên hệ biên đáng chú ý với log giá trong các biến khảo sát. Tình trạng xe cũng có liên hệ, nhưng cần đọc cùng cơ chế không khai báo tình trạng. η² phụ thuộc cách chia nhóm và có thể tăng khi có nhiều nhãn; bảng này không thay thế kiểm chứng mô hình của M3.

## 3.4 Q1b Loại người bán và dữ liệu thiếu

Có 123.590 tin đại lý và 69.809 tin chính chủ, tương ứng tỷ trọng đại lý 63,90%. Tỷ lệ không khai báo tình trạng ở đại lý là 50,57%, cao hơn mức 14,95% ở chính chủ. Cờ thiếu tình trạng và loại người bán có Cramér's V = 0,353. Đây là bằng chứng mô tả cho thấy việc thiếu thông tin liên hệ với nhóm quan sát được; chưa đủ để xác định cơ chế MAR hay MNAR.

Nhãn unknown được giữ để thể hiện không khai báo, không xem là một bậc chất lượng nằm trên new hoặc dưới salvage. Khi so giá giữa các mức tình trạng, cần xem thêm tuổi, loại xe và loại người bán. Trung vị giá của unknown không trực tiếp cho biết chất lượng vật lý của các xe trong nhóm.

Spearman riêng phần tuổi–log giá khi loại ảnh hưởng tuyến tính của hạng số dặm là −0,403. Với số dặm–log giá khi kiểm soát hạng tuổi, hệ số là −0,440. Liên hệ âm vẫn còn sau bước kiểm soát này. Tuy nhiên, tương quan riêng phần trên hạng chưa xử lý mọi dạng phi tuyến và không loại trừ nhiễu do phiên bản xe, lịch sử tai nạn hoặc tình trạng thực tế.

## 3.5 Q2 Chênh lệch giá theo tuổi và số dặm giữa các cụm hãng

Kết quả dưới đây dùng cùng cấu hình odometer_type, tuổi 1–20 và sai số HC3. Dấu âm cho biết giá rao thấp hơn ở xe nhiều tuổi hơn, khi giữ các biến kiểm soát trong mô hình cố định.

| Cụm trọng tâm | n ước lượng | % theo mỗi năm tuổi | KTC 95% | % theo 10.000 dặm |
|---|---:|---:|---|---:|
| JP | 24.209 | −6,54 | [−6,70; −6,38] | −3,82 |
| US | 42.566 | −7,04 | [−7,17; −6,91] | −4,19 |
| DE | 13.749 | −7,39 | [−7,65; −7,14] | −6,42 |

![Độ dốc có kiểm soát theo cụm hãng](assets/m2_v1/eda_Q2_depreciation_by_cluster.png)

Hình 3.3 Độ dốc giá theo tuổi và số dặm của ba cụm trọng tâm. Hệ số được quy đổi từ OLS log giá; khoảng tin cậy dùng HC3.

JP có ước lượng độ dốc tuổi âm nhẹ nhất trong ba cụm khảo sát. Theo số dặm, DE có ước lượng độ dốc âm lớn nhất về độ lớn. Kết luận chỉ áp dụng cho tập hãng, miền tuổi và cấu hình kiểm soát đã nêu; chưa đủ để kết luận mọi xe Nhật giữ giá tốt hơn mọi xe Mỹ hoặc Đức. Các mô hình được fit riêng từng cụm, chưa có kiểm định tương tác chung để khẳng định mọi chênh lệch cặp cụm đều có ý nghĩa thống kê.

Số mẫu ước lượng thấp hơn số xe cùng cụm trong cửa sổ tuổi: JP loại 21 tin, US loại 12 tin và DE loại 37 tin thuộc loại xe quá hiếm. Đây là lý do n ở bảng tĩnh có thể nhỏ hơn n đang hiển thị trên visual động.

Kiểm tra trong riêng SUV, vẫn giới hạn tuổi 1–20 và kiểm soát số dặm, cho kết quả JP −5,81%/năm (n = 7.150), US −8,26% (n = 11.045) và DE −8,28% (n = 5.068). Thứ tự mô tả của JP còn giữ trong phân khúc này, trong khi US và DE gần nhau hơn. Không suy rộng kết quả SUV sang mọi loại xe hoặc dùng thứ tự này như một kiểm định chênh lệch.

## 3.6 Q3 Liên hệ tuổi và giá thay đổi theo đời xe

| Đời xe | Năm sản xuất | Tuổi quan sát | n | Spearman tuổi–log giá |
|---|---|---|---:|---:|
| Classic | 1950–1999 | 27–76 | 14.579 | +0,427 |
| Old | 2000–2010 | 16–26 | 43.154 | −0,027 |
| Mid | 2011–2016 | 10–15 | 63.948 | −0,272 |
| Modern | 2017–2027 | 0–9 | 71.718 | −0,526 |

![Spearman theo nhóm đời xe](assets/m2_v1/eda_Q3_rho_by_era.png)

Hình 3.4 Liên hệ tuổi–log giá theo đời xe trên V1.0. Các nhóm có miền năm và miền tuổi khác nhau.

Classic có hệ số dương, còn Modern và Mid có hệ số âm; Old có liên hệ âm rất yếu. Kết quả cho thấy một hệ số chung có thể che khuất sự thay đổi quan hệ theo miền tuổi. Riêng nhóm Old, cỡ mẫu lớn không biến hệ số −0,027 thành một liên hệ mạnh về thực tế.

Các mốc đời xe được xác định trước theo hợp đồng dữ liệu. Kết quả phân nhóm chỉ cho thấy liên hệ dương xuất hiện trong miền Classic quan sát 27–76 tuổi, không xác định một tuổi chuyển chiều chính xác cho toàn thị trường. Muốn ước lượng điểm gãy cần một mô hình riêng và kiểm tra độ bất định. Giá trị sưu tầm, độ hiếm và phục chế là những giải thích có thể xem xét, chưa được xác nhận trực tiếp bởi các biến hiện có.

## 3.7 Xếp hạng biến và kết nối với mô hình M3

Ranking dùng 100.667 dòng train có xi-lanh quan sát; chuẩn hóa các biến trên cùng tập dòng. Bảng không dùng thống kê toàn ABT để thay cho kết quả lựa chọn biến trên train.

| Hạng OLS | Biến | β OLS chuẩn hóa | β Ridge chuẩn hóa | VIF |
|---|---|---:|---:|---:|
| 1 | odometer | −0,544 | −0,544 | 1,323 |
| 2 | cylinders_num | +0,242 | +0,242 | 1,101 |
| 3 | miles_per_year | +0,215 | +0,215 | 1,651 |
| 4 | car_age | −0,106 | −0,106 | 1,603 |

Bộ biến đã thống nhất với M3 và Sheet 08b: odometer, cylinders_num, miles_per_year và car_age. Kết quả M2 khớp 52 trường kiểm tra trong CSV M3 và 48 trường trong Sheet 08b. VIF lớn nhất khoảng 1,651, nhưng mức VIF thấp không chứng minh các hệ số là nhân quả.

Hệ số có điều kiện khác liên hệ biên: miles_per_year có β dương khi đưa cùng tuổi và tổng số dặm vào mô hình, trong khi đây là biến dẫn xuất có quan hệ với cả hai. Không diễn giải dấu dương thành khuyến nghị chạy xe nhiều hơn để tăng giá. Ranking cũng không thay cho Gain của mô hình cây. Kết quả dự báo cuối cùng và các chẩn đoán sai số thuộc chương M3.

## 3.8 Dashboard Power BI và kiểm chứng số

Mô hình gồm một Fact theo listing_id và bốn Dim cho hãng, bang, tình trạng và đời xe, với quan hệ một–nhiều và lọc một chiều. Trang 1 trình bày quy mô, giá trung vị, tuổi trung vị, tỷ lệ đại lý và phân phối giá. Trang 2 trình bày đường trung vị theo tuổi, hệ số theo hãng, đời xe và bảng độ dốc có kiểm soát.

Tám measure gốc được giữ nguyên. Đối chiếu sáu bộ lọc gồm toàn bộ, Toyota, BMW, SUV, Modern và tuổi 1–20 trên năm đại lượng cho 30/30 PASS. Đếm và giá trung vị khớp tuyệt đối; sai lệch lớn nhất của hệ số hoặc %/năm khoảng 1,55 × 10⁻¹³. Các cột Python đã được tính lại từ Fact khớp ABT V1.0 theo ID.

KPI bổ sung tỷ lệ đại lý dùng KEEPFILTERS và COALESCE để giữ lựa chọn người bán. Bảng kết quả DAX và ảnh sau sửa được đối chiếu với Python trên 10 ngữ cảnh, đều khớp: toàn bộ khoảng 63,9%, private bằng 0%, dealer bằng 100%, ngữ cảnh không có dòng trả BLANK. Đây là kiểm tra trên bằng chứng xuất từ Power BI; phép so CSV không tự thực thi DAX hay đo tốc độ tương tác.

Các measure Pearson và độ dốc động là liên hệ biên trong bộ lọc. Với tuổi 1–20, n = 159.740 và mức biên khoảng −9,68%/năm. Kết quả này khác mức có kiểm soát toàn ABT cùng cửa sổ tuổi là −6,76%/năm do hai mô hình có tập biến giải thích khác nhau. Không dùng một số thay cho số còn lại.

Bảng phễu làm sạch và bảng OLS từ Python không nối quan hệ và ghi rõ không đổi theo slicer. Khoảng giá trên histogram là cận dưới của nhóm rộng 5 nghìn USD. Bản hoàn thiện ngày 09/12 đã chuyển toàn bộ nhãn trục/chú giải sang tiếng Việt, bổ sung `Số tin (n)` vào tooltip của ba biểu đồ giá trung vị, xác nhận cả bốn quan hệ `*:1` lọc một chiều (`Active`) trong *Manage relationships*, và đo Performance Analyzer trên máy demo qua 8 thao tác: mỗi lần đổi slicer hoàn tất trong **205–244 ms (`0,20–0,24 giây`)**, chuyển trang **359 ms**, đạt tiêu chí lọc `< 2 giây`. Khi trình bày nhóm `Classic` (tuổi 27–76) trên trang 2, cần kéo slicer tuổi lên tối thiểu 27 (ví dụ 0–80); cột `Classic` trong Power BI hiển thị Pearson `+0,431`, khác nhẹ Spearman `+0,427` từ Python.

## 3.9 Giới hạn và kết luận

Dữ liệu phản ánh các tin đăng trong khoảng thu thập năm 2026, không phải một mẫu xác suất đại diện toàn thị trường. Các mô tả có thể chịu ảnh hưởng của quy tắc lọc, tự khai thông tin, giá trả góp được rao như giá xe và phụ thuộc còn lại giữa các tin. Không có đầy đủ trim, option, tình trạng tai nạn, mức phục chế và giá giao dịch.

Chênh lệch giá giữa các xe khác tuổi tại một thời điểm gồm cả khác biệt đời xe và cơ cấu mẫu. Các độ dốc trong chương mô tả liên hệ giá rao theo tuổi và số dặm có điều kiện trong mẫu. Muốn đánh giá diễn biến giá của cùng một xe qua các năm cần dữ liệu theo dõi xe theo thời gian. HC3 điều chỉnh sai số chuẩn trước phương sai thay đổi, trong khi nhiễu còn sót, phụ thuộc giữa tin và sai đặc tả vẫn cần được xem xét.

Q1 cho thấy cần kết hợp mô tả giá, số dặm và nhóm đời xe, đồng thời đọc tình trạng xe cùng dữ liệu thiếu. Q2 cho thấy các cụm trọng tâm có ước lượng độ dốc khác nhau trong miền tuổi đã chọn. Q3 cho thấy quan hệ tuổi–giá thay đổi giữa xe hiện đại và Classic. Các kết quả này cung cấp căn cứ diễn giải và định hướng đặc trưng cho M3. Ranking và CV được tính trên train. EDA dùng toàn ABT và 28.999 ID test V1.0 đã xuất hiện trong test v0.9 có kết quả được tham khảo trước đó, nên cần đánh giá thêm trên dữ liệu mới độc lập để kiểm chứng khả năng khái quát.

## Nguồn kết quả và khả năng tái lập

Các bảng xuất từ lần chạy M2 V1.0 ngày 05/12/2026 ở outputs/reports/m2_v1_20261205 gồm eda_numeric.csv, correlation_results.csv, common_scale_ranking.csv, partial_correlations.csv, confounding_condition_missing.csv, confounding_cramers_v.csv, group_depreciation.csv, era_ranges.csv và feature_ranking_m2.csv. Số chính nằm trong m2_key_numbers.csv; hình sử dụng đúng các bảng của lần chạy này.

SHA-256 của ABT là b372a912a9be22feb330c251a0e380ec29d6603802893eb924a1d8b0168be067. Phương pháp và lệnh tái lập ở src/analysis/M2_HANDOFF.md. Bằng chứng DAX và KPI bổ sung ở dashboard/GATE2_REVIEW_20261205.md và dashboard/GATE2_FOLLOWUP_20261206.md. Các số hiển thị được làm tròn từ giá trị gốc, không làm tròn trước khi đối chiếu.
