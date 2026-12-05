"""Smoke test pipeline TV1 trên CSV giả lập có lỗi điển hình của Craigslist."""

import numpy as np
import pandas as pd
import pytest

from src.core.bootstrap_and_validate import validate_handoff_dataset
from src.core.vin_reposts import resolve_vin_reposts
from src.data.feature_engineer import FEATURES
from src.models.ablation_runner import read_raw_exp0_features
from src.data.pipeline_m1 import build_clean_dataset, main
from src.models.split_manifest import make_split_manifest
from src.data.raw_profile import PIPELINE_COLUMNS, load_raw, profile_raw


def _fake_raw(n: int = 800, seed: int = 0) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    year = rng.integers(1995, 2022, n)
    df = pd.DataFrame({
        "id": np.arange(7_000_000_000, 7_000_000_000 + n),
        "region": rng.choice(["Boston", " seattle-tacoma ", None], n),
        "price": rng.integers(1_000, 60_000, n),
        "year": year,
        "manufacturer": rng.choice(["ford", "Chevy", "toyota", "VW", None], n),
        "model": rng.choice(["ford f-150", "camry", "civic", None], n),
        "condition": rng.choice(["good", "excellent", "like new", "mint", None], n),
        "cylinders": rng.choice(["4 cylinders", "6 cylinders", "other", None], n),
        "fuel": rng.choice(["gas", "diesel", "electric", None], n),
        "odometer": rng.integers(0, 250_000, n).astype(float),
        "title_status": rng.choice(["clean", "rebuilt", "weird", None], n),
        "transmission": rng.choice(["automatic", "manual"], n),
        "drive": rng.choice(["fwd", "4wd", None], n),
        "type": rng.choice(["sedan", "SUV", None], n),
        "state": rng.choice(["ma", "WA"], n),
        "posting_date": "2021-05-04T12:31:18-0500",
        "url": "https://example.invalid",
        "title": "2015 Toyota Camry",
        "VIN": pd.NA,
        "address_country": "US",
        "odometer_broken": 0,
        "odometer_rolled_over": 0,
        "seller_type": rng.choice(["dealer", "owner", None], n),
    })
    # Lỗi điển hình: giá 0/ảo, năm lạ, odometer khuyết, id trùng.
    df.loc[:9, "price"] = 0
    df.loc[10:14, "price"] = 1_234_567_890
    df.loc[15:19, "year"] = 1900
    df.loc[20:29, "odometer"] = np.nan
    df.loc[30, "id"] = df.loc[31, "id"]
    return df


def test_m1_pipeline_passes_handoff_validation(tmp_path):
    raw_csv = tmp_path / "vehicles.csv"
    _fake_raw().to_csv(raw_csv, index=False)
    out, store = tmp_path / "clean.parquet", tmp_path / "store.joblib"

    assert main(["--raw", str(raw_csv), "--out", str(out), "--store", str(store),
                 "--log", str(tmp_path / "log.csv"),
                 "--vin-out", str(tmp_path / "vin.parquet"),
                 "--vin-report", str(tmp_path / "vin_report.csv"),
                 "--exp0-raw-out", str(tmp_path / "exp0.csv")]) == 0
    # Không được ghi đè file thật trong data/processed (lỗi 26/11).
    assert (tmp_path / "vin.parquet").is_file()

    # CSV mỏng cho Exp0: đúng 3 cột, đủ mọi dòng gốc, TV3 ghép được theo listing_id.
    thin = pd.read_csv(tmp_path / "exp0.csv")
    assert list(thin.columns) == ["id", "year", "odometer"] and thin["id"].is_unique
    assert len(thin) == _fake_raw()["id"].nunique()
    ids = pd.read_parquet(out)["listing_id"]
    exp0 = read_raw_exp0_features(tmp_path / "exp0.csv", ids)
    assert exp0 is not None and set(exp0.index) == set(ids)

    report = validate_handoff_dataset(out, store)
    failed = [f"{c.name}: {c.detail}" for c in report.checks if not c.passed]
    assert report.passed, failed


