@echo off
cd /d "%~dp0"
py -m pip install pyinstaller || goto fail
py -m PyInstaller --noconfirm --clean --onefile --windowed --name SUNNY_EXECUTOR_X_2_0 sunny_executor_x.py || goto fail
echo DONE: dist\SUNNY_EXECUTOR_X_2_0.exe
pause
exit /b 0
:fail
echo BUILD FAILED
pause
exit /b 1
