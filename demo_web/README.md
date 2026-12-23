# DS111 Nhóm 29 – Website Demo & Ứng dụng Định giá Xe Cũ (`demo_web/`)

Thư mục này chứa toàn bộ mã nguồn demo thực nghiệm và định giá trực tiếp từ mô hình chốt **V1.0 (`Exp5_LightGBM_Huber_Reg` + đối chứng `Exp5_Ridge_WearAdjHier`)**, không huấn luyện lại khi trình diễn.

## 1. Kiến trúc các tệp chính

| Tệp / Thư mục | Vai trò |
|---|---|
| `server.py` | Máy chủ HTTP thuần Python (`ThreadingHTTPServer`, cổng `8050`) phục vụ giao diện web tương tác 7 chặng thuyết trình và API `/api/bootstrap`, `/api/predict`, `/api/random-test`, `/api/health`. |
| `static/` | Giao diện frontend (`index.html`, `styles.css`, `studio.css`, `app.js`, `studio.js`), dữ liệu hồ sơ cấu hình dòng xe (`model_profiles.json`), thư viện ECharts cục bộ (`vendor/`) và bộ ảnh biểu đồ nén (`gallery/*.webp`). |
| `streamlit_app.py` | Ứng dụng Streamlit độc lập (cổng `8501`) nạp trực tiếp checkpoint đã lưu (`CylinderModeImputer` → `WearAdjustedHierarchicalEncoder` 5 tầng → `ColumnTransformer` → `LGBMRegressor(huber)` → `BinnedDuanSmearing`), hỗ trợ đối chiếu khớp 100% với tệp dự báo tập Test (`n = 28.999`). |
| `predict_new_car.py` | Công cụ dòng lệnh (CLI) và hàm Python nạp checkpoint để định giá nhanh 1 xe mới. |
| `build_demo_artifacts.py` | Kịch bản tái tạo trọn bộ `artifacts/exp5_model_bundle.joblib`, `artifacts/analytics_data.json` và `artifacts/checkpoint_test_predictions.parquet` từ `ABT V1.0` + `split_manifest_v1.parquet`, kèm kiểm chứng khớp tuyệt đối Test V1.0 (`R² = 0,8153`, `RMSE = 6.374,59 USD`, `MAE = 3.244,36 USD`, `MdAPE = 16,03%`). |
| `build_model_profiles.py` | Tạo `static/model_profiles.json` tổng hợp cấu hình thực tế từng `(hãng, dòng xe)` từ ABT V1.0 để lọc đầu vào hợp lệ trên form định giá. |
| `build_offline_html.py` | Đóng gói một tệp HTML dự phòng tự chứa (nhúng sẵn CSS, font, ECharts, ảnh và kết quả tính sẵn) khi không có Python/mạng. |
| `artifacts/analytics_data.json` | Dữ liệu tổng hợp thực tế V1.0 (không chứa VIN hay thông tin cá nhân) phục vụ toàn bộ biểu đồ tương tác của Web Demo. |

## 2. Khởi chạy cục bộ (Windows PowerShell)

> Lưu ý: Tệp checkpoint `artifacts/exp5_model_bundle.joblib` và `artifacts/checkpoint_test_predictions.parquet` được loại khỏi Git qua `.gitignore` theo quy ước dữ liệu/nhị phân của repo. Nếu chạy lần đầu từ bản clone sạch (đã có `data/processed/used_cars_clean_v1.parquet` và `split_manifest_v1.parquet`), chạy bước 1 trước.

```powershell
# 1. Tạo checkpoint mô hình & dữ liệu demo (chỉ cần chạy 1 lần)
.\.venv\Scripts\python.exe -X utf8 demo_web/build_demo_artifacts.py

# 2. Chạy Website Demo 7 chặng thuyết trình (http://127.0.0.1:8050)
.\.venv\Scripts\python.exe -X utf8 demo_web/server.py --host 127.0.0.1 --port 8050

# 3. Chạy Streamlit App định giá trực tiếp từ checkpoint (http://127.0.0.1:8501)
python -m streamlit run demo_web/streamlit_app.py --server.address 127.0.0.1 --server.port 8501

# 4. Hoặc thử định giá nhanh qua CLI
.\.venv\Scripts\python.exe -X utf8 demo_web/predict_new_car.py --manufacturer toyota --model camry --year 2018 --odometer 65000
```
