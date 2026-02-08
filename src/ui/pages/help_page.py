"""
Help page placeholder
"""
from PySide6.QtCore import Qt
from .base_page import BasePage  # ✅ Correct
from PySide6.QtWidgets import QLabel

class HelpPage(BasePage):
    """Help & Support page"""
    
    def __init__(self, parent=None):
        super().__init__(parent)  # ✅ Only parent parameter
        
        # Add content
        message = QLabel("Help & Support page is under development")
        message.setStyleSheet("color: #7f8c8d; font-size: 16px;")
        message.setAlignment(Qt.AlignCenter)
        #self.content_layout.addWidget(message, 1)