"""Xuất riêng các sheet kỹ thuật của TV3."""

import math
import os
import textwrap
import warnings
from pathlib import Path
from uuid import uuid4

import numpy as np
import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from src.models.model_registry import ModelRegistry

TRACKING_SHEETS = (
    "08_Experiment_Tracking",
    "08b_VIF_Feature_Ranking",
    "08c_Metrics_Explanation",
    "08d_Full_Metrics",
)

COMPACT_TRACKING_COLUMNS = (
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
    "notes",
)

_METRICS = [
    (
        "R²",
        "1 − SS_res / SS_tot. SS_res là tổng bình phương phần dư. SS_tot đo độ lệch quanh trung bình y của tập đang đánh giá.",
    ),
    (
        "Adjusted R²",
        "1 − (1 − R²)(n − 1)/(n − p − 1). Ô trống khi nhãn hằng hoặc n ≤ p + 1. Với cây, p là số cột đầu vào chứ không đại diện bậc tự do của mô hình.",
    ),
    (
        "MSE / RMSE / MAE",
        "MSE = SS_res / n; RMSE = √MSE (cùng đơn vị USD, phạt mạnh sai số lớn ở đuôi); MAE = trung bình |sai số|. Các cột train/val/test chính tính bằng USD.",
    ),
    (
        "Kiểm tra Underfit / Overfit",
        "So train_r2 với cv_r2_mean (train_cv_r2_gap) và train_rmse với cv_rmse_mean (cv_train_rmse_gap). Cả hai cùng kém là Underfit; train cao vượt trội còn CV thấp là Overfit.",
    ),
    (
        "MAPE (%) & MdAPE (%)",
        "MAPE là trung bình |phần dư / giá thực| × 100, rất nhạy với đuôi giá thấp (2,4% tin ≤1.500 USD chứa nhiều tin trả góp hàng tháng đóng góp 37,3% tổng MAPE V1.0). MdAPE (trung vị sai số phần trăm, 16,0% trên Test V1.0) phản ánh sát hơn sai số xe phổ thông.",
    ),
    (
        "Exp0 vs Exp1 trên cùng tập sạch",
        "Exp0 (year, odometer gốc CSV) và Exp1 (car_age = 2026 − year, odometer) cùng đánh giá trên 193.399 ID sạch để so sánh công bằng; vì posting_year=2026 là hằng số nên OLS bất biến với phép tịnh tiến. Tác động thực của làm sạch thể hiện ở việc loại 102.052 tin rác/trùng VIN và mức giảm −137 USD RMSE từ v0.9 sang V1.0 trên đúng 28.999 xe test.",
    ),
    (
        "Exp2_OLS (R² USD âm) & Exp3B_OLS vs Exp4_OLS",
        "Exp2_OLS chưa có car_age² nên ngoại suy tuyến tính trên log_price ở xe cổ/xe chạy nhiều bị hàm mũ exp() khuếch đại làm R² USD âm (dù log R² ~0,41); bổ sung car_age² ở Exp2_OLS_AgeSquared lập tức đưa CV RMSE từ 27.740 xuống 11.125 USD. Exp3B_OLS và Exp4_OLS trùng chỉ số tới chữ số cuối vì cả hai cố tình dùng cùng bộ biến tuyến tính chuẩn (đã gồm sẵn car_age², odometer gốc, year_era, seller_type) để Exp4 tách thuần so sánh giữa các họ mô hình (OLS / Ridge / Tree / RF / LightGBM).",
    ),
    (
        "Cờ condition_missing",
        "Kiểm tra chéo trên 135.352 dòng train V1.0 cho thấy condition_missing trùng khớp 100% (0 dòng lệch) với condition_clean == 'unknown', vốn đã được đưa vào mô hình trong bước mã hóa condition_clean; thêm riêng sẽ gây đa cộng tuyến hoàn hảo (VIF = ∞).",
    ),
    (
        "Thang log",
        "Cột *_log_* đo trực tiếp trên log tự nhiên trước nghịch đảo. MAPE theo log không diễn giải bằng phần trăm USD.",
    ),
    (
        "Hiệu chỉnh Duan (toàn cục & phân vị)",
        "Dự báo USD = exp(dự báo log) × hệ số Duan từ phần dư OOF trên train. Nhánh Exp5 dùng Duan theo 10 phân vị dự báo để xử lý phương sai không đồng nhất giữa xe phổ thông và xe cổ.",
    ),
    (
        "Exp5 — Phần dư hao mòn phân cấp",
        "Khớp đường hao mòn cơ sở (tuổi gãy khúc 15/25, odometer gốc, xi-lanh) trong từng fold train rồi co mượt Bayes phân cấp 5 tầng (Hãng → Hãng|Kiểu → Hãng|Gốc1 → Hãng|Gốc2 → Hãng|Dòng) kèm nhánh đời xe (Hãng|Gốc1|Đời xe) theo GroupKFold; so trực tiếp với Target Encoding phẳng.",
    ),
    (
        "Tuyến tính theo tham số & Đa thức",
        "Thực nghiệm V1.0 xác nhận ln(P) = ln(P₀) − k×car_age + k₂×car_age² − γ×odometer vượt trội giả thuyết log_odometer ban đầu (tránh điểm đòn bẩy của 1,6% xe <1.000 dặm) và bắt được vùng xe cổ tăng giá.",
    ),
    (
        "VIF và ranking",
        "VIF > 5 cảnh báo, > 10 nghiêm trọng. OLS/Ridge dùng cùng mẫu train và cùng biến đã chuẩn hóa. Dấu hệ số mô tả liên hệ có điều kiện.",
    ),
    (
        "Chọn mô hình",
        "Xếp theo RMSE USD trung bình của CV trên train. Validation phá hòa. Chỉ mô hình đã chốt có số đo test.",
    ),
    (
        "Phiên bản dữ liệu",
        "Kết quả mang tiền tố mock chỉ dùng kiểm thử. Manifests chia tập và dataset_version xác định lần chạy.",
    ),
]


