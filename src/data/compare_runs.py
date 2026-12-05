"""M1-16 · Đối chiếu hai lần chạy main_pipeline: dữ liệu, công thức, phiên bản.

    python -X utf8 -m src.data.compare_runs --a <thư mục lần A> --b <thư mục lần B> \
        --workbook-a <Workbook A> --workbook-b <Workbook B> --out <bảng kết quả .csv>

So từng đầu ra của lần chạy A với lần chạy B. Chỉ bỏ qua những chỗ đổi theo thời điểm chạy:
- ABT, danh sách VIN (parquet): so md5 và so từng ô;
- nhật ký làm sạch, báo cáo VIN, CSV thô Exp0: so từng ô, trừ cột ``timestamp`` của nhật ký;
- FormulaStore: so từng Series công thức và metadata, trừ ``created_at``;
- Workbook: so từng ô từng sheet, trừ ô "Ngày xuất" và bảng lịch sử chạy ở Sheet 00.
Ngoài ra quét Workbook tìm lỗi công thức Excel (#REF!, #DIV/0!...), ô công thức và liên kết ra
file ngoài (tiêu chí M1-16/M1-17: "không lỗi công thức Excel hay vỡ liên kết dữ liệu").

Kết quả chỉ chứa tên file, mã băm, số dòng và tọa độ ô; không chứa dữ liệu xe hay VIN.
"""

from __future__ import annotations

import argparse
import dataclasses
import math
import re
from pathlib import Path

import joblib
import pandas as pd
from openpyxl import load_workbook

from src.data.main_pipeline import OFFICIAL_PATHS, md5

MATCH, DIFF, ERROR = "KHỚP", "KHÁC", "LỖI"
EXCEL_ERRORS = ("#REF!", "#DIV/0!", "#N/A", "#VALUE!", "#NAME?", "#NUM!", "#NULL!")
VOLATILE_CSV_COLUMNS = ("timestamp",)       # nhật ký làm sạch ghi thời điểm từng bước
VOLATILE_META_FIELDS = ("created_at",)      # FormulaStore ghi thời điểm tạo công thức
HISTORY_TITLE = "Lịch sử chạy main_pipeline.py"
ISO_TIME = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}")  # created_at chép vào Sheet 04
EXPORT_TIME_LABEL = "Ngày xuất"
SAMPLE_CELLS = 5
# Đầu ra dữ liệu cần đối chiếu (tên file lấy từ đường dẫn V1.0 của main_pipeline).
DATA_OUTPUTS = ("out", "vin_out", "log", "vin_report", "exp0_raw_out", "store")


def _row(item: str, result: str, detail: str) -> dict[str, str]:
    return {"Hạng mục": item, "Kết quả": result, "Chi tiết": detail}


def _same(a: object, b: object) -> bool:
    """So sánh sâu, coi NaN bằng NaN (metadata FormulaStore có thống kê NaN)."""
    if isinstance(a, (pd.Series, pd.DataFrame, pd.Index)):
        return type(a) is type(b) and a.equals(b)
    if dataclasses.is_dataclass(a) and not isinstance(a, type):
        return dataclasses.is_dataclass(b) and _same(dataclasses.asdict(a), dataclasses.asdict(b))
    if isinstance(a, dict):
        return isinstance(b, dict) and a.keys() == b.keys() and all(_same(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)):
        return isinstance(b, (list, tuple)) and len(a) == len(b) and all(map(_same, a, b))
    if isinstance(a, float) and isinstance(b, float) and math.isnan(a) and math.isnan(b):
        return True
    return a == b


def _missing(a: Path, b: Path) -> dict[str, str] | None:
    """Cả hai lần đều không có file (vd. báo cáo VIN của bản phát triển) là khớp; thiếu một bên là lỗi."""
    if a.is_file() and b.is_file():
        return None
    if not a.is_file() and not b.is_file():
        return _row(a.name, MATCH, "cả hai lần chạy đều không tạo file này")
    return _row(a.name, ERROR, f"thiếu file: {a if not a.is_file() else b}")


def _read(path: Path) -> pd.DataFrame:
    if path.suffix == ".parquet":
        return pd.read_parquet(path)
    frame = pd.read_csv(path, dtype="string", keep_default_na=False)
    return frame.drop(columns=[c for c in VOLATILE_CSV_COLUMNS if c in frame])


