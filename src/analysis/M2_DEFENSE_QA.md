# Vấn đáp M2 — 12 câu trả lời ngắn và bằng chứng

Mở các bảng/hình từ cùng thư mục đầu ra của `run_m2`. Đọc `dataset_version` và
`run_manifest.json` trước khi đưa số. Bản dev là minh họa; thay bằng số đã khóa
khi nộp. Câu trả lời dưới đây không giả định kết quả phải đẹp theo kỳ vọng.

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
Mở `bi/dax_parity_check.csv` và bảng kết quả đối chiếu đã hoàn thành.

## 12. Giới hạn lớn nhất của kết luận mất giá là gì?

Đây là dữ liệu cắt ngang về giá rao, không phải giá giao dịch hay chuỗi thời gian
của cùng chiếc xe. Chênh lệch theo tuổi còn có hiệu ứng đời xe, trim, độ hiếm,
tình trạng tự khai và thông tin thiếu. Vì vậy em kết luận liên hệ có kiểm soát
một số yếu tố, không khẳng định quy luật nhân quả hoặc dự báo giá bán chắc chắn.
