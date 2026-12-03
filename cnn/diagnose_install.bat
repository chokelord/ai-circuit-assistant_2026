@echo off
setlocal
set "PY=%LOCALAPPDATA%\ACAI_vision_v1\Scripts\python.exe"
set "UV=%LOCALAPPDATA%\ACAI_Runtime\uv_0.13.10\uv.exe"
set "LOG=%LOCALAPPDATA%\ACAI_Runtime\logs\vision_v14_install.log"
echo ================ AI Model installer diagnostics ================
if exist "%PY%" (
 echo [CHECK] Project Python executable exists:
 echo %PY%
 "%PY%" --version
 echo [CHECK] Python exit code: %ERRORLEVEL%
 "%PY%" "%~dp0tools\env_probe.py" --minimal
) else (
 echo [WARN] Project venv Python executable is missing.
)
echo.
echo [CHECK] Any installed Python:
where python 2>nul
where py 2>nul
if exist "%UV%" "%UV%" --version
echo.
if exist "%LOG%" (
 echo [CHECK] Recent installation logs:
 powershell.exe -NoProfile -Command "Get-Content -LiteralPath '%LOG%' -Tail 80"
) else echo [WARN] No v1.4 installation log found.
echo.
echo Share the last error lines if still failing, excluding private user paths if desired.
pause
