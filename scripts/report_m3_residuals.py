"""Báo cáo sai số của mô hình đã khóa trên tập test.

Chạy từ gốc repo:
python -m scripts.report_m3_residuals --abt <parquet> --splits <parquet>
    --predictions <parquet> --summary <csv> --dataset-version <phiên bản>
    --out <thư mục mới>
"""

from __future__ import annotations

import argparse
from hashlib import file_digest
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.ticker import MaxNLocator, StrMethodFormatter
import numpy as np
import pandas as pd
from scipy.stats import gaussian_kde

from src.models.metrics import evaluate_regression
from src.models.split_manifest import GROUP_COLUMN, validate_split_manifest

plt.switch_backend("Agg")

ACTUAL = "actual_price_usd"
PREDICTED = "predicted_price_usd"
RESIDUAL = "residual_usd"
VERSION = "dataset_version"
SEGMENTS = ("seller_type", "year_era", "type", "manufacturer_clean")
METRICS = {"rmse": "USD", "mae": "USD", "mape_pct": "%", "r2": "", "n_samples": "tin"}
PRICE_BAND_EDGES = (0.0, 1500.0, 3000.0, 5000.0, 10000.0, 25000.0, 50000.0, float("inf"))
PRICE_BAND_LABELS = ("≤1.5k", "1.5k–3k", "3k–5k", "5k–10k", "10k–25k", "25k–50k", ">50k")


def validate_test_predictions(abt, splits, predictions, summary, version):
    """Đối chiếu phiên bản, ID, mô hình đã chốt, giá thật và số liệu test."""
    for name, frame in (
        ("manifest", splits), ("dự báo", predictions), ("bảng mô hình", summary)
    ):
        if frame.empty or not frame[VERSION].eq(version).fillna(False).all():
            raise ValueError(f"Sai hoặc thiếu phiên bản dữ liệu trong {name}.")

    ids = abt["listing_id"]
    manifest = validate_split_manifest(splits, ids)
    if abt["posting_year"].ge(2026).any() and GROUP_COLUMN not in manifest:
        raise ValueError("ABT từ 2026 cần manifest nhóm xe.")
    if not abt["split_set"].astype("string").reset_index(drop=True).equals(
        manifest["split_set"].reset_index(drop=True).astype("string")
    ):
        raise ValueError("split_set của ABT không khớp manifest.")

    selected = summary.loc[summary["test_evaluated"].eq(True)]
    if len(selected) != 1:
        raise ValueError("Bảng mô hình phải có đúng một mô hình được chấm test.")
    winner = selected.iloc[0]
    if not (
        predictions["model_name"].eq(winner["model_name"]).fillna(False).all()
        and predictions["experiment_id"].eq(
            winner["experiment_stage"].split("_", 1)[0]
        ).fillna(False).all()
        and predictions["split_set"].eq("test").fillna(False).all()
    ):
        raise ValueError("Dự báo phải thuộc mô hình đã chốt và chỉ chứa tập test.")

    cohort = abt.loc[abt["split_set"].eq("test")].set_index("listing_id")
    observed_ids = pd.Index(predictions["listing_id"])
    if (
        observed_ids.dtype != np.dtype("int64")
        or not observed_ids.is_unique
        or len(observed_ids) != len(cohort)
        or not observed_ids.difference(cohort.index).empty
    ):
        raise ValueError("ID dự báo không khớp toàn bộ ID test của ABT.")
    data = predictions.set_index("listing_id").loc[cohort.index, [ACTUAL, PREDICTED]]
    if not np.array_equal(data[ACTUAL].to_numpy(), cohort["price"].to_numpy()):
        raise ValueError("Giá thật trong dự báo không khớp ABT theo listing_id.")
    if data.le(0).any().any():
        raise ValueError("Giá thật và giá dự báo phải dương.")

    metrics = evaluate_regression(data[ACTUAL], data[PREDICTED], int(winner["test_n_features"]))
    for metric in METRICS:
        if not np.isclose(
            getattr(metrics, metric), winner[f"test_{metric}"], rtol=1e-10,
            atol=1e-8, equal_nan=True
        ):
            raise ValueError(f"Số test_{metric} trong bảng mô hình lệch với dự báo.")

    data = data.join(cohort.loc[:, cohort.columns.intersection(SEGMENTS)])
    data[RESIDUAL] = data[ACTUAL] - data[PREDICTED]
    return data, winner, metrics