def compare_table(a: Path, b: Path) -> dict[str, str]:
    """Parquet/CSV: cùng md5 là khớp ngay; khác md5 thì so từng ô (trừ cột thời điểm)."""
    item = a.name
    if (missing := _missing(a, b)) is not None:
        return missing
    if md5(a) == md5(b):
        return _row(item, MATCH, f"cùng md5 {md5(a)[:8]}…")
    fa, fb = _read(a), _read(b)
    if fa.shape != fb.shape or list(fa.columns) != list(fb.columns):
        return _row(item, DIFF, f"kích thước {fa.shape} ≠ {fb.shape} hoặc khác cột")
    if fa.equals(fb):
        skipped = [c for c in VOLATILE_CSV_COLUMNS if a.suffix == ".csv"]
        note = f" trừ cột {', '.join(skipped)}" if skipped else ""
        return _row(item, MATCH, f"khác md5 nhưng mọi ô trùng{note}; {len(fa):,} dòng".replace(",", "."))
    bad = (fa != fb) & ~(fa.isna() & fb.isna())
    cols = [c for c in fa.columns if bad[c].any()]
    return _row(item, DIFF, f"{int(bad.to_numpy().sum())} ô khác ở cột {', '.join(cols[:SAMPLE_CELLS])}")


def compare_store(a: Path, b: Path) -> dict[str, str]:
    """FormulaStore: so từng Series công thức và metadata, trừ thời điểm tạo."""
    item = a.name
    if (missing := _missing(a, b)) is not None:
        return missing
    if md5(a) == md5(b):
        return _row(item, MATCH, f"cùng md5 {md5(a)[:8]}…")
    sa, sb = joblib.load(a), joblib.load(b)
    problems = []
    if sa.get("format_version") != sb.get("format_version"):
        problems.append("format_version")
    if not _same(sa.get("reference_index"), sb.get("reference_index")):
        problems.append("reference_index")
    series_a, series_b = sa.get("series_memory", {}), sb.get("series_memory", {})
    if series_a.keys() != series_b.keys():
        problems.append("danh sách công thức")
    problems += [f"Series {k}" for k in series_a if k in series_b and not _same(series_a[k], series_b[k])]

    def meta(store: dict) -> dict:
        return {k: {f: v for f, v in dataclasses.asdict(m).items() if f not in VOLATILE_META_FIELDS}
                for k, m in store.get("metadata_registry", {}).items()}
    ma, mb = meta(sa), meta(sb)
    problems += [f"metadata {k}" for k in ma if not _same(ma[k], mb.get(k))]
    if problems:
        return _row(item, DIFF, "; ".join(problems[:SAMPLE_CELLS]))
    return _row(item, MATCH, f"khác md5 nhưng {len(series_a)} công thức trùng Series và metadata "
                             f"(trừ {', '.join(VOLATILE_META_FIELDS)})")


def _cells(path: Path) -> dict[str, dict[str, object]]:
    """Giá trị từng ô theo sheet; bỏ ô thời điểm chạy.

    - Sheet 00: ô 'Ngày xuất' và cả bảng lịch sử chạy;
    - mọi sheet: ô dạng thời điểm ISO nằm dưới tiêu đề cột created_at/timestamp (vd. Sheet 04).
    """
    book = load_workbook(path)
    out: dict[str, dict[str, object]] = {}
    for ws in book.worksheets:
        cells: dict[str, object] = {}
        skip_from = None
        time_cols: set[int] = set()
        for row in ws.iter_rows():
            for c in row:
                if c.value is None:
                    continue
                if c.value in VOLATILE_CSV_COLUMNS + VOLATILE_META_FIELDS:
                    time_cols.add(c.column)
                elif c.column in time_cols and isinstance(c.value, str) and ISO_TIME.match(c.value):
                    continue
                if ws.title == "00_Log" and isinstance(c.value, str) and c.value.startswith(HISTORY_TITLE):
                    skip_from = c.row
                if skip_from is not None and c.row >= skip_from:
                    continue
                cells[c.coordinate] = c.value
        if ws.title == "00_Log":
            for coord, value in list(cells.items()):
                if value == EXPORT_TIME_LABEL:
                    cells.pop(coord.replace("A", "B", 1), None)
        out[ws.title] = cells
    return out