def test_m1_cleaning_rules(tmp_path):
    raw_csv = tmp_path / "vehicles.csv"
    _fake_raw().to_csv(raw_csv, index=False)
    result = build_clean_dataset(load_raw(raw_csv))
    data = result.data

    assert data["price"].between(500, 150_000).all()
    assert data["year"].ge(1950).all()
    assert data["listing_id"].is_unique
    assert set(data["manufacturer_clean"]) <= {"ford", "chevrolet", "toyota", "volkswagen", "unknown"}
    assert "mint" not in set(data["condition_clean"])
    assert result.store.formula_count >= 3
    assert len(result.log) > 0 and result.log.to_dataframe()["reason"].str.len().gt(0).all()


def _manifest_from(result) -> pd.DataFrame:
    """Đóng vai TV3: quyết định gộp tin từ danh sách VIN rồi khóa manifest."""
    decisions = resolve_vin_reposts(result.vin_candidates)
    return make_split_manifest(decisions[decisions["keep_for_abt"]])


def _two_pass(raw_csv):
    first = build_clean_dataset(load_raw(raw_csv))
    manifest = _manifest_from(first)
    return first, manifest, build_clean_dataset(load_raw(raw_csv), split_manifest=manifest)


def test_m1_new_cleaning_rules(tmp_path):
    raw = _fake_raw()
    ids = raw["id"]
    # Hãng thiếu → cứu từ title, kể cả hãng ngoài 42 hãng và hãng 2 từ.
    raw.loc[100, ["manufacturer", "title"]] = [pd.NA, "2019 Maserati Ghibli S"]
    raw.loc[101, ["manufacturer", "title"]] = [pd.NA, "2016 Land Rover Range Rover"]
    # model rỗng: model ngẫu nhiên kiểu 'camry' sẽ suy ra toyota (nhóm 4), không phải điều cần thử.
    raw.loc[102, ["manufacturer", "title", "model"]] = [pd.NA, "Smart key remote for sale", pd.NA]
    # Đồng hồ hỏng, tin Canada.
    raw.loc[110, "odometer_broken"] = 1
    raw.loc[111, "odometer_rolled_over"] = 1
    raw.loc[112, "address_country"] = "CA"
    # Cùng VIN, tin 121 mới hơn → giữ 121, bỏ 120.
    vin = "1M8GDM9AXKP042788"  # VIN mẫu công khai (qua chữ số kiểm tra), không có trong dữ liệu
    raw.loc[[120, 121], "VIN"] = vin
    raw.loc[120, "posting_date"] = "2021-05-01T10:00:00-0500"
    raw.loc[121, "posting_date"] = "2021-05-09T10:00:00-0500"
    for r in (100, 101, 102, 110, 111, 112, 120, 121):
        raw.loc[r, ["price", "year", "odometer"]] = [15_000, 2015, 50_000]
    raw_csv = tmp_path / "vehicles.csv"
    raw.to_csv(raw_csv, index=False)

    first, _, second = _two_pass(raw_csv)
    data = second.data.set_index("listing_id")
    assert data.loc[ids[100], "manufacturer_clean"] == "maserati"
    assert data.loc[ids[101], "manufacturer_clean"] == "land rover"
    assert data.loc[ids[102], "manufacturer_clean"] == "unknown"
    assert not {ids[110], ids[111], ids[112], ids[120]} & set(data.index)
    assert ids[121] in data.index

    # Lượt 1 (chưa có manifest) → giữ cả hai tin trùng VIN, xuất VIN cho TV3.
    assert {ids[120], ids[121]} <= set(first.data["listing_id"])
    assert list(first.vin_candidates.columns) == ["listing_id", "VIN", "posting_date"]
    assert first.vin_report is None