def segment_errors(data, min_group_n):
    """Nhóm nhỏ vẫn có số dòng và không công bố chỉ số sai số."""
    rows = []
    for column in SEGMENTS:
        if column not in data:
            continue
        for label, group in data.groupby(column, dropna=False, observed=True, sort=True):
            count = len(group)
            row = {"segment": column, "level": str(label), "n": count}
            if count >= min_group_n:
                measured = evaluate_regression(group[ACTUAL], group[PREDICTED], 0)
                row.update(
                    mae_usd=measured.mae,
                    rmse_usd=measured.rmse,
                    mean_residual_usd=group[RESIDUAL].mean(),
                    median_residual_usd=group[RESIDUAL].median(),
                )
            rows.append(row)
    return pd.DataFrame(
        rows, columns=["segment", "level", "n", "mae_usd", "rmse_usd",
                       "mean_residual_usd", "median_residual_usd"]
    )


def price_band_errors(data):
    """Phân tích sai số theo dải giá thật để tách rõ tác động của đuôi giá thấp lên MAPE."""
    frame = data[[ACTUAL, PREDICTED, RESIDUAL]].copy()
    frame["abs_err"] = frame[RESIDUAL].abs()
    frame["ape_pct"] = frame["abs_err"] / frame[ACTUAL] * 100.0
    frame["price_band"] = pd.cut(
        frame[ACTUAL],
        bins=PRICE_BAND_EDGES,
        labels=PRICE_BAND_LABELS,
        right=True,
    )
    total_n = len(frame)
    total_ape = float(frame["ape_pct"].sum())
    rows = []
    for band, group in frame.groupby("price_band", observed=True, sort=True):
        n = len(group)
        rows.append(
            {
                "price_band": str(band),
                "n": int(n),
                "pct_n": float(n / total_n * 100.0) if total_n else np.nan,
                "mae_usd": float(group["abs_err"].mean()),
                "rmse_usd": float(np.sqrt(np.mean(group[RESIDUAL].to_numpy() ** 2))),
                "mape_pct": float(group["ape_pct"].mean()),
                "mdape_pct": float(group["ape_pct"].median()),
                "mape_contribution_pct": (
                    float(group["ape_pct"].sum() / total_ape * 100.0)
                    if total_ape > 0
                    else 0.0
                ),
            }
        )
    return pd.DataFrame(
        rows,
        columns=[
            "price_band",
            "n",
            "pct_n",
            "mae_usd",
            "rmse_usd",
            "mape_pct",
            "mdape_pct",
            "mape_contribution_pct",
        ],
    )


