@echo off
rem ===========================================================================
rem  Title     : pyM-code serial port report
rem  Filename  : list_ports.bat
rem  Version   : 0.0.2
rem  Author    : William W. Wallace, NRAO/GBO (wwallace@nrao.edu)
rem  Attribution: AI-assisted (Claude).
rem
rem  Lists every serial port with its USB VID:PID, the adapter pyM-code
rem  recognises, and any FTDI D2XX devices. The same text is saved to
rem  ports_report.txt in this folder. Nothing is sent to any port.
rem  Requires setup_env.bat to have been run once.
rem ===========================================================================
setlocal
cd /d "%~dp0"
if not exist ".env\python.exe" (
    echo The environment is missing - run setup_env.bat first.
    pause
    exit /b 1
)
(
    echo pyM-code port report  %DATE% %TIME%
    echo.
    ".env\python.exe" -m pymcode --list-ports
    echo.
    echo ---- Windows PnP details for USB serial devices ----
    powershell -NoProfile -Command "Get-PnpDevice -PresentOnly | Where-Object { ($_.Class -eq 'Ports') -or (($_.InstanceId -like 'USB*') -and ($_.FriendlyName -match 'serial|uart|rs-?232')) } | Format-Table -AutoSize FriendlyName, Manufacturer, InstanceId | Out-String -Width 220"
) > ports_report.txt 2>&1
type ports_report.txt
echo.
echo Saved to "%CD%\ports_report.txt"
pause
endlocal
