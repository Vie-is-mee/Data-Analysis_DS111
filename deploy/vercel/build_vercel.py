"""Vercel CI/CD build step for DS111 Nhom 29 Demo Web (100% Python stdlib).

Runs inside deploy/vercel/ on every Git push:
  1. Downloads exp5_model_bundle.joblib + libgomp.so.1 from GitHub Release demo-v1.0
  2. Stages minimal runtime modules into _runtime/ so Vercel bundles api/index.py cleanly
  3. Builds static public/ (index.html, static/*, data/bootstrap.json, data/health.json)
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

VERCEL_DIR = Path(__file__).resolve().parent
REPO_ROOT = VERCEL_DIR.parent.parent
DEMO_DIR = REPO_ROOT / "demo_web"
PUBLIC_DIR = VERCEL_DIR / "public"
RUNTIME_DIR = VERCEL_DIR / "_runtime"

sys.path.insert(0, str(DEMO_DIR))
from fetch_artifacts import ensure_artifacts  # noqa: E402


def _copy_tree(src: Path, dst: Path) -> None:
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))


def main() -> None:
    # 1. Fetch verified release binaries (stdlib urllib + hashlib only)
    ensure_artifacts(target="vercel")

    # 2. Stage minimal runtime tree inside deploy/vercel/_runtime/
    if RUNTIME_DIR.exists():
        shutil.rmtree(RUNTIME_DIR)
    (RUNTIME_DIR / "demo_web" / "artifacts").mkdir(parents=True, exist_ok=True)
    (RUNTIME_DIR / "demo_web" / "lib").mkdir(parents=True, exist_ok=True)

    shutil.copy2(DEMO_DIR / "server.py", RUNTIME_DIR / "demo_web" / "server.py")
    shutil.copy2(
        DEMO_DIR / "artifacts" / "exp5_model_bundle.joblib",
        RUNTIME_DIR / "demo_web" / "artifacts" / "exp5_model_bundle.joblib",
    )
    shutil.copy2(
        DEMO_DIR / "artifacts" / "analytics_data.json",
        RUNTIME_DIR / "demo_web" / "artifacts" / "analytics_data.json",
    )
    shutil.copy2(
        DEMO_DIR / "lib" / "libgomp.so.1",
        RUNTIME_DIR / "demo_web" / "lib" / "libgomp.so.1",
    )
    _copy_tree(REPO_ROOT / "configs", RUNTIME_DIR / "configs")
    _copy_tree(REPO_ROOT / "src" / "core", RUNTIME_DIR / "src" / "core")
    _copy_tree(REPO_ROOT / "src" / "models", RUNTIME_DIR / "src" / "models")
    (RUNTIME_DIR / "src" / "__init__.py").write_text("", encoding="utf-8")

    # 3. Build static public/ directory
    if PUBLIC_DIR.exists():
        shutil.rmtree(PUBLIC_DIR)
    PUBLIC_DIR.mkdir(parents=True, exist_ok=True)

    shutil.copy2(DEMO_DIR / "static" / "index.html", PUBLIC_DIR / "index.html")
    _copy_tree(DEMO_DIR / "static", PUBLIC_DIR / "static")
    (PUBLIC_DIR / "static" / "index.html").unlink(missing_ok=True)

    # 4. Copy prebuilt static JSON endpoints (/api/bootstrap and /api/health)
    data_dir = PUBLIC_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(DEMO_DIR / "artifacts" / "bootstrap.json", data_dir / "bootstrap.json")
    (data_dir / "health.json").write_text(
        json.dumps(
            {
                "status": "ok",
                "model": "Exp5_LightGBM_Huber_Reg",
                "version": "V1.0",
            },
            separators=(",", ":"),
        ),
        encoding="utf-8",
    )
    print(f"[VERCEL BUILD OK] public/ and _runtime/ ready inside {VERCEL_DIR}.")


if __name__ == "__main__":
    main()
