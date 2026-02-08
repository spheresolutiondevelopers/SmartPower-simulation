"""
Setup script for creating EXE with PyInstaller
"""

import os
import sys
from pathlib import Path
import PyInstaller.__main__

def create_exe():
    """Create EXE file using PyInstaller"""
    
    # Get project paths
    project_root = Path(__file__).parent
    src_dir = project_root / "src"
    ui_dir = src_dir / "ui"
    
    # Main script path
    main_script = project_root / "run.py"
    
    # PyInstaller options
    options = [
        str(main_script),           # Main script
        '--name=SmartGridOptimization',  # EXE name
        '--onefile',                # Single EXE file
        '--windowed',               # No console window
        '--clean',                  # Clean build
        '--icon=none',              # No icon (add your .ico file path)
        
        # Add data files
        '--add-data', f'{ui_dir / "styles"};styles',
        '--add-data', f'{ui_dir / "resources"};resources',
        
        # Hidden imports (PySide6 modules)
        '--hidden-import=PySide6.QtWidgets',
        '--hidden-import=PySide6.QtCore',
        '--hidden-import=PySide6.QtGui',
        '--hidden-import=numpy',
        '--hidden-import=pandas',
        '--hidden-import=matplotlib',
        '--hidden-import=pyqtgraph',
        
        # Optimization flags
        '--optimize=2',
        
        # Windows specific
        '--uac-admin',              # Request admin privileges if needed
    ]
    
    print("Building EXE file...")
    print(f"Options: {' '.join(options)}")
    
    # Run PyInstaller
    PyInstaller.__main__.run(options)

if __name__ == "__main__":
    create_exe()
