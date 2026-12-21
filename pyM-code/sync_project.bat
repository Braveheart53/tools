@echo off
rem ===========================================================================
rem  Title     : pyM-code two-computer sync (Google Drive)
rem  Filename  : sync_project.bat
rem  Version   : 0.0.6
rem  Author    : William W. Wallace, NRAO/GBO
rem  Attribution: AI-assisted (Claude).
rem
rem  Keeps the project folder on both computers (laptop and desktop) at the
rem  same release by copying it through one Google Drive folder:
rem
rem      G:\My Drive\Claude\Projects\pyM-code
rem
rem  (Google Drive for desktop uploads/downloads it in the background.)
rem
rem  Usage:  sync_project.bat push    this computer  -> Google Drive
rem          sync_project.bat pull    Google Drive   -> this computer
rem          sync_project.bat check   compare this computer with the manifest
rem
rem  Rules: newer files win in both directions (robocopy /XO) and nothing is
rem  ever deleted. Never copied: .env, .envs (Python environments), caches,
rem  LaTeX by-products, ports_report.txt. "push" writes SYNC_MANIFEST.txt
rem  (version, computer, time, size and SHA-256 of every file); "pull" and
rem  "check" compare against it. Push after each release, pull before
rem  working on the other computer.
rem
rem  REVISION HISTORY
rem  0.0.6  2026-12-20  :check and :manifest hash with .NET and clear an
rem                     inherited PSModulePath, so they work when started
rem                     from PowerShell 7; errors now count as failures
rem                     (0.0.5 could report a false 'All files match').
rem  0.0.5  2026-12-20  First version.
rem ===========================================================================
setlocal
cd /d "%~dp0"
set "DRIVE=G:\My Drive\Claude\Projects\pyM-code"
set "XD=.env .envs __pycache__ .pytest_cache"
set "XF=*.aux *.log *.fls *.fdb_latexmk *.toc *.out ports_report.txt SYNC_MANIFEST.txt"

if /i "%~1"=="push"  goto :push
if /i "%~1"=="pull"  goto :pull
if /i "%~1"=="check" goto :check
echo Usage: sync_project.bat push ^| pull ^| check
echo Sync folder: %DRIVE%
pause
exit /b 2

:push
if not exist "G:\My Drive\Claude" (
    echo ERROR: G:\My Drive\Claude not found - is Google Drive for desktop running?
    goto :fail
)
echo Pushing "%CD%" -^> "%DRIVE%" ...
robocopy "%CD%" "%DRIVE%" /E /XO /XD %XD% /XF %XF% /R:2 /W:2 /NP /NDL
if errorlevel 8 goto :fail
call :manifest "%DRIVE%" || goto :fail
echo Push done. Google Drive uploads the files in the background.
goto :end

:pull
if not exist "%DRIVE%\SYNC_MANIFEST.txt" (
    echo ERROR: "%DRIVE%\SYNC_MANIFEST.txt" not found - push from the other computer first.
    goto :fail
)
echo Pulling "%DRIVE%" -^> "%CD%" ...
robocopy "%DRIVE%" "%CD%" /E /XO /XD %XD% /XF %XF% /R:2 /W:2 /NP /NDL
if errorlevel 8 goto :fail
goto :check

:check
rem  0.0.6: hashes with .NET only (no Get-FileHash, which is missing when
rem  this runs from PowerShell 7 and the inherited PSModulePath points at
rem  pwsh modules); any error counts as a failure, never as a match.
set "PSModulePath="
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "$ErrorActionPreference = 'Stop'; $bad = 0; $n = 0;" ^
  "function Get-Sha16([string]$p) { $s = [IO.File]::OpenRead($p); try { [BitConverter]::ToString([Security.Cryptography.SHA256]::Create().ComputeHash($s)).Replace('-', '').Substring(0, 16) } finally { $s.Dispose() } }" ^
  "try { $m = [IO.File]::ReadAllLines('%DRIVE%\SYNC_MANIFEST.txt') } catch { 'ERROR: cannot read the manifest: ' + $_.Exception.Message; exit 1 }" ^
  "$m[0..5] | ForEach-Object { '  ' + $_ };" ^
  "foreach ($l in $m[8..($m.Count - 1)]) { if (-not $l) { continue }; $n++;" ^
  "  $p = $l -split '  ', 3; $f = [IO.Path]::Combine('%CD%', $p[2]);" ^
  "  try { if (-not [IO.File]::Exists($f)) { 'MISSING  ' + $p[2]; $bad++ } elseif ((Get-Sha16 $f) -ne $p[0]) { 'DIFFERS  ' + $p[2]; $bad++ } }" ^
  "  catch { 'ERROR    ' + $p[2] + ': ' + $_.Exception.Message; $bad++ } };" ^
  "if ($n -eq 0) { 'ERROR: the manifest lists no files.'; exit 1 }" ^
  "if ($bad) { [string]$bad + ' of ' + $n + ' file(s) missing, different or unreadable (a newer local file is normal).'; exit 1 }" ^
  "'All ' + $n + ' files match the manifest.'"
goto :end

:manifest
rem  %1 = folder to describe; writes SYNC_MANIFEST.txt there (.NET only, as
rem  in :check, so it works from PowerShell 7 too).
set "PSModulePath="
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "$ErrorActionPreference = 'Stop'; $d = '%~1';" ^
  "function Get-Sha16([string]$p) { $s = [IO.File]::OpenRead($p); try { [BitConverter]::ToString([Security.Cryptography.SHA256]::Create().ComputeHash($s)).Replace('-', '').Substring(0, 16) } finally { $s.Dispose() } }" ^
  "$v = ([regex]::Match([IO.File]::ReadAllText('%CD%\python\pymcode.py'), '__version__ = \x22([0-9A-Za-z.+-]+)\x22')).Groups[1].Value;" ^
  "$fs = [IO.Directory]::GetFiles($d, '*', 'AllDirectories') | Where-Object { [IO.Path]::GetFileName($_) -ne 'SYNC_MANIFEST.txt' } | Sort-Object;" ^
  "$o = New-Object System.Collections.Generic.List[string];" ^
  "foreach ($x in @('pyM-code sync manifest', ('version: ' + $v), ('pushed from: ' + $env:COMPUTERNAME), ('pushed at: ' + [DateTime]::Now.ToString('s')), 'git: none (not a git repository)', ('files: ' + @($fs).Count), '', 'sha256-16  size  path')) { $o.Add($x) };" ^
  "foreach ($x in $fs) { $o.Add((Get-Sha16 $x) + '  ' + (New-Object IO.FileInfo $x).Length + '  ' + $x.Substring($d.Length + 1)) };" ^
  "[IO.File]::WriteAllLines([IO.Path]::Combine($d, 'SYNC_MANIFEST.txt'), $o.ToArray());" ^
  "'Manifest: ' + @($fs).Count + ' files, version ' + $v"
if errorlevel 1 (
    echo ERROR: the manifest could not be written.
    exit /b 1
)
exit /b 0

:fail
echo.
echo Sync FAILED - see the messages above.
:end
echo.
pause
endlocal
