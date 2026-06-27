@echo off
setlocal
cd /d "%~dp0"
set "OUTPUT_NAME=MarkdownMergeTool"
set "RELEASE_DIR=dist\%OUTPUT_NAME%"
py -3 -m pip install --upgrade pip
py -3 -m pip install -r requirements.txt pyinstaller
py -3 -m PyInstaller --noconfirm --clean --windowed --onefile --distpath "%RELEASE_DIR%" --name "%OUTPUT_NAME%" run_gui.py
if not exist "%RELEASE_DIR%" mkdir "%RELEASE_DIR%"
copy /Y "run_gui.bat" "%RELEASE_DIR%\run_gui.bat"
copy /Y "README.md" "%RELEASE_DIR%\README.txt"
copy /Y "LICENSE.txt" "%RELEASE_DIR%\LICENSE.txt"
copy /Y "version.txt" "%RELEASE_DIR%\version.txt"
copy /Y "CHANGELOG.txt" "%RELEASE_DIR%\CHANGELOG.txt"
echo Build complete. Output folder is %RELEASE_DIR%
endlocal
