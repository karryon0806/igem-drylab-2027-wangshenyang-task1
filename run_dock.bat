@echo off
setlocal
call "%~dp0..\..\tools\env.bat"
if not exist "%IGEM_VINA%" (
  echo [ERROR] tool bundle not found, check ..\..\tools\env.bat
  pause & exit /b 1
)
cd /d "%~dp0docking"
if not exist ..\prep\receptor.pdbqt (
  echo [ERROR] run run_prep.bat first
  pause & exit /b 1
)
echo.
echo ==== docking with AutoDock Vina ====
"%IGEM_VINA%" --config config.txt > vina_log.txt 2>&1
REM capture Vina's exit code immediately: the following "type" would overwrite it
set "VINA_RC=%ERRORLEVEL%"
type vina_log.txt
if not "%VINA_RC%"=="0" (
  echo [ERROR] docking failed with exit code %VINA_RC%
  pause & exit /b 1
)
echo.
echo [done] docking\vina_out.pdbqt   docking\vina_log.txt
pause
