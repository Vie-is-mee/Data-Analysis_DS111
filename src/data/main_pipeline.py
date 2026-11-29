"""M1-14 · Chạy toàn bộ quy trình TV1 bằng một lệnh (từ gốc repo).

    python -X utf8 main_pipeline.py                      # dùng manifest v1 nếu đã có, không thì bản phát triển
    python -X utf8 main_pipeline.py --split-manifest data/processed/split_manifest_v1.parquet
    python -X utf8 main_pipeline.py --no-manifest        # ép bản phát triển (chỉ xuất VIN cho TV3)

Các bước:
1. (tùy chọn ``--profile``) Hồ sơ cột gốc → ``workbook/01_Raw_Profile.csv`` (Sheet 01).
2. Làm sạch ``pipeline_m1``: có manifest → ABT chính thức (gộp tin đăng lại, split của TV3);
   không có → ABT phát triển + ``vin_candidates_local.parquet`` để TV3 khóa manifest.
3. Kiểm định bàn giao của TV3 (``validate_handoff_dataset``). Lỗi thì DỪNG, không xuất Workbook.
4. Xuất Workbook Sheet 00–07 (giữ nguyên sheet 08 của TV3).
5. Kiểm mọi file đầu ra tồn tại và KHÔNG rỗng, rồi ghi một dòng vào bảng lịch sử chạy
   ``data/processed/m1_run_history.csv`` (md5, số dòng, commit, manifest, kết quả kiểm định).
   Sheet 00 hiển thị bảng này để đối chiếu phiên bản (M1-16).

Lịch sử chạy chỉ chứa đường dẫn tương đối, số dòng và mã băm; không chứa dữ liệu xe hay VIN.
"""

from __future__ import annotations

import argparse
import hashlib
import subprocess
import time
from datetime import datetime
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

from configs.project_config import CONFIG
from src.core.bootstrap_and_validate import validate_handoff_dataset
from src.data import pipeline_m1, workbook_exporter
from src.data.raw_profile import load_raw, profile_raw

DEFAULT_MANIFEST = CONFIG.clean_parquet.with_name("split_manifest_v1.parquet")
DEFAULT_HISTORY = CONFIG.clean_parquet.with_name("m1_run_history.csv")
HISTORY_COLUMNS = [
    "Lần chạy", "Thời điểm", "Commit", "Có sửa chưa commit", "Chế độ", "Manifest", "md5 manifest",
    "Dòng gốc", "Dòng ABT", "Cột ABT", "Số công thức", "Kiểm định", "md5 ABT", "md5 FormulaStore",
    "md5 VIN", "md5 Exp0", "md5 Workbook", "Thời gian (giây)", "Trạng thái",
]


class OutputError(RuntimeError):
    """File đầu ra thiếu hoặc rỗng (từng xảy ra: test ghi đè file thật bằng file rỗng)."""


def md5(path: Path) -> str:
    h = hashlib.md5()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_output(path: Path, *, parquet: bool = False) -> str:
    """Báo lỗi nếu file thiếu, 0 byte, hoặc Parquet 0 dòng; trả về md5."""
    path = Path(path)
    if not path.is_file() or path.stat().st_size == 0:
        raise OutputError(f"File đầu ra thiếu hoặc rỗng: {path}")
    if parquet and pq.ParquetFile(path).metadata.num_rows == 0:
        raise OutputError(f"Parquet 0 dòng: {path}")
    return md5(path)


def _rel(path: Path | None) -> str:
    if path is None:
        return ""
    try:
        return Path(path).resolve().relative_to(CONFIG.root.resolve()).as_posix()
    except ValueError:
        return Path(path).name  # ngoài repo (vd thư mục test) → chỉ ghi tên file


def _git(*args: str) -> str:
    try:
        out = subprocess.run(["git", *args], cwd=CONFIG.root, capture_output=True, text=True, timeout=20)
        return out.stdout.strip() if out.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def read_history(path: Path) -> pd.DataFrame:
    if Path(path).is_file() and Path(path).stat().st_size > 0:
        return pd.read_csv(path, dtype=str, encoding="utf-8-sig").reindex(columns=HISTORY_COLUMNS)
    return pd.DataFrame(columns=HISTORY_COLUMNS)


def _append(history: pd.DataFrame, row: dict[str, object]) -> pd.DataFrame:
    new = pd.DataFrame([{k: "" if v is None else str(v) for k, v in row.items()}]).reindex(columns=HISTORY_COLUMNS)
    return new if history.empty else pd.concat([history, new], ignore_index=True)