def plot_price_band_errors(band_df, out, subtitle, overall_mape, overall_mdape):
    """Vẽ MAPE vs MdAPE và tỷ trọng đóng góp MAPE theo dải giá thật (300 DPI)."""
    if band_df.empty:
        return None
    labels = band_df["price_band"].astype(str).tolist()
    x = np.arange(len(labels))
    mape = band_df["mape_pct"].to_numpy(dtype=float)
    mdape = band_df["mdape_pct"].to_numpy(dtype=float)
    pct_n = band_df["pct_n"].to_numpy(dtype=float)
    contrib = band_df["mape_contribution_pct"].to_numpy(dtype=float)

    fig, (ax_err, ax_share) = plt.subplots(1, 2, figsize=(12.6, 4.8), layout="constrained")
    try:
        # Cắt trần hiển thị trục Y nếu dải ≤1.5k vọt quá cao để giữ rõ các dải phổ thông.
        sorted_err = np.sort(np.concatenate([mape, mdape]))
        cap = 110.0 if float(mape.max()) > 140.0 else float(max(sorted_err[-1] * 1.25, 10.0))
        mape_plot = np.minimum(mape, cap)
        mdape_plot = np.minimum(mdape, cap)
        w = 0.36
        b1 = ax_err.bar(x - w / 2, mape_plot, width=w, color="#c2410c", label=f"MAPE TB (toàn test: {overall_mape:.1f}%)")
        b2 = ax_err.bar(x + w / 2, mdape_plot, width=w, color="#0f766e", label=f"MdAPE trung vị (toàn test: {overall_mdape:.1f}%)")
        for idx, (bar, val, plotted) in enumerate(zip(b1, mape, mape_plot)):
            clipped = val > cap
            both_clipped = clipped and mdape[idx] > cap
            ax_err.text(
                bar.get_x() + (bar.get_width() * 0.42 if both_clipped else bar.get_width() / 2),
                plotted + cap * 0.02,
                f"{val:.0f}%↑" if clipped else f"{val:.1f}%",
                ha="right" if both_clipped else "center",
                va="bottom",
                fontsize=7.6,
                color="#991b1b" if clipped else "#7c2d12",
                fontweight="bold" if clipped else "normal",
            )
        for idx, (bar, val, plotted) in enumerate(zip(b2, mdape, mdape_plot)):
            clipped = val > cap
            both_clipped = clipped and mape[idx] > cap
            ax_err.text(
                bar.get_x() + (bar.get_width() * 0.58 if both_clipped else bar.get_width() / 2),
                plotted + cap * 0.02,
                f"{val:.0f}%↑" if clipped else f"{val:.1f}%",
                ha="left" if both_clipped else "center",
                va="bottom",
                fontsize=7.6,
                color="#115e59",
                fontweight="bold" if clipped else "normal",
            )
        ax_err.set_xticks(x, labels)
        ax_err.set_xlim(-0.68, len(labels) - 0.35)
        ax_err.set_ylim(0, cap * 1.24)
        ax_err.set(
            xlabel="Dải giá rao thực tế (USD)",
            ylabel="Sai số phần trăm (%)",
            title="MAPE vs MdAPE theo dải giá (lộ đuôi tin trả góp ≤1.5k)",
        )
        ax_err.grid(axis="y", linestyle=":", alpha=0.35)
        ax_err.legend(loc="upper right", fontsize=8.3, frameon=True, facecolor="white", framealpha=0.92)

        s1 = ax_share.bar(x - w / 2, pct_n, width=w, color="#64748b", label="Tỷ trọng số tin test (%)")
        s2 = ax_share.bar(x + w / 2, contrib, width=w, color="#b91c1c", label="Tỷ trọng đóng góp vào tổng MAPE (%)")
        top_share = float(max(pct_n.max(), contrib.max(), 10.0))
        for bar, val in zip(s1, pct_n):
            ax_share.text(
                bar.get_x() + bar.get_width() / 2,
                val + top_share * 0.015,
                f"{val:.1f}%",
                ha="center",
                va="bottom",
                fontsize=7.8,
                color="#334155",
            )
        for bar, val in zip(s2, contrib):
            ax_share.text(
                bar.get_x() + bar.get_width() / 2,
                val + top_share * 0.015,
                f"{val:.1f}%",
                ha="center",
                va="bottom",
                fontsize=7.8,
                color="#991b1b",
                fontweight="bold" if val >= 25.0 else "normal",
            )
        ax_share.set_xticks(x, labels)
        ax_share.set_ylim(0, top_share * 1.30)
        ax_share.set(
            xlabel="Dải giá rao thực tế (USD)",
            ylabel="Tỷ trọng (%)",
            title="Cơ cấu số tin vs Đóng góp vào tổng MAPE",
        )
        ax_share.grid(axis="y", linestyle=":", alpha=0.35)
        ax_share.legend(loc="upper right", fontsize=8.3, frameon=True, facecolor="white", framealpha=0.92)
        fig.suptitle(f"Chẩn đoán sai số phần trăm theo dải giá · {subtitle}", fontsize=11)

        output_path = out / "model_error_by_price_band.png"
        fig.savefig(output_path, dpi=300)
        return output_path
    finally:
        plt.close(fig)


COMPACT_SUMMARY_COLUMNS = (
    "model_id",
    "experiment_stage",
    "model_name",
    "target_mode",
    "train_r2",
    "cv_r2_mean",
    "train_cv_r2_gap",
    "cv_rmse_mean",
    "cv_mae_mean",
    "cv_log_r2_mean",
    "val_r2",
    "val_rmse",
    "test_r2",
    "test_rmse",
    "test_mae",
    "train_time_sec",
)