def compare_workbook(a: Path, b: Path) -> list[dict[str, str]]:
    if not a.is_file() or not b.is_file():
        return [_row(a.name, ERROR, f"thiếu file: {a if not a.is_file() else b}")]
    ca, cb = _cells(a), _cells(b)
    rows = []
    if list(ca) != list(cb):
        rows.append(_row("Workbook · danh sách sheet", DIFF, f"{list(ca)} ≠ {list(cb)}"))
    for sheet in ca:
        if sheet not in cb:
            continue
        keys = ca[sheet].keys() | cb[sheet].keys()
        bad = sorted(k for k in keys if not _same(ca[sheet].get(k), cb[sheet].get(k)))
        note = (" (trừ ngày xuất và lịch sử chạy)" if sheet == "00_Log"
                else " (trừ ô thời điểm created_at)"
                if set(ca[sheet].values()) & set(VOLATILE_CSV_COLUMNS + VOLATILE_META_FIELDS) else "")
        rows.append(_row(f"Workbook · {sheet}", DIFF if bad else MATCH,
                         f"{len(bad)} ô khác, ví dụ {', '.join(bad[:SAMPLE_CELLS])}" if bad
                         else f"{len(ca[sheet])} ô trùng{note}"))
    return rows


def workbook_health(path: Path) -> list[dict[str, str]]:
    """Lỗi công thức Excel, ô công thức và liên kết ra file ngoài."""
    if not path.is_file():
        return [_row(f"Kiểm Workbook {path.name}", ERROR, "thiếu file")]
    book = load_workbook(path)
    errors, formulas = [], []
    for ws in book.worksheets:
        for row in ws.iter_rows():
            for c in row:
                if c.data_type == "e" or (isinstance(c.value, str) and c.value.strip() in EXCEL_ERRORS):
                    errors.append(f"{ws.title}!{c.coordinate}")
                elif c.data_type == "f":
                    formulas.append(f"{ws.title}!{c.coordinate}")
    links = len(getattr(book, "_external_links", []))
    broken_names = [n for n in book.defined_names if "#REF!" in str(book.defined_names[n].attr_text)]
    rows = [
        _row(f"Lỗi công thức · {path.name}", DIFF if errors else MATCH,
             f"{len(errors)} ô lỗi: {', '.join(errors[:SAMPLE_CELLS])}" if errors
             else f"không có ô {' / '.join(EXCEL_ERRORS[:2])}… trên {len(book.sheetnames)} sheet"),
        _row(f"Liên kết ngoài · {path.name}", DIFF if links or broken_names else MATCH,
             f"{links} liên kết ngoài, {len(broken_names)} tên vùng hỏng" if links or broken_names
             else "không có liên kết ra file khác, không có tên vùng hỏng"),
        _row(f"Ô công thức · {path.name}", MATCH,
             f"{len(formulas)} ô công thức" + (f": {', '.join(formulas[:SAMPLE_CELLS])}" if formulas
                                                  else " (mọi số được ghi sẵn từ Python)")),
    ]
    return rows


def compare_runs(dir_a: Path, dir_b: Path, workbook_a: Path, workbook_b: Path) -> pd.DataFrame:
    rows = []
    for key in DATA_OUTPUTS:
        name = OFFICIAL_PATHS[key].name
        fn = compare_store if key == "store" else compare_table
        rows.append(fn(dir_a / name, dir_b / name))
    rows += compare_workbook(workbook_a, workbook_b)
    rows += workbook_health(workbook_b)
    return pd.DataFrame(rows)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="M1-16 · Đối chiếu hai lần chạy main_pipeline")
    p.add_argument("--a", type=Path, required=True, help="Thư mục đầu ra lần chạy A (mốc so sánh)")
    p.add_argument("--b", type=Path, required=True, help="Thư mục đầu ra lần chạy B")
    p.add_argument("--workbook-a", type=Path, required=True)
    p.add_argument("--workbook-b", type=Path, required=True)
    p.add_argument("--out", type=Path, default=None, help="Ghi bảng kết quả ra CSV (utf-8-sig)")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    table = compare_runs(args.a, args.b, args.workbook_a, args.workbook_b)
    with pd.option_context("display.max_colwidth", 120, "display.width", 200):
        print(table.to_string(index=False))
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        table.to_csv(args.out, index=False, encoding="utf-8-sig")
    bad = int(table["Kết quả"].ne(MATCH).sum())
    print(f"Tổng: {len(table)} hạng mục; {bad} hạng mục không khớp")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
