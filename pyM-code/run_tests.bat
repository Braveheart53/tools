@echo off
rem ===========================================================================
rem  Title     : pyM-code test runner
rem  Filename  : run_tests.bat
rem  Version   : 0.0.2
rem  Author    : William W. Wallace, NRAO/GBO (wwallace@nrao.edu)
rem  Attribution: AI-assisted (Claude).
rem
rem  Runs the test suite (no hardware needed). To include the live FTDI
rem  check, which never transmits:  set PYMCODE_HW_PORT=COM1  first.
rem ===========================================================================
setlocal
cd /d "%~dp0"
if not exist ".env\python.exe" (
    echo The environment is missing - run setup_env.bat first.
    pause
    exit /b 1
)
".env\python.exe" -m pytest -rs
pause
endlocal