def _write_table(sheet, frame, start=1, *, max_width=35):
    headers = list(frame.columns)
    for row_index, values in enumerate(
        (headers, *frame.itertuples(index=False, name=None)), start
    ):
        for col_index, value in enumerate(values, 1):
            cell = sheet.cell(row_index, col_index)
            if isinstance(value, (float, np.floating)) and math.isinf(value):
                value = "∞" if value > 0 else "−∞"
            cell.value = None if pd.isna(value) else value
            if isinstance(value, str):
                cell.data_type = "s"
            if row_index == start:
                cell.fill = PatternFill("solid", fgColor="17425F")
                cell.font = Font(color="FFFFFF", bold=True)
            elif isinstance(value, (float, np.floating)):
                cell.number_format = "#,##0.0000" if abs(value) < 100 else "#,##0.00"
            cell.alignment = Alignment(vertical="center", wrap_text=True)

    for index, column in enumerate(headers, 1):
        letter = get_column_letter(index)
        lengths = [
            len(column),
            *(len(str(value)) for value in frame[column] if pd.notna(value)),
        ]
        width = min(max(max(lengths) + 3, 12), max_width)
        sheet.column_dimensions[letter].width = max(
            sheet.column_dimensions[letter].width, width
        )
    for row in sheet.iter_rows(
        min_row=start, max_row=start + len(frame), max_col=len(headers)
    ):
        lines = max(
            len(
                textwrap.wrap(
                    str(cell.value),
                    max(8, int(sheet.column_dimensions[cell.column_letter].width) - 3),
                )
            )
            if cell.value is not None
            else 1
            for cell in row
        )
        sheet.row_dimensions[row[0].row].height = max(20, 15 * lines + 5)


