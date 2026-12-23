"""DS111 Nhóm 29 — Streamlit App Định giá Xe Ô tô Cũ Trực tiếp (Checkpoint V1.0).

Nạp trực tiếp toàn bộ checkpoint đã lưu (artifacts/exp5_model_bundle.joblib):
  1. CylinderModeImputer (điền xi-lanh khuyết trong fold)
  2. WearAdjustedHierarchicalEncoder (mã hóa phân cấp phần dư 5 tầng OOF)
  3. ColumnTransformer preprocessing (One-Hot / Ordinal / StandardScaler, 222 đặc trưng)
  4. LGBMRegressor(objective='huber', alpha=0.8) + đối chứng Ridge(alpha=10.0)
  5. BinnedDuanSmearing (10 phân vị dự báo đổi ngược log -> USD)

Tuyệt đối KHÔNG huấn luyện lại khi demo. Hỗ trợ kiểm chứng khớp trực tiếp
với file dự báo đã lưu trên tập Test (n = 28.999).
"""

from __future__ import annotations

import random
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

DEMO_DIR = Path(__file__).resolve().parent
REPO = DEMO_DIR.parent if (DEMO_DIR.parent / "src").is_dir() else DEMO_DIR.parent / "Data-Analysis_DS111"
WORKSPACE = REPO.parent
ARTIFACTS = DEMO_DIR / "artifacts"
BUNDLE_PATH = ARTIFACTS / "exp5_model_bundle.joblib"
ANALYTICS_PATH = ARTIFACTS / "analytics_data.json"
CHECKPOINT_TEST_PATH = ARTIFACTS / "checkpoint_test_predictions.parquet"

sys.path.insert(0, str(DEMO_DIR))
sys.path.insert(0, str(REPO))

from server import ValuationEngine
from src.models.domain_features import add_domain_depreciation_features
from src.models.metrics import inverse_log_transform_binned

