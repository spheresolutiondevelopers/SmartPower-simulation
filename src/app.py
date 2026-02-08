#!/usr/bin/env python3
"""
Smart Grid Optimization - Main Application Entry
"""

import sys
import os
from pathlib import Path

# Add the project root to Python path
sys.path.insert(0, str(Path(__file__).parent.parent))

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt, QSettings
from PySide6.QtGui import QFontDatabase, QIcon

from src.ui.main_window import MainWindow
from src.ui.utils.resource_manager import ResourceManager
from src.ui.styles import load_stylesheet

class SmartGridApp:
    """Main application class"""
    
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.app.setApplicationName("Smart Grid Optimization")
        self.app.setOrganizationName("EnergyTech")
        self.app.setApplicationVersion("1.0.0")
        
        # Enable high DPI scaling
        self.app.setAttribute(Qt.AA_EnableHighDpiScaling)
        self.app.setAttribute(Qt.AA_UseHighDpiPixmaps)
        
        # Load fonts
        self.load_fonts()
        
        # Initialize resource manager
        self.resource_manager = ResourceManager()
        
        # Load settings
        self.settings = QSettings("EnergyTech", "SmartGridOptimization")
        
        # Create main window
        self.main_window = MainWindow()
        
    def load_fonts(self):
        """Load custom fonts"""
        font_dir = Path(__file__).parent / "ui" / "fonts"
        if font_dir.exists():
            for font_file in font_dir.glob("*.ttf"):
                QFontDatabase.addApplicationFont(str(font_file))
    
    def run(self):
        """Run the application"""
        # Apply stylesheet
        stylesheet = load_stylesheet("dark")
        self.app.setStyleSheet(stylesheet)
        
        # Show main window
        self.main_window.showMaximized()
        
        # Run application
        sys.exit(self.app.exec())

def main():
    """Application entry point"""
    app = SmartGridApp()
    app.run()

if __name__ == "__main__":
    main()