def export_experiment_tracking_to_excel(
    registry: ModelRegistry,
    vif_df: pd.DataFrame,
    ranking_df: pd.DataFrame,
    workbook_path: Path,
) -> Path:
    path = Path(workbook_path)
    if path.exists():
        # Nếu openpyxl phát hiện thành phần mà nó sẽ loại bỏ, giữ file nguồn.
        with warnings.catch_warnings():
            warnings.filterwarnings("error", category=UserWarning, module="openpyxl")
            book = load_workbook(path)
    else:
        book = Workbook()
        book.remove(book.active)
    for name in TRACKING_SHEETS:
        position = book.index(book[name]) if name in book else len(book.sheetnames)
        if name in book:
            book.remove(book[name])
        book.create_sheet(name, position)
    summary, diagnostics, explanation, full_sheet = (book[name] for name in TRACKING_SHEETS)

    results = registry.to_summary_dataframe()
    compact_cols = [c for c in COMPACT_TRACKING_COLUMNS if c in results.columns]
    compact = results[compact_cols] if compact_cols else results
    _write_table(summary, compact, max_width=46)
    summary.auto_filter.ref = summary.dimensions
    summary.freeze_panes = "B2"
    _write_table(diagnostics, vif_df)
    _write_table(diagnostics, ranking_df, start=len(vif_df) + 4)
    note_start = len(vif_df) + len(ranking_df) + 7
    note_span = max(min(len(ranking_df.columns), 8), 2)
    note_rows = [
        ("Ghi chú đối chiếu", "Giải thích"),
        (
            "Phạm vi mẫu Sheet 08b",
            "VIF và bảng xếp hạng chỉ tính trên các dòng tập train có cylinders quan sát thực (cylinders_was_missing == False; n = 100.667 ở V1.0), chưa đưa car_age² để khớp tuyệt đối 52/52 với ranking M2 (feature_ranking_m2.csv).",
        ),
        (
            "Khác biệt so với Sheet 06 (TV1)",
            "Sheet 06 tính VIF trên toàn bộ 135.352 dòng train (gồm xi-lanh đã điền) và có thêm car_age², nên giá trị VIF khác nhẹ (vd. odometer 1,32 ở 08b vs 2,41 ở 06; year/car_age 128.944 vs 123.347). Cả hai đều kết luận bỏ year và mọi biến còn lại VIF thấp; khi trích lên slide chỉ dùng thống nhất một bảng.",
        ),
    ]
    for offset, (label, detail) in enumerate(note_rows):
        row_idx = note_start + offset
        c_label = diagnostics.cell(row_idx, 1, label)
        c_detail = diagnostics.cell(row_idx, 2, detail)
        if note_span > 2:
            diagnostics.merge_cells(
                start_row=row_idx, start_column=2, end_row=row_idx, end_column=note_span
            )
        for cell in (c_label, c_detail):
            cell.data_type = "s"
            cell.alignment = Alignment(vertical="center", wrap_text=True)
            if offset == 0:
                cell.fill = PatternFill("solid", fgColor="17425F")
                cell.font = Font(color="FFFFFF", bold=True)
        if offset > 0:
            c_label.font = Font(bold=True)
            diagnostics.row_dimensions[row_idx].height = 42
        else:
            diagnostics.row_dimensions[row_idx].height = 22
    diagnostics.freeze_panes = "B2"
    _write_table(
        explanation,
        pd.DataFrame(_METRICS, columns=["Chỉ số", "Cách đọc"]),
        max_width=85,
    )
    explanation.freeze_panes = "A2"
    _write_table(full_sheet, results, max_width=46)
    full_sheet.auto_filter.ref = full_sheet.dimensions
    full_sheet.freeze_panes = "B2"

    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(f".{path.stem}.{uuid4().hex}.xlsx")
    try:
        book.save(temp)
        os.replace(temp, path)
    finally:
        book.close()
        temp.unlink(missing_ok=True)
    return path
