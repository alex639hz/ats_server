@echo off
rem Kill the process(es) listening on a TCP port.
rem Usage: kill_port.bat [port]   (default: 8089, the ATS API server)

setlocal
set "PORT=%~1"
if "%PORT%"=="" set "PORT=8089"

set "FOUND="
for /f "tokens=5" %%P in ('netstat -ano ^| findstr /r /c:":%PORT% .*LISTENING"') do (
    if not "%%P"=="0" (
        set "FOUND=1"
        echo Killing PID %%P listening on port %PORT%:
        tasklist /fi "PID eq %%P" /nh
        taskkill /PID %%P /F
    )
)

if not defined FOUND echo No process is listening on port %PORT%.
endlocal
