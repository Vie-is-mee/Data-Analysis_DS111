"""Kiểm tra CSV đối chiếu Power BI do người dùng điền; không thực thi DAX.

python -m src.analysis.parity_check --csv dashboard/dax_parity_check.csv
Mã thoát: 0 đạt, 1 sai lệch/đầu vào sai, 2 còn thiếu kết quả DAX.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

MEASURES = {
    "n": 0.0, "median_price": 0.0, "pearson_age_logprice": 0.005,
    "pearson_odometer_logprice": 0.005, "pct_per_year": 0.005,
}


def check_parity(table: pd.DataFrame) -> pd.DataFrame:
    """%/năm ở cả hai phía là số phần trăm (vd -2,003), không phải tỷ lệ."""
    required = ["dataset_version", "filter_name", *(
        f"{measure}_{side}" for measure in MEASURES for side in ("python", "dax")
    )]
    missing = sorted(set(required) - set(table.columns))
    if missing:
        raise ValueError(f"CSV thiếu cột: {missing}")
    if table.empty or table["filter_name"].isna().any() or table["filter_name"].duplicated().any():
        raise ValueError("Cần các tổ hợp lọc khác nhau, có tên, và ít nhất một dòng")
    if table["dataset_version"].isna().any() or table["dataset_version"].nunique() != 1:
        raise ValueError("Bảng đối chiếu phải thuộc đúng một dataset_version")
    rows = []
    for _, row in table.iterrows():
        for measure, tolerance in MEASURES.items():
            expected, actual = row[f"{measure}_python"], row[f"{measure}_dax"]
            status, difference = "PENDING", np.nan
            if pd.notna(actual):
                try:
                    expected, actual = float(expected), float(actual)
                    difference = abs(actual - expected)
                    matches = np.isfinite(expected) and np.isfinite(actual) and (
                        difference == 0 if tolerance == 0 else difference < tolerance
                    )
                    status = "PASS" if matches else "FAIL"
                except (TypeError, ValueError):
                    status = "FAIL"
            rows.append({"dataset_version": row["dataset_version"], "filter_name": row["filter_name"],
                         "measure": measure, "python": expected, "dax": actual,
                         "abs_diff": difference, "tolerance": tolerance, "status": status})
    return pd.DataFrame(rows)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, required=True)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    try:
        result = check_parity(pd.read_csv(args.csv))
    except ValueError as exc:
        print(f"FAIL: {exc}")
        return 1
    if args.out:
        result.to_csv(args.out, index=False, encoding="utf-8-sig")
    print(result.to_string(index=False))
    if result["status"].eq("FAIL").any():
        return 1
    return 2 if result["status"].eq("PENDING").any() else 0


if __name__ == "__main__":
    raise SystemExit(main())
