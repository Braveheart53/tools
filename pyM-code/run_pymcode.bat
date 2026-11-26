@echo off
rem ===========================================================================
rem  Title     : pyM-code launcher
rem  Filename  : run_pymcode.bat
rem  Version   : 0.0.2
rem  Author    : William W. Wallace, NRAO/GBO (wwallace@nrao.edu)
rem  Attribution: AI-assisted (Claude).
rem
rem  Starts the GUI with the project environment. Extra arguments are passed
rem  through, e.g.  run_pymcode.bat --sim   or   run_pymcode.bat --backend d2xx
rem ===========================================================================
setlocal
cd /d "%~dp0"
if not exist ".env\python.exe" (
    echo The environment is missing - run setup_env.bat first.
    pause
    exit /b 1
)
".env\python.exe" -m pymcode %*
endlocal
