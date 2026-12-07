@echo off
setlocal
set "H2_LEGACY_ROOT=C:\Forschungsarbeit\H2_Altmodell_20261112"
if not exist "%H2_LEGACY_ROOT%\_version_control\snapshot_manifest.json" (
  echo Die gepruefte Altmodell-Kopie fehlt: %H2_LEGACY_ROOT%
  pause
  exit /b 1
)
echo Altmodell vor Phase A - eigener Server auf Port 8511
"%H2_LEGACY_ROOT%\.venv-gui\Scripts\python.exe" -B "%H2_LEGACY_ROOT%\_version_control\start_legacy_gui.py" %*
if errorlevel 1 pause
