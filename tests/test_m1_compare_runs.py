"""M1-16 · Đối chiếu hai lần chạy: chạy lại phải khớp, sửa một ô phải bị phát hiện, Workbook không lỗi công thức.

Mọi đường dẫn đầu ra trỏ vào tmp_path (bài học 26/11: test từng ghi đè file thật).
"""

import pandas as pd
from openpyxl import load_workbook

from src.data.compare_runs import DIFF, MATCH, compare_runs, main as compare_main, workbook_health
from src.data.main_pipeline import OFFICIAL_PATHS, main as pipeline_main
from tests.test_m1_pipeline_smoke import _fake_raw

KEYS = ("out", "store", "log", "vin_out", "vin_report", "exp0_raw_out")


def _run(tmp_path, raw, name):
    out = tmp_path / name
    out.mkdir()
    paths = {k: out / OFFICIAL_PATHS[k].name for k in KEYS} | {"workbook": out / "wb.xlsx"}
    argv = ["--raw", str(raw), "--no-manifest", "--history", str(out / "history.csv")]
    argv += [x for k, p in paths.items() for x in (f"--{k.replace('_', '-')}", str(p))]
    assert pipeline_main(argv) == 0
    return out, paths["workbook"]


def test_rerun_matches_and_edits_are_caught(tmp_path):
    raw = tmp_path / "vehicles.csv"
    _fake_raw().to_csv(raw, index=False)
    dir_a, wb_a = _run(tmp_path, raw, "a")
    dir_b, wb_b = _run(tmp_path, raw, "b")

    table = compare_runs(dir_a, dir_b, wb_a, wb_b).set_index("Hạng mục")
    assert table["Kết quả"].eq(MATCH).all(), table[table["Kết quả"] != MATCH]
    # Hai lần chạy khác thời điểm → nhật ký/FormulaStore khác byte nhưng vẫn phải khớp nội dung.
    assert "Workbook · 06_Selection" in table.index and "Workbook · 00_Log" in table.index

    # Ô thời điểm created_at chép vào Sheet 04 đổi theo lần chạy → không tính là khác.
    book = load_workbook(wb_b)
    ws = book["04_Features"]
    header = next(c for row in ws.iter_rows() for c in row if c.value == "created_at")
    ws.cell(header.row + 1, header.column).value = "2000-01-01T00:00:00+00:00"
    book.save(wb_b)
    assert compare_runs(dir_a, dir_b, wb_a, wb_b).set_index("Hạng mục").loc[
        "Workbook · 04_Features", "Kết quả"] == MATCH

    # Sửa 1 ô của ABT và 1 ô Sheet 06 ở lần B → phải báo KHÁC đúng chỗ.
    abt = OFFICIAL_PATHS["out"].name
    frame = pd.read_parquet(dir_b / abt)
    frame.loc[0, "price"] = frame.loc[0, "price"] + 1
    frame.to_parquet(dir_b / abt, index=False)
    book = load_workbook(wb_b)
    book["06_Selection"]["A1"] = "đã sửa tay"
    book.save(wb_b)
    table = compare_runs(dir_a, dir_b, wb_a, wb_b).set_index("Hạng mục")
    assert table.loc[abt, "Kết quả"] == DIFF and "price" in table.loc[abt, "Chi tiết"]
    assert table.loc["Workbook · 06_Selection", "Kết quả"] == DIFF
    assert table.loc["Workbook · 05_Encoding", "Kết quả"] == MATCH
    assert compare_main(["--a", str(dir_a), "--b", str(dir_b), "--workbook-a", str(wb_a),
                         "--workbook-b", str(wb_b), "--out", str(tmp_path / "r.csv")]) == 1
    assert (tmp_path / "r.csv").stat().st_size > 0


def test_workbook_health_finds_excel_errors(tmp_path):
    raw = tmp_path / "vehicles.csv"
    _fake_raw().to_csv(raw, index=False)
    _, wb = _run(tmp_path, raw, "a")
    health = pd.DataFrame(workbook_health(wb))
    assert health["Kết quả"].eq(MATCH).all()

    book = load_workbook(wb)
    book["02_Missing"]["Z1"] = "=1/0"
    book["03_Format"]["Z1"] = "#REF!"
    book.save(wb)
    health = pd.DataFrame(workbook_health(wb)).set_index("Hạng mục")
    errors = health.loc[f"Lỗi công thức · {wb.name}"]
    assert errors["Kết quả"] == DIFF and "03_Format!Z1" in errors["Chi tiết"]
    assert "02_Missing!Z1" in health.loc[f"Ô công thức · {wb.name}", "Chi tiết"]
