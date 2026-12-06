"""Hình slide 2 và 4 của TV1 — số lấy thẳng từ nhật ký làm sạch và Sheet 06, không gõ tay.

Chạy từ gốc repo:
    python -X utf8 workbook/slides_m1/ve_hinh_slide.py data/processed/m1_transform_log.csv workbook/Project_Workbook.xlsx workbook/slides_m1
"""
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from openpyxl import load_workbook

log_path, wb_path, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
BLUE, GRAY, INK, INK2, GRID = "#257de0", "#b8b8b8", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "Segoe UI", "font.size": 12, "axes.edgecolor": GRID,
                     "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK, "text.color": INK})
vn = lambda x: f"{x:,.0f}".replace(",", ".")

# ---- Slide 2: phễu làm sạch theo 3 nhóm bước ----
log = pd.read_csv(log_path)
raw = int(log.rows_before.iloc[0]); final = int(log.rows_after.iloc[-1])
vin = log[log.action.str.contains("VIN")].iloc[0]
miss_end = int(log[log.sheet == "02_Missing"].rows_after.iloc[-1])
stages = [("Dữ liệu gốc", raw), ("Sau xử lý thiếu & odometer lỗi", miss_end),
          ("Sau lọc miền giá/năm/số dặm, tin rác", int(vin.rows_before)), ("Sau gộp tin trùng VIN (ABT V1.0)", final)]
pct = lambda n: str(round(n / raw * 100, 1)).replace(".", ",") + "%"
drops = [None, raw - miss_end, miss_end - int(vin.rows_before), int(vin.rows_before) - final]
fig, ax = plt.subplots(figsize=(10, 4.2), dpi=300)
ys = list(range(len(stages)))[::-1]
ax.barh(ys, [n for _, n in stages], height=0.62, color=BLUE)
ax.set_yticks(ys, [name for name, _ in stages], fontsize=12)
for y, (_, n), d in zip(ys, stages, drops):
    ax.text(n + raw * 0.015, y, f"{vn(n)} ({pct(n)})", va="center", fontsize=12)
    if d:
        ax.text(1.0, y, f"−{vn(d)}", transform=ax.get_yaxis_transform(), va="center", ha="right",
                fontsize=12, color=INK2, fontweight="bold" if d == drops[-1] else "normal")
ax.text(1.0, ys[0], "Bị loại", transform=ax.get_yaxis_transform(), va="center", ha="right", fontsize=11, color=INK2)
ax.set_xlim(0, raw * 1.45); ax.set_xticks([]); ax.tick_params(axis="y", length=0)
for s in ax.spines.values(): s.set_visible(False)
ax.set_title(f"Phễu làm sạch: {vn(raw)} → {vn(final)} tin · {len(log)} bước · giữ {pct(final)}",
             loc="left", fontsize=14, fontweight="bold", pad=12)
fig.text(0.01, 0.015, "Nguồn: m1_transform_log.csv (lần chạy 11, ABT V1.0). Gộp VIN theo manifest của TV3.", fontsize=9, color=INK2)
fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(out / "slide2_pheu_lam_sach.png", dpi=300); plt.close(fig)
# ---- Slide 4: căn cứ chọn biến (Sheet 06, tập train) ----
rows = {}
for r in load_workbook(wb_path, read_only=True)["06_Selection"].iter_rows(values_only=True):
    if r and isinstance(r[0], str) and len(r) > 5 and isinstance(r[5], str):
        rows.setdefault(r[0], r)
odo, logodo = rows["odometer"][4], 0.109  # log_odometer: r² riêng ghi trong cột bằng chứng
assert "10,9%" in rows["log_odometer"][5]
r2_age, r2_sq = 0.062, 0.302
assert "6,2%" in rows["car_age_squared"][5] and "30,2%" in rows["car_age_squared"][5]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4.2), dpi=300, sharey=True)
for ax, labels, vals, cols, title in [
        (a1, ["odometer\n(Giữ)", "log_odometer\n(Bỏ)"], [odo, logodo], [BLUE, GRAY], "Biến số dặm: r² riêng với log_price"),
        (a2, ["car_age", "car_age + car_age²"], [r2_age, r2_sq], [GRAY, BLUE], "Tuổi xe: R² của OLS")]:
    bars = ax.bar(labels, vals, width=0.55, color=cols)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.008, f"{v * 100:.1f}%".replace(".", ","), ha="center", fontsize=13, fontweight="bold")
    ax.set_title(title, loc="left", fontsize=13, fontweight="bold")
    ax.set_ylim(0, 0.36); ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v * 100:.0f}%"))
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0)
fig.text(0.01, 0.01, f"Nguồn: Sheet 06_Selection, tính trên tập train V1.0 (n = 135.352).", fontsize=9, color=INK2)
fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(out / "slide4_chon_bien.png", dpi=300); plt.close(fig)
print("Đã ghi", out / "slide2_pheu_lam_sach.png", "và", out / "slide4_chon_bien.png")