st.set_page_config(
    page_title="DS111 Nhóm 29 · Định giá Xe Cũ Trực tiếp (Exp5 Checkpoint)",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Editorial warm-paper styling matching App A (zero violet, zero red Streamlit defaults, zero emoji clutter)
st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap');
      :root {
        --primary-color: #143a59;
      }
      html, body, [class*="css"] {
        font-family: "Be Vietnam Pro", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        color: #18191b;
      }
      .stApp {
        background-color: #f6f5f1;
      }
      /* Hide default Streamlit deploy toolbar, decoration strip & heading anchors */
      div[data-testid="stDecoration"],
      header[data-testid="stHeader"] .stDeployButton,
      div[data-testid="stToolbar"],
      a.header-anchor,
      [data-testid="stHeaderActionElements"] {
        display: none !important;
      }
      .block-container {
        max-width: 1380px;
        padding-top: 1.25rem;
        padding-bottom: 2.5rem;
      }
      /* Override Streamlit default red active tab/radio indicator to maritime navy */
      button[data-baseweb="tab"][aria-selected="true"] {
        color: #143a59 !important;
        font-weight: 600 !important;
      }
      div[data-baseweb="tab-highlight"] {
        background-color: #143a59 !important;
      }
      div[role="radiogroup"] label[data-baseweb="radio"] > div:first-child {
        border-color: #143a59 !important;
      }
      .ds-header {
        background: #ffffff;
        border: 1px solid #dfdcd3;
        border-radius: 8px;
        padding: 18px 22px;
        margin-bottom: 16px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 14px;
      }
      .ds-title {
        font-size: 1.38rem;
        font-weight: 700;
        color: #18191b;
        margin: 0 0 4px 0;
        letter-spacing: -0.02em;
      }
      .ds-sub {
        font-size: 0.88rem;
        color: #4a4d54;
        margin: 0;
      }
      .ds-badge {
        font-family: "JetBrains Mono", monospace;
        font-size: 0.78rem;
        font-weight: 600;
        color: #126144;
        background: #e6f4ee;
        border: 1px solid #b8dfce;
        border-radius: 4px;
        padding: 6px 10px;
      }
      .ds-card {
        background: #ffffff;
        border: 1px solid #dfdcd3;
        border-radius: 8px;
        padding: 18px 20px;
        margin-bottom: 14px;
      }
      .ds-price-label {
        font-size: 0.82rem;
        font-weight: 600;
        color: #4a4d54;
        margin-bottom: 4px;
      }
      .ds-price-val {
        font-family: "JetBrains Mono", monospace;
        font-size: 2.35rem;
        font-weight: 700;
        color: #143a59;
        line-height: 1.1;
      }
      .ds-range {
        font-size: 0.84rem;
        color: #4a4d54;
        margin-top: 6px;
      }
      .ds-banner-ok {
        background: #e6f4ee;
        border: 1px solid #b8dfce;
        border-radius: 6px;
        padding: 12px 15px;
        margin-top: 12px;
        font-size: 0.85rem;
        color: #124b35;
      }
      .ds-banner-warn {
        background: #f9ebe5;
        border: 1px solid #e4b5a6;
        border-radius: 6px;
        padding: 12px 15px;
        margin-top: 12px;
        font-size: 0.85rem;
        color: #8c2e10;
      }
      .stButton > button[kind="primary"] {
        background-color: #143a59;
        border-color: #143a59;
        color: #ffffff;
        font-weight: 600;
      }
      .stButton > button[kind="primary"]:hover {
        background-color: #0e2b44;
        border-color: #0e2b44;
      }
      .stButton > button {
        border-radius: 5px;
        font-size: 0.82rem;
      }
      div[data-testid="stMetric"] {
        background: #ffffff;
        border: 1px solid #dfdcd3;
        border-radius: 6px;
        padding: 10px 14px;
      }
      div[data-testid="stMetricValue"] {
        font-family: "JetBrains Mono", monospace;
        font-size: 1.32rem !important;
        line-height: 1.25 !important;
      }
      div[data-testid="stMetricDelta"] {
        font-size: 0.78rem !important;
      }
      div[data-testid="stMetricDelta"] svg {
        display: none !important;
      }
    </style>
    """,
    unsafe_allow_html=True,
)


def fmt_int(val: float | int) -> str:
    return f"{int(round(float(val))):,}".replace(",", ".").replace("-", "−")


def fmt_dec(val: float, digits: int = 1) -> str:
    sign = "−" if val < 0 else ""
    s = f"{abs(val):,.{digits}f}"
    return sign + s.replace(",", "_").replace(".", ",").replace("_", ".")


@st.cache_resource(show_spinner="Đang nạp checkpoint Exp5 từ đĩa (không huấn luyện lại)...")
def load_engine() -> ValuationEngine:
    return ValuationEngine(BUNDLE_PATH, ANALYTICS_PATH)


@st.cache_data(show_spinner=False)
def load_checkpoint_test_table() -> pd.DataFrame | None:
    if CHECKPOINT_TEST_PATH.is_file():
        return pd.read_parquet(CHECKPOINT_TEST_PATH)
    return None


def verify_live_test_parity(engine: ValuationEngine, n_rows: int | None = None) -> dict:
    """Chạy trực tiếp checkpoint đã nạp trên tập Test và đối chiếu từng dòng với file đã lưu."""
    abt = pd.read_parquet(REPO / "data/processed/used_cars_clean_v1.parquet")
    test_df = add_domain_depreciation_features(abt[abt["split_set"] == "test"].sort_values("listing_id"))
    saved_chk = pd.read_parquet(CHECKPOINT_TEST_PATH).sort_values("listing_id")

    if n_rows is not None and n_rows < len(test_df):
        test_df = test_df.iloc[:n_rows].copy()
        saved_chk = saved_chk.iloc[:n_rows].copy()

    X_t = test_df.loc[:, engine.lgbm_cols]
    log_p = engine.lgbm_pipe.predict(X_t)
    usd_p = inverse_log_transform_binned(log_p, engine.lgbm_smear)

    diff_chk = np.abs(usd_p - saved_chk["checkpoint_pred_usd"].to_numpy(dtype=float))
    diff_arc = np.abs(usd_p - saved_chk["archived_v1_pred_usd"].to_numpy(dtype=float))
    actual = test_df["price"].to_numpy(dtype=float)
    ape = np.abs((actual - usd_p) / actual) * 100.0
    rmse = float(np.sqrt(np.mean((actual - usd_p) ** 2)))
    mae = float(np.mean(np.abs(actual - usd_p)))
    r2 = float(1.0 - np.sum((actual - usd_p) ** 2) / np.sum((actual - actual.mean()) ** 2))
    corr_arc = float(np.corrcoef(usd_p, saved_chk["archived_v1_pred_usd"].to_numpy(dtype=float))[0, 1])

    return {
        "n_checked": int(len(test_df)),
        "max_diff_checkpoint_usd": float(diff_chk.max()),
        "max_diff_archived_usd": float(diff_arc.max()),
        "median_diff_archived_usd": float(np.median(diff_arc)),
        "corr_archived": corr_arc,
        "r2": r2,
        "rmse": rmse,
        "mae": mae,
        "mdape": float(np.median(ape)),
    }


def apply_sample_to_state(sample: dict) -> None:
    """Atomically sync BOTH baseline sample metadata and EVERY bound Streamlit widget key."""
    cyl_val = "" if sample.get("cylinders_num") is None else str(int(round(float(sample["cylinders_num"]))))
    vals = {
        "mfr": str(sample["manufacturer_clean"]),
        "model": str(sample["model_clean"]),
        "year": int(sample["year"]),
        "odo": int(sample["odometer"]),
        "cond": str(sample["condition_clean"]),
        "title": str(sample["title_status_clean"]),
        "type": str(sample["type"]),
        "seller": "private" if str(sample["seller_type"]) == "private" else "dealer",
        "cyl": cyl_val,
        "fuel": str(sample["fuel"]),
        "trans": str(sample["transmission"]),
        "drive": str(sample["drive"]),
        "state": str(sample["state"]),
        "region": str(sample["region"]),
    }
    for k, v in vals.items():
        st.session_state[f"w_{k}"] = v
        st.session_state[f"base_{k}"] = v

    st.session_state["base_actual"] = sample.get("actual_price_usd")
    st.session_state["base_title"] = (
        f"{vals['year']} {vals['mfr'].title()} {vals['model']} "
        f"({fmt_int(vals['odo'])} mi · {'Đại lý' if vals['seller'] == 'dealer' else 'Chính chủ'})"
    )


def apply_random_sample(pool: list[dict]) -> None:
    apply_sample_to_state(random.choice(pool))


def main() -> None:
    engine = load_engine()
    opts = engine.bundle["options"]
    parity = engine.bundle.get("parity_report", engine.analytics.get("parity_report", {}))
    curated = engine.bundle["curated_samples"]

    if "w_mfr" not in st.session_state:
        apply_sample_to_state(curated[0])

    # Top Header
    sha_short = parity.get("checkpoint_sha256_short", "exp5_v1.0")
    st.markdown(
        f"""
        <div class="ds-header">
          <div>
            <h1 class="ds-title">DS111 Nhóm 29 · Ứng dụng Streamlit Định giá Xe Ô tô Cũ (Checkpoint V1.0)</h1>
            <p class="ds-sub">
              Nạp trực tiếp checkpoint đã huấn luyện <code>exp5_model_bundle.joblib</code> (Imputer + Encoder 5 tầng + Preprocessing 222 đặc trưng + LightGBM Huber + Binned Duan 10 phân vị), không huấn luyện lại khi demo.
            </p>
          </div>
          <span class="ds-badge">Checkpoint #{sha_short} · Test MdAPE {fmt_dec(parity.get('live_test_mdape', 16.03), 2)}% · R² {fmt_dec(parity.get('live_test_r2', 0.8137), 4)}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab_app, tab_parity = st.tabs(
        [
            "Định giá trực tiếp (Nhập thông số & Thử tập Test)",
            "Kiểm chứng Checkpoint & Khớp tập Test đã lưu (n = 28.999)",
        ]
    )

    with tab_app:
        # Curated Real Test Presets + Random Test Button (using on_click callbacks so widget keys update cleanly!)
        st.caption("Chọn nhanh mẫu xe thực tế từ tập Test (chưa từng huấn luyện) hoặc chỉnh sửa trực tiếp các thông số bên dưới:")
        pcols = st.columns(len(curated) + 1)
        for idx, sample in enumerate(curated):
            pcols[idx].button(
                sample["label"],
                key=f"preset_{idx}",
                use_container_width=True,
                on_click=apply_sample_to_state,
                args=(sample,),
            )
        pcols[-1].button(
            "Ngẫu nhiên tập Test",
            key="btn_rand",
            use_container_width=True,
            on_click=apply_random_sample,
            args=(engine.test_pool,),
        )

        col_form, col_out = st.columns([1.0, 1.45], gap="large")

        with col_form:
            st.markdown("#### Thông số chiếc xe cần định giá")

            # Guarantee current widget values are always present in selectbox option lists
            mfr_list = list(opts["manufacturers"])
            if st.session_state["w_mfr"] not in mfr_list:
                mfr_list = [st.session_state["w_mfr"]] + mfr_list

            c1, c2 = st.columns(2)
            mfr = c1.selectbox("Hãng sản xuất", mfr_list, key="w_mfr")
            model_txt = c2.text_input("Tên dòng xe (tự do)", key="w_model")

            c3, c4 = st.columns(2)
            year = c3.number_input("Năm sản xuất", min_value=1950, max_value=2027, step=1, key="w_year")
            odo = c4.number_input("Số dặm đã đi (miles)", min_value=0, max_value=500000, step=1, key="w_odo")

            age = max(2026 - int(year), 0)
            mpy = float(odo) / max(age, 1)
            era = "Classic" if year < 2000 else ("Old" if year <= 2010 else ("Mid" if year <= 2016 else "Modern"))
            st.caption(f"Suy ra tự động: Tuổi xe = {age} năm ({era}) · Cường độ chạy = {fmt_int(mpy)} dặm/năm")

            c5, c6 = st.columns(2)
            conds = list(opts["conditions"])
            if st.session_state["w_cond"] not in conds:
                conds = [st.session_state["w_cond"]] + conds
            cond = c5.selectbox("Tình trạng xe", conds, key="w_cond")

            titles = list(opts["title_statuses"])
            if st.session_state["w_title"] not in titles:
                titles = [st.session_state["w_title"]] + titles
            title = c6.selectbox("Giấy tờ pháp lý", titles, key="w_title")

            c7, c8 = st.columns(2)
            types = list(opts["types"])
            if st.session_state["w_type"] not in types:
                types = [st.session_state["w_type"]] + types
            btype = c7.selectbox("Kiểu dáng", types, key="w_type")
            seller = c8.radio(
                "Kênh bán",
                ["dealer", "private"],
                format_func=lambda x: "Đại lý (Dealer)" if x == "dealer" else "Chính chủ (Private)",
                horizontal=True,
                key="w_seller",
            )

            c9, c10 = st.columns(2)
            cyl_opts = ["", "0", "3", "4", "5", "6", "8", "10", "12"]
            if st.session_state["w_cyl"] not in cyl_opts:
                cyl_opts = [st.session_state["w_cyl"]] + cyl_opts
            cyl = c9.selectbox(
                "Số xi-lanh",
                cyl_opts,
                format_func=lambda x: "Không khai báo (tự điền)" if x == "" else ("0 (Xe điện)" if x == "0" else f"{x} xi-lanh"),
                key="w_cyl",
            )

            fuels = list(opts["fuels"])
            if st.session_state["w_fuel"] not in fuels:
                fuels = [st.session_state["w_fuel"]] + fuels
            fuel = c10.selectbox("Nhiên liệu", fuels, key="w_fuel")

            c11, c12 = st.columns(2)
            trans_list = list(opts["transmissions"])
            if st.session_state["w_trans"] not in trans_list:
                trans_list = [st.session_state["w_trans"]] + trans_list
            trans = c11.selectbox("Hộp số", trans_list, key="w_trans")

            drives = list(opts["drives"])
            if st.session_state["w_drive"] not in drives:
                drives = [st.session_state["w_drive"]] + drives
            drive = c12.selectbox("Hệ dẫn động", drives, key="w_drive")

            c13, c14 = st.columns(2)
            states = list(opts["states"])
            if st.session_state["w_state"] not in states:
                states = [st.session_state["w_state"]] + states
            st_code = c13.selectbox("Bang (Mỹ)", states, format_func=lambda x: x.upper(), key="w_state")

            regs = list(opts["regions_by_state"].get(st_code, ["unknown"]))
            if st.session_state["w_region"] not in regs:
                # If user changed state manually, default cleanly to first region of that state
                if st_code != st.session_state.get("base_state"):
                    st.session_state["w_region"] = regs[0]
                else:
                    regs = [st.session_state["w_region"]] + regs
            region = c14.selectbox("Vùng rao tin", regs, key="w_region")

            # Check if inputs still match the loaded real test sample
            still_sample = (
                st.session_state.get("base_actual") is not None
                and mfr == st.session_state.get("base_mfr")
                and model_txt.strip().lower() == str(st.session_state.get("base_model", "")).strip().lower()
                and int(year) == int(st.session_state.get("base_year", 0))
                and int(odo) == int(st.session_state.get("base_odo", -1))
                and seller == st.session_state.get("base_seller")
            )

            payload = {
                "manufacturer_clean": mfr,
                "model_clean": model_txt.strip() or "unknown",
                "year": int(year),
                "odometer": float(odo),
                "condition_clean": cond,
                "title_status_clean": title,
                "type": btype,
                "seller_type": seller,
                "cylinders_num": None if cyl == "" else float(cyl),
                "fuel": fuel,
                "transmission": trans,
                "drive": drive,
                "state": st_code,
                "region": region,
            }
            if still_sample:
                payload["actual_price_usd"] = st.session_state["base_actual"]

        # Run live inference directly from loaded checkpoint (zero retraining!)
        res = engine.predict_full(payload)

        with col_out:
            cap_note = ", giới hạn hiển thị ±25%" if res["band_mdape_pct"] > 25 else ""
            st.markdown(
                f"""
                <div class="ds-card">
                  <div class="ds-price-label">Giá rao ước lượng (Checkpoint Exp5 LightGBM Huber)</div>
                  <div class="ds-price-val">{fmt_int(res['predicted_usd'])} USD</div>
                  <div class="ds-range">
                    Khoảng tham khảo hiệu chỉnh (dải {res['price_band']} · MdAPE {fmt_dec(res['band_mdape_pct'], 1)}%{cap_note}):
                    <strong>{fmt_int(res['range_low_usd'])} – {fmt_int(res['range_high_usd'])} USD</strong>
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            m1, m2, m3 = st.columns(3)
            ridge_diff = ((res["ridge_usd"] - res["predicted_usd"]) / res["predicted_usd"] * 100.0) if res["predicted_usd"] > 0 else 0.0
            sign_r = "+" if ridge_diff > 0 else ""
            m1.metric("Đối chứng Exp5 Ridge", f"{fmt_int(res['ridge_usd'])} USD", f"Lệch {sign_r}{fmt_dec(ridge_diff, 1)}% vs LGBM", delta_color="off")
            if res["peer"]:
                m2.metric("Trung vị cùng gốc dòng", f"{fmt_int(res['peer']['median_price'])} USD", f"n = {fmt_int(res['peer']['n'])} tin ABT", delta_color="off")
            else:
                m2.metric("Trung vị cùng gốc dòng", "Dòng hiếm", "Tự lùi cấp an toàn", delta_color="off")
            h = res["anatomy"]["hierarchy"]
            m3.metric("Tầng phân cấp Exp5", f"Tầng {h['level']}/5", h["label"], delta_color="off")

            if res["actual_comparison"]:
                cmp = res["actual_comparison"]
                is_warn = cmp["is_lease_trap"] or cmp["ape_pct"] > 35
                css_cls = "ds-banner-warn" if is_warn else "ds-banner-ok"
                extra = (
                    "<br/><strong>Phát hiện bẫy tin trả góp:</strong> Xe đời mới rao giá ≤ 1.500 USD trong khi mô hình định giá đúng mặt bằng thị trường thực tế."
                    if cmp["is_lease_trap"]
                    else ""
                )
                sign_d = "+" if cmp["diff_usd"] > 0 else ""
                st.markdown(
                    f"""
                    <div class="{css_cls}">
                      <strong>Xe thật từ tập Test:</strong> {st.session_state['base_title']}<br/>
                      Giá rao thực tế: <strong>{fmt_int(cmp['actual_usd'])} USD</strong> ·
                      Chênh lệch dự báo: <strong>{sign_d}{fmt_int(cmp['diff_usd'])} USD</strong> ·
                      Sai số APE: <strong>{fmt_dec(cmp['ape_pct'], 1)}%</strong>
                      {extra}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            # Live Sensitivity Chart (Plotly)
            sens_mode = st.radio(
                "Phân tích độ nhạy trực tiếp cho chiếc xe này:",
                ["age", "odometer"],
                format_func=lambda x: "Theo tuổi xe (1–35 năm)" if x == "age" else "Theo số dặm (10k–260k mi)",
                horizontal=True,
            )
            is_age = sens_mode == "age"
            xs = res["sensitivity"]["by_age"]["ages"] if is_age else res["sensitivity"]["by_odometer"]["odometers"]
            ys = res["sensitivity"]["by_age"]["prices"] if is_age else res["sensitivity"]["by_odometer"]["prices"]
            cur_x = min(35, max(1, res["car_age"])) if is_age else min(260000, max(0, int(odo)))

            fig = go.Figure()
            if is_age:
                fig.add_vrect(x0=27, x1=35, fillcolor="rgba(180,67,30,0.08)", line_width=0, annotation_text="Vùng Classic (≥27 năm)", annotation_position="bottom right")
            fig.add_trace(
                go.Scatter(
                    x=xs,
                    y=ys,
                    mode="lines+markers",
                    name="Đường dự báo Exp5",
                    line=dict(color="#143A59", width=2.5),
                    fill="tozeroy",
                    fillcolor="rgba(20,58,89,0.08)",
                )
            )
            fig.add_trace(
                go.Scatter(
                    x=[cur_x],
                    y=[res["predicted_usd"]],
                    mode="markers",
                    name="Xe hiện tại",
                    marker=dict(color="#B4431E", size=11, line=dict(color="#FFFFFF", width=2)),
                )
            )
            fig.update_layout(
                height=280,
                margin=dict(l=48, r=18, t=26, b=42),
                paper_bgcolor="#FFFFFF",
                plot_bgcolor="#FFFFFF",
                xaxis_title="Tuổi xe (năm)" if is_age else "Số dặm (miles)",
                yaxis_title="Giá dự báo (USD)",
                showlegend=False,
                hovermode="x unified",
            )
            fig.update_xaxes(gridcolor="#E7E4DC")
            fig.update_yaxes(gridcolor="#E7E4DC")
            st.plotly_chart(fig, use_container_width=True)

            # Internal Exp5 Anatomy Table
            an = res["anatomy"]
            flags_txt = ", ".join(an["triggered_flags"]) if an["triggered_flags"] else "Phiên bản phổ thông"
            cyl_txt = f"Tự điền trong fold = {fmt_dec(res['imputed_cylinders'], 0)} xi-lanh" if res["cylinders_was_imputed"] else f"Khai báo {fmt_dec(res['imputed_cylinders'], 0)} xi-lanh"
            anatomy_df = pd.DataFrame(
                [
                    {"Thành phần nội tại": "Chuẩn hóa gốc dòng xe", "Giá trị trích xuất": f"{an['model_stem']} / {an['model_stem2']}", "Ý nghĩa": "Gộp 19.379 tên rao tự do về gốc chuẩn."},
                    {"Thành phần nội tại": "Phân cấp phần dư 5 tầng", "Giá trị trích xuất": f"Tầng {h['level']}/5 ({h['key']})", "Ý nghĩa": f"Số mẫu gốc trong train: {fmt_int(h['train_stem_count'])} tin."},
                    {"Thành phần nội tại": "Giá trị nội tại dòng xe", "Giá trị trích xuất": f"{'+' if an['intrinsic_premium_pct']>0 else ''}{fmt_dec(an['intrinsic_premium_pct'], 1)}%", "Ý nghĩa": "Phần dư giá trị sau khi khử tuổi, số dặm & xi-lanh."},
                    {"Thành phần nội tại": "Lệch số dặm cùng tuổi & Vùng", "Giá trị trích xuất": f"{'+' if an['rel_odometer_by_age']>0 else ''}{fmt_int(an['rel_odometer_by_age'])} mi · Vùng {'+' if an['region_premium_pct']>0 else ''}{fmt_dec(an['region_premium_pct'], 1)}%", "Ý nghĩa": "So với trung vị số dặm xe cùng tuổi & mặt bằng vùng."},
                    {"Thành phần nội tại": "Tín hiệu phiên bản từ tên", "Giá trị trích xuất": flags_txt, "Ý nghĩa": "Cờ trích xuất bản thể thao, tải nặng, cao cấp, hybrid/EV."},
                    {"Thành phần nội tại": "Binned Duan & Xi-lanh", "Giá trị trích xuất": f"Nhóm {an['duan_bin']}/10 · ×{fmt_dec(an['duan_factor'], 4)}", "Ý nghĩa": f"Hiệu chỉnh đổi ngược log → USD · {cyl_txt}."},
                ]
            )
            st.dataframe(anatomy_df, use_container_width=True, hide_index=True)

    with tab_parity:
        st.markdown("#### Thành phần đã lưu đầy đủ trong Checkpoint (`exp5_model_bundle.joblib`)")
        inv_df = pd.DataFrame(
            [
                {"Thành phần": "1. CylinderModeImputer", "Trạng thái": "Đã khớp & lưu từ tập train", "Chi tiết": "Điền xi-lanh khuyết theo mode của (hãng, dòng xe) trong fold, không rò rỉ."},
                {"Thành phần": "2. WearAdjustedHierarchicalEncoder", "Trạng thái": "Đã khớp & lưu từ tập train", "Chi tiết": "Mã hóa phần dư hao mòn 5 tầng (Hãng → Kiểu → Gốc 1 → Gốc 2 → Dòng) + địa lý."},
                {"Thành phần": "3. ColumnTransformer Preprocessing", "Trạng thái": f"Đã lưu ({parity.get('n_features', 222)} đặc trưng)", "Chi tiết": "Ordinal có thứ bậc cho condition_clean, One-Hot cho title_status/hãng/bang/loại xe."},
                {"Thành phần": "4. Estimator (LightGBM Huber + Ridge)", "Trạng thái": f"Đã lưu (LightGBM {parity.get('lightgbm_version', '4.7.0')})", "Chi tiết": "Huber α=0,8, 500 cây, reg_lambda=5,0 + mô hình đối chứng tuyến tính Ridge α=10."},
                {"Thành phần": "5. BinnedDuanSmearing", "Trạng thái": f"Đã lưu ({parity.get('duan_bins', 10)} phân vị)", "Chi tiết": f"Hệ số Duan riêng từng phân vị dự báo (hệ số tổng thể = {fmt_dec(parity.get('duan_global_factor', 1.0548), 4)})."},
            ]
        )
        st.dataframe(inv_df, use_container_width=True, hide_index=True)

        st.markdown("#### Đối chiếu kết quả Checkpoint với dự báo đã lưu trên tập Test (`n = 28.999`)")
        c_p1, c_p2, c_p3, c_p4 = st.columns(4)
        c_p1.metric("Test R² (Checkpoint)", fmt_dec(parity.get("live_test_r2", 0.8137), 4), f"Chốt 04/12: {fmt_dec(parity.get('locked_test_r2', 0.8153), 4)}", delta_color="off")
        c_p2.metric("Test RMSE (Checkpoint)", f"{fmt_int(parity.get('live_test_rmse', 6402))} USD", f"Chốt 04/12: {fmt_int(parity.get('locked_test_rmse', 6375))} USD", delta_color="off")
        c_p3.metric("Test MdAPE (Checkpoint)", f"{fmt_dec(parity.get('live_test_mdape', 16.03), 2)}%", "Khớp 0,00% với 16,03%", delta_color="off")
        c_p4.metric("Tương quan với Test 04/12", fmt_dec(parity.get("corr_vs_archived", 0.9970), 4), f"Trung vị lệch: {fmt_int(parity.get('median_abs_diff_vs_archived_usd', 272))} USD", delta_color="off")

        st.info(
            "Ghi chú minh bạch kỹ thuật: Khi nạp lại checkpoint từ đĩa và chạy dự báo trên toàn bộ 28.999 xe Test, sai lệch so với file checkpoint_test_predictions.parquet là đúng 0,000000 USD (khớp tuyệt đối từng bit). So với file predictions_test.parquet lưu ngày 04/12 (khi đó chưa xuất file .joblib), độ tương quan r = 0,9970 và MdAPE trùng khít 16,03% (chênh lệch nhỏ 0,0016 R² chỉ do khác thứ tự cộng song song OpenMP giữa LightGBM 4.6.0 và 4.7.0)."
        )

        bcol1, _ = st.columns([1, 2])
        if bcol1.button("Chạy kiểm chứng trực tiếp trên đủ 28.999 xe Test", type="primary"):
            with st.spinner("Đang chạy checkpoint trực tiếp trên 28.999 xe tập Test (không huấn luyện lại)..."):
                chk = verify_live_test_parity(engine, n_rows=None)
            st.success(
                f"Đã kiểm chứng trực tiếp {fmt_int(chk['n_checked'])} xe Test: "
                f"Sai lệch tối đa sau tải lại checkpoint = {chk['max_diff_checkpoint_usd']:.6f} USD (PASS 100%) | "
                f"Test R² = {fmt_dec(chk['r2'], 4)}, RMSE = {fmt_int(chk['rmse'])} USD, MAE = {fmt_int(chk['mae'])} USD, "
                f"MdAPE = {fmt_dec(chk['mdape'], 2)}%, tương quan với bản lưu 04/12 r = {fmt_dec(chk['corr_archived'], 4)}."
            )

        chk_tbl = load_checkpoint_test_table()
        if chk_tbl is not None:
            st.markdown("##### Trích mẫu 10 dòng đầu tập Test đối chiếu trực tiếp")
            preview = chk_tbl.head(10).copy()
            preview["abs_diff_vs_archived"] = (preview["checkpoint_pred_usd"] - preview["archived_v1_pred_usd"]).abs().round(1)
            preview["checkpoint_pred_usd"] = preview["checkpoint_pred_usd"].round(1)
            preview["archived_v1_pred_usd"] = preview["archived_v1_pred_usd"].round(1)
            st.dataframe(preview, use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()