def test_dedup_vin_keeps_valid_older_listing_when_newest_has_no_price(tmp_path):
    raw = _fake_raw()
    ids = raw["id"]
    raw.loc[[200, 201], "VIN"] = "1HGCM82633A004352"  # VIN mẫu công khai
    raw.loc[[200, 201], ["year", "odometer"]] = [2015, 50_000]
    raw.loc[200, ["posting_date", "price"]] = ["2021-05-01T10:00:00-0500", 15_000]
    raw.loc[201, ["posting_date", "price"]] = ["2021-05-09T10:00:00-0500", 0]  # "gọi để biết giá"
    raw_csv = tmp_path / "vehicles.csv"
    raw.to_csv(raw_csv, index=False)
    # Danh sách VIN xuất SAU lọc giá → tin giá 0 không vào manifest, tin cũ hợp lệ được giữ.
    kept = set(_two_pass(raw_csv)[2].data["listing_id"])
    assert ids[200] in kept and ids[201] not in kept


def test_manifest_sets_split_and_vin_report(tmp_path):
    raw = _fake_raw()
    raw.loc[[300, 301, 302], "VIN"] = "1HGCM82633A004352"
    raw.loc[300, "posting_date"] = "2021-05-01T10:00:00-0500"
    raw.loc[301, "posting_date"] = "2021-05-02T10:00:00-0500"
    raw.loc[302, "posting_date"] = "2021-05-03T10:00:00-0500"
    raw.loc[[300, 301, 302], "seller_type"] = "dealer"
    for r in (300, 301, 302):
        raw.loc[r, ["price", "year", "odometer"]] = [15_000, 2015, 50_000]
    raw_csv = tmp_path / "vehicles.csv"
    raw.to_csv(raw_csv, index=False)
    first, manifest, second = _two_pass(raw_csv)

    data = second.data.set_index("listing_id")
    assert set(data.index) == set(manifest["listing_id"])
    assert len(first.data) - len(second.data) == 2
    expected = manifest.set_index("listing_id").loc[data.index, "split_set"]
    assert (data["split_set"] == expected).all()

    report = second.vin_report.set_index("seller_type")
    assert report.loc["dealer", "Bị gộp"] == 2 and report.loc["Tổng", "Bị gộp"] == 2
    assert report.loc["Tổng", "Số dòng sau"] == len(second.data)
    assert report.loc["Tổng", "Năm trung vị sau"] == second.data["year"].median()
    assert report.loc["Tổng", "Odometer trung vị trước"] == first.data["odometer"].median()


def test_stale_manifest_is_rejected(tmp_path):
    raw_csv = tmp_path / "vehicles.csv"
    _fake_raw().to_csv(raw_csv, index=False)
    manifest = _manifest_from(build_clean_dataset(load_raw(raw_csv)))
    stale = pd.concat([manifest, manifest.tail(1).assign(listing_id=1)], ignore_index=True)
    with pytest.raises(ValueError, match="manifest cũ"):
        build_clean_dataset(load_raw(raw_csv), split_manifest=stale)


def test_price_iqr_flags_outliers_without_dropping_rows(tmp_path):
    raw = _fake_raw(1_500, seed=1)
    raw["manufacturer"] = "ford"
    raw["price"] = np.random.default_rng(1).integers(10_000, 20_000, len(raw))
    raw.loc[:4, "price"] = 140_000   # trong miền tầng 1 nhưng bất thường với hãng
    raw_csv = tmp_path / "vehicles.csv"
    raw.to_csv(raw_csv, index=False)
    data = build_clean_dataset(load_raw(raw_csv)).data.set_index("listing_id")
    # TV3 chốt: chỉ gắn cờ, không xóa dòng.
    assert set(raw.loc[:4, "id"]) <= set(data.index)
    assert data.loc[raw.loc[:4, "id"], "price_outlier_iqr"].all()
    assert data["price_outlier_iqr"].mean() < 0.05


def test_iqr_bounds_learned_on_train_only(tmp_path):
    """Đổi giá của dòng val/test không được làm đổi cờ của dòng train."""
    raw = _fake_raw(1_500, seed=2)
    raw["manufacturer"] = "ford"
    raw_csv = tmp_path / "vehicles.csv"
    raw.to_csv(raw_csv, index=False)
    base = build_clean_dataset(load_raw(raw_csv)).data.set_index("listing_id")
    holdout = base.index[base["split_set"].ne("train")]
    raw.loc[raw["id"].isin(holdout), "price"] = 149_000
    raw.to_csv(raw_csv, index=False)
    again = build_clean_dataset(load_raw(raw_csv)).data.set_index("listing_id")
    train = base.index[base["split_set"].eq("train")]
    assert again.loc[train, "price_outlier_iqr"].equals(base.loc[train, "price_outlier_iqr"])


