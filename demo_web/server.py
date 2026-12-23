"""DS111 Demo Web Server — Real V1.0 Exp5 Live Valuation & Interactive EDA Server.

Uses only Python stdlib ThreadingHTTPServer + existing project .venv (lightgbm,
sklearn, pandas, joblib). Serves:
  GET  /                    -> static/index.html
  GET  /static/<file>       -> static assets
  GET  /api/health          -> readiness check
  GET  /api/bootstrap       -> form options, curated real test samples, analytics JSON
  GET  /api/random-test     -> random real unseen vehicle from V1.0 test split
  POST /api/predict         -> real Exp5_LightGBM_Huber_Reg + Exp5_Ridge_WearAdjHier
                               live prediction + internal Exp5 feature breakdown +
                               peer market context + real-model age & odometer sensitivity
"""

from __future__ import annotations

import argparse
import json
import mimetypes
import random
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

import joblib
import numpy as np
import pandas as pd

DEMO_DIR = Path(__file__).resolve().parent
REPO = DEMO_DIR.parent if (DEMO_DIR.parent / "src").is_dir() else DEMO_DIR.parent / "Data-Analysis_DS111"
WORKSPACE = REPO.parent
STATIC_DIR = DEMO_DIR / "static"
ARTIFACTS_DIR = DEMO_DIR / "artifacts"

sys.path.insert(0, str(REPO))

from src.models.domain_features import DOMAIN_TOKEN_FEATURES, add_domain_depreciation_features
from src.models.metrics import inverse_log_transform_binned

TOKEN_LABELS: dict[str, str] = {
    "tok_heavy_duty": "Tải nặng (HD/2500/3500)",
    "tok_performance": "Bản thể thao (AMG/GT/SRT/Raptor)",
    "tok_luxury_trim": "Bản cao cấp (Limited/Denali/Platinum)",
    "tok_commercial_van": "Xe thương mại (Sprinter/Transit)",
    "tok_awd_4wd": "Dẫn động 4WD/AWD trong tên",
    "tok_hybrid_ev": "Hybrid / Xe điện",
}


def _year_to_era(year: int) -> str:
    if year < 2000:
        return "Classic"
    if year <= 2010:
        return "Old"
    if year <= 2016:
        return "Mid"
    return "Modern"


def _band_for_price(price: float) -> str:
    if price <= 1500:
        return "≤1.5k"
    if price <= 3000:
        return "1.5k–3k"
    if price <= 5000:
        return "3k–5k"
    if price <= 10000:
        return "5k–10k"
    if price <= 25000:
        return "10k–25k"
    if price <= 50000:
        return "25k–50k"
    return ">50k"


