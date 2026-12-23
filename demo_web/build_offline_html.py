"""Dựng một file HTML duy nhất để dự phòng khi không có mạng hoặc không có Python.

    python -X utf8 build_offline_html.py [duong_dan_ra.html]

Ảnh, font, ECharts và dữ liệu được nhúng sẵn. Phần định giá là kết quả tính trước bằng
checkpoint Exp5 cho các xe thật của tập Test (xe mẫu + test_pool), không chạy mô hình.
"""

from __future__ import annotations

import base64
import json
import re
import sys
from pathlib import Path

from server import ARTIFACTS_DIR, STATIC_DIR, ValuationEngine

LIVE_URL = "ds111-nhom29.vercel.app"


def data_uri(path: Path, mime: str) -> str:
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def replace_once(text: str, old: str, new: str) -> str:
    if text.count(old) != 1:
        raise ValueError(f"Cần đúng 1 chỗ, thấy {text.count(old)}: {old[:80]}")
    return text.replace(old, new)


def js(text: str) -> str:
    return "<script>\n" + text.replace("</script", "<\\/script") + "\n</script>"


SHIM = r"""
(() => {
  const D = JSON.parse(document.getElementById("offline-data").textContent);
  const F = ["manufacturer_clean","model_clean","year","odometer","condition_clean","title_status_clean","cylinders_num","fuel","transmission","drive","type","state","region","seller_type"];
  const key = (p) => F.map((f) => { const v = p[f]; return v === null || v === undefined || v === "" ? "" : String(typeof v === "number" ? v : String(v).trim().toLowerCase()); }).join("|");
  const reply = (data, status = 200) => Promise.resolve(new Response(JSON.stringify(data), { status, headers: { "Content-Type": "application/json" } }));
  const show = (on) => { const e = document.querySelector("#panel-model .output-stage, .output-stage"); if (e) e.style.visibility = on ? "" : "hidden"; };
  window.fetch = (url, opt) => {
    const u = String(url);
    if (u === "/api/bootstrap") return reply(D.bootstrap);
    if (u === "/static/model_profiles.json") return reply(D.profiles);
    if (u === "/api/random-test") return reply(D.pool[Math.floor(Math.random() * D.pool.length)]);
    if (u === "/api/predict") {
      const p = JSON.parse(opt.body), r = D.predictions[key(p)];
      show(!!r);
      if (!r) return reply({ error: "Bản dự phòng chỉ có kết quả tính sẵn cho " + D.n + " xe thật của tập Test. Bấm một xe mẫu hoặc “Ngẫu nhiên tập Test”. Muốn nhập xe bất kỳ, mở __LIVE__." }, 422);
      const out = Object.assign({}, r);
      if (!p.actual_price_usd) out.actual_comparison = null;
      return reply(out);
    }
    return Promise.reject(new Error("Bản dự phòng không gọi mạng: " + u));
  };
  document.addEventListener("DOMContentLoaded", () => {
    const n = document.createElement("div");
    n.textContent = "Bản dự phòng · định giá tính sẵn";
    n.style.cssText = "position:fixed;right:14px;bottom:12px;z-index:60;padding:6px 12px;border-radius:99px;background:#143A59;color:#fff;font:600 12px 'Be Vietnam Pro',sans-serif;pointer-events:none";
    document.body.appendChild(n);
  });
})();
"""


def main() -> None:
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("DS111_Demo_DuPhong.html")
    engine = ValuationEngine(ARTIFACTS_DIR / "exp5_model_bundle.joblib", ARTIFACTS_DIR / "analytics_data.json")
    fields = ["manufacturer_clean", "model_clean", "year", "odometer", "condition_clean", "title_status_clean",
              "cylinders_num", "fuel", "transmission", "drive", "type", "state", "region", "seller_type"]

    def key(p: dict) -> str:
        parts = []
        for f in fields:
            v = p.get(f)
            if v is None or v == "":
                parts.append("")
            elif isinstance(v, (int, float)):
                parts.append(str(int(v)) if float(v).is_integer() else str(v))
            else:
                parts.append(str(v).strip().lower())
        return "|".join(parts)

    curated, pool = engine.bundle["curated_samples"], engine.test_pool
    predictions = {key(s): engine.predict_full(s) for s in [*curated, *pool]}
    payload = {
        "bootstrap": {"options": engine.bundle["options"], "curated_samples": curated, "analytics": engine.analytics},
        "profiles": json.loads((STATIC_DIR / "model_profiles.json").read_text(encoding="utf-8")),
        "pool": pool, "predictions": predictions, "n": len(predictions),
    }
    raw = json.dumps(payload, ensure_ascii=False, allow_nan=False).replace("<", "\\u003c")

    fonts = re.sub(r"/static/vendor/fonts/([\w.]+)", lambda m: data_uri(STATIC_DIR / "vendor/fonts" / m[1], "font/woff2"),
                   (STATIC_DIR / "vendor/fonts.css").read_text(encoding="utf-8"))
    css = "\n".join([fonts, *((STATIC_DIR / n).read_text(encoding="utf-8") for n in ("styles.css", "studio.css"))])
    imgs = {p.stem: data_uri(p, "image/webp") for p in sorted((STATIC_DIR / "gallery").glob("*.webp"))}

    studio = replace_once((STATIC_DIR / "studio.js").read_text(encoding="utf-8"),
                          'const img = (id, thumb) => `/static/gallery/${id}${thumb ? "_t" : ""}.webp`;',
                          'const img = (id, thumb) => window.OFFLINE_IMG[id + (thumb ? "_t" : "")];')

    html = (STATIC_DIR / "index.html").read_text(encoding="utf-8")
    html = re.sub(r'\s*<link[^>]*href="/static/[^>]*>', "", html)
    html = re.sub(r'\s*<script src="/static/[^>]*></script>', "", html)
    html = re.sub(r"/static/gallery/([\w-]+)\.webp", lambda m: imgs[m[1]], html)
    html = replace_once(html, "phần định giá do checkpoint tính trực tiếp.", "phần định giá là kết quả checkpoint đã tính sẵn cho các xe Test.")
    html = replace_once(html, "Định giá xe cũ trực tiếp từ Checkpoint chốt V1.0", "Định giá xe cũ từ Checkpoint chốt V1.0 (kết quả tính sẵn)")
    html = re.sub(r"Nạp trực tiếp gói <strong>exp5_model_bundle\.joblib</strong>.*?khi demo\.",
                  f"Bản dự phòng chứa kết quả tính sẵn của gói <strong>exp5_model_bundle.joblib</strong> cho {len(predictions)} xe thật của tập Test. Nhập xe bất kỳ tại {LIVE_URL}.", html, count=1, flags=re.S)
    html = replace_once(html, "</head>", "<style>\n" + css + "\n</style>\n</head>")
    scripts = "\n".join([
        f'<script type="application/json" id="offline-data">{raw}</script>',
        js("window.OFFLINE_IMG=" + json.dumps(imgs)), js(SHIM.replace("__LIVE__", LIVE_URL)),
        js((STATIC_DIR / "vendor/echarts.min.js").read_text(encoding="utf-8")),
        js(studio), js((STATIC_DIR / "app.js").read_text(encoding="utf-8")),
    ])
    head, tail = html.rsplit("</body>", 1)
    out.write_text(head + scripts + "\n</body>" + tail, encoding="utf-8")
    print(f"{out} · {out.stat().st_size / 1e6:.1f} MB · {len(predictions)} xe")


if __name__ == "__main__":
    main()
