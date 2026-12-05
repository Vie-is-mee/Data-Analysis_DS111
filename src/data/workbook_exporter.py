"""M1-01 / M1-12 / M1-13 / M1-14 · Xuất Project_Workbook.xlsx (Sheet 00–07).

Workbook trình bày theo CRISP-DM (Bài 1): Sheet 01 = Data Understanding,
Sheet 02–06 = Data Preparation, file parquet bàn giao = ABT.

- Chỉ thay các sheet của TV1 (00–07); giữ nguyên các sheet 08* do TV3 ghi
  bằng ``src.models.workbook_sync`` vào cùng file.
- Nguồn: parquet sạch, FormulaStore, log biến đổi, hồ sơ cột, CSV gốc (Sheet 07).

Chạy từ gốc repo (sau ``python -m src.data.pipeline_m1``):
    python -X utf8 -m src.data.workbook_exporter
"""

from __future__ import annotations

import argparse
import os
import warnings
from datetime import datetime
from pathlib import Path
from uuid import uuid4

import numpy as np
import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from configs.project_config import (
    CONDITION_ORDINAL,
    CONFIG,
    HIGH_CARDINALITY_CATEGORICAL,
    LOW_CARDINALITY_CATEGORICAL,
    REQUIRED_CLEAN_SCHEMA,
    TITLE_STATUS_ORDINAL_EXPERIMENTAL,
)
from src.analysis.correlation_engine import correlate_pairs
from src.analysis.eda_summary import vn_number
from src.core.formula_store import FormulaStore
from src.data import formatter, missing_handler, selector, workbook_notes
from src.data.pipeline_m1 import DEFAULT_LOG, DEFAULT_STORE, DEFAULT_VIN_REPORT

M1_SHEETS = (
    "00_Log", "01_Raw_Profile", "02_Missing", "03_Format",
    "04_Features", "05_Encoding", "06_Selection", "07_Sample_Comparison",
)
M3_PLACEHOLDER = "08_Experiment_Tracking"
PROFILE_CSV = CONFIG.root / "workbook" / "01_Raw_Profile.csv"
SAMPLE_SIZE = 300

HEADER_FILL = PatternFill("solid", fgColor="1F4E78")
HEADER_FONT = Font(bold=True, color="FFFFFF")
TITLE_FONT = Font(bold=True, size=13)

# ── Nội dung mô tả (lý do theo slide môn học) ─────────────────────────────────
MISSING_METHODS: list[tuple[str, str, str, str]] = [
    # (cột gốc, cách xử lý, lý do, căn cứ)
    ("price", "Xóa dòng", "Biến mục tiêu, không được điền", "Bài 2 · Xóa dòng"),
    ("year", "Xóa dòng", "Không tính được car_age", "Bài 2 · Xóa dòng"),
    ("odometer", "Xóa dòng; xóa cả dòng đồng hồ hỏng/quay vòng",
     "Điền theo nhóm là học từ dữ liệu trước khi chia tập; số dặm tự báo sai không tin cậy",
     "Bài 2 · Xóa dòng"),
    ("manufacturer", "Cứu từ title, rồi từ đầu cột model (gồm hãng xe tải/bus thương mại, hãng cổ, "
     "sửa lỗi chính tả), rồi suy từ tên dòng xe chỉ thuộc một hãng, rồi title không có năm; còn lại → "
     "'unknown'; lưu nguồn ở manufacturer_source, "
     "gắn cờ manufacturer_title_conflict khi hãng gốc ≠ hãng trong title",
     "Thiếu không ngẫu nhiên: hãng ngoài danh sách 42 hãng của Craigslist",
     "Bài 2 · Tạo đặc trưng từ chuỗi + giá trị cố định"),
    ("condition", "→ 'unknown' (nhãn riêng) + cờ condition_missing (thiếu gốc)",
     "Thiếu 46%: điền mode sẽ bóp méo phân phối; condition_missing tách thiếu thật khỏi nhãn lạ",
     "Bài 2 · Giá trị cố định / Missingness Indicator"),
    ("cylinders", "Xe điện → 0; còn lại median theo (hãng, dòng xe) → hãng → toàn bộ; "
     "cờ cylinders_was_missing để TV3 điền lại trong từng fold",
     "Hợp đồng yêu cầu số hữu hạn; median bền với ngoại lệ", "Bài 2 · Median"),
    ("title_status", "→ 'unknown'", "Nhãn pháp lý, không suy đoán được", "Bài 2 · Giá trị cố định"),
    ("fuel / transmission / drive / type", "→ 'unknown'", "Biến phân loại, giữ dòng",
     "Bài 2 · Giá trị cố định"),
]