def _plot_distribution(data, out, subtitle):
    """Biểu đồ phân phối mật độ Thực tế vs Dự báo (Distribution Plot, Bài 05)."""
    actual = data[ACTUAL].to_numpy(dtype=float)
    predicted = data[PREDICTED].to_numpy(dtype=float)
    upper = (
        float(max(np.quantile(actual, 0.995), np.quantile(predicted, 0.995)))
        if len(data) >= 50
        else float(max(actual.max(), predicted.max()))
    )
    lower = 0.0
    if upper <= lower:
        upper = lower + 1.0
    grid = np.linspace(lower, upper, 320)
    med_actual = float(np.median(actual))
    med_pred = float(np.median(predicted))

    fig, ax = plt.subplots(figsize=(8.8, 5.2), layout="constrained")
    try:
        used_kde = False
        if (
            len(data) >= 5
            and np.std(actual) > 0
            and np.std(predicted) > 0
        ):
            try:
                kde_actual = gaussian_kde(actual)(grid)
                kde_pred = gaussian_kde(predicted)(grid)
                ax.plot(
                    grid,
                    kde_actual,
                    color="#1f5a85",
                    linewidth=2.2,
                    label=f"Giá rao thực tế (trung vị {med_actual:,.0f} USD)",
                )
                ax.fill_between(grid, kde_actual, color="#1f5a85", alpha=0.14)
                ax.plot(
                    grid,
                    kde_pred,
                    color="#d95f02",
                    linewidth=2.2,
                    linestyle="--",
                    label=f"Giá dự báo (trung vị {med_pred:,.0f} USD)",
                )
                ax.fill_between(grid, kde_pred, color="#d95f02", alpha=0.12)
                used_kde = True
            except np.linalg.LinAlgError:
                used_kde = False
        if not used_kde:
            bins = min(30, max(5, len(data)))
            ax.hist(
                actual,
                bins=bins,
                range=(lower, upper),
                density=True,
                histtype="step",
                linewidth=2.0,
                color="#1f5a85",
                label=f"Giá rao thực tế (trung vị {med_actual:,.0f} USD)",
            )
            ax.hist(
                predicted,
                bins=bins,
                range=(lower, upper),
                density=True,
                histtype="step",
                linewidth=2.0,
                linestyle="--",
                color="#d95f02",
                label=f"Giá dự báo (trung vị {med_pred:,.0f} USD)",
            )
        ax.axvline(med_actual, color="#1f5a85", linestyle=":", linewidth=1.2, alpha=0.8)
        ax.axvline(med_pred, color="#d95f02", linestyle=":", linewidth=1.2, alpha=0.8)
        clipped = int((actual > upper).sum())
        note = f" · hiển thị tới P99.5 ({clipped:,} tin đuôi trên)" if clipped > 0 else ""
        ax.set(
            xlabel="Giá xe (USD)",
            ylabel="Mật độ phân phối (KDE)" if used_kde else "Mật độ phân phối",
            xlim=(lower, upper),
        )
        ax.set_title(
            f"Phân phối giá thực tế và giá dự báo\n{subtitle}{note}",
            fontsize=11,
        )
        ax.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
        ax.grid(axis="y", linestyle=":", alpha=0.35)
        ax.legend(frameon=True, facecolor="white", framealpha=0.9)
        fig.savefig(out / "model_distribution_actual_vs_predicted.png", dpi=300)
    finally:
        plt.close(fig)


