"""M1-14 · main_pipeline chạy từ đầu đến cuối, ghi lịch sử chạy, không bao giờ để lại file rỗng.

Mọi đường dẫn đầu ra đều trỏ vào tmp_path (bài học 26/11: test từng ghi đè file thật).
"""

import pandas as pd
import pytest
from openpyxl import load_workbook

from src.data.main_pipeline import OutputError, check_output, main, md5, read_history
from src.data.pipeline_m1 import build_clean_dataset
from src.data.raw_profile import load_raw, profile_raw
from tests.test_m1_pipeline_smoke import _fake_raw, _manifest_from


def _paths(tmp_path):
    raw = tmp_path / "vehicles.csv"
    if not raw.exists():
        _fake_raw().to_csv(raw, index=False)
    p = {k: tmp_path / v for k, v in {
        "out": "clean.parquet", "store": "store.joblib", "log": "log.csv", "vin-out": "vin.parquet",
        "vin-report": "vin_report.csv", "exp0-raw-out": "exp0.csv", "workbook": "wb.xlsx",
        "history": "history.csv", "profile-csv": "profile.csv"}.items()}
    argv = ["--raw", str(raw), "--profile"] + [x for k, v in p.items() for x in (f"--{k}", str(v))]
    return raw, p, argv


def test_dev_then_official_run_end_to_end(tmp_path):
    raw, p, argv = _paths(tmp_path)
    assert main(argv + ["--no-manifest"]) == 0
    h = read_history(p["history"])
    assert len(h) == 1 and h.loc[0, "Trạng thái"] == "OK" and h.loc[0, "Chế độ"].startswith("phát triển")
    assert h.loc[0, "md5 ABT"] == md5(p["out"]) and h.loc[0, "md5 Workbook"] == md5(p["workbook"])
    assert not p["vin-report"].exists()  # chưa gộp VIN thì không có báo cáo gộp

    manifest = tmp_path / "manifest.parquet"
    _manifest_from(build_clean_dataset(load_raw(raw))).to_parquet(manifest, index=False)
    assert main(argv + ["--split-manifest", str(manifest)]) == 0
    h = read_history(p["history"])
    assert list(h["Lần chạy"]) == ["1", "2"] and h.loc[1, "Chế độ"].startswith("chính thức")
    assert h.loc[1, "md5 manifest"] == md5(manifest) and h.loc[1, "Kiểm định"].split("/")[0] == \
        h.loc[1, "Kiểm định"].split("/")[1]
    assert p["vin-report"].stat().st_size > 0

    texts = [c.value for row in load_workbook(p["workbook"])["00_Log"].iter_rows() for c in row
             if isinstance(c.value, str)]
    assert any(t.startswith("Lịch sử chạy main_pipeline.py") for t in texts)
    assert "Trạng thái" in texts


def test_stale_manifest_stops_and_is_logged(tmp_path):
    raw, p, argv = _paths(tmp_path)
    manifest = _manifest_from(build_clean_dataset(load_raw(raw)))
    extra = manifest.iloc[[0]].assign(listing_id=1)  # ID không có trong ABT → manifest cũ
    bad = tmp_path / "stale.parquet"
    pd.concat([manifest, extra], ignore_index=True).to_parquet(bad, index=False)
    assert main(argv + ["--split-manifest", str(bad)]) == 2
    h = read_history(p["history"])
    assert h.loc[0, "Trạng thái"] == "LỖI làm sạch"
    assert not p["workbook"].exists()


def test_empty_output_is_rejected(tmp_path):
    empty = tmp_path / "empty.parquet"
    empty.write_bytes(b"")
    with pytest.raises(OutputError):
        check_output(empty, parquet=True)
    zero_rows = tmp_path / "zero.parquet"
    pd.DataFrame({"listing_id": pd.Series([], dtype="int64")}).to_parquet(zero_rows, index=False)
    with pytest.raises(OutputError):
        check_output(zero_rows, parquet=True)