ENCODING_PLAN: dict[str, tuple[str, str, str]] = {
    # cột: (loại biến, mã hóa đề xuất, ghi chú)
    "condition_clean": ("Định tính có thứ tự", "Ordinal (salvage=0 … new=5)", "'unknown' xử lý riêng"),
    "title_status_clean": ("Định tính (thứ tự chỉ là giả thuyết)", "One-Hot; đối chứng Ordinal",
                           "Không kết luận Ordinal trước khi có số liệu (Exp 3)"),
    "year_era": ("Định tính có thứ tự", "Ordinal", "Classic < Old < Mid < Modern"),
}
for _c in LOW_CARDINALITY_CATEGORICAL:
    ENCODING_PLAN[_c] = ("Định tính không thứ tự, ít nhãn", "One-Hot", "")
for _c in HIGH_CARDINALITY_CATEGORICAL:
    ENCODING_PLAN[_c] = ("Định tính không thứ tự, nhiều nhãn", "One-Hot; đối chứng Label Encoding",
                         "Target Encoding theo fold chỉ ở phần mở rộng (ngoài slide)")
# TV3 chốt 24/11: One-Hot cho hãng, Ordinal cho tình trạng, Label Encoding làm đối chứng.
ENCODING_PLAN["manufacturer_clean"] = ("Định tính không thứ tự, nhiều nhãn", "One-Hot (nhánh chính)",
                                       "Label Encoding làm đối chứng; Target Encoding = mở rộng")
ENCODING_PLAN["condition_clean"] = ("Định tính có thứ tự", "Ordinal (salvage=0 … new=5)",
                                    "'unknown' tách cờ riêng; thêm condition_missing để thử qua CV")
for _c, _v in {
    "condition_missing": ("Cờ boolean", "Giữ nguyên 0/1", "Thiếu gốc (khác nhãn lạ); phục vụ EDA"),
    "cylinders_was_missing": ("Cờ boolean", "Không đưa vào mô hình",
                              "TV3 dùng để điền lại cylinders trong từng fold (học trên train)"),
    "seller_type": ("Định tính không thứ tự, ít nhãn", "One-Hot",
                    "Hợp đồng 1.1 cho phép private/dealer/unknown; CV của TV3 trên train V1.0 (04/12) "
                    "xác nhận giữ cho cả OLS/Ridge và cây"),
    "manufacturer_title_conflict": ("Cờ boolean", "Không đưa vào mô hình", "Dùng để kiểm tra dữ liệu"),
    "price_outlier_iqr": ("Cờ boolean", "Không đưa vào mô hình (dùng để lọc thử train)",
                          "Ngưỡng học trên train; test giữ nguyên"),
}.items():
    ENCODING_PLAN[_c] = _v

COLUMN_ROLES: dict[str, str] = {
    "listing_id": "Khóa", "price": "Mục tiêu (USD)", "log_price": "Mục tiêu (log)",
    "split_set": "Chia tập (TV3)", "year_era": "Nhóm phân tích (TV2); đặc trưng OLS/Ridge",
    "model_clean": "Mô tả (quá nhiều nhãn)", "region": "Mô tả", "posting_year": "Trung gian",
    "condition_missing": "Cờ (EDA, thử qua CV)", "cylinders_was_missing": "Cờ (TV3 điền lại trong fold)",
    "seller_type": "Đặc trưng", "manufacturer_source": "Truy vết",
    "manufacturer_title_conflict": "Cờ kiểm tra", "price_outlier_iqr": "Cờ kiểm tra (TV3 thử lọc train)",
}
NUMERIC_FEATURES = ["car_age", "car_age_squared", "year", "odometer", "log_odometer", "miles_per_year", "cylinders_num"]