def test_condition_missing_and_manufacturer_source(tmp_path):
    raw = _fake_raw()
    ids = raw["id"]
    raw.loc[200, "condition"] = pd.NA          # thiếu thật
    raw.loc[201, "condition"] = "mint"         # nhãn lạ → unknown nhưng KHÔNG thiếu
    raw.loc[202, ["manufacturer", "title"]] = [pd.NA, "2019 Maserati Ghibli S"]
    raw.loc[203, ["manufacturer", "title"]] = ["ford", "2015 Toyota Camry"]     # mâu thuẫn
    raw.loc[204, ["manufacturer", "title"]] = ["rover", "2016 Land Rover LR4"]  # alias, không mâu thuẫn
    raw.loc[205, ["manufacturer", "title", "model"]] = [pd.NA, "Smart key remote", pd.NA]
    raw.loc[206, ["manufacturer", "title"]] = ["ram", "2008 Dodge Ram 1500"]  # cùng gia đình hãng
    # Hãng xe tải thương mại: từ title có năm, hoặc từ đầu cột model khi title không có năm.
    raw.loc[207, ["manufacturer", "title"]] = [pd.NA, "2018 Peterbilt 579 sleeper"]
    raw.loc[208, ["manufacturer", "title", "model"]] = [pd.NA, "Clean daycab, call now",
                                                         "*freightliner* cascadia"]
    for r in range(200, 209):
        raw.loc[r, ["price", "year", "odometer"]] = [15_000, 2015, 50_000]
    raw_csv = tmp_path / "vehicles.csv"
    raw.to_csv(raw_csv, index=False)
    data = build_clean_dataset(load_raw(raw_csv)).data.set_index("listing_id")

    assert data.loc[ids[200], "condition_missing"]
    assert data.loc[ids[201], ["condition_missing", "condition_clean"]].tolist() == [False, "unknown"]
    assert data.loc[ids[202], "manufacturer_source"] == "title"
    assert data.loc[ids[203], ["manufacturer_source", "manufacturer_title_conflict"]].tolist() == ["original", True]
    assert not data.loc[ids[204], "manufacturer_title_conflict"]
    assert not data.loc[ids[206], "manufacturer_title_conflict"]
    assert data.loc[ids[205], "manufacturer_source"] == "none"
    assert data.loc[ids[207], ["manufacturer_clean", "manufacturer_source"]].tolist() == ["peterbilt", "title"]
    assert data.loc[ids[208], ["manufacturer_clean", "manufacturer_source"]].tolist() == ["freightliner", "model"]
    assert set(data["manufacturer_source"]) <= {"original", "title", "model", "model_name", "title_no_year",
                                                "none"}


def test_fake_listings_are_dropped_before_vin_export(tmp_path):
    raw = _fake_raw()
    ids = raw["id"]
    for r in range(300, 305):
        raw.loc[r, ["price", "year", "odometer", "model"]] = [15_000, 2015, 50_000, "camry"]
    raw.loc[300, "price"] = 123_456                      # giá giữ chỗ
    raw.loc[301, ["price", "odometer"]] = [48_900, 48_900]  # price == odometer
    raw.loc[302, "model"] = "All Makes and Models"        # quảng cáo chung
    raw.loc[303, "model"] = "cars for sale"
    raw_csv = tmp_path / "vehicles.csv"
    raw.to_csv(raw_csv, index=False)
    result = build_clean_dataset(load_raw(raw_csv))

    kept = set(result.data["listing_id"])
    assert not kept & set(ids[300:304]) and ids[304] in kept
    # Lọc trước bước VIN → tin rác không vào danh sách gửi TV3.
    assert not set(result.vin_candidates["listing_id"]) & set(ids[300:304])
    steps = set(result.log.to_dataframe()["action"])
    assert {"Lọc giá giữ chỗ 123456", "Lọc price == odometer", "Lọc tin quảng cáo chung (model rác)"} <= steps