class ValuationEngine:
    """Thread-safe wrapper around the verified V1.0 Exp5 model bundle."""

    def __init__(self, bundle_path: Path, analytics_path: Path) -> None:
        if not bundle_path.is_file():
            raise FileNotFoundError(
                f"Không tìm thấy gói mô hình {bundle_path}. Hãy chạy build_demo_artifacts.py trước."
            )
        self.bundle = joblib.load(bundle_path)
        self.analytics = json.loads(analytics_path.read_text(encoding="utf-8"))
        self.lgbm_pipe = self.bundle["lgbm_pipeline"]
        self.lgbm_smear = self.bundle["lgbm_binned_smearing"]
        self.lgbm_cols = self.bundle["lgbm_features"]
        self.ridge_pipe = self.bundle["ridge_pipeline"]
        self.ridge_smear = self.bundle["ridge_binned_smearing"]
        self.ridge_cols = self.bundle["ridge_features"]
        self.band_mdape = self.bundle["band_mdape"]
        self.peer_stats = self.bundle["peer_stats"]
        self.test_pool = self.bundle["test_pool"]

    def _build_frame(self, rows: list[dict]) -> pd.DataFrame:
        records = []
        for raw in rows:
            year = int(np.clip(int(raw.get("year", 2018)), 1950, 2027))
            odo = float(np.clip(float(raw.get("odometer", 65000)), 0.0, 500000.0))
            age = max(2026 - year, 0)
            cyl_raw = raw.get("cylinders_num")
            if cyl_raw in (None, "", "unknown"):
                cyl_missing = True
                cyl_val = 6.0  # will be masked & re-imputed by CylinderModeImputer
            else:
                cyl_missing = False
                cyl_val = float(np.clip(float(cyl_raw), 0.0, 16.0))

            mfr = str(raw.get("manufacturer_clean", "toyota")).strip().lower() or "unknown"
            model = str(raw.get("model_clean", "camry")).strip().lower() or "unknown"
            cond = str(raw.get("condition_clean", "good")).strip().lower() or "unknown"
            title = str(raw.get("title_status_clean", "clean")).strip().lower() or "unknown"
            fuel = str(raw.get("fuel", "gas")).strip().lower() or "unknown"
            trans = str(raw.get("transmission", "automatic")).strip().lower() or "unknown"
            drive = str(raw.get("drive", "fwd")).strip().lower() or "unknown"
            body = str(raw.get("type", "sedan")).strip().lower() or "unknown"
            state = str(raw.get("state", "ca")).strip().lower() or "unknown"
            region = str(raw.get("region", "los angeles")).strip().lower() or "unknown"
            seller = str(raw.get("seller_type", "dealer")).strip().lower()
            if seller not in ("dealer", "private"):
                seller = "dealer"

            records.append(
                {
                    "listing_id": 1,
                    "price": 10000.0,
                    "log_price": float(np.log(10000.0)),
                    "year": np.int32(year),
                    "posting_year": np.int32(2026),
                    "car_age": np.int32(age),
                    "odometer": float(odo),
                    "log_odometer": float(np.log1p(odo)),
                    "miles_per_year": float(odo / max(age, 1)),
                    "manufacturer_clean": mfr,
                    "model_clean": model,
                    "condition_clean": cond,
                    "title_status_clean": title,
                    "cylinders_num": float(cyl_val),
                    "cylinders_was_missing": bool(cyl_missing),
                    "fuel": fuel,
                    "transmission": trans,
                    "drive": drive,
                    "type": body,
                    "state": state,
                    "region": region,
                    "year_era": _year_to_era(year),
                    "seller_type": seller,
                    "split_set": "test",
                }
            )
        frame = pd.DataFrame(records)
        str_cols = (
            "manufacturer_clean",
            "model_clean",
            "condition_clean",
            "title_status_clean",
            "fuel",
            "transmission",
            "drive",
            "type",
            "state",
            "region",
            "year_era",
            "seller_type",
            "split_set",
        )
        for col in str_cols:
            frame[col] = frame[col].astype("string")
        frame["cylinders_was_missing"] = frame["cylinders_was_missing"].astype(bool)
        return add_domain_depreciation_features(frame)

    def _predict_batch_lgbm(self, frame: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
        X = frame.loc[:, self.lgbm_cols]
        log_pred = self.lgbm_pipe.predict(X)
        usd_pred = inverse_log_transform_binned(log_pred, self.lgbm_smear)
        return log_pred, usd_pred

    def _hierarchy_tier(self, row: pd.Series) -> dict:
        """Inspect exact matched tier inside the fitted 5-level WearAdjustedHierarchicalEncoder."""
        enc = self.lgbm_pipe["domain_encode"]
        st = enc.state_
        mfr = str(row["manufacturer_clean"])
        body = str(row["type"])
        stem1 = str(row["model_stem"])
        stem2 = str(row["model_stem2"])
        model = str(row["model_clean"])

        checks = [
            (5, "Hãng | Tên đầy đủ", f"{mfr}|{model}", st["mm"]),
            (4, "Hãng | Gốc 2 từ", f"{mfr}|{stem2}", st["ms2"]),
            (3, "Hãng | Gốc 1 từ", f"{mfr}|{stem1}", st["ms"]),
            (2, "Hãng | Kiểu dáng", f"{mfr}|{body}", st["mt"]),
            (1, "Hãng sản xuất", mfr, st["make"]),
        ]
        matched_level = 0
        matched_label = "Toàn thị trường (mặc định)"
        matched_key = "global"
        for lvl, label, key, mapping in checks:
            if key in mapping:
                matched_level = lvl
                matched_label = label
                matched_key = key
                break
        stem_count = int(st.get("stem_counts", {}).get(f"{mfr}|{stem1}", 0))
        return {
            "level": matched_level,
            "label": matched_label,
            "key": matched_key,
            "train_stem_count": stem_count,
            "is_backoff": matched_level < 5,
        }

    def predict_full(self, payload: dict) -> dict:
        frame = self._build_frame([payload])
        row = frame.iloc[0]

        log_lgbm, usd_lgbm_arr = self._predict_batch_lgbm(frame)
        usd_lgbm = float(usd_lgbm_arr[0])

        X_ridge = frame.loc[:, self.ridge_cols]
        log_ridge = self.ridge_pipe.predict(X_ridge)
        usd_ridge = float(inverse_log_transform_binned(log_ridge, self.ridge_smear)[0])

        # Extract real internal Exp5 features from fitted encoder
        X_enc_in = self.lgbm_pipe["cylinders_mode"].transform(frame.loc[:, self.lgbm_cols])
        encoded_df = self.lgbm_pipe["domain_encode"].transform(X_enc_in)
        enc_row = encoded_df.iloc[0]

        # Duan bin lookup (matches inverse_log_transform_binned exactly: interior edges -> no -1 offset)
        if self.lgbm_smear.edges:
            edges = np.asarray(self.lgbm_smear.edges, dtype=np.float64)
            bin_idx = int(np.clip(np.searchsorted(edges, float(log_lgbm[0]), side="right"), 0, len(self.lgbm_smear.factors) - 1))
        else:
            bin_idx = 0
        duan_factor = float(self.lgbm_smear.factors[bin_idx])

        # Calibrated confidence range based on real V1.0 test MdAPE for the predicted band
        band = _band_for_price(usd_lgbm)
        # Cap display band uncertainty at 25% for ≤1.5k (where actual test APE was distorted by lease traps)
        band_mdape_val = float(self.band_mdape.get(band, 16.03))
        spread_pct = min(band_mdape_val, 25.0) / 100.0
        low_usd = max(500.0, usd_lgbm * (1.0 - spread_pct))
        high_usd = usd_lgbm * (1.0 + spread_pct)

        # Triggered version flags
        flags = [TOKEN_LABELS[col] for col in DOMAIN_TOKEN_FEATURES if float(row[col]) > 0.5]

        # Peer stats from V1.0 ABT
        peer_key = f"{row['manufacturer_clean']}|{row['model_stem']}"
        peer = self.peer_stats.get(peer_key)

        # Optional comparison if testing a real unseen V1.0 test listing
        actual = payload.get("actual_price_usd")
        actual_cmp = None
        if actual not in (None, ""):
            act_val = float(actual)
            if act_val > 0:
                diff = usd_lgbm - act_val
                ape = abs(diff) / act_val * 100.0
                actual_cmp = {
                    "actual_usd": round(act_val, 0),
                    "diff_usd": round(diff, 0),
                    "ape_pct": round(ape, 1),
                    "is_lease_trap": bool(act_val <= 1500 and usd_lgbm >= 10000 and int(row["year"]) >= 2022),
                }

        # Live sensitivity curves evaluated by the REAL Exp5 LightGBM model!
        age_grid = [1, 3, 5, 7, 10, 12, 15, 18, 22, 26, 30, 35]
        age_rows = []
        for a in age_grid:
            r = dict(payload)
            r["year"] = max(1950, 2026 - a)
            age_rows.append(r)
        age_frame = self._build_frame(age_rows)
        _, age_preds = self._predict_batch_lgbm(age_frame)

        odo_grid = [10000, 25000, 50000, 75000, 100000, 125000, 150000, 180000, 220000, 260000]
        odo_rows = []
        for o in odo_grid:
            r = dict(payload)
            r["odometer"] = o
            odo_rows.append(r)
        odo_frame = self._build_frame(odo_rows)
        _, odo_preds = self._predict_batch_lgbm(odo_frame)

        stem_premium_pct = float((np.exp(float(enc_row["wear_adj_model_premium"])) - 1.0) * 100.0)
        region_premium_pct = float((np.exp(float(enc_row["wear_adj_region_premium"])) - 1.0) * 100.0)

        return {
            "predicted_usd": round(usd_lgbm, 0),
            "ridge_usd": round(usd_ridge, 0),
            "range_low_usd": round(low_usd, 0),
            "range_high_usd": round(high_usd, 0),
            "price_band": band,
            "band_mdape_pct": round(band_mdape_val, 1),
            "imputed_cylinders": round(float(X_enc_in.iloc[0]["cylinders_num"]), 1),
            "cylinders_was_imputed": bool(row["cylinders_was_missing"]),
            "car_age": int(row["car_age"]),
            "year_era": str(row["year_era"]),
            "miles_per_year": round(float(row["miles_per_year"]), 0),
            "anatomy": {
                "model_stem": str(row["model_stem"]),
                "model_stem2": str(row["model_stem2"]),
                "hierarchy": self._hierarchy_tier(row),
                "triggered_flags": flags,
                "intrinsic_premium_pct": round(stem_premium_pct, 1),
                "region_premium_pct": round(region_premium_pct, 1),
                "rel_odometer_by_age": round(float(enc_row["rel_odometer_by_age"]), 0),
                "duan_bin": bin_idx + 1,
                "duan_factor": round(duan_factor, 4),
            },
            "peer": peer,
            "actual_comparison": actual_cmp,
            "sensitivity": {
                "by_age": {"ages": age_grid, "prices": [round(float(x), 0) for x in age_preds]},
                "by_odometer": {"odometers": odo_grid, "prices": [round(float(x), 0) for x in odo_preds]},
            },
        }


def make_handler(engine: ValuationEngine):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):
            # Concise server logging
            sys.stdout.write(f"[http] {self.address_string()} - {fmt % args}\n")
            sys.stdout.flush()

        def _send_json(self, data: dict, status: int = 200) -> None:
            raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(raw)

        def _send_file(self, path: Path) -> None:
            if not path.is_file():
                self.send_error(HTTPStatus.NOT_FOUND, "Not found")
                return
            mime, _ = mimetypes.guess_type(str(path))
            if path.suffix == ".html":
                mime = "text/html; charset=utf-8"
            elif path.suffix == ".css":
                mime = "text/css; charset=utf-8"
            elif path.suffix == ".js":
                mime = "application/javascript; charset=utf-8"
            elif path.suffix == ".svg":
                mime = "image/svg+xml"
            elif path.suffix == ".webp":
                mime = "image/webp"
            data = path.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", mime or "application/octet-stream")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            path = parsed.path
            if path == "/" or path == "/index.html":
                self._send_file(STATIC_DIR / "index.html")
                return
            if path == "/favicon.ico":
                self.send_response(HTTPStatus.NO_CONTENT)
                self.end_headers()
                return
            if path.startswith("/static/"):
                rel = path[len("/static/"):]
                target = (STATIC_DIR / rel).resolve()
                if not str(target).startswith(str(STATIC_DIR.resolve())):
                    self.send_error(HTTPStatus.FORBIDDEN, "Forbidden")
                    return
                self._send_file(target)
                return
            if path == "/api/health":
                self._send_json({"status": "ok", "model": "Exp5_LightGBM_Huber_Reg", "version": "v1.0"})
                return
            if path == "/api/bootstrap":
                self._send_json(
                    {
                        "options": engine.bundle["options"],
                        "curated_samples": engine.bundle["curated_samples"],
                        "analytics": engine.analytics,
                    }
                )
                return
            if path == "/api/random-test":
                sample = random.choice(engine.test_pool)
                self._send_json(sample)
                return
            self.send_error(HTTPStatus.NOT_FOUND, "Not found")

        def do_POST(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path != "/api/predict":
                self.send_error(HTTPStatus.NOT_FOUND, "Not found")
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if length <= 0 or length > 65536:
                    self._send_json({"error": "Dữ liệu gửi lên không hợp lệ."}, status=400)
                    return
                body = self.rfile.read(length)
                payload = json.loads(body.decode("utf-8"))
                result = engine.predict_full(payload)
                self._send_json(result)
            except Exception as exc:
                self._send_json({"error": f"Không thể định giá với đầu vào hiện tại: {exc}"}, status=400)

    return Handler


def main() -> None:
    parser = argparse.ArgumentParser(description="DS111 Demo Web Server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8050)
    args = parser.parse_args()

    print("Đang nạp mô hình V1.0 (Exp5_LightGBM_Huber_Reg + Exp5_Ridge_WearAdjHier)...")
    engine = ValuationEngine(
        ARTIFACTS_DIR / "exp5_model_bundle.joblib",
        ARTIFACTS_DIR / "analytics_data.json",
    )
    server = ThreadingHTTPServer((args.host, args.port), make_handler(engine))
    print(f"DS111 Demo Web đã sẵn sàng tại http://{args.host}:{args.port}/")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nĐang tắt máy chủ...")
        server.server_close()


if __name__ == "__main__":
    main()
