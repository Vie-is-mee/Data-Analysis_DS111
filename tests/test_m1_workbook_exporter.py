"""Kiểm thử xuất Workbook TV1: đủ sheet, giữ sheet TV3, Sheet 07 đối chiếu đúng."""

from openpyxl import load_workbook

from src.data.pipeline_m1 import build_clean_dataset
from src.data.raw_profile import load_raw, profile_raw
from src.data.workbook_exporter import M1_SHEETS, SAMPLE_SIZE, build_label_table, export_workbook
from tests.test_m1_pipeline_smoke import _fake_raw


def _export(tmp_path, out):
    raw_csv = tmp_path / "vehicles.csv"
    _fake_raw().to_csv(raw_csv, index=False)
    raw = load_raw(raw_csv)
    result = build_clean_dataset(raw)
    export_workbook(result.data, result.log.to_dataframe(), result.store,
                    profile_raw(load_raw(raw_csv, usecols=None)), raw, out)
    return result


def test_exporter_writes_all_sheets_and_keeps_m3_sheets(tmp_path):
    out = tmp_path / "Project_Workbook.xlsx"
    _export(tmp_path, out)
    book = load_workbook(out)
    assert list(book.sheetnames[:8]) == list(M1_SHEETS)
    assert "08_Experiment_Tracking" in book.sheetnames and len(book.sheetnames) == 9

    # TV3 ghi sheet 08 → TV1 xuất lại không được làm mất.
    book["08_Experiment_Tracking"]["A1"] = "Exp0 R2=0.5"
    book.create_sheet("08b_VIF_Feature_Ranking")["A1"] = "giữ nguyên"
    book.save(out)
    _export(tmp_path, out)
    book = load_workbook(out)
    assert book["08_Experiment_Tracking"]["A1"].value == "Exp0 R2=0.5"
    assert book["08b_VIF_Feature_Ranking"]["A1"].value == "giữ nguyên"
    assert book.sheetnames.count("00_Log") == 1


def test_sheet07_compares_fixed_ids_one_to_one(tmp_path):
    out = tmp_path / "wb.xlsx"
    result = _export(tmp_path, out)
    ws = load_workbook(out)["07_Sample_Comparison"]
    header = [c.value for c in ws[2]]
    rows = list(ws.iter_rows(min_row=3, values_only=True))
    assert header[:2] == ["listing_id", "Trường đã thay đổi"]
    assert len(rows) == SAMPLE_SIZE
    ids = [r[0] for r in rows]
    assert len(set(ids)) == SAMPLE_SIZE and set(ids) <= set(result.data["listing_id"])
    # Dữ liệu giả có 'Chevy', 'VW', nhãn lạ → phải có dòng ghi nhận thay đổi.
    assert any(r[1] != "—" for r in rows)

    # Chạy lại cho cùng mẫu (seed cố định).
    _export(tmp_path, out)
    again = [r[0] for r in load_workbook(out)["07_Sample_Comparison"].iter_rows(min_row=3, values_only=True)]
    assert again == ids


def test_label_table_covers_every_label_with_ordinal_codes(tmp_path):
    out = tmp_path / "Project_Workbook.xlsx"
    data = _export(tmp_path, out).data
    table = build_label_table(data)

    # Mỗi cột: đủ mọi nhãn, tổng số dòng = số dòng ABT.
    for col, part in table.groupby("Cột"):
        assert set(part["Nhãn chuẩn"]) == set(data[col].unique())
        assert part["Số dòng"].sum() == len(data)

    cond = table[table["Cột"] == "condition_clean"].set_index("Nhãn chuẩn")
    assert cond["Mã Ordinal"].drop("unknown", errors="ignore").is_monotonic_increasing
    if "unknown" in cond.index:
        assert cond.loc["unknown", "Mã Ordinal"] == ""
    # Luật gộp lấy thẳng từ code: chevy/chev → chevrolet.
    manu = table[table["Cột"] == "manufacturer_clean"].set_index("Nhãn chuẩn")
    if "chevrolet" in manu.index:
        assert "chevy" in manu.loc["chevrolet", "Gộp từ nhãn gốc"]

    sheet = load_workbook(out)["05_Encoding"]
    texts = [c.value for row in sheet.iter_rows() for c in row if isinstance(c.value, str)]
    assert any(t.startswith("Bảng nhãn chuẩn") for t in texts)


