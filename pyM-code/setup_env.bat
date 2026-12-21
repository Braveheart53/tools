@echo off
rem ===========================================================================
rem  Title     : pyM-code environment setup
rem  Filename  : setup_env.bat
rem  Version   : 0.0.5
rem  Author    : William W. Wallace, NRAO/GBO
rem  Attribution: AI-assisted (Claude).
rem
rem  Creates (or updates) the project-local mamba environment in .env next to
rem  this file, using the mamba that is already installed (Miniforge).
rem  Nothing is installed system-wide or into the base environment.
rem  Install Miniforge first if needed: see docs\INSTALL.md.
rem
rem  Usage:   setup_env.bat              Python 3.12 (environment.yml)
rem           setup_env.bat 3.8          Python 3.8  (envs\environment_py38.yml)
rem           setup_env.bat 3.14         Python 3.14 (envs\environment_py314.yml)
rem           setup_env.bat 3.15         Python 3.15 (envs\environment_py315.yml)
rem  Changing the Python version of an existing .env: delete the .env folder
rem  first, then run this file again.
rem
rem  REVISION HISTORY
rem  0.0.5  2026-12-20  Optional Python version argument (3.8/3.12/3.14/3.15).
rem  0.0.4  2026-11-26  python\ layout; removes the old 0.0.1-0.0.3 package.
rem ===========================================================================
setlocal
cd /d "%~dp0"

rem ---- choose the environment file -----------------------------------------
set "YML=environment.yml"
if not "%~1"=="" (
    set "VER=%~1"
    call set "TAG=%%VER:.=%%"
    call set "YML=envs\environment_py%%TAG%%.yml"
)
if not exist "%YML%" (
    echo ERROR: %YML% not found. Supported versions: 3.8 3.12 3.14 3.15
    goto :fail
)
echo Environment file: %YML%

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
    echo ERROR: mamba was not found. Install Miniforge ^(docs\INSTALL.md^),
    echo        or edit MAMBA in this file.
    goto :fail
)
echo Using mamba: %MAMBA%

rem ---- create or update the environment -----------------------------------
if exist ".env\python.exe" (
    echo Updating existing environment in "%CD%\.env" ...
    call "%MAMBA%" env update -y -p "%CD%\.env" -f "%YML%" --prune
) else (
    echo Creating environment in "%CD%\.env" ...
    call "%MAMBA%" env create -y -p "%CD%\.env" -f "%YML%"
)
if errorlevel 1 goto :fail

rem ---- pyM-code is plain scripts in this folder: nothing to install ---------
rem  (0.0.1-0.0.3 installed a package; remove that if an old env has it)
".env\python.exe" -m pip uninstall -y pymcode >nul 2>&1

".env\python.exe" --version
".env\python.exe" python\pymcode.py --version
echo.
echo Done. Next:
echo   run_pymcode.bat          start the program
echo   list_ports.bat           list serial adapters (saves ports_report.txt)
echo   run_tests.bat            run the test suite
echo   run_sib_test.bat         live SIB test runner (see the test plan)
goto :end

:fail
echo.
echo Setup FAILED - see the messages above.
:end
echo.
pause
endlocal
