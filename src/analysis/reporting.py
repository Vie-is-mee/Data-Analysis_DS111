"""Sinh bản nháp báo cáo và nội dung slide từ đúng các bảng của một lần chạy M2.

Không chốt số liệu hay nghiệm thu thay nhóm. Các bản sinh ra luôn mang nhãn
nháp, phiên bản dữ liệu, SHA-256 ABT và liên kết tới bảng/hình cùng thư mục.
"""

from __future__ import annotations

import math
from pathlib import Path

import pandas as pd


def _number(value: object, digits: int = 3) -> str:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return "chưa có số hợp lệ"
    if not math.isfinite(number):
        return "chưa có số hợp lệ"
    return f"{number:,.{digits}f}".replace(",", " ").replace(".", ",")


def write_analysis_drafts(
    out_dir: Path, tables: dict[str, pd.DataFrame], *, version: str, abt_sha256: str,
    handoff_verified: bool = False,
) -> list[Path]:
    """Chỉ nhận bảng tổng hợp của run_m2, không đọc hoặc sao chép tin đăng gốc."""
    keys = tables["m2_key_numbers"].set_index("key")["value"]

    def value(key: str, digits: int = 3) -> str:
        return _number(keys.get(key), digits)

    def finite(key: str) -> float | None:
        number = keys.get(key)
        return float(number) if number is not None and pd.notna(number) and math.isfinite(float(number)) else None

    skew, skew_log = finite("price_skew"), finite("price_skew_log")
    log_insight = "Chưa đủ số để đánh giá thay đổi độ lệch sau log."
    if skew is not None and skew_log is not None:
        log_insight = (
            "Log làm giảm độ lệch tuyệt đối của phân phối giá trong mẫu này; điều đó không chứng minh phân phối chuẩn."
            if abs(skew_log) < abs(skew) else
            "Log không làm giảm độ lệch tuyệt đối của phân phối giá trong mẫu này."
        )
    r_odo, r_logodo = finite("r_odometer_log_price"), finite("r_log_odometer_log_price")
    mileage_insight = "Chưa đủ số để so hai cách biểu diễn số dặm."
    if r_odo is not None and r_logodo is not None:
        mileage_insight = (
            "Lấy log số dặm cho |r| lớn hơn số dặm gốc trên toàn mẫu này."
            if abs(r_logodo) > abs(r_odo) else
            "Lấy log số dặm không cho |r| lớn hơn số dặm gốc trên toàn mẫu này; không mặc định log mọi biến là tốt hơn."
        )
    classic = finite("rho_car_age_log_price_era_classic")
    era_insight = "Chưa đủ số hợp lệ để kết luận chiều liên hệ trong nhóm Classic."
    if classic is not None:
        direction = "dương" if classic > 0 else "âm" if classic < 0 else "bằng 0"
        era_insight = f"Trong nhóm Classic, hệ số quan sát {direction}; đây là mô tả liên hệ trong mẫu, chưa phải bằng chứng nguyên nhân sưu tầm."
    source_status = (
        "Đã đối chiếu mã băm và nhật ký gói bàn giao M1; bản thảo chưa nghiệm thu Gate 3."
        if handoff_verified else "Chạy lại khi nhận ABT chính thức."
    )
    closing_status = (
        "Đã nhận gói V1.0 của M1 và chạy lại trên ABT đã kiểm mã băm. Còn đối chiếu mô hình TV3,"
        if handoff_verified else "M1/M3 cần chốt ABT và manifest; M2 chạy lại, đối chiếu key numbers với"
    )
    header = (
        f"> **BẢN NHÁP — CHƯA NGHIỆM THU.** Dataset: `{version}`.\n"
        f"> SHA-256 ABT: `{abt_sha256}`.\n> Số liệu chỉ có giá trị cho đúng phiên bản này; "
        f"{source_status} Power BI chưa được kiểm chứng bởi script.\n"
    )
    clusters = tables["group_depreciation"]
    clusters = clusters[(clusters["group_type"] == "cluster") & (clusters["controls"] == "odometer_type")]
    slope_rows = "\n".join(
        f"| {row.group_value} | {_number(row.n, 0)} | {_number(row.pct_per_year, 2)} | "
        f"[{_number(row.pct_ci_low, 2)}; {_number(row.pct_ci_high, 2)}] |"
        for row in clusters.itertuples()
    )
    common = tables["common_scale_ranking"].dropna(subset=["share_explained"])
    common = common.sort_values("share_explained", ascending=False).head(5)
    ranking_rows = "\n".join(
        f"| `{row.feature}` | {row.measure} | {_number(100 * row.share_explained, 2)} | "
        f"{_number(row.n_samples, 0)} |" for row in common.itertuples()
    )
    era_lines = "\n".join(
        f"- {era}: ρ = {value('rho_car_age_log_price_era_' + era.lower())}."
        for era in ("Classic", "Old", "Mid", "Modern")
    )
    report = f"""# Bản nháp phần phân tích M2

{header}
## Dữ liệu và phương pháp

Phân tích dùng {value('n_listings', 0)} tin trong ABT do pipeline M1 tạo. Đơn vị là tin
sau quy tắc lọc/gộp của phiên bản đầu vào. Nhãn chia tập lấy nguyên từ ABT M1;
không tự chia lại train/val/test trong pipeline M2.
Giá là giá rao bán USD, không phải giá giao dịch. Toàn ABT dùng mô tả; ranking hỗ trợ
lựa chọn mô hình dùng train và chỉ xi-lanh quan sát khi có cờ nguồn hợp lệ.

Pearson đo liên hệ tuyến tính, Spearman đo liên hệ thứ hạng. Báo số mẫu và KTC 95%
cùng hệ số. Log tự nhiên của giá giữ nguyên thứ hạng, vì vậy Spearman không đổi
trên cùng tập dòng. KTC Pearson dùng Fisher z; Spearman dùng xấp xỉ Bonett–Wright.
Tương quan riêng phần loại ảnh hưởng tuyến tính của các biến kiểm soát (trên hạng
nếu dùng Spearman); phần dư suy biến trả kết quả không xác định.

## Q1 — Phân phối và các yếu tố liên hệ với giá

Giá trung vị là **{value('price_median', 0)} USD**; Q1–Q3 là
{value('price_q1', 0)}–{value('price_q3', 0)} USD. Độ lệch phân phối giá là
{value('price_skew')}, sau log là {value('price_skew_log')}.
{log_insight}
Nguồn: [EDA số](eda_numeric.csv), [phân phối giá](figures/eda_Q1_price_distribution.png).

Với tuổi xe và log giá: Pearson r = {value('r_car_age_log_price')}, Spearman
ρ = {value('rho_car_age_log_price')}. Với số dặm và log giá: r =
{value('r_odometer_log_price')}; với log số dặm: r = {value('r_log_odometer_log_price')}.
{mileage_insight}
Nguồn: [tương quan](correlation_results.csv), [hình hai thang giá](figures/eda_Q1_pearson_vs_spearman.png).

Xếp hạng liên hệ biên trên cùng tập dòng (r² cho biến số, η² cho biến phân loại):

| Biến | Thước đo | % phương sai liên hệ | n |
|---|---|---:|---:|
{ranking_rows}

Đây là liên hệ trong mẫu, chưa phải khả năng dự báo ngoài mẫu. η² có thể cao khi
biến có nhiều nhãn; không dùng riêng bảng này để khẳng định biến quan trọng nhất.
Nguồn: [xếp hạng cùng thang](common_scale_ranking.csv), [liên hệ phân loại](categorical_association.csv).

## Q1b — Biến nhiễu và dữ liệu thiếu

Tỷ lệ thiếu tình trạng ở đại lý: {value('condition_missing_pct_dealer', 2)}%; ở
chính chủ: {value('condition_missing_pct_private', 2)}%. Không suy ra cơ chế thiếu
hoàn toàn chỉ từ tỷ lệ này; đối chiếu theo tuổi, loại xe và loại người bán.
Spearman riêng phần tuổi–log giá khi kiểm soát số dặm là
{value('partial_rho_car_age_log_price_given_odometer')}; số dặm–log giá khi kiểm soát
tuổi là {value('partial_rho_odometer_log_price_given_car_age')}.
Nguồn: [thiếu theo nhóm](confounding_condition_missing.csv),
[phân tầng người bán](confounding_condition_by_seller.csv), [riêng phần](partial_correlations.csv).
Nếu bảng tùy chọn không được sinh, xem mục SKIP trong `run_manifest.json`.

## Q2 — Chênh lệch giá theo tuổi giữa các cụm hãng

OLS ln(giá) theo tuổi, kiểm soát số dặm và loại xe, giới hạn tuổi 1–20; sai số HC3.
Quy đổi hệ số b sang phần trăm: 100 × (exp(b) − 1).

| Cụm | n | % thay đổi mỗi năm tuổi | KTC 95% |
|---|---:|---:|---|
{slope_rows}

JP gồm Toyota/Honda; US gồm Ford/Chevrolet; DE gồm BMW/Mercedes-Benz/Audi.
Chúng là bảy hãng trọng tâm, không đại diện mọi hãng cùng quốc gia.
Đọc độ lớn và KTC; không suy ra khác biệt có ý nghĩa giữa hai độ dốc chỉ từ thứ hạng.
Nguồn: [độ dốc](group_depreciation.csv), [đường trung vị](figures/eda_Q2_cluster_age_curves.png).

## Q3 — Tuổi xe và giá trong từng đời xe

{era_lines}

{era_insight}

Nếu hệ số đổi dấu giữa các nhóm, mô tả như bằng chứng liên hệ thay đổi theo miền
tuổi. Không khẳng định hiệu ứng sưu tầm là nguyên nhân. Nhóm Classic là năm < 2000;
Old 2000–2010; Mid 2011–2016; Modern từ 2017. Miền năm khác nhau ảnh hưởng hệ số.
Nguồn: [miền đời xe](era_ranges.csv), [hình theo đời xe](figures/eda_Q3_rho_by_era.png).

## Giới hạn và việc cần xác nhận trước nộp

Dữ liệu cắt ngang trong khoảng thu thập năm 2026: “mất giá” là chênh lệch giữa các
đời xe tại một thời điểm, không phải theo dõi cùng chiếc xe qua nhiều năm. Tin tự
khai, thiếu trim/option, lịch sử tai nạn và giá giao dịch. Liên hệ không chứng minh
nhân quả. KTC dùng giả định cấp tin, chưa điều chỉnh mọi phụ thuộc theo người bán.

{closing_status} Workbook,
dashboard và slide. Người dùng tự dựng Power BI và kiểm chứng DAX trước Gate 2.
Tài liệu này chưa chứng nhận dashboard hay Gate 3. Việc kiểm mã băm gói M1
không thay thế kiểm độc lập manifest nhóm xe của TV3.
"""
    slides = f"""# Nội dung slide M2 — ghép theo khung chung của M3

{header}
Không cố định số trang; dùng tối đa năm trang cho phần M2 trong khung chung.

| Trang nội dung | Thông điệp / số minh họa | Hình | Gợi ý nói |
|---|---|---|---|
| Phân phối thị trường | n = {value('n_listings', 0)}; trung vị {value('price_median', 0)} USD | `eda_Q1_price_distribution.png` | Giải thích vì sao kiểm tra log giá; đây là giá rao |
| Liên hệ với giá | ρ tuổi–log giá = {value('rho_car_age_log_price')} | `eda_Q1_pearson_vs_spearman.png` | Pearson và Spearman đo hai khía cạnh; n và KTC đi kèm |
| So sánh cụm hãng | Lấy độ dốc kiểm soát `odometer_type` từ bảng Q2 trong báo cáo nháp | `eda_Q2_depreciation_by_cluster.png` | Phân biệt độ chặt của liên hệ với tốc độ thay đổi giá |
| Khác biệt theo đời xe | ρ Classic = {value('rho_car_age_log_price_era_classic')} | `eda_Q3_rho_by_era.png` | Không dùng một đường thẳng chung cho toàn miền tuổi |
| Dashboard / giới hạn | Người dùng bổ sung ảnh hai trang Power BI sau khi hoàn thành | Ảnh `.pbix` thực tế | Demo bộ lọc, n, Pearson; ghi rõ DAX đã hay chưa đối chiếu |

Số trình chiếu phải lấy từ `m2_key_numbers.csv` cùng phiên bản. Trang dự báo tùy
chọn dùng hình phần dư TV3 hoặc dữ liệu test đã bàn giao; không tự tạo số mô hình.
"""
    paths = [Path(out_dir) / "m2_report_draft.md", Path(out_dir) / "m2_slide_outline.md"]
    for path, text in zip(paths, (report, slides)):
        path.write_text(text, encoding="utf-8")
    return paths
