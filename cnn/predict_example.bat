@echo off
setlocal
cd /d "%~dp0"
set "PY=%LOCALAPPDATA%\ACAI_vision_v1\Scripts\python.exe"
if not exist "%PY%" (echo First run install.bat & pause & exit /b 1)
if not exist models\composition_cnn.pt (echo First run train.bat & pause & exit /b 1)
set "IMAGE="
for %%f in (dataset\raw\3\*.jpg) do if not defined IMAGE set "IMAGE=%%f"
if not defined IMAGE (echo No sample image & pause & exit /b 1)
"%PY%" scripts\predict.py "%IMAGE%"
pause