def test_selection_table_covers_every_column_with_train_only_evidence(tmp_path):
    from src.data.selector import DROP, KEEP, LINEAR, TARGET, TREE, TRY, selection_evidence

    out = tmp_path / "Project_Workbook.xlsx"
    data = _export(tmp_path, out).data
    table, vif, notes = selection_evidence(data)

    # Mỗi cột ABT có đúng một dòng quyết định, mỗi quyết định thuộc miền cố định.
    assert sorted(table["Cột"]) == sorted(data.columns)
    assert set(table[LINEAR]) | set(table[TREE]) <= {KEEP, DROP, TRY, TARGET}
    assert table["Bằng chứng định lượng"].str.len().gt(0).all()
    pick = table.set_index("Cột")
    assert pick.loc["year", LINEAR] == DROP            # posting_year hằng → year trùng car_age
    assert pick.loc["posting_year", LINEAR] == DROP
    assert pick.loc["price_outlier_iqr", LINEAR] == DROP  # tính từ price → rò rỉ
    assert pick.loc["car_age", LINEAR] == KEEP
    assert pick.loc["car_age_squared", TREE] == DROP   # biến đổi đơn điệu: thừa với cây
    # CV của TV3 trên train V1.0 (04/12): year_era giữ cho tuyến tính, seller_type giữ cho cả hai nhánh.
    if "year_era" in pick.index:
        assert (pick.loc["year_era", LINEAR], pick.loc["year_era", TREE]) == (KEEP, DROP)
    if "seller_type" in pick.index:
        assert (pick.loc["seller_type", LINEAR], pick.loc["seller_type", TREE]) == (KEEP, KEEP)
    # Biến số dặm yếu hơn: log_odometer bị bỏ ở cả hai nhánh (CV TV3), odometer thì vẫn để TV3 thử.
    odo = pick.loc[["odometer", "log_odometer"]]
    weaker = odo[odo[LINEAR] != KEEP].index[0]
    assert pick.loc[weaker, LINEAR] == (DROP if weaker == "log_odometer" else TRY)
    assert pick.loc[weaker, TREE] == DROP
    assert set(vif[vif["Bộ biến"].str.startswith("2.")]["Biến"]).isdisjoint(
        {weaker} if weaker == "log_odometer" else set())  # cột "Bỏ" không vào bộ VIF đề xuất
    assert set(vif["Bộ biến"].str[:2]) == {"1.", "2.", "3."} and len(notes) >= 3

    # Căn cứ chọn biến chỉ dùng train: đổi giá val/test không làm đổi số liệu (trừ split_set, đo toàn ABT).
    noisy = data.copy()
    other = noisy["split_set"].ne("train")
    noisy.loc[other, "log_price"] = noisy.loc[other, "log_price"].sample(frac=1, random_state=1).to_numpy()
    again, _, _ = selection_evidence(noisy)
    keep_rows = table["Cột"].ne("split_set")
    assert again.loc[keep_rows, "Giá trị"].equals(table.loc[keep_rows, "Giá trị"])

    sheet = load_workbook(out)["06_Selection"]
    texts = [c.value for row in sheet.iter_rows() for c in row if isinstance(c.value, str)]
    assert any(t.startswith("Quyết định chọn biến") for t in texts)
    assert any(t.startswith("• Bộ 2: car_age và car_age²") for t in texts)


def test_sheets_00_to_05_have_generated_notes_and_readable_log(tmp_path):
    out = tmp_path / "Project_Workbook.xlsx"
    result = _export(tmp_path, out)
    book = load_workbook(out)
    for name in ("00_Log", "01_Raw_Profile", "02_Missing", "03_Format", "04_Features", "05_Encoding"):
        notes = [c.value for row in book[name].iter_rows() for c in row
                 if isinstance(c.value, str) and c.value.startswith("• ")]
        assert notes, name
    texts = [c.value for row in book["00_Log"].iter_rows() for c in row if isinstance(c.value, str)]
    assert {"Hành động", "Cơ sở (lý do)", "Căn cứ", "Tác động"} <= set(texts)
    # Số trong câu diễn giải lấy từ dữ liệu: số dòng ABT phải xuất hiện đúng.
    from src.analysis.eda_summary import vn_number
    assert any(vn_number(len(result.data)) in t for t in texts)


def test_proofread_fixes_v1(tmp_path):
    """M1-12 đọc soát V1.0 (01/12): đếm Sheet 01 đúng, tác động rất nhỏ không hiện 0,00%, nhãn miền dễ đọc."""
    import pandas as pd

    from src.data.workbook_notes import impact_of, notes_sheet01

    profile = pd.DataFrame({"column": ["id", "VIN", "url", "size"], "n_rows": 10,
                            "missing_pct": [0.0, 40.0, 0.0, 100.0],
                            "keep_drop": ["giữ", "giữ (phụ trợ làm sạch)", "bỏ", ""]})
    text = notes_sheet01(profile)
    assert "giữ 1 cột làm dữ liệu, 1 cột phụ trợ làm sạch (không bàn giao), bỏ 1 cột" in text[0]
    assert any(t.startswith("Chưa có quyết định giữ/bỏ: size") for t in text)

    row = pd.Series({"rows_before": 272563, "rows_after": 272551, "cols_before": 31, "cols_after": 31})
    assert impact_of(row) == "−12 dòng (< 0,01%)"

    result = _export(tmp_path, tmp_path / "wb.xlsx")
    actions = result.log.to_dataframe()["action"].tolist()
    assert any(a.startswith("Lọc miền price [500; 150.000]") for a in actions)
    assert any(a.startswith("Lọc miền year [1950; ") for a in actions)
    assert not any("cột cờ bổ sung" in a for a in actions)

    from src.data.workbook_exporter import build_sheet02
    shares = build_sheet02(result.log.to_dataframe(),
                           pd.DataFrame({"column": ["price", "fuel", "drive"], "missing_pct": [0.0, 0.38, 23.82]}))
    shares = shares.set_index("Cột gốc")["% khuyết (gốc)"]
    assert shares["price"] == "0,00" and shares["fuel / transmission / drive / type"] == "0,38–23,82"
