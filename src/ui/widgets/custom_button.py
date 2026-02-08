"""
Custom button widget with various styles
"""

from PySide6.QtWidgets import QPushButton
from PySide6.QtCore import Qt, Signal, Property
from PySide6.QtGui import QFont, QColor

class CustomButton(QPushButton):
    """Custom button with different styles"""
    
    clicked = Signal()
    
    def __init__(self, text="", button_style="primary", parent=None):
        super().__init__(text, parent)
    
        # FIX: Set valid font size
        font = self.font()
        font.setPointSize(12)  # Use positive number like 12
        self.setFont(font)
    
        # Rest of your code...
        
        self.button_style = button_style
        self._active = False
        
        self.setCursor(Qt.PointingHandCursor)
        self.setup_style()
    
    def setup_style(self):
        """Setup button style based on button_style"""
        if self.button_style == "primary":
            self.setStyleSheet("""
                QPushButton {
                    background-color: #3498db;
                    color: white;
                    border: none;
                    border-radius: 6px;
                    padding: 8px 16px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #2980b9;
                }
                QPushButton:pressed {
                    background-color: #2472a4;
                }
            """)
        elif self.button_style == "secondary":
            self.setStyleSheet("""
                QPushButton {
                    background-color: #95a5a6;
                    color: white;
                    border: none;
                    border-radius: 6px;
                    padding: 8px 16px;
                }
                QPushButton:hover {
                    background-color: #7f8c8d;
                }
                QPushButton:pressed {
                    background-color: #6c7b7d;
                }
            """)
        elif self.button_style == "warning":
            self.setStyleSheet("""
                QPushButton {
                    background-color: #e74c3c;
                    color: white;
                    border: none;
                    border-radius: 6px;
                    padding: 8px 16px;
                }
                QPushButton:hover {
                    background-color: #c0392b;
                }
                QPushButton:pressed {
                    background-color: #a93226;
                }
            """)
        elif self.button_style == "success":
            self.setStyleSheet("""
                QPushButton {
                    background-color: #2ecc71;
                    color: white;
                    border: none;
                    border-radius: 6px;
                    padding: 8px 16px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #27ae60;
                }
                QPushButton:pressed {
                    background-color: #219653;
                }
            """)
        elif self.button_style == "tab":
            if self._active:
                self.setStyleSheet("""
                    QPushButton {
                        background-color: #3498db;
                        color: white;
                        border: none;
                        border-radius: 6px;
                        padding: 10px 20px;
                        font-weight: bold;
                    }
                    QPushButton:hover {
                        background-color: #2980b9;
                    }
                """)
            else:
                self.setStyleSheet("""
                    QPushButton {
                        background-color: #ecf0f1;
                        color: #7f8c8d;
                        border: 2px solid #bdc3c7;
                        border-radius: 6px;
                        padding: 10px 20px;
                    }
                    QPushButton:hover {
                        background-color: #d5dbdb;
                        border-color: #3498db;
                    }
                """)
    
    def set_active(self, active):
        """Set button active state (for tabs)"""
        self._active = active
        if self.button_style == "tab":
            self.setup_style()
    
    def set_button_style(self, style):
        """Change button style dynamically"""
        self.button_style = style
        self.setup_style()
    
    def set_text(self, text):
        """Set button text"""
        self.setText(text)