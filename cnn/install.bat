@echo off
setlocal EnableExtensions
cd /d "%~dp0"
set "VENV=%LOCALAPPDATA%\ACAI_vision_v1"
echo ==========================================================
echo AI Circuit Assistant CNN - Installer v1.4.1
echo Existing Python 3.12 environment is reused when working.
echo ==========================================================
where powershell.exe >nul 2>&1
if errorlevel 1 (
  echo [ERROR] Windows PowerShell not found.
  pause
  exit /b 1
)
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\bootstrap_uv.ps1" -EnvDir "%VENV%" -ProjectDir "%~dp0."
if errorlevel 1 goto :error
echo.
echo [OK] Installation completed. Use predict_new_photo.bat or train.bat.
pause
exit /b 0
:error
echo.
echo [ERROR] Setup failed. Run diagnose_install.bat for details.
echo [INFO] Log: %LOCALAPPDATA%\ACAI_Runtime\logs\vision_v14_install.log
pause
exit /b 1
