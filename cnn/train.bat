@echo off
setlocal
cd /d "%~dp0"
set "PY=%LOCALAPPDATA%\ACAI_vision_v1\Scripts\python.exe"
if not exist "%PY%" (echo First run install.bat & pause & exit /b 1)
"%PY%" scripts\validate.py
if errorlevel 1 (echo Data validation failed & pause & exit /b 1)
"%PY%" scripts\train.py --epochs 35
if errorlevel 1 (echo Training failed & pause & exit /b 1)
echo Training complete. Check models\ and reports\
pause
