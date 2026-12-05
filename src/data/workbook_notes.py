"""M1-12 · Diễn giải Workbook Sheet 00–05, sinh từ số liệu (không ghi cứng con số).

Tiêu chí M1-12: "mỗi xử lý có hành động, cơ sở và tác động số dòng/cột".
- ``readable_log``: nhật ký Sheet 00 dạng đọc được: hành động, cơ sở (lý do), căn cứ (slide/hợp
  đồng) và tác động (dòng bỏ, cột thêm/bớt, dòng bị sửa).
- ``notes_sheetXX``: các câu diễn giải ngắn cho từng sheet. Vì sinh từ log/ABT/FormulaStore nên khi
  xuất lại trên ABT V1.0, chữ luôn khớp số. Câu ở đây là bản nháp để viết báo cáo/slide.
"""

from __future__ import annotations

import re

import numpy as np
import pandas as pd

from src.analysis.eda_summary import vn_number

# Căn cứ của từng loại thao tác (khớp theo tên hành động trong log). Thứ tự quan trọng:
# luật cụ thể đứng trước luật chung.
BASIS_RULES: tuple[tuple[str, str], ...] = (
    (r"^Đọc dữ liệu", "Bài 1 · CRISP-DM (hiểu dữ liệu)"),
    (r"^Ép .* sang số", "Bài 2 · Kiểu dữ liệu"),
    (r"odometer_broken|odometer_rolled", "Bài 2 · Xóa dòng (giá trị không tin cậy)"),
    (r"^Loại dòng thiếu", "Bài 2 · Xóa dòng thiếu"),
    (r"manufacturer_title_conflict", "Kiểm tra mâu thuẫn (TV3 yêu cầu 24/11)"),
    (r"manufacturer từ", "Bài 2 · Tạo đặc trưng từ chuỗi + lưu nguồn suy diễn"),
    (r"condition_missing", "Bài 2 · Missingness Indicator"),
    (r"id trùng", "Bài 2 · Dữ liệu trùng lặp; DATA_CONTRACT (khóa duy nhất)"),
    (r"ngoài Mỹ", "Bài 2 · Đồng nhất đơn vị (USD)"),
    (r"Chuẩn hóa nhãn", "Bài 2 · Chuẩn hóa dữ liệu phân loại"),
    (r"posting_year \+ 1|^Lọc miền", "DATA_CONTRACT · miền hợp lệ"),
    (r"Tách posting_year", "Bài 2 · Chuẩn kiểu ngày"),
    (r"giữ chỗ|price == odometer|model rác", "Bài 4 · Giá trị bất thường (TV3 chốt 28/11)"),
    (r"phạm vi định giá", "Bài 1 · Phạm vi bài toán (TV3 chốt 28/11)"),
    (r"cylinders", "Bài 2 · Điền median theo nhóm"),
    (r"price_outlier_iqr", "Bài 4 · Boxplot/IQR (chỉ gắn cờ)"),
    (r"Gộp tin đăng lại", "DATA_CONTRACT 1.1 · gộp tin đăng lại theo VIN"),
    (r"^Tạo đặc trưng car_age_squared", "Bài 5 · Hồi quy đa thức (FormulaStore)"),
    (r"^Tạo đặc trưng", "Bài 2 · Tạo/biến đổi đặc trưng (FormulaStore)"),
    (r"split_set", "Bài 5 · Chia train/validation/test (TV3)"),
    (r"^Giữ 22 cột", "DATA_CONTRACT · schema bàn giao"),
)
NO_BASIS = "—"
HIGH_UNKNOWN = 0.20   # nhãn 'unknown' > 20% số dòng → nhắc trong diễn giải
RARE_SHARE = 0.001    # khớp Sheet 05 (nhãn < 0,1%)


def _n(x: float, digits: int = 0) -> str:
    return vn_number(float(x), digits)


def _pct(part: float, whole: float, digits: int = 1) -> str:
    return f"{vn_number(100 * float(part) / float(whole), digits)}%" if whole else "—"


def basis_of(action: str) -> str:
    return next((ref for pat, ref in BASIS_RULES if re.search(pat, action)), NO_BASIS)


