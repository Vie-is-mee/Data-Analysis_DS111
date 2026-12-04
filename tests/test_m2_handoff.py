import copy
import json

import pandas as pd
import pytest

from src.analysis.handoff import bind_receipt, file_hash, verify_handoff


@pytest.fixture
def handoff(tmp_path):
    data = pd.DataFrame({"listing_id": range(6), "split_set": ["train"] * 4 + ["val", "test"]})
    data.to_parquet(tmp_path / "abt.parquet", index=False)
    log = pd.DataFrame({"rows_before": [8, 8], "rows_after": [8, 6],
                        "cols_before": [2, 2], "cols_after": [2, 2]})
    log.to_csv(tmp_path / "log.csv", index=False)
    files = {name: {"md5": file_hash(tmp_path / name, "md5"), "bytes": (tmp_path / name).stat().st_size}
             for name in ("abt.parquet", "log.csv")}
    spec = {"dataset_version": "v1-test", "files": files,
            "abt": {"filename": "abt.parquet", "rows": 6, "columns": 2,
                    "split_counts": {"train": 4, "val": 1, "test": 1}},
            "transform_log": {"filename": "log.csv", "steps": 2, "raw_rows": 8}}
    return tmp_path, spec


def test_receipt_binds_exact_abt_log_and_version(handoff):
    folder, spec = handoff
    receipt = verify_handoff(folder, spec)
    assert receipt["status"] == "PASS" and not receipt["manifest_independently_checked"]
    bind_receipt(receipt, folder / "abt.parquet", folder / "log.csv", "v1-test")
    with pytest.raises(ValueError, match="dataset_version"):
        bind_receipt(receipt, folder / "abt.parquet", folder / "log.csv", "dev")
    with pytest.raises(ValueError, match="cả ABT"):
        bind_receipt(receipt, folder / "abt.parquet", None, "v1-test")
    data = pd.read_parquet(folder / "abt.parquet")
    # Giữ nguyên tập ID và số dòng, chỉ đổi nhãn chia tập: vẫn phải bị phát hiện.
    data.loc[[0, 4], "split_set"] = ["val", "train"]
    data.to_parquet(folder / "abt.parquet", index=False)
    with pytest.raises(ValueError, match="Đầu vào"):
        bind_receipt(receipt, folder / "abt.parquet", folder / "log.csv", "v1-test")
    assert "listing_id" not in json.dumps(receipt)


def test_m1_checksum_mismatch_stops_before_analysis(handoff):
    folder, spec = handoff
    wrong = copy.deepcopy(spec)
    wrong["files"]["abt.parquet"]["md5"] = "0" * 32
    with pytest.raises(ValueError, match="Mã băm"):
        verify_handoff(folder, wrong)


def test_receipt_rejects_disconnected_log_even_if_hash_matches(handoff):
    folder, spec = handoff
    log = pd.read_csv(folder / "log.csv")
    log.loc[1, "rows_before"] = 7
    log.to_csv(folder / "log.csv", index=False)
    path = folder / "log.csv"
    spec["files"]["log.csv"] = {"md5": file_hash(path, "md5"), "bytes": path.stat().st_size}
    with pytest.raises(ValueError, match="nối liền"):
        verify_handoff(folder, spec)


def test_receipt_rejects_wrong_split_counts(handoff):
    folder, spec = handoff
    spec["abt"]["split_counts"] = {"train": 3, "val": 2, "test": 1}
    with pytest.raises(ValueError, match="nhãn chia tập"):
        verify_handoff(folder, spec)
