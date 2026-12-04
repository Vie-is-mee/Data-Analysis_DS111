"""Kiểm gói M1 và ràng buộc lần chạy M2 với đúng ABT/nhật ký đã nhận.

Không đọc VIN, không tạo manifest chia tập, không tự chứng nhận Gate 3.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd

DEFAULT_SPEC = Path(__file__).with_name("M1_V1_HANDOFF_20261204.json")


def file_hash(path: Path, algorithm: str = "sha256") -> str:
    digest = hashlib.new(algorithm)
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _file(directory: Path, name: str) -> Path:
    if Path(name).name != name or name in {"", ".", ".."}:
        raise ValueError("Tên file bàn giao phải là tên file trực tiếp trong thư mục")
    return directory / name


def verify_handoff(directory: Path, spec: dict) -> dict:
    """Hash tất cả file trước khi đọc ABT/log; chỉ lưu thông tin tổng hợp."""
    directory = Path(directory)
    files = {}
    if not spec.get("dataset_version") or not spec.get("files"):
        raise ValueError("Thiếu phiên bản hoặc danh sách file bàn giao")
    for name, expected in spec["files"].items():
        path = _file(directory, name)
        if not path.is_file() or path.stat().st_size != expected["bytes"]:
            raise ValueError(f"File thiếu hoặc sai kích thước: {name}")
        md5 = file_hash(path, "md5")
        if md5 != expected["md5"].lower():
            raise ValueError(f"Mã băm không khớp M1: {name}")
        files[name] = {"md5": md5, "sha256": file_hash(path), "bytes": path.stat().st_size}
    abt_spec, log_spec = spec["abt"], spec["transform_log"]
    if {abt_spec["filename"], log_spec["filename"]} - files.keys():
        raise ValueError("ABT và nhật ký phải có trong danh sách mã băm")
    data = pd.read_parquet(_file(directory, abt_spec["filename"]))
    splits = {str(key): int(value) for key, value in data["split_set"].value_counts().items()}
    if (data.shape != (abt_spec["rows"], abt_spec["columns"])
            or splits != abt_spec["split_counts"] or data["split_set"].isna().any()
            or not data["listing_id"].is_unique):
        raise ValueError("Kích thước, ID hoặc nhãn chia tập không khớp gói bàn giao")
    log = pd.read_csv(_file(directory, log_spec["filename"]))
    columns = ["rows_before", "rows_after", "cols_before", "cols_after"]
    if not set(columns) <= set(log) or len(log) != log_spec["steps"] or log.empty:
        raise ValueError("Nhật ký thiếu cột hoặc không đủ số bước")
    counts = log[columns].apply(pd.to_numeric, errors="coerce")
    if counts.isna().any().any() or (counts < 0).any().any():
        raise ValueError("Nhật ký có số dòng/cột không hợp lệ")
    for before, after in (("rows_before", "rows_after"), ("cols_before", "cols_after")):
        if not (counts[before].iloc[1:].to_numpy() == counts[after].iloc[:-1].to_numpy()).all():
            raise ValueError("Nhật ký không nối liền số dòng/cột giữa các bước")
    if (counts["rows_before"].iloc[0] != log_spec["raw_rows"]
            or counts["rows_after"].iloc[-1] != len(data)
            or counts["cols_after"].iloc[-1] != data.shape[1]):
        raise ValueError("Nhật ký không kết thúc ở kích thước ABT đã nhận")
    return {
        "status": "PASS", "dataset_version": spec["dataset_version"],
        "source_folder": spec.get("source_folder"), "source_commit": spec.get("source_commit"),
        "source_run": spec.get("source_run"),
        "manifest_md5_declared_by_m1": spec.get("manifest_md5_declared_by_m1"),
        "manifest_independently_checked": False,
        "files": files, "abt": abt_spec, "transform_log": log_spec,
    }


def bind_receipt(receipt: dict, abt: Path, transform_log: Path | None, version: str) -> None:
    """Chặn đổi đầu vào hoặc nhãn phiên bản sau khi đã kiểm nhận gói M1."""
    if receipt.get("status") != "PASS" or receipt.get("dataset_version") != version:
        raise ValueError("Phiếu nhận chưa PASS hoặc dataset_version không khớp")
    for key, path in (("abt", abt), ("transform_log", transform_log)):
        if path is None:
            raise ValueError("Lần chạy có phiếu nhận phải dùng cả ABT và nhật ký M1")
        name = receipt[key]["filename"]
        if file_hash(path) != receipt["files"][name]["sha256"]:
            raise ValueError(f"Đầu vào không khớp phiếu nhận: {key}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, required=True)
    parser.add_argument("--spec", type=Path, default=DEFAULT_SPEC)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    spec = json.loads(args.spec.read_text(encoding="utf-8"))
    receipt = verify_handoff(args.input_dir, spec)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"PASS: {len(receipt['files'])} file, {receipt['abt']['rows']:,} dòng, {receipt['transform_log']['steps']} bước")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
