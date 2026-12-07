@echo off
REM ===========================================================================
REM  run_all.bat - 一键跑完整条流程（第 2、3、5、6、7 步）
REM  双击即可。每一步都会打印标题，跑完停在 "ALL DONE"。
REM ===========================================================================
setlocal
call "%~dp0..\..\tools\env.bat"
set "PATH=%IGEM_PYLIB%\openbabel\bin;%PATH%"
set "PYTHONPATH=%IGEM_PYLIB%"

echo.
echo ################ STEP 2/7  split receptor + ligand (PyMOL) ################
cd /d "%~dp0prep"
"%IGEM_PYTHON%" 01_extract.py
if errorlevel 1 goto :err

echo.
echo ################ STEP 3/7  convert to PDBQT (Open Babel) ##################
"%IGEM_OBABEL%" receptor.pdb -O receptor.pdbqt -xr
if errorlevel 1 goto :err
"%IGEM_OBABEL%" ligand.pdb -O ligand.pdbqt -p 7.4 --partialcharge gasteiger
if errorlevel 1 goto :err

echo.
echo ################ STEP 5/7  docking (AutoDock Vina) ########################
cd /d "%~dp0docking"
"%IGEM_VINA%" --config config.txt > vina_log.txt 2>&1
set "RC=%ERRORLEVEL%"
type vina_log.txt
if not "%RC%"=="0" goto :err

echo.
echo ################ STEP 6/7  RMSD (Python) #################################
cd /d "%~dp0analysis"
"%IGEM_PYTHON%" rmsd.py
if errorlevel 1 goto :err

echo.
echo ################ STEP 7/7  figures (PyMOL, 3 scripts, ~1-2 min) ##########
cd /d "%~dp0"
"%IGEM_PYTHON%" -m pymol -cq pymol\fig1.pml
if errorlevel 1 goto :err
"%IGEM_PYTHON%" -m pymol -cq pymol\fig2.pml
if errorlevel 1 goto :err
"%IGEM_PYTHON%" -m pymol -cq pymol\fig3.pml
if errorlevel 1 goto :err

echo.
echo ################ POST-PROCESS  annotate figures (Pillow) #################
"%IGEM_PYTHON%" postprocess.py
if errorlevel 1 goto :err

echo.
echo ================================ ALL DONE ================================
echo  figures\figure1_overview.png
echo  figures\figure2_superposition.png
echo  figures\figure3_closeup.png
echo  analysis\rmsd_report.txt
pause
exit /b 0

:err
echo.
echo [ERROR] a step failed - scroll up to see which one
pause
exit /b 1
