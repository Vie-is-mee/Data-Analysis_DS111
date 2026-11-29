"""M1-14 · main_pipeline chạy từ đầu đến cuối, ghi lịch sử chạy, không bao giờ để lại file rỗng.

Mọi đường dẫn đầu ra đều trỏ vào tmp_path (bài học 26/11: test từng ghi đè file thật).
"""

import pandas as pd
import pytest
from openpyxl import load_workbook

from src.data.main_pipeline import OutputError, check_output, main, md5, read_history
from src.data.pipeline_m1 import build_clean_dataset
from src.data.raw_profile import load_raw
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