# (manufacturer, title, model) cho các ca TV3 chốt 28/11.
BRAND_CASES: dict[int, tuple[object, str, object]] = {
    400: (pd.NA, "2019 BrightDrop Zevo 600", pd.NA),              # nhóm 1: hãng thương mại
    401: (pd.NA, "1974 Triumph TR6", pd.NA),                      # nhóm 3: hãng cổ
    402: (pd.NA, "2012 Volkswagon Jetta", pd.NA),                 # nhóm 2: lỗi chính tả
    403: (pd.NA, "Clean truck for sale", "86 chevorlet c10"),     # lỗi chính tả ở model có năm
    404: (pd.NA, "2006 Corvette Z06", pd.NA),                     # nhóm 4: tên model ở title
    405: (pd.NA, "Great truck", "f-150 xlt"),                     # nhóm 4: tên model ở model
    406: (pd.NA, "2016 Sprinter 2500", "sprinter 2500"),          # tên dùng chung → unknown
    407: (pd.NA, "2019 Keystone Springdale RV", "keystone springdale"),        # nhóm 5: RV
    408: (pd.NA, "2011 F150 4x4 trade for motorhome", "f150"),    # 'trade for' không tính
    409: (pd.NA, "1987 Charger bass boat", "charger bass boat"),  # hãng chỉ suy từ model → vẫn xét
    410: ("ford", "2015 Ford F-250 with camper shell", "f-250"),  # hãng rõ → không đụng tới
    411: (pd.NA, "Yamaha golf cart", "yamaha drive2"),            # nhóm 5: xe golf
    412: (pd.NA, "Mercedes Benz Sprinter 2004", "sprinter"),      # title không năm (TV3 01/12)
    413: (pd.NA, "Ford E350 motorhome", pd.NA),                   # title không năm nhưng là RV → vẫn loại
    414: (pd.NA, "Smart car runs great", pd.NA),                  # tên mơ hồ ('smart key') → không cứu
}


def test_brand_groups_model_name_and_non_car_filter(tmp_path):
    raw = _fake_raw()
    ids = raw["id"]
    for r, values in BRAND_CASES.items():
        raw.loc[r, ["manufacturer", "title", "model"]] = list(values)
        raw.loc[r, ["price", "year", "odometer"]] = [15_000, 2015, 50_000]
    raw_csv = tmp_path / "vehicles.csv"
    raw.to_csv(raw_csv, index=False)
    result = build_clean_dataset(load_raw(raw_csv))
    data = result.data.set_index("listing_id")
    got = lambda r: data.loc[ids[r], ["manufacturer_clean", "manufacturer_source"]].tolist()

    assert got(400) == ["brightdrop", "title"]
    assert got(401) == ["triumph", "title"]
    assert got(402) == ["volkswagen", "title"]
    assert got(403) == ["chevrolet", "model"]
    assert got(404) == ["chevrolet", "model_name"]
    assert got(405) == ["ford", "model_name"]
    assert got(406) == ["unknown", "none"]
    assert got(408) == ["ford", "model_name"]
    assert got(410) == ["ford", "original"]
    assert got(412) == ["mercedes-benz", "title_no_year"]
    assert got(414) == ["unknown", "none"]
    dropped = {ids[r] for r in (407, 409, 411, 413)}
    assert not dropped & set(data.index)
    # Lọc trước bước VIN → xe không phải ô tô không vào danh sách gửi TV3.
    assert not dropped & set(result.vin_candidates["listing_id"])
    assert "Loại ngoài phạm vi định giá ô tô" in set(result.log.to_dataframe()["action"])


def test_model_name_table_is_one_to_one():
    from src.data.missing_handler import _MODEL_NAMES, MODEL_NAME_BRANDS
    assert sum(map(len, _MODEL_NAMES.values())) == len(MODEL_NAME_BRANDS)  # không tên nào thuộc 2 hãng
    assert not {"sprinter", "1500", "2500", "e350", "e 350", "ranger", "sierra"} & set(MODEL_NAME_BRANDS)


