"""
Custom title bar with window controls
"""

from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QLabel, QPushButton, QSpacerItem, 
    QSizePolicy, QToolButton
)
from PySide6.QtCore import Qt, Signal, QSize, QPoint
from PySide6.QtGui import QIcon, QFont

class TitleBar(QWidget):
    """Custom title bar for the application"""
    
    # Signals
    minimize_clicked = Signal()
    maximize_clicked = Signal()
    close_clicked = Signal()
    menu_clicked = Signal()  # New signal for menu button
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Setup UI
        self.setup_ui()
        self.setup_style()
        
        # Set fixed height
        self.setFixedHeight(40)
        
        # Enable dragging
        self.setMouseTracking(True)
        self.dragging = False
        self.drag_position = None
    
    def setup_ui(self):
        """Setup title bar UI"""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 0, 10, 0)
        layout.setSpacing(10)
        
        # Menu button (new)
        self.menu_btn = QToolButton()
        self.menu_btn.setObjectName("menuButton")
        self.menu_btn.setText("☰")  # Hamburger menu icon
        self.menu_btn.setFixedSize(30, 30)
        layout.addWidget(self.menu_btn)
        
        # Application logo/icon
        self.logo_label = QLabel("⚡")
        self.logo_label.setObjectName("logoLabel")
        self.logo_label.setFont(QFont("Arial", 16))
        layout.addWidget(self.logo_label)
        
        # Application title
        self.title_label = QLabel("Smart Grid Optimization")
        self.title_label.setObjectName("titleLabel")
        layout.addWidget(self.title_label)
        
        # Spacer
        layout.addSpacerItem(QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum))
        
        # Window controls
        self.minimize_btn = QToolButton()
        self.minimize_btn.setObjectName("minimizeButton")
        self.minimize_btn.setText("−")
        self.minimize_btn.setFixedSize(30, 30)
        layout.addWidget(self.minimize_btn)
        
        self.maximize_btn = QToolButton()
        self.maximize_btn.setObjectName("maximizeButton")
        self.maximize_btn.setText("□")
        self.maximize_btn.setFixedSize(30, 30)
        layout.addWidget(self.maximize_btn)
        
        self.close_btn = QToolButton()
        self.close_btn.setObjectName("closeButton")
        self.close_btn.setText("×")
        self.close_btn.setFixedSize(30, 30)
        layout.addWidget(self.close_btn)
        
        # Connect signals
        self.menu_btn.clicked.connect(self.menu_clicked.emit)
        self.minimize_btn.clicked.connect(self.minimize_clicked.emit)
        self.maximize_btn.clicked.connect(self.maximize_clicked.emit)
        self.close_btn.clicked.connect(self.close_clicked.emit)
    
    def menu_button_pos(self):
        """Get menu button position relative to title bar"""
        return self.menu_btn.pos()
    
    def setup_style(self):
        """Setup title bar style"""
        self.setObjectName("titleBar")
        self.setStyleSheet("""
            QWidget#titleBar {
                background-color: #2c3e50;
            }
            QLabel#titleLabel {
                color: #ecf0f1;
                font-size: 14px;
                font-weight: bold;
            }
            QLabel#logoLabel {
                color: #f39c12;
                font-size: 18px;
            }
            QToolButton {
                border: none;
                border-radius: 4px;
                font-size: 16px;
                font-weight: bold;
            }
            QToolButton#menuButton {
                background-color: transparent;
                color: #95a5a6;
                font-size: 20px;
            }
            QToolButton#menuButton:hover {
                background-color: #34495e;
                color: #ecf0f1;
            }
            QToolButton#minimizeButton,
            QToolButton#maximizeButton {
                background-color: transparent;
                color: #95a5a6;
            }
            QToolButton#minimizeButton:hover,
            QToolButton#maximizeButton:hover {
                background-color: #34495e;
                color: #ecf0f1;
            }
            QToolButton#closeButton {
                background-color: transparent;
                color: #95a5a6;
            }
            QToolButton#closeButton:hover {
                background-color: #e74c3c;
                color: white;
            }
        """)
    
    def mousePressEvent(self, event):
        """Handle mouse press for window dragging"""
        if event.button() == Qt.LeftButton:
            self.dragging = True
            self.drag_position = event.globalPosition().toPoint() - self.window().frameGeometry().topLeft()
            event.accept()
    
    def mouseMoveEvent(self, event):
        """Handle mouse move for window dragging"""
        if self.dragging:
            self.window().move(event.globalPosition().toPoint() - self.drag_position)
            event.accept()
    
    def mouseReleaseEvent(self, event):
        """Handle mouse release"""
        self.dragging = False
        event.accept()
    
    def update_maximize_button(self, is_maximized):
        """Update maximize button text based on window state"""
        if is_maximized:
            self.maximize_btn.setText("❐")
        else:
            self.maximize_btn.setText("□")