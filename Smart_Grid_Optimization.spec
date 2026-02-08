# -*- mode: python ; coding: utf-8 -*-

import sys
import os
from pathlib import Path

# Project root
project_root = Path(__file__).parent

# Add to Python path
sys.path.append(str(project_root))
sys.path.append(str(project_root / 'src'))

# Collect data files
datas = []

# Add config files
if (project_root / 'config').exists():
    for config_file in (project_root / 'config').glob('**/*'):
        if config_file.is_file():
            dest = str(config_file.relative_to(project_root).parent)
            datas.append((str(config_file), dest))

# Add data directories
data_dirs = ['data', 'reports', 'logs', 'models']
for data_dir in data_dirs:
    data_path = project_root / data_dir
    if data_path.exists():
        for file in data_path.rglob('*'):
            if file.is_file():
                dest = str(file.relative_to(project_root).parent)
                datas.append((str(file), dest))

# Hidden imports (all your dependencies)
hiddenimports = [
    'dash',
    'plotly',
    'pandas',
    'numpy',
    'scipy',
    'scikit-learn',
    'tensorflow',
    'torch',
    'pvlib',
    'openmeteo_requests',
    'requests_cache',
    'yaml',
    'flask',
    'werkzeug',
    'jinja2',
    'dash_bootstrap_components',
    
    # Your custom modules
    'src',
    'src.simulation',
    'src.forecasting',
    'src.optimization',
    'src.visualization',
    'src.data',
    'src.utils',
]

# Exclude unnecessary packages
excludes = [
    'matplotlib.tests',
    'numpy.random._examples',
    'tkinter',
    'PyQt5',
    'PyQt6',
    'wx',
    'test',
    'tests',
    'unittest',
    'pytest',
    'notebook',
    'jupyter',
]

a = Analysis(
    ['main.py'],
    pathex=[str(project_root), str(project_root / 'src')],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    noarchive=False,
    optimize=2,
)

pyz = PYZ(a.pure)

# Console or windowed application (False = no console window)
console = False

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='Smart Grid Optimization',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=console,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,
)

# One-file executable
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='Smart Grid Optimization',
)
