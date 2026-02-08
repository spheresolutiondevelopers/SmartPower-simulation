# Clean previous builds
if (Test-Path "build") { Remove-Item -Recurse -Force "build" }
if (Test-Path "dist") { Remove-Item -Recurse -Force "dist" }

Write-Host "Building SmartGrid Optimization..." -ForegroundColor Cyan

pyinstaller --name "SmartGridOptimization" `
  --windowed `
  --onefile `
  --clean `
  --noconfirm `
  --add-data "config;config" `
  --add-data "data;data" `
  --add-data "src;src" `
  --add-data "logs;logs" `
  --add-data "reports;reports" `
  --collect-submodules PySide6 `
  --collect-data PySide6 `
  --hidden-import PySide6 `
  --hidden-import PySide6.QtWidgets `
  --hidden-import PySide6.QtCore `
  --hidden-import PySide6.QtGui `
  --hidden-import PySide6.QtNetwork `
  --hidden-import PySide6.QtWebEngineWidgets `
  --hidden-import PySide6.QtWebEngineCore `
  --hidden-import shiboken6 `
  --hidden-import pandas `
  --hidden-import numpy `
  --hidden-import matplotlib `
  --hidden-import scipy `
  --hidden-import plotly `
  --hidden-import yaml `
  --hidden-import requests `
  --exclude PyQt6 `
  --exclude PyQt5 `
  --paths "src" `
  run.py

if (Test-Path "dist\SmartGridOptimization.exe") {
    $size = (Get-Item "dist\SmartGridOptimization.exe").Length / 1MB
    Write-Host "`n✅ Build successful!" -ForegroundColor Green
    Write-Host "📁 Location: dist\SmartGridOptimization.exe" -ForegroundColor Cyan
    Write-Host "📦 Size: $([math]::Round($size, 2)) MB" -ForegroundColor Yellow
} else {
    Write-Host "`n❌ Build failed!" -ForegroundColor Red
}