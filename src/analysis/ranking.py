"""M2-07 · Xếp hạng đặc trưng: dùng lại hàm của TV3, TV2 bổ sung liên hệ biên.

- |β_std| (OLS/Ridge trên biến chuẩn hóa, cùng tập dòng) là liên hệ CÓ ĐIỀU KIỆN:
  giữ các biến khác cố định. Tính bằng ``src.models.feature_ranking`` của TV3.
- |ρ| là liên hệ BIÊN của riêng từng biến với ``log_price``.
Hai bảng có thể xếp khác nhau vì tuổi xe và số dặm tương quan với nhau; cả hai
đều đúng theo nghĩa riêng. Chạy trên tập train để khớp với số của TV3.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
import pandas as pd

from src.analysis.correlation_engine import compute_series_correlation
from src.models.feature_ranking import rank_features_on_common_support

# Trùng LINEARIZED_NUMERIC của TV3 (src/models/ablation_runner.py) để so được với Sheet 08b.
RANKING_FEATURES: tuple[str, ...] = ("car_age", "log_odometer", "miles_per_year", "cylinders_num")


def ranking_with_marginal(
    train_df: pd.DataFrame,
    features: Sequence[str] = RANKING_FEATURES,
    *,
    target: str = "log_price",
    dataset_version: str | None = None,
) -> pd.DataFrame:
    """Bảng ranking TV3 và liên hệ biên trên cùng train, chỉ xi-lanh quan sát.

    Khớp nhánh production của scripts/run_m3_baseline.py: loại các giá trị
    cylinders do TV1 điền trước khi chọn tập dòng hữu hạn chung.
    """
    features = list(features)
    frame = train_df
    note = ""
    if "cylinders_num" in features:
        if "cylinders_was_missing" in frame:
            flag = frame["cylinders_was_missing"]
            if not pd.api.types.is_bool_dtype(flag) or flag.isna().any():
                raise ValueError("Ranking cần cylinders_was_missing là boolean không khuyết")
            frame = frame.loc[~flag]
            note = "Chỉ xi-lanh quan sát; cùng tập dòng ranking production TV3"
        else:
            note = "Thiếu cờ nguồn xi-lanh: có thể gồm giá trị TV1 đã điền"
    ranking = rank_features_on_common_support(frame, features, target_col=target)
    rows = frame.loc[:, [*features, target]].replace([np.inf, -np.inf], np.nan).dropna()
    if len(rows) != int(ranking["n_samples"].iloc[0]):
        raise AssertionError("Tập dòng của ranking TV3 và liên hệ biên không trùng nhau")
    marginal = {f: compute_series_correlation(rows[f], rows[target], f, target, min_n=4) for f in features}
    ranking["pearson_r_marginal"] = ranking["feature"].map(lambda f: marginal[f]["pearson_r"])
    ranking["spearman_rho_marginal"] = ranking["feature"].map(lambda f: marginal[f]["spearman_rho"])
    ranking["abs_rho_marginal"] = ranking["spearman_rho_marginal"].abs()
    ranking["rank_marginal_rho"] = ranking["abs_rho_marginal"].rank(ascending=False, method="min")
    ranking["note"] = np.where(
        ranking["feature"].eq("cylinders_num"), note, ""
    )
    ranking.insert(0, "scope", "train")
    ranking.insert(0, "dataset_version", dataset_version)
    return ranking
