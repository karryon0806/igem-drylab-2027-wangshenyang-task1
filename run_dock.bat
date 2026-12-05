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
type vina_log.txt
if errorlevel 1 ( echo [ERROR] docking failed & pause & exit /b 1 )
echo.
echo [done] docking\vina_out.pdbqt   docking\vina_log.txt
pause