def test_formula_latex_has_no_control_characters():
    for meta, _ in FEATURES:
        assert meta.expression_latex.isprintable(), meta.formula_id


def test_contract_11_extra_columns(tmp_path):
    """DATA_CONTRACT 1.1: cờ boolean không rỗng, seller_type private/dealer/unknown."""
    raw = _fake_raw()
    raw.loc[300, ["cylinders", "fuel"]] = [pd.NA, "electric"]   # điện → 0, không tính khuyết
    raw.loc[301, ["cylinders", "fuel"]] = ["other", "gas"]      # không tách được số → khuyết
    for r in (300, 301):
        raw.loc[r, ["price", "year", "odometer"]] = [15_000, 2015, 50_000]
    raw_csv = tmp_path / "vehicles.csv"
    raw.to_csv(raw_csv, index=False)
    data = build_clean_dataset(load_raw(raw_csv)).data.set_index("listing_id")
    for flag in ("condition_missing", "cylinders_was_missing", "manufacturer_title_conflict",
                 "price_outlier_iqr"):
        assert data[flag].dtype == bool and data[flag].notna().all(), flag
    assert set(data["seller_type"]) <= {"private", "dealer", "unknown"}
    assert "owner" not in set(data["seller_type"]) and "private" in set(data["seller_type"])
    ids = raw["id"]
    assert data.loc[ids[300], ["cylinders_num", "cylinders_was_missing"]].tolist() == [0.0, False]
    assert data.loc[ids[301], "cylinders_was_missing"]
    assert data["cylinders_num"].notna().all()
    assert (data["car_age_squared"] == data["car_age"].astype(float) ** 2).all()


def test_raw_profile_has_decision_columns(tmp_path):
    raw_csv = tmp_path / "vehicles.csv"
    _fake_raw(50).to_csv(raw_csv, index=False)
    raw = _fake_raw(50)
    raw["description"] = "CALL OR TEXT: (555) 555-0142"  # số hư cấu (dải 555-01xx)
    raw.to_csv(raw_csv, index=False)
    profile = profile_raw(load_raw(raw_csv, usecols=None)).set_index("column")
    assert {"keep_drop", "reason", "missing_pct"} <= set(profile.columns)
    assert set(PIPELINE_COLUMNS) <= set(profile.index)
    # Sheet 01 lên Git → không được lộ SĐT/URL/VIN trong cột ví dụ.
    assert "555-0142" not in profile.loc["description", "example_values"]
    assert "example.invalid" not in profile.loc["url", "example_values"]


def test_log_chain_has_no_hidden_steps_and_every_step_has_basis(tmp_path):
    """M1-12: mỗi xử lý có hành động, cơ sở, tác động; không bước nào làm đổi dòng/cột mà không ghi log."""
    from src.data.workbook_notes import NO_BASIS, readable_log

    raw_csv = tmp_path / "vehicles.csv"
    _fake_raw().to_csv(raw_csv, index=False)
    first, _, second = _two_pass(raw_csv)
    for result in (first, second):
        log = result.log.to_dataframe()
        # Dòng/cột trước của bước sau = dòng/cột sau của bước trước.
        assert (log["rows_before"].iloc[1:].to_numpy() == log["rows_after"].iloc[:-1].to_numpy()).all()
        assert (log["cols_before"].iloc[1:].to_numpy() == log["cols_after"].iloc[:-1].to_numpy()).all()
        assert log["rows_after"].iloc[-1] == len(result.data)
        assert log["cols_after"].iloc[-1] == result.data.shape[1]
        assert log["action"].str.startswith("Tạo đặc trưng").sum() == len(FEATURES)
        assert log["action"].str.contains("Gộp tin đăng lại").any() == (result is second)
        nice = readable_log(log)
        assert not nice["Căn cứ"].eq(NO_BASIS).any(), nice.loc[nice["Căn cứ"].eq(NO_BASIS), "Hành động"].tolist()
        assert nice["Tác động"].str.len().gt(0).all() and log["reason"].str.len().gt(0).all()
