@echo off
setlocal
cd /d "%~dp0"
set "PY=%LOCALAPPDATA%\ACAI_vision_v1\Scripts\python.exe"
if not exist "%PY%" (echo First run install.bat & pause & exit /b 1)
if not exist models\composition_cnn.pt (echo First run train.bat & pause & exit /b 1)
"%PY%" scripts\predict_dialog.py
if errorlevel 1 pause
