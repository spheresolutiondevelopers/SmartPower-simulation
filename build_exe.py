#!/usr/bin/env python3
"""
Build Smart Grid Optimization EXE file
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

def print_step(step, message):
    print(f"\n{'='*60}")
    print(f"STEP {step}: {message}")
    print(f"{'='*60}")

def main():
    # Project configuration
    PROJECT_NAME = "Smart Grid Optimization"
    MAIN_FILE = "main.py"  # Using main.py as entry point
    ICON_FILE = "assets/icon.ico" if Path("assets/icon.ico").exists() else None
    
    print(f"\n🔨 Building: {PROJECT_NAME}")
    print(f"📁 Entry point: {MAIN_FILE}")
    print(f"🎯 Target: Windows EXE")
    print("-" * 50)
    
    # Step 1: Check environment
    print_step(1, "Checking Environment")
    
    # Check Python
    try:
        python_version = subprocess.check_output([sys.executable, '--version']).decode().strip()
        print(f"✓ Python: {python_version}")
    except:
        print("✗ Python not found")
        return 1
    
    # Check PyInstaller
    try:
        import PyInstaller
        print(f"✓ PyInstaller: {PyInstaller.__version__}")
    except ImportError:
        print("✗ PyInstaller not installed. Installing...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        print("✓ PyInstaller installed")
    
    # Step 2: Install dependencies
    print_step(2, "Installing Dependencies")
    
    if Path("requirements.txt").exists():
        print("Installing from requirements.txt...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ Dependencies installed")
    else:
        print("⚠ No requirements.txt found")
    
    # Step 3: Prepare build directory
    print_step(3, "Preparing Build Directory")
    
    build_dir = Path("build")
    dist_dir = Path("dist")
    
    # Clean previous builds
    if build_dir.exists():
        shutil.rmtree(build_dir)
    if dist_dir.exists():
        shutil.rmtree(dist_dir)
    
    build_dir.mkdir(exist_ok=True)
    dist_dir.mkdir(exist_ok=True)
    
    print("✓ Build directories cleaned")
    
    # Step 4: Create spec file content
    print_step(4, "Creating PyInstaller Configuration")
    
    spec_content = f'''# -*- mode: python ; coding: utf-8 -*-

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
    ['{MAIN_FILE}'],
    pathex=[str(project_root), str(project_root / 'src')],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={{}},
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
    name='{PROJECT_NAME}',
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
    icon={repr(str(ICON_FILE)) if ICON_FILE and Path(ICON_FILE).exists() else None},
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
    name='{PROJECT_NAME}',
)
'''
    
    # Write spec file
    spec_file = f"{PROJECT_NAME.replace(' ', '_')}.spec"
    with open(spec_file, 'w', encoding='utf-8') as f:
        f.write(spec_content)
    
    print(f"✓ Spec file created: {spec_file}")
    
    # Step 5: Build the EXE
    print_step(5, "Building EXE File")
    
    print("This may take several minutes...")
    cmd = [sys.executable, "-m", "PyInstaller", "--clean", spec_file]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        print("✓ Build completed successfully!")
        
        # Show build output
        if result.stdout:
            print("\nBuild Output:")
            print("-" * 40)
            print(result.stdout[-2000:])  # Last 2000 chars
        
    except subprocess.CalledProcessError as e:
        print(f"✗ Build failed with error:")
        print(f"Return code: {e.returncode}")
        print(f"Error output:\n{e.stderr}")
        return 1
    
    # Step 6: Verify and package
    print_step(6, "Verifying Build")
    
    exe_path = dist_dir / PROJECT_NAME / f"{PROJECT_NAME}.exe"
    
    if exe_path.exists():
        print(f"✓ EXE file created: {exe_path}")
        print(f"✓ Size: {exe_path.stat().st_size / (1024*1024):.2f} MB")
        
        # Copy additional files
        additional_dirs = ['config', 'data', 'reports']
        for dir_name in additional_dirs:
            src_dir = Path(dir_name)
            if src_dir.exists():
                dst_dir = dist_dir / PROJECT_NAME / dir_name
                if dst_dir.exists():
                    shutil.rmtree(dst_dir)
                shutil.copytree(src_dir, dst_dir)
                print(f"✓ Copied: {dir_name}/")
        
        # Create a README file
        readme_content = f"""Smart Grid Optimization
========================

This application provides smart grid simulation, weather-aware forecasting,
and energy optimization.

To run: Double-click "{PROJECT_NAME}.exe"

System Requirements:
- Windows 10/11
- 4GB RAM minimum
- 500MB free disk space

Features:
• Real-time grid monitoring
• Weather data integration
• Battery optimization
• Interactive visualization
• Multiple location support

For support or issues, check the documentation.
"""
        
        readme_path = dist_dir / PROJECT_NAME / "README.txt"
        readme_path.write_text(readme_content)
        print(f"✓ Created: README.txt")
        
        # Create batch file for easy launch
        bat_content = f'''@echo off
echo Starting Smart Grid Optimization...
echo.
"{PROJECT_NAME}.exe"
pause
'''
        
        bat_path = dist_dir / PROJECT_NAME / "Run Smart Grid.bat"
        bat_path.write_text(bat_content)
        print(f"✓ Created: Run Smart Grid.bat")
        
        print(f"\n🎉 BUILD SUCCESSFUL!")
        print(f"📁 Output directory: {dist_dir / PROJECT_NAME}")
        print(f"🚀 To run: Double-click '{PROJECT_NAME}.exe'")
        
    else:
        print(f"✗ EXE file not found at: {exe_path}")
        return 1
    
    # Step 7: Cleanup
    print_step(7, "Cleaning Up")
    
    # Remove spec file
    if Path(spec_file).exists():
        Path(spec_file).unlink()
        print(f"✓ Removed: {spec_file}")
    
    # Remove build directory (keep dist)
    if build_dir.exists():
        shutil.rmtree(build_dir)
        print("✓ Removed build directory")
    
    print("\n✅ Build process complete!")
    print(f"\nYour application is ready in: {dist_dir / PROJECT_NAME}")
    print(f"To distribute: Zip the folder '{PROJECT_NAME}' and share it.")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