def impact_of(row: pd.Series) -> str:
    """'−12.825 dòng (4,47%)', '+1 cột', 'sửa/gắn 6.428 dòng' hoặc 'không đổi'."""
    parts = []
    removed = int(row["rows_before"] - row["rows_after"])
    if removed:
        share = removed / row["rows_before"]
        parts.append(f"−{_n(removed)} dòng ({'< 0,01%' if share < 0.0001 else _pct(removed, row['rows_before'], 2)})")
    dc = int(row["cols_after"] - row["cols_before"])
    if dc:
        parts.append(f"{'+' if dc > 0 else '−'}{abs(dc)} cột")
    if int(row.get("affected", 0)) and not removed:
        parts.append(f"sửa/gắn {_n(row['affected'])} dòng")
    return "; ".join(parts) or "không đổi (không có dòng vi phạm)"


def readable_log(log: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame({
        "#": range(1, len(log) + 1),
        "Sheet": log["sheet"].to_numpy(),
        "Hành động": log["action"].to_numpy(),
        "Cơ sở (lý do)": log["reason"].to_numpy(),
        "Căn cứ": log["action"].map(basis_of).to_numpy(),
        "Dòng trước": log["rows_before"].to_numpy(),
        "Dòng sau": log["rows_after"].to_numpy(),
        "Cột trước": log["cols_before"].to_numpy(),
        "Cột sau": log["cols_after"].to_numpy(),
        "Tác động": log.apply(impact_of, axis=1).to_numpy(),
    })


def _removed(log: pd.DataFrame) -> pd.Series:
    return (log["rows_before"] - log["rows_after"]).astype(int)


def notes_sheet00(log: pd.DataFrame, clean: pd.DataFrame) -> list[str]:
    raw_rows, raw_cols = int(log["rows_before"].iloc[0]), int(log["cols_before"].iloc[0])
    removed = _removed(log)
    by_sheet = removed.groupby(log["sheet"]).sum()
    notes = [
        f"Từ {_n(raw_rows)} tin gốc còn {_n(len(clean))} tin ({_pct(len(clean), raw_rows)}); "
        f"{raw_cols} cột đọc vào → {clean.shape[1]} cột bàn giao; {len(log)} bước, bước nào cũng ghi "
        "số dòng/cột trước–sau.",
        "Bỏ theo sheet: " + "; ".join(
            f"{sheet} {_n(n)} tin ({_pct(n, raw_rows)} tin gốc)" for sheet, n in by_sheet.items() if n) + ".",
    ]
    top = removed.sort_values(ascending=False).head(3)
    if top.gt(0).any():
        notes.append("Ba bước bỏ nhiều nhất: " + "; ".join(
            f"{log.loc[i, 'action']} (−{_n(removed[i])})" for i in top.index if removed[i] > 0) + ".")
    if not log["action"].str.contains("Gộp tin đăng lại").any():
        notes.append("Bản này CHƯA gộp tin đăng lại theo VIN (chưa có manifest TV3): chỉ dùng phát triển.")
    notes.append("Cột 'Căn cứ' ghi slide/hợp đồng làm cơ sở; 'Tác động' tính từ số dòng/cột trước–sau "
                 "và số dòng bị sửa giá trị (không xóa).")
    return notes


def notes_sheet01(profile: pd.DataFrame | None) -> list[str]:
    if profile is None or profile.empty:
        return ["Chưa có hồ sơ cột: chạy src.data.raw_profile."]
    decision = profile["keep_drop"].fillna("").astype(str).str.strip().str.lower()
    keep, helper = decision.eq("giữ"), decision.str.startswith("giữ (")
    drop, undecided = decision.eq("bỏ"), decision.eq("")
    miss = profile.sort_values("missing_pct", ascending=False)
    heavy = miss[miss["missing_pct"] >= 30]
    notes = [
        f"File gốc có {len(profile)} cột, {_n(int(profile['n_rows'].iloc[0]))} dòng; giữ {int(keep.sum())} cột "
        f"làm dữ liệu, {int(helper.sum())} cột phụ trợ làm sạch (không bàn giao), bỏ {int(drop.sum())} cột "
        "(lý do ở cột 'reason').",
    ]
    if undecided.any():
        notes.append("Chưa có quyết định giữ/bỏ: " + ", ".join(profile.loc[undecided, "column"]) + ".")
    if len(heavy):
        notes.append("Cột khuyết ≥ 30%: " + ", ".join(
            f"{c} {_n(p, 1)}%" for c, p in zip(heavy["column"], heavy["missing_pct"])) + ".")
    notes.append("Ví dụ giá trị của cột có thể chứa dữ liệu cá nhân (url, VIN...) được ẩn.")
    return notes


def notes_sheet02(log: pd.DataFrame, clean: pd.DataFrame) -> list[str]:
    part = log[log["sheet"].eq("02_Missing")]
    removed = _removed(part)
    raw_rows = int(log["rows_before"].iloc[0])
    notes = [f"Sheet 02 bỏ {_n(removed.sum())} tin ({_pct(removed.sum(), raw_rows)} tin gốc); "
             + "; ".join(f"{a} −{_n(n)}" for a, n in zip(part["action"], removed) if n) + "."]
    n = len(clean)
    if "manufacturer_source" in clean:
        src = clean["manufacturer_source"].value_counts()
        rescued = int(src.drop(["original", "none"], errors="ignore").sum())
        unknown = int(clean["manufacturer_clean"].eq("unknown").sum())
        detail = ", ".join(f"{k} {_n(v)}" for k, v in src.items() if k not in ("original", "none"))
        notes.append(f"Hãng (đếm trên ABT): {_pct(src.get('original', 0), n)} có sẵn; cứu được {_n(rescued)} tin "
                     f"({detail}); còn {_n(unknown)} tin 'unknown' ({_pct(unknown, n, 2)}). Nhật ký đếm lúc cứu, "
                     "trước các bước lọc phía sau, nên số ở đó lớn hơn.")
    if "condition_missing" in clean:
        cm = int(clean["condition_missing"].sum())
        cu = int(clean["condition_clean"].eq("unknown").sum())
        odd = f" (gồm cả {_n(cu - cm)} nhãn lạ ngoài miền)" if cu > cm else ""
        notes.append(f"condition (trên ABT): thiếu gốc {_pct(cm, n)} → nhãn 'unknown' {_pct(cu, n)}{odd}; cờ "
                     "condition_missing tách phần thiếu thật để TV3 thử qua CV.")
    if "cylinders_was_missing" in clean:
        notes.append(f"cylinders (trên ABT): {_pct(clean['cylinders_was_missing'].sum(), n)} giá trị đã điền median theo "
                     "(hãng, dòng xe); TV3 điền lại trong từng fold theo cờ cylinders_was_missing.")
    high = [f"{c} {_pct(clean[c].eq('unknown').sum(), n)}" for c in ("drive", "type", "title_status_clean",
                                                                     "fuel", "transmission")
            if c in clean and clean[c].eq("unknown").mean() > HIGH_UNKNOWN]
    if high:
        notes.append(f"Nhãn 'unknown' trên {_n(100 * HIGH_UNKNOWN)}%: {', '.join(high)} → giữ dòng, mã hóa "
                     "thành một nhãn riêng (Bài 2 · giá trị cố định).")
    return notes


def notes_sheet03(log: pd.DataFrame, clean: pd.DataFrame, vin_report: pd.DataFrame | None) -> list[str]:
    part = log[log["sheet"].eq("03_Format")]
    removed = _removed(part)
    raw_rows = int(log["rows_before"].iloc[0])
    notes = [f"Sheet 03 bỏ {_n(removed.sum())} tin ({_pct(removed.sum(), raw_rows)} tin gốc)."]
    if removed.gt(0).any():
        i = removed.idxmax()
        notes.append(f"Bước bỏ nhiều nhất: {part.loc[i, 'action']} (−{_n(removed[i])}, "
                     f"{_pct(removed[i], part.loc[i, 'rows_before'], 2)} số tin lúc đó).")
    fake = part["action"].str.contains("giữ chỗ|price == odometer|model rác|phạm vi định giá")
    if fake.any():
        notes.append(f"Lọc tin giả/ngoài phạm vi (giá giữ chỗ, price = odometer, model rác, xe không phải ô tô): "
                     f"−{_n(removed[fake].sum())} tin.")
    n = len(clean)
    notes.append(f"Sau làm sạch: giá trung vị {_n(clean['price'].median())} USD; "
                 f"{_n((clean['price'] >= 100_000).sum())} tin ≥ 100.000 USD ({_pct((clean['price'] >= 100_000).sum(), n, 2)}).")
    if "price_outlier_iqr" in clean and "split_set" in clean:
        rate = clean.groupby("split_set")["price_outlier_iqr"].mean().reindex(["train", "val", "test"]).dropna()
        notes.append(f"Cờ price_outlier_iqr: {_n(clean['price_outlier_iqr'].sum())} tin ({_pct(clean['price_outlier_iqr'].sum(), n, 2)}); "
                     "tỷ lệ theo tập " + " / ".join(f"{k} {_n(100 * v, 2)}%" for k, v in rate.items())
                     + " → ngưỡng học trên train áp đều, không lọc.")
    if vin_report is None or vin_report.empty:
        notes.append("Chưa có báo cáo gộp VIN (chưa có manifest TV3).")
    else:
        notes.extend(_vin_notes(vin_report))
    return notes


def _vin_notes(rep: pd.DataFrame) -> list[str]:
    rep = rep.set_index("seller_type")
    notes = []
    for k, row in rep.iterrows():
        change = row["Giá trung vị sau"] / row["Giá trung vị trước"] - 1 if row["Giá trung vị trước"] else np.nan
        notes.append(f"Gộp VIN · {k}: {_n(row['Số dòng trước'])} → {_n(row['Số dòng sau'])} tin "
                     f"(−{_n(row['% bị gộp'], 2)}%); giá trung vị {_n(row['Giá trung vị trước'])} → "
                     f"{_n(row['Giá trung vị sau'])} USD ({'+' if change >= 0 else '−'}{_n(abs(100 * change), 1)}%).")
    if {"dealer", "Tổng"} <= set(rep.index):
        before = rep.loc["dealer", "Số dòng trước"] / rep.loc["Tổng", "Số dòng trước"]
        after = rep.loc["dealer", "Số dòng sau"] / rep.loc["Tổng", "Số dòng sau"]
        if abs(after - before) >= 0.01:
            notes.append(f"Tỷ trọng tin đại lý {_n(100 * before, 1)}% → {_n(100 * after, 1)}%: trung vị chung "
                         "đổi một phần do cơ cấu người bán thay đổi, không chỉ do giá trong từng nhóm.")
        else:
            notes.append(f"Tỷ trọng tin đại lý gần như không đổi ({_n(100 * before, 1)}% → {_n(100 * after, 1)}%).")
    return notes


def notes_sheet04(report: pd.DataFrame, clean: pd.DataFrame) -> list[str]:
    notes = []
    for _, r in report.iterrows():
        name, b, a = r["feature_name"], r["before_skewness"], r["after_skewness"]
        if not (np.isfinite(b) and np.isfinite(a)):
            continue
        # FormulaStore lấy thống kê "trước" từ cột đầu vào đầu tiên (car_age: trước = year).
        first_input = str(r.get("input_columns", "")).split(",")[0].strip()
        src = f" (trước = {first_input})" if first_input and first_input != name else ""
        text = f"{name}: độ lệch (skew){src} {_n(b, 2)} → {_n(a, 2)}"
        if name == "log_price":
            text += " → phân phối giá gần đối xứng hơn, hợp với OLS/Ridge."
        elif name == "log_odometer" and a < -1:
            text += (" → log làm lệch TRÁI mạnh vì các xe có odometer gần 0; Sheet 06 cho thấy odometer gốc "
                     "tuyến tính với log_price tốt hơn.")
        elif name == "car_age_squared":
            text += " → chỉ dùng cùng car_age (đa thức bậc 2, Bài 5)."
        else:
            text += "."
        notes.append(text)
    if "year_era" in clean:
        share = clean["year_era"].value_counts(normalize=True)
        notes.append("year_era: " + ", ".join(f"{k} {_n(100 * share.get(k, 0), 1)}%"
                                              for k in ("Classic", "Old", "Mid", "Modern")) + ".")
    notes.append("Mọi công thức lưu trong FormulaStore (biểu thức, lý do, cột đầu vào, thống kê trước/sau) "
                 "để TV3 tái tạo đúng trên dữ liệu mới.")
    return notes


def notes_sheet05(labels: pd.DataFrame) -> list[str]:
    notes = []
    if labels.empty:
        return notes
    for col, part in labels.groupby("Cột", sort=False):
        unknown = part.loc[part["Nhãn chuẩn"].eq("unknown"), "% dòng"]
        rare = int((part["% dòng"] < 100 * RARE_SHARE).sum())
        bits = [f"{len(part)} nhãn"]
        if len(unknown) and unknown.iloc[0] > 100 * HIGH_UNKNOWN:
            bits.append(f"'unknown' {_n(unknown.iloc[0], 1)}%")
        if rare:
            bits.append(f"{rare} nhãn hiếm < 0,1%")
        if len(bits) > 1 or col == "manufacturer_clean":
            notes.append(f"{col}: " + ", ".join(bits) + ".")
    notes.append("Nhãn hiếm: One-Hot ra cột gần như toàn 0; Ridge của TV3 co hệ số nên chịu được, cần kiểm "
                 "nhãn chưa gặp ở val/test (handle_unknown).")
    return notes
