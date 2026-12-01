import numpy as np
import pandas as pd
import pytest

from src.analysis.parity_check import MEASURES, check_parity


def _table():
    row = {"dataset_version": "dev-test", "filter_name": "all"}
    for measure in MEASURES:
        for side in ("python", "dax"):
            row[f"{measure}_{side}"] = -2.003 if measure == "pct_per_year" else 123
    return pd.DataFrame([row])


def test_parity_requires_actual_dax_values_and_percent_units():
    table = _table()
    assert check_parity(table)["status"].eq("PASS").all()
    table["pct_per_year_dax"] = -0.02003
    assert check_parity(table).set_index("measure").loc["pct_per_year", "status"] == "FAIL"
    table["pct_per_year_dax"] = np.nan
    assert check_parity(table).set_index("measure").loc["pct_per_year", "status"] == "PENDING"


def test_parity_rejects_inexact_counts_infinite_values_and_mixed_versions():
    table = _table()
    table["n_dax"] = 123.001
    table["median_price_dax"] = np.inf
    assert check_parity(table)["status"].eq("FAIL").sum() == 2
    other = _table().assign(dataset_version="other", filter_name="toyota")
    with pytest.raises(ValueError, match="dataset_version"):
        check_parity(pd.concat([table, other]))
    with pytest.raises(ValueError, match="thiếu cột"):
        check_parity(table.drop(columns="n_dax"))