def plot_ablation_summary(summary, out, version):
    """Vẽ đối chứng CV RMSE và Train vs CV R² (kiểm tra Underfit/Overfit)."""
    if len(summary) < 2 or "cv_rmse_mean" not in summary:
        return None
    frame = summary.loc[summary["cv_rmse_mean"].notna()].copy()
    if len(frame) < 2:
        return None
    labels = frame["model_id"].astype(str).tolist()
    y_pos = np.arange(len(labels))
    has_train_r2 = "train_r2" in frame and frame["train_r2"].notna().any()
    has_cv_r2 = "cv_r2_mean" in frame and frame["cv_r2_mean"].notna().any()

    ncols = 2 if has_cv_r2 else 1
    fig, axes = plt.subplots(
        1, ncols, figsize=(13.2 if ncols == 2 else 7.6, max(4.6, 0.45 * len(labels) + 1.4)),
        layout="constrained",
    )
    ax_rmse = axes[0] if ncols == 2 else axes
    try:
        colors = [
            "#1b7837"
            if bool(row.get("test_evaluated", False))
            else ("#2b6cb0" if row.get("model_family") == "Traditional" else "#d97706")
            for _, row in frame.iterrows()
        ]
        rmses = frame["cv_rmse_mean"].to_numpy(dtype=float)
        sorted_rmses = np.sort(rmses)
        second_max = float(sorted_rmses[-2]) if len(sorted_rmses) >= 2 else float(sorted_rmses[-1])
        clip_rmse = second_max * 1.28 if float(rmses.max()) > second_max * 1.65 else None
        plot_rmses = np.minimum(rmses, clip_rmse) if clip_rmse is not None else rmses
        bars = ax_rmse.barh(y_pos, plot_rmses, color=colors, height=0.62)
        ax_rmse.set_yticks(y_pos, labels)
        ax_rmse.invert_yaxis()
        stages = [str(s).split("_", 1)[0] for s in frame.get("experiment_stage", []) if pd.notna(s)]
        stage_span = f"{stages[0]}–{stages[-1]}" if len(stages) >= 2 else "các mô hình"
        ax_rmse.set(
            xlabel="CV RMSE (USD) — càng thấp càng tốt",
            title=f"Đối chứng {stage_span} ({version})",
        )
        ax_rmse.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
        x_rmse_max = float(clip_rmse if clip_rmse is not None else rmses.max())
        ax_rmse.set_xlim(0, x_rmse_max * 1.24)
        ax_rmse.grid(axis="x", linestyle=":", alpha=0.35)
        ax_rmse.legend(
            handles=[
                Patch(facecolor="#2b6cb0", label="Truyền thống (OLS/Ridge)"),
                Patch(facecolor="#d97706", label="Cây / Ensemble"),
                Patch(facecolor="#1b7837", label="Mô hình chốt theo CV"),
            ],
            loc="lower right",
            fontsize=8.2,
            frameon=True,
            facecolor="white",
            framealpha=0.9,
        )
        for bar, value, plotted in zip(bars, rmses, plot_rmses):
            is_clipped = clip_rmse is not None and value > clip_rmse
            ax_rmse.text(
                plotted + x_rmse_max * 0.015,
                bar.get_y() + bar.get_height() / 2,
                f"{value:,.0f} →" if is_clipped else f"{value:,.0f}",
                va="center",
                fontsize=8.5,
                color="#991b1b" if is_clipped else "#111827",
                fontweight="bold" if is_clipped else "normal",
            )

        if ncols == 2:
            ax_r2 = axes[1]
            cv_r2 = frame["cv_r2_mean"].to_numpy(dtype=float)
            tr_r2 = frame["train_r2"].to_numpy(dtype=float) if has_train_r2 else None
            all_r2 = np.concatenate([cv_r2, tr_r2]) if tr_r2 is not None else cv_r2
            r2_floor = -0.25 if float(np.nanmin(all_r2)) < -0.35 else None
            cv_plot = np.maximum(cv_r2, r2_floor) if r2_floor is not None else cv_r2
            if tr_r2 is not None:
                tr_plot = np.maximum(tr_r2, r2_floor) if r2_floor is not None else tr_r2
                h = 0.34
                ax_r2.barh(y_pos - h / 2, tr_plot, height=h, color="#94a3b8", label="Train R² (USD)")
                ax_r2.barh(y_pos + h / 2, cv_plot, height=h, color="#0f766e", label="CV R² (USD)")
                ax_r2.set_title("Chẩn đoán Underfit / Overfit (Train vs CV R²)")
            else:
                ax_r2.barh(y_pos, cv_plot, height=0.58, color="#0f766e", label="CV R² (USD)")
                ax_r2.set_title("Hệ số giải thích CV R² (USD)")
            if r2_floor is not None:
                ax_r2.set_xlim(r2_floor - 0.05, max(1.02, float(np.nanmax(all_r2)) + 0.14))
                for idx, val in enumerate(cv_r2):
                    if val < r2_floor:
                        ax_r2.text(
                            0.02,
                            y_pos[idx],
                            f"← CV R²={val:.2f} (thiếu car_age²)",
                            va="center",
                            fontsize=8.0,
                            color="#991b1b",
                            fontweight="bold",
                        )
            else:
                ax_r2.set_xlim(min(0.0, float(np.nanmin(all_r2)) - 0.05), max(1.02, float(np.nanmax(all_r2)) + 0.14))
            ax_r2.axvline(0, color="#aa3439", linestyle="--", linewidth=1)
            ax_r2.set_yticks(y_pos, [""] * len(labels))
            ax_r2.invert_yaxis()
            ax_r2.set_xlabel("R² trên thang giá USD")
            ax_r2.grid(axis="x", linestyle=":", alpha=0.35)
            ax_r2.legend(loc="upper right", fontsize=8.5, frameon=True, facecolor="white", framealpha=0.9)

        output_path = out / "model_ablation_comparison.png"
        fig.savefig(output_path, dpi=300)
        return output_path
    finally:
        plt.close(fig)


