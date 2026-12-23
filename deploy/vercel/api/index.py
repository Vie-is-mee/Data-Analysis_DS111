"""Vercel serverless entrypoint: POST /api/predict and GET /api/random-test."""

from __future__ import annotations

import ctypes
import sys
from pathlib import Path

VERCEL_DIR = Path(__file__).resolve().parent.parent
RUNTIME = VERCEL_DIR / "_runtime"

if sys.platform == "linux":
    libgomp = RUNTIME / "demo_web" / "lib" / "libgomp.so.1"
    if libgomp.is_file():
        ctypes.CDLL(str(libgomp), mode=ctypes.RTLD_GLOBAL)

sys.path.insert(0, str(RUNTIME))
sys.path.insert(0, str(RUNTIME / "demo_web"))

from server import ARTIFACTS_DIR, ValuationEngine, make_handler  # noqa: E402

_Base = make_handler(
    ValuationEngine(
        ARTIFACTS_DIR / "exp5_model_bundle.joblib",
        ARTIFACTS_DIR / "analytics_data.json",
    )
)


class handler(_Base):
    def do_GET(self):
        self.path = "/api/random-test"
        super().do_GET()

    def do_POST(self):
        self.path = "/api/predict"
        super().do_POST()