# Cặp (cột gốc, cột sạch) cho Sheet 07
COMPARE_PAIRS = [
    ("price", "price"), ("year", "year"), ("odometer", "odometer"),
    ("manufacturer", "manufacturer_clean"), ("model", "model_clean"),
    ("condition", "condition_clean"), ("cylinders", "cylinders_num"),
    ("title_status", "title_status_clean"), ("fuel", "fuel"), ("type", "type"),
    ("drive", "drive"), ("state", "state"),
]


# ── Ghi bảng ─────────────────────────────────────────────────────────────────
def _write_title(ws, row: int, text: str) -> int:
    ws.cell(row, 1, text).font = TITLE_FONT
    return row + 1


def _write_table(ws, df: pd.DataFrame, start_row: int = 1, max_width: int = 60) -> int:
    """Ghi DataFrame có tiêu đề định dạng; trả về dòng trống kế tiếp."""
    for j, col in enumerate(df.columns, 1):
        cell = ws.cell(start_row, j, str(col))
        cell.fill, cell.font = HEADER_FILL, HEADER_FONT
        cell.alignment = Alignment(wrap_text=True, vertical="center")
    for i, row in enumerate(df.itertuples(index=False), start_row + 1):
        for j, value in enumerate(row, 1):
            if isinstance(value, (np.generic,)):
                value = value.item()
            if value is pd.NA or (isinstance(value, float) and np.isnan(value)):
                value = None
            elif isinstance(value, float) and np.isinf(value):
                value = "∞"  # Excel không lưu được inf (vd VIF khi cộng tuyến hoàn hảo)
            ws.cell(i, j, value)
    for j, col in enumerate(df.columns, 1):
        letter = get_column_letter(j)
        sample = [str(col)] + [str(v) for v in df.iloc[:200, j - 1].tolist()]
        width = min(max_width, max(10, max(len(s) for s in sample) + 2))
        ws.column_dimensions[letter].width = max(ws.column_dimensions[letter].width or 0, width)
    return start_row + len(df) + 2


