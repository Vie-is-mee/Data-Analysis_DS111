"""Đối chiếu ranking TV2 với đường chạy production của TV3."""

import numpy as np
import pandas as pd
import pytest
from scipy import stats

from src.analysis.ranking import RANKING_FEATURES, ranking_with_marginal
from src.models.feature_ranking import rank_features_on_common_support
from src.models.ablation_runner import LINEARIZED_NUMERIC


def test_ranking_matches_m3_after_excluding_imputed_cylinders():
    assert RANKING_FEATURES == LINEARIZED_NUMERIC
    rng = np.random.default_rng(24)
    frame = pd.DataFrame(rng.normal(size=(120, 5)), columns=[*RANKING_FEATURES, "log_price"])
    frame["cylinders_was_missing"] = np.arange(len(frame)) % 3 == 0
    # Giá trị điền cực đoan không được ảnh hưởng bất kỳ hệ số nào.
    frame.loc[frame["cylinders_was_missing"], "cylinders_num"] = 1e9
    frame.loc[1, "odometer"] = np.inf
    expected_frame = frame.loc[~frame["cylinders_was_missing"]]
    expected = rank_features_on_common_support(expected_frame, list(RANKING_FEATURES)).set_index("feature")
    actual = ranking_with_marginal(frame).set_index("feature")
    for col in ("n_samples", "vif", "beta_ols", "beta_ridge", "rank"):
        np.testing.assert_allclose(actual.loc[expected.index, col], expected[col], atol=1e-12)
    common = expected_frame.replace([np.inf, -np.inf], np.nan).dropna()
    assert actual["n_samples"].eq(len(common)).all()
    for feature in RANKING_FEATURES:
        assert actual.loc[feature, "spearman_rho_marginal"] == pytest.approx(
            stats.spearmanr(common[feature], common["log_price"])[0], abs=1e-12
        )
    changed = frame.copy()
    changed.loc[changed["cylinders_was_missing"], "log_price"] = -1e12
    pd.testing.assert_frame_equal(ranking_with_marginal(frame), ranking_with_marginal(changed))


def test_ranking_rejects_ambiguous_cylinder_provenance():
    frame = pd.DataFrame(np.random.default_rng(2).normal(size=(40, 5)),
                         columns=[*RANKING_FEATURES, "log_price"])
    frame["cylinders_was_missing"] = "False"
    with pytest.raises(ValueError, match="boolean"):
        ranking_with_marginal(frame)
    frame["cylinders_was_missing"] = pd.Series(False, index=frame.index, dtype="boolean")
    frame.loc[0, "cylinders_was_missing"] = pd.NA
    with pytest.raises(ValueError, match="khuyết"):
        ranking_with_marginal(frame)


def test_legacy_ranking_keeps_rows_and_discloses_missing_flag():
    frame = pd.DataFrame(np.random.default_rng(3).normal(size=(40, 5)),
                         columns=[*RANKING_FEATURES, "log_price"])
    table = ranking_with_marginal(frame)
    assert table["n_samples"].eq(40).all()
    assert "Thiếu cờ" in table.set_index("feature").loc["cylinders_num", "note"]