def write_history(path: Path, history: pd.DataFrame) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    history.to_csv(path, index=False, encoding="utf-8-sig")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--raw", type=Path, default=CONFIG.raw_csv)
    group = p.add_mutually_exclusive_group()
    group.add_argument("--split-manifest", type=Path, default=None,
                       help=f"Manifest TV3; bỏ trống thì dùng {_rel(DEFAULT_MANIFEST)} nếu đã có")
    group.add_argument("--no-manifest", action="store_true", help="Ép chạy bản phát triển")
    p.add_argument("--profile", action="store_true", help="Chạy lại hồ sơ cột gốc (Sheet 01)")
    p.add_argument("--profile-csv", type=Path, default=workbook_exporter.PROFILE_CSV)
    p.add_argument("--out", type=Path, default=CONFIG.clean_parquet)
    p.add_argument("--store", type=Path, default=pipeline_m1.DEFAULT_STORE)
    p.add_argument("--log", type=Path, default=pipeline_m1.DEFAULT_LOG)
    p.add_argument("--vin-out", type=Path, default=pipeline_m1.DEFAULT_VIN)
    p.add_argument("--vin-report", type=Path, default=pipeline_m1.DEFAULT_VIN_REPORT)
    p.add_argument("--exp0-raw-out", type=Path, default=pipeline_m1.DEFAULT_EXP0_RAW)
    p.add_argument("--workbook", type=Path, default=CONFIG.workbook_xlsx)
    p.add_argument("--history", type=Path, default=DEFAULT_HISTORY)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    started = time.perf_counter()
    manifest = None if args.no_manifest else (
        args.split_manifest or (DEFAULT_MANIFEST if DEFAULT_MANIFEST.is_file() else None))
    mode = "chính thức (có manifest)" if manifest else "phát triển (chưa gộp VIN)"
    history = read_history(args.history)
    row: dict[str, object] = {
        "Lần chạy": len(history) + 1, "Thời điểm": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "Commit": _git("rev-parse", "--short", "HEAD"),
        "Có sửa chưa commit": "có" if _git("status", "--porcelain", "--untracked-files=no") else "không",
        "Chế độ": mode, "Manifest": _rel(manifest),
        "md5 manifest": md5(manifest) if manifest and Path(manifest).is_file() else "",
    }

    def finish(status: str, code: int) -> int:
        row["Thời gian (giây)"] = round(time.perf_counter() - started, 1)
        row["Trạng thái"] = status
        write_history(args.history, _append(history, row))
        print(f"[{status}] Lịch sử chạy → {args.history}")
        return code

    print(f"== Bước 1/5 · Hồ sơ cột gốc {'(chạy lại)' if args.profile else '(dùng file có sẵn)'}")
    if args.profile:
        profile = profile_raw(load_raw(args.raw, usecols=None))
        args.profile_csv.parent.mkdir(parents=True, exist_ok=True)
        profile.to_csv(args.profile_csv, index=False, encoding="utf-8-sig")

    print(f"== Bước 2/5 · Làm sạch — bản {mode}")
    clean_argv = ["--raw", str(args.raw), "--out", str(args.out), "--store", str(args.store),
                  "--log", str(args.log), "--vin-out", str(args.vin_out),
                  "--vin-report", str(args.vin_report), "--exp0-raw-out", str(args.exp0_raw_out)]
    if manifest:
        clean_argv += ["--split-manifest", str(manifest)]
    try:
        pipeline_m1.main(clean_argv)
    except (ValueError, KeyError) as exc:  # vd manifest cũ không khớp ABT
        print(f"[LỖI] Làm sạch dừng: {exc}")
        return finish("LỖI làm sạch", 2)

    print("== Bước 3/5 · Kiểm định bàn giao (validator TV3)")
    report = validate_handoff_dataset(args.out, args.store)
    row.update({"Kiểm định": f"{len(report.checks) - report.failed_count}/{len(report.checks)}"})
    log = pd.read_csv(args.log)
    row.update({"Dòng gốc": int(log["rows_before"].iloc[0]), "Dòng ABT": pq.ParquetFile(args.out).metadata.num_rows,
                "Cột ABT": len(pq.ParquetFile(args.out).schema_arrow.names)})
    if not report.passed:
        return finish(f"LỖI kiểm định ({report.failed_count} mục)", 1)

    try:
        row.update({"md5 ABT": check_output(args.out, parquet=True), "md5 FormulaStore": check_output(args.store),
                    "md5 VIN": check_output(args.vin_out, parquet=True),
                    "md5 Exp0": check_output(args.exp0_raw_out)})
        check_output(args.log)
        if manifest:
            check_output(args.vin_report)
    except OutputError as exc:
        print(f"[LỖI] {exc}")
        return finish("LỖI file rỗng", 3)
    from src.core.formula_store import FormulaStore
    row["Số công thức"] = FormulaStore.load(args.store).formula_count

    print("== Bước 4/5 · Xuất Workbook")
    # Ghi trước dòng lịch sử của lần này (chưa có md5 Workbook) để Sheet 00 thấy cả lần chạy hiện tại.
    row["Trạng thái"] = "đang xuất Workbook"
    write_history(args.history, _append(history, row))
    exporter_argv = ["--parquet", str(args.out), "--store", str(args.store), "--log", str(args.log),
                     "--profile", str(args.profile_csv), "--raw", str(args.raw), "--out", str(args.workbook),
                     "--vin-report", str(args.vin_report), "--history", str(args.history)]
    workbook_exporter.main(exporter_argv)

    print("== Bước 5/5 · Kiểm file đầu ra + lịch sử chạy")
    try:
        row["md5 Workbook"] = check_output(args.workbook)
    except OutputError as exc:
        print(f"[LỖI] {exc}")
        return finish("LỖI file rỗng", 3)
    code = finish("OK", 0)
    if not manifest:
        print(f"Chưa có manifest: gửi {_rel(args.vin_out)} cho TV3 qua Drive riêng (không lên Git), "
              f"nhận {_rel(DEFAULT_MANIFEST)} rồi chạy lại lệnh này.")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