def plot_errors(data, out, subtitle):
    """Vẽ phân tán thực tế–dự báo, phần dư và phân phối mật độ (Bài 05)."""
    upper = float(data[[ACTUAL, PREDICTED]].max().max())
    for name, x, y, x_label, y_label in (
        ("model_actual_vs_predicted.png", ACTUAL, PREDICTED, "Giá rao thực tế (USD)", "Giá dự báo (USD)"),
        ("model_residuals.png", PREDICTED, RESIDUAL, "Giá dự báo (USD)", "Phần dư thực tế − dự báo (USD)"),
    ):
        fig, ax = plt.subplots(figsize=(8.5, 5.4), layout="constrained")
        try:
            points = ax.hexbin(data[x], data[y], gridsize=48, mincnt=1, bins="log", cmap="viridis")
            if y == RESIDUAL:
                ax.axhline(0, color="#aa3439", linestyle="--", linewidth=1)
            else:
                ax.plot([0, upper], [0, upper], color="#aa3439", linestyle="--", linewidth=1)
                ax.set_aspect("equal", adjustable="box")
            ax.set(xlabel=x_label, ylabel=y_label, title=subtitle)
            ax.xaxis.set_major_locator(MaxNLocator(nbins=6))
            ax.yaxis.set_major_locator(MaxNLocator(nbins=6))
            ax.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
            ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
            fig.colorbar(points, ax=ax, label="Số tin trong ô (thang log)")
            fig.savefig(out / name, dpi=300)
        finally:
            plt.close(fig)
    _plot_distribution(data, out, subtitle)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("abt", "splits", "predictions", "summary", "out"):
        parser.add_argument(f"--{flag}", type=Path, required=True)
    parser.add_argument("--dataset-version", required=True)
    parser.add_argument("--min-group-n", default=30, type=int)
    args = parser.parse_args(argv)
    version = args.dataset_version.strip()
    if args.min_group_n < 2 or not version:
        parser.error("Cần nhãn phiên bản và ngưỡng nhóm tối thiểu từ hai tin.")
    if args.out.exists():
        parser.error("Chọn thư mục đầu ra mới.")

    try:
        abt = pd.read_parquet(args.abt)
        summary = pd.read_csv(args.summary)
        data, winner, metrics = validate_test_predictions(
            abt, pd.read_parquet(args.splits), pd.read_parquet(args.predictions),
            summary, version,
        )
    except (KeyError, OSError, ValueError) as error:
        parser.error(str(error))

    args.out.mkdir(parents=True, exist_ok=False)
    model = winner["model_id"]
    identity = {"dataset_version": version, "model_id": model}
    mdape_pct = float((data[RESIDUAL].abs() / data[ACTUAL] * 100.0).median())
    key_rows = [
        {**identity, "key": f"test_{name}", "value": getattr(metrics, name), "unit": unit}
        for name, unit in METRICS.items()
    ]
    key_rows.insert(
        3,
        {**identity, "key": "test_mdape_pct", "value": mdape_pct, "unit": "%"},
    )
    key_numbers = pd.DataFrame(key_rows)
    key_numbers.to_csv(args.out / "m3_key_numbers.csv", index=False, encoding="utf-8-sig")
    segment_errors(data, args.min_group_n).assign(**identity).to_csv(
        args.out / "m3_residual_segments.csv", index=False, encoding="utf-8-sig"
    )
    bands = price_band_errors(data)
    bands.assign(**identity).to_csv(
        args.out / "m3_error_by_price_band.csv", index=False, encoding="utf-8-sig"
    )
    compact_cols = [col for col in COMPACT_SUMMARY_COLUMNS if col in summary.columns]
    if compact_cols:
        summary[compact_cols].to_csv(
            args.out / "m3_ablation_compact.csv", index=False, encoding="utf-8-sig"
        )
    subtitle = f"{model} · {version} · test n={len(data):,}"
    plot_errors(data, args.out, subtitle)
    plot_price_band_errors(bands, args.out, subtitle, float(metrics.mape_pct), mdape_pct)
    plot_ablation_summary(summary, args.out, version)
    hashes = {}
    for name in ("abt", "splits", "predictions", "summary"):
        with getattr(args, name).open("rb") as source:
            hashes[name] = file_digest(source, "sha256").hexdigest()
    test_metrics = {key: getattr(metrics, key) for key in METRICS}
    test_metrics["mdape_pct"] = mdape_pct
    report = {
        **identity,
        "cohort": "test", "min_group_n": args.min_group_n,
        "input_sha256": hashes,
        "test_metrics": {
            key: value if np.isfinite(value) else None for key, value in test_metrics.items()
        },
    }
    (args.out / "residual_run_manifest.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    print(f"[PASS] {model}, {len(data):,} dự báo test · {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
