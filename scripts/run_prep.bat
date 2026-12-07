@echo off
REM ===========================================================================
REM  run_prep.bat - steps 2 and 3: split the structure and convert to PDBQT
REM  Double-click from anywhere; paths are resolved relative to this file.
REM ===========================================================================
setlocal
call "%~dp0..\..\..\tools\env.bat"
if not exist "%IGEM_VINA%" (
  echo [ERROR] tool bundle not found, check tools\env.bat
  pause & exit /b 1
)
set "PATH=%IGEM_PYLIB%\openbabel\bin;%PATH%"
set "PYTHONPATH=%IGEM_PYLIB%"
cd /d "%~dp0..\prep"

if not exist 3PTB.pdb (
  echo [ERROR] prep\3PTB.pdb missing. Download it from https://files.rcsb.org/download/3PTB.pdb
  pause & exit /b 1
)

echo.
echo ==== step 2/7  split receptor / ligand with PyMOL ====
"%IGEM_PYTHON%" 01_extract.py
if errorlevel 1 ( echo [ERROR] extraction failed & pause & exit /b 1 )

echo.
echo ==== step 3/7  convert to PDBQT with Open Babel ====
"%IGEM_OBABEL%" receptor.pdb -O receptor.pdbqt -xr
if errorlevel 1 ( echo [ERROR] receptor conversion failed & pause & exit /b 1 )
"%IGEM_OBABEL%" ligand.pdb -O ligand.pdbqt -p 7.4 --partialcharge gasteiger
if errorlevel 1 ( echo [ERROR] ligand conversion failed & pause & exit /b 1 )

echo.
echo [done] prep\receptor.pdbqt  prep\ligand.pdbqt
pause
