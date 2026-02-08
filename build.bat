@echo off
echo ========================================
echo   SmartGrid Optimization Build Tool
echo ========================================
echo.

REM Clean previous builds
echo [1/4] Cleaning previous builds...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

REM Install PyInstaller if not present
echo [2/4] Checking dependencies...
python -c "import PyInstaller" 2>nul
if errorlevel 1 (
    echo Installing PyInstaller...
    pip install pyinstaller
)

REM Build the application
echo [3/4] Building application...
echo This may take a few minutes...
echo.

pyinstaller --name "SmartGridOptimization" ^
  --windowed ^
  --onefile ^
  --clean ^
  --noconfirm ^
  --add-data "config;config" ^
  --add-data "data;data" ^
  --add-data "src;src" ^
  --add-data "logs;logs" ^
  --add-data "reports;reports" ^
  --hidden-import PyQt5 ^
  --hidden-import pandas ^
  --hidden-import numpy ^
  --hidden-import yaml ^
  --hidden-import plotly ^
  --hidden-import scipy ^
  --hidden-import sklearn ^
  run.py

REM Check if build succeeded
if errorlevel 1 (
    echo.
    echo ❌ BUILD FAILED!
    echo Check the error messages above.
    pause
    exit /b 1
)

echo [4/4] Build complete!
echo.
echo ✅ Executable created successfully!
echo 📁 Location: dist\SmartGridOptimization.exe
echo 📦 Size: %~z0 bytes
echo.
echo To run the application:
echo   1. Navigate to 'dist' folder
echo   2. Double-click 'SmartGridOptimization.exe'
echo.
echo Press any key to open the dist folder...
pause >nul
explorer dist