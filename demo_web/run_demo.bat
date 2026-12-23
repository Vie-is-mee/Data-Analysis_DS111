@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ========================================================================
echo   DS111 Nhom 29 - Web Demo Dinh gia & Truc quan hoa Xe Cu (V1.0)
echo ========================================================================
set "PY=%~dp0..\.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=%~dp0..\Data-Analysis_DS111\.venv\Scripts\python.exe"
if not exist "%~dp0artifacts\exp5_model_bundle.joblib" (
  echo [1/2] Chua co goi mo hinh V1.0, dang huan luyen va xuat artifacts...
  "%PY%" -X utf8 "%~dp0build_demo_artifacts.py"
  if errorlevel 1 (
    echo [LOI] Khong the tao artifacts. Kiem tra lai moi truong .venv.
    pause
    exit /b 1
  )
)
echo [2/2] Dang khoi dong may chu tai http://127.0.0.1:8050 ...
start "" "http://127.0.0.1:8050"
"%PY%" -X utf8 "%~dp0server.py" --host 127.0.0.1 --port 8050
pause
