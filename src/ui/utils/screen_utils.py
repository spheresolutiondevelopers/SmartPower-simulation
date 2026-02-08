"""
Screen utilities for responsive design
"""

from PySide6.QtCore import QRect, QSize
from PySide6.QtGui import QScreen
from PySide6.QtWidgets import QApplication

class ScreenUtils:
    """Utilities for screen size handling"""
    
    @staticmethod
    def get_primary_screen():
        """Get primary screen"""
        return QApplication.primaryScreen()
    
    @staticmethod
    def get_screen_geometry():
        """Get screen geometry"""
        screen = ScreenUtils.get_primary_screen()
        return screen.geometry() if screen else QRect(0, 0, 1920, 1080)
    
    @staticmethod
    def get_screen_size():
        """Get screen size"""
        geometry = ScreenUtils.get_screen_geometry()
        return geometry.size()
    
    @staticmethod
    def get_available_geometry():
        """Get available geometry (excluding taskbar)"""
        screen = ScreenUtils.get_primary_screen()
        return screen.availableGeometry() if screen else QRect(0, 0, 1920, 1080)
    
    @staticmethod
    def get_screen_dpi():
        """Get screen DPI"""
        screen = ScreenUtils.get_primary_screen()
        if screen:
            return screen.logicalDotsPerInch()
        return 96.0
    
    @staticmethod
    def scale_value(value: int) -> int:
        """Scale value based on DPI"""
        dpi = ScreenUtils.get_screen_dpi()
        scale_factor = dpi / 96.0
        return int(value * scale_factor)
    
    @staticmethod
    def is_high_dpi() -> bool:
        """Check if screen is high DPI"""
        return ScreenUtils.get_screen_dpi() > 120
    
    @staticmethod
    def get_responsive_size(base_size: int, min_size: int = None, max_size: int = None) -> int:
        """Get responsive size based on screen width"""
        screen_width = ScreenUtils.get_screen_size().width()
        
        # Reference sizes for responsive design
        if screen_width < 1366:  # HD Ready
            size = base_size * 0.8
        elif screen_width < 1920:  # Full HD
            size = base_size * 1.0
        elif screen_width < 2560:  # QHD
            size = base_size * 1.2
        else:  # 4K and above
            size = base_size * 1.4
        
        # Apply min/max constraints
        if min_size:
            size = max(size, min_size)
        if max_size:
            size = min(size, max_size)
        
        return int(size)