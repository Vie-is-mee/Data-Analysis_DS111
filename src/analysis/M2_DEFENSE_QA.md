# Vấn đáp M2 — 20 câu trả lời và bằng chứng V1.0

Rà ngày 06/12/2026 trên ABT V1.0. Dùng bảng/hình ở
`outputs/reports/m2_v1_20261205/`, [chương M2](../../docs/M2_REPORT_V1.md)
và [nội dung slide 5–9](../../docs/M2_SLIDES_5_9_V1.md).
Đối chiếu DAX gốc 30/30 và KPI đại lý bổ sung 10/10 đã có bằng chứng.
Gate 3 vẫn cần nhóm xác nhận.

## 1. Pearson và Spearman khác nhau thế nào?

Pearson đo mức liên hệ tuyến tính giữa hai biến số. Spearman là tương quan trên
thứ hạng, phù hợp khi quan hệ đơn điệu nhưng không tuyến tính hoặc có thứ bậc.
Em báo cả hai, kèm n và KTC; chọn hệ số chính theo quy tắc đã ghi trước phân tích.
Mở `correlation_results.csv` và `eda_Q1_pearson_vs_spearman.png`.

## 2. Tại sao Spearman với price và log_price bằng nhau?

Log tăng nghiêm ngặt trên giá dương nên giữ nguyên thứ hạng và các nhóm đồng hạng.
Trên cùng tập dòng, Spearman không đổi; Pearson có thể đổi vì khoảng cách số đổi.
Log không mặc nhiên cải thiện mọi quan hệ. Mở hai dòng tương ứng trong bảng tương quan.

## 3. Tại sao không chỉ đọc p-value?

Mẫu rất lớn khiến liên hệ nhỏ cũng có p-value rất thấp. Cần đọc độ lớn hệ số,
khoảng tin cậy, số mẫu và ý nghĩa thực tế; p không đo mức quan trọng hay nhân quả.
Mở cột hệ số, p, n và KTC trong `correlation_results.csv`.

## 4. Vì sao không dùng một tương quan chung cho mọi tuổi xe?

Quan hệ có thể phi tuyến và khác nhau giữa các miền tuổi. Em xem đường trung vị,
phân nhóm đời xe và hệ số từng nhóm. Miền năm mỗi nhóm khác nhau nên không dùng
chênh lệch hệ số để kết luận ngay nhóm nào khấu hao nhanh hơn. Mở hình Q3.

## 5. Tương quan âm hơn có đồng nghĩa mất giá nhanh hơn không?

Không. Hệ số tương quan đo độ chặt của liên hệ, không đo mức thay đổi giá trên
mỗi năm. Độ dốc OLS trên log giá mới quy đổi được thành 100 × (exp(b) − 1)%/năm.
Mở `group_depreciation.csv`; so cấu hình cùng cửa sổ tuổi và cùng biến kiểm soát.

## 6. Em đã kiểm soát biến nhiễu như thế nào?

Em so độ dốc chưa kiểm soát với độ dốc có số dặm và loại xe, xem cơ cấu loại xe
theo cụm hãng, phân tầng người bán và tính tương quan riêng phần. Các bước này
giúp diễn giải thận trọng, chưa loại mọi yếu tố nhiễu. Mở `confounding_*` và bảng độ dốc.

## 7. Xi-lanh đã được điền thì có dùng trực tiếp không?

Phân tích liên hệ dùng giá trị quan sát dựa trên `cylinders_was_missing`. Ranking
production cũng bỏ dòng đã điền trước khi chọn mẫu chung, khớp TV3. Nếu thiếu cờ,
kết quả có ghi giới hạn. Các mô hình của TV3 học cách điền trong từng fold train.
Mở `feature_ranking_m2.csv`, `eda_numeric.csv` và `ranking.py`.

## 8. Vì sao ranking OLS khác ranking Spearman?

Spearman biên nhìn từng biến riêng. Hệ số OLS chuẩn hóa thể hiện liên hệ có điều
kiện khi giữ các biến khác cố định và có thể bị cộng tuyến tác động. Em dùng
cùng train, cùng tập dòng, cùng thang cho OLS/Ridge; không gọi một bảng là chân lý
duy nhất. Mở các cột `beta_ols`, `vif` và `spearman_rho_marginal`.

## 9. Biến phân loại có dùng Pearson trên mã nhãn không?

Không tự gán mã tùy ý cho biến không thứ tự rồi diễn giải Pearson. Em dùng η²
cho liên hệ với log giá, ε² từ Kruskal–Wallis và Cramér's V giữa hai biến phân loại.
η² trên mẫu có thể tăng theo số nhãn nên cần diễn giải và kiểm chứng mô hình.
Mở `categorical_association.csv` và `common_scale_ranking.csv`.

## 10. Tương quan riêng phần là gì, khi nào không xác định?

Em hồi quy hai biến theo các biến kiểm soát rồi tính tương quan của hai phần dư;
với Spearman thì lấy hạng trước. Nếu một phần dư bằng 0 trong độ chính xác số học,
không còn biến thiên để tính hệ số: hàm trả NaN kèm lý do. Mở kiểm thử phần dư
suy biến trong `tests/test_m2_correlation.py` và `partial_correlations.csv`.

## 11. DAX được kiểm chứng thế nào?

