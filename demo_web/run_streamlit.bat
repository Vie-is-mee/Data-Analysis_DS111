@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ========================================================================
echo   DS111 Nhom 29 - Streamlit App Dinh gia Xe Cu (Checkpoint V1.0)
echo ========================================================================
set "PY_ST=%~dp0..\.venv\Scripts\python.exe"
if not exist "%PY_ST%" set "PY_ST=I:\Python\python.exe"
if not exist "%PY_ST%" set "PY_ST=python"
if not exist "%~dp0artifacts\exp5_model_bundle.joblib" (
  echo [LOI] Chua co checkpoint artifacts\exp5_model_bundle.joblib.
  echo Hay chay build_demo_artifacts.py mot lan truoc khi demo.
  pause
  exit /b 1
)
echo Dang khoi dong Streamlit tai http://127.0.0.1:8501 (khong huan luyen lai)...
"%PY_ST%" -m streamlit run "%~dp0streamlit_app.py" --server.address 127.0.0.1 --server.port 8501 --server.headless false
pause
