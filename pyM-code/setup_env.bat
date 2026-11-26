@echo off
rem ===========================================================================
rem  Title     : pyM-code environment setup
rem  Filename  : setup_env.bat
rem  Version   : 0.0.4
rem  Author    : William W. Wallace, NRAO/GBO
rem  Attribution: AI-assisted (Claude).
rem
rem  Creates (or updates) the project-local mamba environment in .env next to
rem  this file, using the mamba that is already installed (Miniforge).
rem  Nothing is installed system-wide or into the base environment.
rem
rem  Usage: double-click, or run from a Command Prompt in this folder.
rem ===========================================================================
setlocal
cd /d "%~dp0"

rem ---- find mamba ----------------------------------------------------------
set "MAMBA="
for %%P in ("%USERPROFILE%\miniforge3" "%USERPROFILE%\mambaforge" ^
            "%ProgramData%\miniforge3" "%LOCALAPPDATA%\miniforge3") do (
    if not defined MAMBA if exist "%%~P\condabin\mamba.bat" set "MAMBA=%%~P\condabin\mamba.bat"
)
if not defined MAMBA (
    for /f "delims=" %%M in ('where mamba.bat 2^>nul') do if not defined MAMBA set "MAMBA=%%M"
)
if not defined MAMBA (
    echo ERROR: mamba was not found. Install Miniforge, or edit MAMBA in this file.
    goto :fail
)
echo Using mamba: %MAMBA%

rem ---- create or update the environment -----------------------------------
if exist ".env\python.exe" (
    echo Updating existing environment in "%CD%\.env" ...
    call "%MAMBA%" env update -y -p "%CD%\.env" -f environment.yml --prune
) else (
    echo Creating environment in "%CD%\.env" ...
    call "%MAMBA%" env create -y -p "%CD%\.env" -f environment.yml
)
if errorlevel 1 goto :fail

rem ---- pyM-code is plain scripts in this folder: nothing to install ---------
rem  (0.0.1-0.0.3 installed a package; remove that if an old env has it)
".env\python.exe" -m pip uninstall -y pymcode >nul 2>&1

".env\python.exe" python\pymcode.py --version
echo.
echo Done. Next:
echo   run_pymcode.bat          start the program
echo   list_ports.bat           list serial adapters (saves ports_report.txt)
echo   run_tests.bat            run the test suite
goto :end

:fail
echo.
echo Setup FAILED - see the messages above.
:end
echo.
pause
endlocal