Python xuất giá trị tham chiếu cho sáu bộ lọc. Người dùng áp đúng bộ lọc trong
Power BI, ghi kết quả measure vào CSV rồi chạy `src.analysis.parity_check`.
Đếm/trung vị khớp tuyệt đối; hệ số sai lệch < 0,005; %/năm thống nhất đơn vị.
Chỉ nói “đã khớp” khi có kết quả DAX thực tế, không dùng cột Python thay cho DAX.
Mở `dashboard/dax_parity_check.csv` và `dashboard/dax_parity_result.csv`:
30/30 PASS, sai lệch lớn nhất khoảng 1,55e-13. Cột Python đã được tính lại từ
Fact khớp ABT. KPI đại lý bổ sung khớp Python ở 10/10 ngữ cảnh sau sửa.
Đây là kiểm bảng xuất từ Power BI, chưa thay thế kiểm trực tiếp tương tác và hiệu năng.

## 12. Giới hạn lớn nhất của kết luận mất giá là gì?

Đây là dữ liệu cắt ngang về giá rao, không phải giá giao dịch hay chuỗi thời gian
của cùng chiếc xe. Chênh lệch theo tuổi còn có hiệu ứng đời xe, trim, độ hiếm,
tình trạng tự khai và thông tin thiếu. Vì vậy em kết luận liên hệ có kiểm soát
một số yếu tố, không khẳng định quy luật nhân quả hoặc dự báo giá bán chắc chắn.

## 13. Vì sao cùng tuổi 1–20 lại có −9,68% và −6,76%/năm?

−9,68% là độ dốc biên của toàn bộ 159.740 tin trong cửa sổ tuổi 1–20.
−6,76% là OLS thêm số dặm và loại xe. Hai mô hình trả lời hai điều kiện khác nhau,
không mâu thuẫn. DAX động trong dashboard là biên; bảng OLS là tĩnh có kiểm soát.
Mở dòng all/all trong group_depreciation.csv theo controls=none và odometer_type.

## 14. Tại sao số mẫu OLS của cụm nhỏ hơn số tin trên slicer?

Cấu hình kiểm soát loại xe bỏ loại có dưới 30 tin trong từng nhóm.
JP bỏ 21, US 12 và DE 37 tin, còn n ước lượng 24.209, 42.566 và 13.749.
Đếm trên visual và n ước lượng có mẫu hợp lệ khác nhau; cần đọc cột note.
Mở group_depreciation.csv, không cộng n giữa các cấu hình.

## 15. JP có chứng minh giữ giá tốt hơn mọi xe Mỹ và Đức không?

Không. JP chỉ Toyota/Honda, US chỉ Ford/Chevrolet, DE chỉ BMW/Mercedes-Benz/Audi.
Các ước lượng tuổi có kiểm soát là −6,54%, −7,04% và −7,39%/năm.
Thứ tự đó thuộc mẫu và đặc tả này; chưa có kiểm định tương tác chung để khẳng định
mọi chênh lệch cặp đều có ý nghĩa, cũng chưa loại hết biến nhiễu.
Mở bảng Q2 trong chương M2, có n và KTC.

## 16. Có thể nói xe bắt đầu tăng giá sau 27 tuổi không?

Không. 27 là cận tuổi quan sát của nhóm Classic trước năm 2000, không phải điểm gãy
được ước lượng. Classic có ρ=+0,427 trên 14.579 tin. Bảng nhóm cho biết liên hệ
thay đổi theo miền tuổi, chưa xác định tuổi chuyển chiều chính xác.
Mở era_ranges.csv và hình Q3; tránh biến mốc nhóm thành kết luận nhân quả.

## 17. Vì sao miles_per_year có β dương nhưng không khuyến nghị chạy nhiều hơn?

Đây là hệ số có điều kiện trong mô hình có cả tổng số dặm và tuổi, trên
100.667 dòng train quan sát xi-lanh. miles_per_year là biến dẫn xuất từ hai đại lượng
này; dấu và độ lớn phụ thuộc đặc tả, không phải tác động can thiệp.
OLS có β≈+0,215, Spearman biên chỉ khoảng +0,036 trên cùng mẫu.
Mở feature_ranking_m2.csv; không lấy hệ số ranking thay cho feature importance của cây.

## 18. Vì sao n=193.399 trong mô tả, 143.879 với xi-lanh và 100.667 trong ranking?

193.399 là toàn ABT. 143.879 là số dòng có xi-lanh quan sát cho tương quan đơn biến.
Ranking còn giới hạn train và cùng tập dòng hợp lệ của bốn biến nên có 100.667.
Không so hệ số từ ba mẫu như thể chỉ đổi phương pháp.
Mở correlation_results.csv và feature_ranking_m2.csv, đọc scope và n_samples.

## 19. KPI đại lý được sửa và kiểm ra sao?

Công thức cũ CALCULATE ghi đè lọc seller_type khiến private có thể hiện khoảng 177%.
KEEPFILTERS giữ giao với slicer; COALESCE đổi tử số trống thành 0.
Sau sửa, bảng DAX xuất và ảnh khớp Python ở 10/10 ngữ cảnh: All≈63,9%, private=0%,
dealer=100%, không có tin thì BLANK. M2 kiểm chứng bằng chứng xuất, không tự chạy DAX.
Mở dashboard/GATE2_FOLLOWUP_20261206.md.

## 20. Refresh 12 giây có nghĩa dashboard lọc nhanh hơn 2 giây không?

Không. Refresh nạp và xử lý dữ liệu là phép đo riêng với lọc visual khi người dùng tương tác.
Ngày 09/12 nhóm đã đo trực tiếp bằng **Performance Analyzer** trên máy demo qua 8 thao tác:
mỗi lần đổi slicer vẽ xong trong **205–244 ms (`0,20–0,24 giây`)**, Refresh trang 2 hết **357 ms**,
chuyển trang hết **359 ms**, DAX lâu nhất **221 ms** → đạt rõ ràng tiêu chí lọc `< 2 giây`.
Mở `dashboard/performance_analyzer_0912_tom_tat.csv` và `docs/M2_DEMO_CHECKLIST_V1.md`.