def test_profile_rerun_keeps_handwritten_decisions(tmp_path):
    """Sự cố 01/12: --profile ghi lại 01_Raw_Profile.csv và xóa trắng keep_drop/reason viết tay."""
    raw, p, argv = _paths(tmp_path)
    old = profile_raw(load_raw(raw, usecols=None))
    old["keep_drop"], old["reason"] = "giữ", "lý do viết tay " + old["column"]
    old.loc[old["column"] == "url", ["keep_drop", "reason"]] = ["bỏ", "Trùng thông tin với id"]
    old = old[old["column"] != "price"]  # coi như cột mới xuất hiện → vẫn để trống cho TV1 điền
    old.to_csv(p["profile-csv"], index=False, encoding="utf-8-sig")

    assert main(argv + ["--no-manifest"]) == 0
    new = pd.read_csv(p["profile-csv"], dtype="string", keep_default_na=False).set_index("column")
    assert new.loc["url", "keep_drop"] == "bỏ" and new.loc["url", "reason"] == "Trùng thông tin với id"
    assert new.loc["year", "reason"] == "lý do viết tay year"
    assert new.loc["price", "keep_drop"] == ""
    texts = [c.value for row in load_workbook(p["workbook"])["01_Raw_Profile"].iter_rows() for c in row]
    assert "Trùng thông tin với id" in texts


def _isolated_defaults(tmp_path, monkeypatch):
    """Đặt mọi đường dẫn mặc định (V1.0, dev, manifest, lịch sử) vào tmp để dùng đúng hành vi mặc định."""
    import src.data.main_pipeline as mp

    official = {k: tmp_path / "processed" / v.name for k, v in mp.OFFICIAL_PATHS.items() if k != "workbook"}
    official["workbook"] = tmp_path / "workbook" / "Project_Workbook.xlsx"
    dev = {k: tmp_path / "processed" / "dev" / v.name for k, v in official.items() if k != "workbook"}
    dev["workbook"] = tmp_path / "workbook" / "Project_Workbook_dev.xlsx"
    monkeypatch.setattr(mp, "OFFICIAL_PATHS", official)
    monkeypatch.setattr(mp, "DEV_PATHS", dev)
    monkeypatch.setattr(mp, "DEV_DIR", tmp_path / "processed" / "dev")
    monkeypatch.setattr(mp, "DEFAULT_MANIFEST", tmp_path / "processed" / "split_manifest_v1.parquet")
    monkeypatch.setattr(mp, "DEFAULT_HISTORY", tmp_path / "processed" / "m1_run_history.csv")
    (tmp_path / "processed").mkdir(parents=True, exist_ok=True)
    return mp, official, dev


def test_dev_run_after_v1_never_overwrites_v1_outputs(tmp_path, monkeypatch):
    """Review TV3 (PR #9): chạy --no-manifest sau V1.0 từng ghi đè ABT/Workbook V1.0 và xóa báo cáo VIN."""
    mp, official, dev = _isolated_defaults(tmp_path, monkeypatch)
    raw = tmp_path / "vehicles.csv"
    _fake_raw().to_csv(raw, index=False)
    _manifest_from(build_clean_dataset(load_raw(raw))).to_parquet(mp.DEFAULT_MANIFEST, index=False)

    assert main(["--raw", str(raw)]) == 0  # tự nhận manifest mặc định → V1.0
    v1 = {k: md5(p) for k, p in official.items()}
    assert official["vin_report"].stat().st_size > 0

    assert main(["--raw", str(raw), "--no-manifest"]) == 0  # chạy phát triển với đường dẫn mặc định
    assert {k: md5(p) for k, p in official.items()} == v1  # V1.0 giữ nguyên từng byte, báo cáo VIN còn
    for key, path in dev.items():
        if key != "vin_report":  # bản phát triển không có báo cáo gộp VIN
            assert path.stat().st_size > 0, key
    assert not dev["vin_report"].exists()

    # Truyền tay đường dẫn V1.0 ở chế độ phát triển → từ chối, không ghi gì.
    assert main(["--raw", str(raw), "--no-manifest", "--out", str(official["out"])]) == 4
    assert md5(official["out"]) == v1["out"]

    h = read_history(mp.DEFAULT_HISTORY)
    assert list(h["Trạng thái"]) == ["OK", "OK"]
    assert h["Chế độ"].str.startswith("chính thức").tolist() == [True, False]
    # Sheet 00 của Workbook V1.0 thấy lần chạy hiện tại ở trạng thái hoàn tất, không phải "đang xuất".
    texts = [c.value for row in load_workbook(official["workbook"])["00_Log"].iter_rows() for c in row
             if isinstance(c.value, str)]
    assert "đang xuất Workbook" not in texts and "OK" in texts
    assert any("m1_run_history.csv" in t for t in texts)