# ── Nội dung từng sheet ──────────────────────────────────────────────────────
def build_sheet00(log: pd.DataFrame, clean: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    raw_rows = int(log["rows_before"].iloc[0])
    meta = pd.DataFrame([
        ("Ngày xuất", datetime.now().strftime("%Y-%m-%d %H:%M")),
        ("Phiên bản dữ liệu", CONFIG.clean_parquet.name),
        ("Số dòng gốc", raw_rows),
        ("Số dòng sạch (ABT)", len(clean)),
        ("Tỷ lệ giữ", f"{vn_number(100 * len(clean) / raw_rows, 1)}%"),
        ("Số cột bàn giao", clean.shape[1]),
        ("Quy trình", "CRISP-DM: Sheet 01 = Data Understanding; 02–06 = Data Preparation; parquet = ABT"),
    ], columns=["Mục", "Giá trị"])
    return meta, log


def build_sheet02(log: pd.DataFrame, profile: pd.DataFrame | None) -> pd.DataFrame:
    pct = {} if profile is None else dict(zip(profile["column"], profile["missing_pct"]))
    rows = []
    for col, method, reason, ref in MISSING_METHODS:
        found = [pct[c] for c in col.split(" / ") if c in pct]
        # Một kiểu chữ cho cả cột (dòng gộp nhiều cột gốc ghi khoảng thấp nhất–cao nhất).
        share = (None if not found else vn_number(found[0], 2) if len(found) == 1
                 else f"{vn_number(min(found), 2)}–{vn_number(max(found), 2)}")
        rows.append({"Cột gốc": col, "% khuyết (gốc)": share, "Cách xử lý": method,
                     "Lý do": reason, "Căn cứ (slide)": ref})
    return pd.DataFrame(rows)


def build_sheet05(clean: pd.DataFrame) -> pd.DataFrame:
    rows = [{"Cột": c, "Số nhãn": int(clean[c].nunique()), "Loại biến": kind,
             "Mã hóa đề xuất": enc, "Ghi chú": note, "Thực hiện": "TV3 (trong từng fold)"}
            for c, (kind, enc, note) in ENCODING_PLAN.items() if c in clean.columns]
    return pd.DataFrame(rows)


# Bảng nhãn chuẩn (M1-08): cột phân loại → mã Ordinal nếu có thứ tự (None = không thứ tự).
LABEL_COLUMNS: dict[str, dict[str, int] | None] = {
    "condition_clean": dict(CONDITION_ORDINAL),
    "title_status_clean": dict(TITLE_STATUS_ORDINAL_EXPERIMENTAL),
    "year_era": {"Classic": 0, "Old": 1, "Mid": 2, "Modern": 3},
    "fuel": None, "transmission": None, "drive": None, "type": None,
    "seller_type": None, "manufacturer_clean": None,
}
RARE_SHARE = 0.001  # nhãn < 0,1% số dòng → nhắc TV3 (One-Hot có thể ra cột gần như toàn 0)


def _merged_from(col: str) -> dict[str, str]:
    """Nhãn chuẩn → các cách viết gốc đã gộp vào (lấy thẳng từ luật trong code)."""
    sources: dict[str, dict[str, str]] = {
        "manufacturer_clean": formatter.MANUFACTURER_ALIASES | missing_handler.MISSPELLED_BRANDS,
        "seller_type": {"owner": "private"},
    }
    merged: dict[str, list[str]] = {}
    for raw, std in sources.get(col, {}).items():
        merged.setdefault(std, []).append(raw)
    return {k: ", ".join(sorted(v)) for k, v in merged.items()}


def build_label_table(clean: pd.DataFrame) -> pd.DataFrame:
    """Mỗi nhãn chuẩn: mã Ordinal (nếu có), số dòng, %, số dòng train, nhãn gốc được gộp vào."""
    rows = []
    train = clean["split_set"].eq("train") if "split_set" in clean else pd.Series(True, index=clean.index)
    for col, codes in LABEL_COLUMNS.items():
        if col not in clean.columns:
            continue
        counts = clean[col].value_counts()
        n_train = clean.loc[train, col].value_counts()
        merged = _merged_from(col)
        order = sorted(counts.index, key=lambda v: (codes.get(v, 99) if codes else 0, -counts[v]))
        for label in order:
            share = counts[label] / len(clean)
            code = codes.get(label) if codes else None
            note = "Khuyết hoặc nhãn ngoài miền hợp đồng" if label == "unknown" else ""
            if codes is not None and code is None:
                note += " → không gán thứ tự, mã hóa riêng (cờ / One-Hot)"
            if share < RARE_SHARE:
                note = (note + "; " if note else "") + "Nhãn hiếm (<0,1%)"
            rows.append({"Cột": col, "Nhãn chuẩn": label,
                         "Mã Ordinal": "" if code is None else int(code),
                         "Số dòng": int(counts[label]), "% dòng": round(share * 100, 2),
                         "Số dòng train": int(n_train.get(label, 0)),
                         "Gộp từ nhãn gốc": merged.get(label, ""), "Ghi chú": note})
    return pd.DataFrame(rows)


def build_sheet06(clean: pd.DataFrame) -> dict[str, object]:
    dictionary = pd.DataFrame([
        {"Cột": c, "Kiểu": t, "Vai trò": COLUMN_ROLES.get(c, "Đặc trưng"),
         "Số giá trị khác nhau": int(clean[c].nunique())}
        for c, t in (dict(REQUIRED_CLEAN_SCHEMA) | selector.EXTRA_COLUMNS).items() if c in clean.columns
    ])
    # Dùng chung bộ máy tương quan của TV2 (src.analysis.correlation_engine) để số trong
    # Workbook trùng với báo cáo EDA: cùng cách bỏ NaN, cùng KTC Fisher, cùng gợi ý phương pháp.
    cols = NUMERIC_FEATURES + ["log_price"]
    target = correlate_pairs(clean, [(c, "log_price") for c in NUMERIC_FEATURES])
    target_corr = pd.DataFrame({
        "Biến": target["x"], "Pearson r": target["pearson_r"].round(4), "p (Pearson)": target["pearson_p"],
        "KTC 95% Pearson": [f"[{lo:.3f}; {hi:.3f}]" for lo, hi in
                            zip(target["pearson_ci_low"], target["pearson_ci_high"])],
        "Spearman ρ": target["spearman_rho"].round(4), "p (Spearman)": target["spearman_p"],
        "Nên dùng (TV2)": target["recommended_method"], "n": target["n_samples"],
    })
    pairs = [(a, b) for i, a in enumerate(cols) for b in cols[i + 1:]]
    long = correlate_pairs(clean, pairs)
    matrix = pd.DataFrame(np.eye(len(cols)), index=cols, columns=cols)
    for a, b, r in zip(long["x"], long["y"], long["pearson_r"]):
        matrix.loc[a, b] = matrix.loc[b, a] = r
    matrix = matrix.round(3).rename_axis("Biến").reset_index()
    decisions, vif, vif_notes = selector.selection_evidence(clean)
    return {"dictionary": dictionary, "target_corr": target_corr, "matrix": matrix,
            "decisions": decisions, "vif": vif, "vif_notes": vif_notes}


def _write_notes(ws, row: int, notes: list[str]) -> int:
    """Ghi từng câu diễn giải một dòng ở cột A; trả về dòng trống kế tiếp."""
    for i, text in enumerate(notes):
        ws.cell(row + i, 1, f"• {text}")
    return row + len(notes) + 1


def build_sheet07(clean: pd.DataFrame, raw: pd.DataFrame | None, n: int = SAMPLE_SIZE) -> pd.DataFrame:
    """Đối chiếu 1–1 theo listing_id cố định (seed 42) trước/sau làm sạch."""
    ids = clean["listing_id"].sort_values().sample(min(n, len(clean)), random_state=CONFIG.random_state)
    after = clean.set_index("listing_id").loc[ids]
    out = pd.DataFrame({"listing_id": ids.to_numpy()})
    if raw is None:
        return out.assign(ghi_chu="Không có CSV gốc để đối chiếu")
    before = raw.assign(listing_id=pd.to_numeric(raw["id"], errors="coerce")).dropna(subset=["listing_id"])
    before = before.astype({"listing_id": "int64"}).drop_duplicates("listing_id").set_index("listing_id")
    before = before.reindex(ids)
    changed = pd.Series([[] for _ in range(len(ids))])
    for raw_col, clean_col in COMPARE_PAIRS:
        b = before[raw_col].reset_index(drop=True) if raw_col in before else pd.Series([None] * len(ids))
        a = after[clean_col].reset_index(drop=True)
        out[f"{raw_col} (gốc)"] = b.astype("object").where(b.notna(), None)
        out[f"{clean_col} (sạch)"] = a.astype("object")
        # cylinders: '6 cylinders' → 6 chỉ là đổi định dạng; so sánh sau khi tách số
        # để chỉ đánh dấu khi giá trị thực sự đổi (ví dụ khuyết → điền median).
        b_cmp = _as_text(formatter.parse_cylinders(b)) if raw_col == "cylinders" else \
            b.astype("string").fillna("").str.strip().str.lower()
        diff = b_cmp != _as_text(a)
        for i in np.flatnonzero(diff.to_numpy()):
            changed[i].append(raw_col)
    out.insert(1, "Trường đã thay đổi", changed.map(", ".join).replace("", "—"))
    return out


def _as_text(s: pd.Series) -> pd.Series:
    """Chuẩn để so sánh: số nguyên không có '.0', chuỗi chữ thường."""
    if pd.api.types.is_numeric_dtype(s):
        s = s.map(lambda v: f"{v:g}" if pd.notna(v) else "")
    return s.astype("string").fillna("").str.strip().str.lower()


# ── Ghi file ─────────────────────────────────────────────────────────────────
def export_workbook(clean: pd.DataFrame, log: pd.DataFrame, store: FormulaStore,
                    profile: pd.DataFrame | None, raw: pd.DataFrame | None, path: Path,
                    vin_report: pd.DataFrame | None = None,
                    history: pd.DataFrame | None = None) -> Path:
    path = Path(path)
    if path.exists():
        with warnings.catch_warnings():
            warnings.filterwarnings("error", category=UserWarning, module="openpyxl")
            book = load_workbook(path)
    else:
        book = Workbook()
        book.remove(book.active)
    for i, name in enumerate(M1_SHEETS):
        if name in book:
            book.remove(book[name])
        book.create_sheet(name, i)
    if not any(n.startswith("08") for n in book.sheetnames):
        ws = book.create_sheet(M3_PLACEHOLDER)
        ws["A1"] = "TV3 ghi sheet này bằng src.models.workbook_sync (Exp 0–4)."

    meta, _ = build_sheet00(log, clean)
    nice = workbook_notes.readable_log(log)
    ws = book["00_Log"]
    r = _write_title(ws, 1, "Nhật ký biến đổi dữ liệu TV1")
    r = _write_table(ws, meta, r)
    r = _write_title(ws, r, "Diễn giải (tự sinh từ log)")
    r = _write_notes(ws, r, workbook_notes.notes_sheet00(log, clean))
    r = _write_title(ws, r, "Nhật ký đầy đủ — hành động, cơ sở, căn cứ, tác động số dòng/cột (M1-12)")
    r = _write_table(ws, nice, r, max_width=70)
    r = _write_title(ws, r, "Lịch sử chạy main_pipeline.py — đối chiếu phiên bản dữ liệu/công thức (M1-14)")
    if history is None or history.empty:
        ws.cell(r, 1, "Chưa có lịch sử: chạy python -X utf8 main_pipeline.py để ghi.")
    else:
        r = _write_table(ws, history.tail(20), r, max_width=34)
        _write_notes(ws, r - 1, [
            "Bản cuối của lịch sử là data/processed/m1_run_history.csv: có md5 Workbook (Workbook không chứa "
            "được mã băm của chính nó) và trạng thái được ghi lại nếu bước kiểm file sau khi xuất phát hiện lỗi.",
        ])

    ws = book["01_Raw_Profile"]
    r = _write_table(ws, profile if profile is not None
                     else pd.DataFrame({"ghi_chu": ["Chạy src.data.raw_profile để tạo hồ sơ cột"]}))
    r = _write_title(ws, r, "Diễn giải")
    _write_notes(ws, r, workbook_notes.notes_sheet01(profile))

    ws = book["02_Missing"]
    r = _write_title(ws, 1, "Cách xử lý dữ liệu khuyết theo cột")
    r = _write_notes(ws, r, workbook_notes.notes_sheet02(log, clean))
    r = _write_table(ws, build_sheet02(log, profile), r)
    r = _write_title(ws, r, "Nhật ký các bước (số dòng trước/sau, tác động)")
    _write_table(ws, nice[nice["Sheet"] == "02_Missing"], r, max_width=70)

    ws = book["03_Format"]
    r = _write_title(ws, 1, "Chuẩn hóa, lọc miền, lọc ngoại lệ (số dòng trước/sau)")
    r = _write_notes(ws, r, workbook_notes.notes_sheet03(log, clean, vin_report))
    r = _write_table(ws, nice[nice["Sheet"] == "03_Format"], r, max_width=70)
    r = _write_title(ws, r, "Gộp tin đăng lại theo VIN — trước/sau theo loại người bán (DATA_CONTRACT 1.1)")
    if vin_report is None:
        ws.cell(r, 1, "Chưa có manifest TV3: ABT này chưa gộp tin đăng lại (bản phát triển).")
    else:
        _write_table(ws, vin_report, r)

    ws = book["04_Features"]
    report = store.to_dataframe_report()
    r = _write_title(ws, 1, "Công thức đặc trưng (FormulaStore) — thống kê trước/sau")
    r = _write_notes(ws, r, workbook_notes.notes_sheet04(report, clean))
    r = _write_table(ws, report, r)
    r = _write_title(ws, r, "Nhật ký tạo đặc trưng (mỗi công thức +1 cột)")
    _write_table(ws, nice[nice["Sheet"] == "04_Features"], r, max_width=70)

    ws = book["05_Encoding"]
    labels = build_label_table(clean)
    r = _write_title(ws, 1, "Kế hoạch mã hóa — TV1 bàn giao nhãn dạng chuỗi, TV3 mã hóa trong từng fold")
    r = _write_notes(ws, r, workbook_notes.notes_sheet05(labels))
    r = _write_table(ws, build_sheet05(clean), r)
    ws.cell(r, 1, "Nhánh chính (theo slide Bài 2): One-Hot cho biến không thứ tự, Ordinal cho condition; "
                  "Label Encoding chỉ làm đối chứng. TV3 fit encoder trên train trong pipeline (Exp3A/3B).")
    r = _write_title(ws, r + 2, "Bảng nhãn chuẩn — miền giá trị sau chuẩn hóa, mã Ordinal và nhãn gốc đã gộp")
    r = _write_table(ws, labels, r)
    ws.cell(r, 1, "Chuẩn hóa chung: chữ thường, bỏ khoảng trắng thừa, rỗng → 'unknown'. "
                  "Mã title_status chỉ là thứ tự thực nghiệm (đối chứng One-Hot ở Exp 3). "
                  "state (51 mã bang) giữ nguyên mã viết thường nên không liệt kê.")

    s06 = build_sheet06(clean)
    ws = book["06_Selection"]
    r = _write_title(ws, 1, "Từ điển cột bàn giao (22 cột hợp đồng + cột bổ sung)")
    r = _write_table(ws, s06["dictionary"], r)
    r = _write_title(ws, r, "Quyết định chọn biến (M1-10) — đề xuất của TV1, tính trên tập train")
    decisions, d_start = s06["decisions"], r
    r = _write_table(ws, decisions, r, max_width=90)
    evidence_col = decisions.columns.get_loc("Bằng chứng định lượng") + 1
    for (cell,) in ws.iter_rows(min_row=d_start + 1, max_row=d_start + len(decisions),
                                min_col=evidence_col, max_col=evidence_col):
        cell.alignment = Alignment(wrap_text=True, vertical="top")
    r = _write_notes(ws, r - 1, [
        "Giữ = đưa vào mô hình; Bỏ = không đưa vào (có lý do định lượng); Thử = TV3 quyết bằng CV; "
        "Mục tiêu = biến cần dự báo.",
        "CV của TV3 trên train V1.0 (04/12) xác nhận 3 đề xuất: odometer gốc và seller_type làm cả hai nhánh "
        "tốt lên; year_era giảm rõ sai số OLS/Ridge, cây không cần → đã đổi 'Thử' thành 'Giữ' tương ứng. "
        f"Dùng log_odometer cùng odometer gốc làm RMSE tăng {vn_number(selector.LOG_ODOMETER_CV_RMSE)} USD "
        "→ log_odometer 'Bỏ' ở OLS/Ridge. Kết quả chốt trên test V1.0 xem Sheet 08.",
        "Thước đo: r² = Pearson r bình phương (biến số); ω² = η² hiệu chỉnh theo số nhãn (biến phân loại, "
        "bộ máy TV2); R² tăng thêm = R² OLS khi thêm biến trừ R² khi chưa thêm (Bài 5).",
        f"Ngưỡng kinh nghiệm: |r| ≥ {vn_number(selector.DUPLICATE_R, 2)} → trùng thông tin; "
        f"< {vn_number(selector.MIN_SHARE * 100)}% phương sai → yếu; R² tăng < "
        f"{vn_number(selector.MIN_GAIN * 100, 1)} điểm % → đóng góp nhỏ; "
        f"> {vn_number(selector.MAX_ONEHOT_LEVELS)} nhãn → không One-Hot.",
    ])
    r = _write_title(ws, r, "VIF theo từng bộ biến — phần mở rộng ngoài slide (> 5 cảnh báo, > 10 nghiêm trọng)")
    r = _write_table(ws, s06["vif"], r)
    r = _write_notes(ws, r - 1, s06["vif_notes"])
    target_corr = s06["target_corr"]
    r = _write_title(ws, r, "Tương quan với log_price (Bài 4: Pearson/Spearman kèm p-value) — toàn ABT")
    r = _write_table(ws, target_corr, r)
    n = int(target_corr["n"].max()) if len(target_corr) else 0
    r = _write_notes(ws, r - 1, [
        f"p ≈ 0 ở hầu hết các biến vì n = {vn_number(n)} dòng: mẫu lớn thì r nhỏ vẫn có ý nghĩa thống kê, "
        "nên đọc độ lớn r/ρ và KTC 95% chứ không chỉ p (Bài 4).",
        "Cột 'Nên dùng (TV2)': Spearman khi |ρ| − |r| > 0,10 hoặc |skew| > 1, ngược lại Pearson. "
        "car_age² có Spearman trùng car_age vì car_age ≥ 0 nên bình phương giữ nguyên thứ hạng.",
    ])
    matrix = s06["matrix"]
    r = _write_title(ws, r, "Ma trận tương quan Pearson (tô màu như heatmap)")
    m_start = r
    _write_table(ws, matrix, r)
    first, last = get_column_letter(2), get_column_letter(matrix.shape[1])
    ws.conditional_formatting.add(
        f"{first}{m_start + 1}:{last}{m_start + len(matrix)}",
        ColorScaleRule(start_type="num", start_value=-1, start_color="5B9BD5",
                       mid_type="num", mid_value=0, mid_color="FFFFFF",
                       end_type="num", end_value=1, end_color="F8696B"),
    )

    ws = book["07_Sample_Comparison"]
    r = _write_title(ws, 1, f"Đối chiếu {SAMPLE_SIZE} listing_id cố định (seed {CONFIG.random_state}) trước/sau làm sạch")
    _write_table(ws, build_sheet07(clean, raw), r, max_width=28)

    for name in M1_SHEETS:
        book[name].freeze_panes = "A2"
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(f".{path.stem}.{uuid4().hex}.xlsx")
    try:
        book.save(temp)
        os.replace(temp, path)
    finally:
        book.close()
        temp.unlink(missing_ok=True)
    return path


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parquet", type=Path, default=CONFIG.clean_parquet)
    p.add_argument("--store", type=Path, default=DEFAULT_STORE)
    p.add_argument("--log", type=Path, default=DEFAULT_LOG)
    p.add_argument("--profile", type=Path, default=PROFILE_CSV)
    p.add_argument("--raw", type=Path, default=CONFIG.raw_csv)
    p.add_argument("--out", type=Path, default=CONFIG.workbook_xlsx)
    p.add_argument("--vin-report", type=Path, default=DEFAULT_VIN_REPORT)
    p.add_argument("--history", type=Path, default=None, help="Bảng lịch sử chạy của main_pipeline")
    args = p.parse_args(argv)

    clean = pd.read_parquet(args.parquet)
    log = pd.read_csv(args.log)
    store = FormulaStore.load(args.store)
    profile = pd.read_csv(args.profile) if args.profile.is_file() else None
    raw = (pd.read_csv(args.raw, usecols=["id"] + [c for c, _ in COMPARE_PAIRS], dtype="string")
           if args.raw.is_file() else None)
    vin_report = pd.read_csv(args.vin_report) if args.vin_report.is_file() else None
    history = (pd.read_csv(args.history, dtype=str, encoding="utf-8-sig")
               if args.history is not None and args.history.is_file() else None)
    out = export_workbook(clean, log, store, profile, raw, args.out, vin_report, history)
    print(f"→ {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
