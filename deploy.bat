@echo off
setlocal
pushd "%~dp0"
set "PYTHONUTF8=1"
call make.bat html
if errorlevel 1 goto failed
python tool\access\lock.py --prompt
if errorlevel 1 goto failed
start "" http://127.0.0.1:8000/
python server.py
if errorlevel 1 goto failed
popd
exit /b 0

:failed
echo Local preview failed. See the message above.
popd
pause
exit /b 1
