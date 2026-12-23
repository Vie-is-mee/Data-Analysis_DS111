"""Download prebuilt V1.0 demo binary artifacts from GitHub Release with SHA256 check.

Used automatically during Vercel and Render CI/CD builds (or locally after a fresh clone)
so large binary files stay out of Git history while deployments stay 100% reproducible.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import urllib.request
from pathlib import Path

DEMO_DIR = Path(__file__).resolve().parent
ARTIFACTS_DIR = DEMO_DIR / "artifacts"
LIB_DIR = DEMO_DIR / "lib"

RELEASE_BASE_URL = os.environ.get(
    "DS111_RELEASE_BASE_URL",
    "https://github.com/Vie-is-mee/Data-Analysis_DS111/releases/download/demo-v1.0",
).rstrip("/")

ASSETS: dict[str, dict[str, object]] = {
    "exp5_model_bundle.joblib": {
        "dest": ARTIFACTS_DIR / "exp5_model_bundle.joblib",
        "sha256": "41a6b9ef4fc779c9532eab4ceaec3d6e92a26d3432a14105312ebde2d5435a75",
        "targets": ("vercel", "streamlit", "all"),
    },
    "checkpoint_test_predictions.parquet": {
        "dest": ARTIFACTS_DIR / "checkpoint_test_predictions.parquet",
        "sha256": "bb5b4083877e7d095b218dcfccd9eb938d8e613f4c70be037046cbfcdd895e01",
        "targets": ("streamlit", "all"),
    },
    "libgomp.so.1": {
        "dest": LIB_DIR / "libgomp.so.1",
        "sha256": "e80b85fef97ff22f2ce71b5438ba6effada3d635498336d836df95647f7325b9",
        "targets": ("vercel", "all"),
    },
}


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest().lower()


def ensure_artifacts(target: str = "all", force: bool = False) -> list[Path]:
    """Download required release assets if missing or checksum-mismatched."""
    downloaded: list[Path] = []
    for name, spec in ASSETS.items():
        if target not in spec["targets"]:  # type: ignore[operator]
            continue
        dest: Path = spec["dest"]  # type: ignore[assignment]
        expected: str = spec["sha256"]  # type: ignore[assignment]
        dest.parent.mkdir(parents=True, exist_ok=True)

        if not force and dest.is_file() and _sha256(dest) == expected:
            print(f"[OK] {name} already verified ({dest})")
            downloaded.append(dest)
            continue

        url = f"{RELEASE_BASE_URL}/{name}"
        tmp = dest.with_suffix(dest.suffix + ".tmp")
        print(f"[GET] {url} -> {dest}")
        urllib.request.urlretrieve(url, tmp)
        actual = _sha256(tmp)
        if actual != expected:
            tmp.unlink(missing_ok=True)
            raise RuntimeError(
                f"SHA256 mismatch for {name}: expected {expected}, got {actual}"
            )
        tmp.replace(dest)
        print(f"[VERIFIED] {name} ({dest.stat().st_size:,} bytes)")
        downloaded.append(dest)
    return downloaded


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--target",
        choices=("vercel", "streamlit", "all"),
        default="all",
        help="Subset of artifacts to fetch.",
    )
    ap.add_argument("--force", action="store_true", help="Re-download even if present.")
    args = ap.parse_args()
    ensure_artifacts(target=args.target, force=args.force)


if __name__ == "__main__":
    main()
