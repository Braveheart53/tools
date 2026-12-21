@echo off
rem ===========================================================================
rem  Title     : pyM-code live SIB test runner
rem  Filename  : run_sib_test.bat
rem  Version   : 0.0.5
rem  Author    : William W. Wallace, NRAO/GBO
rem  Attribution: AI-assisted (Claude).
rem
rem  Runs python\sib_test.py with the project environment. All arguments are
rem  passed through, for example:
rem
rem    run_sib_test.bat --check --id 57                      gate only, no port
rem    run_sib_test.bat --sim --id 57 --allow-setup --read 0-7   rehearsal
rem    run_sib_test.bat --port COM1 --id 57 --loopback --echo off   T1
rem    run_sib_test.bat --port COM1 --id 57                  T2 read-only probe
rem
rem  On a real port nothing is transmitted until the answers in
rem  data\sib_test_answers.json allow the requested steps (test plan
rem  docs\xs880_sib_test_plan.pdf, Section 3). Without arguments this file
rem  shows the options and the current gate result for the ID in the
rem  answers file.
rem
rem  REVISION HISTORY
rem  0.0.5  2026-12-20  First version.
rem ===========================================================================
setlocal
cd /d "%~dp0"
if not exist ".env\python.exe" (
    echo The environment is missing - run setup_env.bat first.
    pause
    exit /b 1
)
if "%~1"=="" (
    ".env\python.exe" python\sib_test.py --help
    echo.
    echo ---- safety gate for a read-only probe of the SIB in the answers file ----
    ".env\python.exe" python\sib_test.py --check
    pause
    exit /b 0
)
".env\python.exe" python\sib_test.py %*
set "RC=%ERRORLEVEL%"
echo.
if "%RC%"=="0" echo Finished: PASS
if "%RC%"=="1" echo Finished: FAIL - see the report above
if "%RC%"=="3" echo Finished: REFUSED by the safety gate - complete data\sib_test_answers.json
pause
endlocal & exit /b %RC%
