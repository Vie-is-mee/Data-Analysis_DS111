"""DS111 · Nạp checkpoint Exp5_LightGBM_Huber_Reg và dự đoán giá một xe mới.

Ví dụ (chạy từ thư mục demo_web, dùng .venv của Data-Analysis_DS111):

    python -X utf8 predict_new_car.py --manufacturer toyota --model camry --year 2017 --odometer 81000
    python -X utf8 predict_new_car.py --json "{\"manufacturer_clean\":\"ford\",\"model_clean\":\"f-150\",\"year\":2018,\"odometer\":60000}"

Dùng trong code khác:

    from predict_new_car import load_engine, predict
    engine = load_engine()
    print(predict(engine, {"manufacturer_clean": "honda", "model_clean": "civic", "year": 2015, "odometer": 90000})["predicted_usd"])

Checkpoint gồm: pipeline LightGBM (Imputer xi-lanh + mã hóa phân cấp phần dư giá 5 tầng + LightGBM Huber),
bảng Binned Duan Smearing (10 bin) để đổi ln(giá) về USD, pipeline Ridge đối chứng và sai số MdAPE theo 7 phân khúc.
Trường không nhập sẽ dùng mặc định của máy chủ demo (xe tự động, dẫn động cầu trước, xăng, bang CA...).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

DEMO_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(DEMO_DIR))

from server import ARTIFACTS_DIR, ValuationEngine  # noqa: E402  (server.py tự thêm Data-Analysis_DS111 vào sys.path)

FIELDS = [
    "manufacturer_clean", "model_clean", "year", "odometer", "condition_clean", "title_status_clean",
    "cylinders_num", "fuel", "transmission", "drive", "type", "state", "region", "seller_type",
]


def load_engine(bundle: Path | None = None) -> ValuationEngine:
    """Nạp checkpoint đã lưu (không huấn luyện lại)."""
    return ValuationEngine(
        bundle or ARTIFACTS_DIR / "exp5_model_bundle.joblib",
        ARTIFACTS_DIR / "analytics_data.json",
    )


def predict(engine: ValuationEngine, car: dict) -> dict:
    """Trả giá dự đoán (USD), khoảng tham khảo theo phân khúc và đối chiếu Ridge."""
    r = engine.predict_full(car)
    return {
        "predicted_usd": r["predicted_usd"],
        "range_usd": [r["range_low_usd"], r["range_high_usd"]],
        "price_band": r["price_band"],
        "band_mdape_pct": r["band_mdape_pct"],
        "ridge_usd": r["ridge_usd"],
        "car_age": r["car_age"],
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json", help="Toàn bộ xe dưới dạng JSON (khóa như trong FIELDS)")
    ap.add_argument("--manufacturer", default="toyota")
    ap.add_argument("--model", default="camry")
    ap.add_argument("--year", type=int, default=2018)
    ap.add_argument("--odometer", type=float, default=65000)
    ap.add_argument("--condition", default="good")
    ap.add_argument("--state", default="ca")
    ap.add_argument("--seller", default="dealer", choices=["dealer", "private"])
    args = ap.parse_args()

    car = json.loads(args.json) if args.json else {
        "manufacturer_clean": args.manufacturer, "model_clean": args.model, "year": args.year,
        "odometer": args.odometer, "condition_clean": args.condition, "state": args.state,
        "seller_type": args.seller,
    }
    out = predict(load_engine(), car)
    print(json.dumps({"input": car, "output": out}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
