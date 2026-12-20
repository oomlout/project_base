@echo off
setlocal
pushd "%~dp0" || exit /b 1
if not exist "helper\documentation.html" (
    python action_helper.py docs
    if errorlevel 1 goto failed
)
start "" "%CD%\helper\documentation.html"
if errorlevel 1 goto failed
popd
exit /b 0

:failed
echo Could not open helper documentation. Run python action_helper.py docs to diagnose.
popd
pause
exit /b 1
