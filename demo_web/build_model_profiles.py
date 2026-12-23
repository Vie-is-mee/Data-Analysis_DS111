"""Tạo static/model_profiles.json: hồ sơ cấu hình thực tế của từng (hãng, dòng xe) trong ABT V1.0.

Dùng cho form định giá: chọn hãng → chỉ gợi ý dòng xe của hãng đó; chọn dòng xe → chỉ giữ
kiểu dáng / dẫn động / nhiên liệu / hộp số / xi-lanh từng xuất hiện ở dòng đó (tỷ lệ >= MIN_SHARE).
Chạy: .venv python -X utf8 demo_web/build_model_profiles.py
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

DEMO = Path(__file__).resolve().parent
REPO = DEMO.parent if (DEMO.parent / "src").is_dir() else DEMO.parent / "Data-Analysis_DS111"
ABT = REPO / "data" / "processed" / "used_cars_clean_v1.parquet"
OUT = DEMO / "static" / "model_profiles.json"
MIN_N = 20        # dòng xe cần ít nhất 20 tin mới đủ căn cứ để lọc
MIN_SHARE = 0.05  # giá trị chiếm < 5% số tin của dòng coi là nhiễu nhập liệu
ATTRS = ["type", "drive", "fuel", "transmission", "cylinders_num"]


def main() -> None:
    cols = ["manufacturer_clean", "model_clean", "year", *ATTRS]
    abt = pd.read_parquet(ABT, columns=cols)
    abt["cylinders_num"] = abt["cylinders_num"].map(lambda v: "" if pd.isna(v) else str(int(round(v))))
    for c in ["manufacturer_clean", "model_clean", "type", "drive", "fuel", "transmission"]:
        abt[c] = abt[c].astype("string").fillna("unknown").str.strip().str.lower()

    profiles: dict[str, dict] = {}
    models_by_mfr: dict[str, list[str]] = {}
    for (mfr, model), g in abt.groupby(["manufacturer_clean", "model_clean"], sort=False):
        n = len(g)
        if n < MIN_N or model in ("", "unknown"):
            continue
        prof = {"n": n, "year": [int(g["year"].quantile(0.02)), int(g["year"].quantile(0.98))]}
        for a in ATTRS:
            share = g[a].value_counts(normalize=True)
            keep = [str(v) for v, s in share.items() if s >= MIN_SHARE and str(v) not in ("unknown", "")]
            prof[a] = keep  # đã xếp theo tần suất giảm dần; phần tử đầu là giá trị phổ biến nhất
        profiles[f"{mfr}|{model}"] = prof
        models_by_mfr.setdefault(mfr, []).append((n, model))

    out = {
        "source": "ABT V1.0 used_cars_clean_v1.parquet",
        "rows": int(len(abt)),
        "min_n": MIN_N,
        "min_share": MIN_SHARE,
        "models_by_manufacturer": {m: [x for _, x in sorted(v, reverse=True)] for m, v in models_by_mfr.items()},
        "profiles": profiles,
    }
    OUT.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    covered = sum(p["n"] for p in profiles.values())
    print(f"{len(profiles)} dòng xe có hồ sơ, phủ {covered}/{len(abt)} tin ({covered / len(abt):.1%}) -> {OUT}")


if __name__ == "__main__":
    main()
