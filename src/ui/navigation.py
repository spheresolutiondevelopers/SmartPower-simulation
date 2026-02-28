"""
Modern navigation sidebar
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QPushButton, QLabel, 
    QSpacerItem, QSizePolicy, QFrame
)
from PySide6.QtCore import Qt, Signal, QSize, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QIcon, QFont, QLinearGradient, QPainter, QBrush, QColor

class NavigationButton(QPushButton):
    """Custom navigation button with hover effects"""
    
    def __init__(self, text, icon="", parent=None):
        super().__init__(parent)
        self.text = text
        self.icon_text = icon
        
        # Setup button
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        
        # Layout for icon and text
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 15, 10, 15)
        layout.setSpacing(5)
        
        # Icon label
        self.icon_label = QLabel(self.icon_text)
        self.icon_label.setAlignment(Qt.AlignCenter)
        self.icon_label.setFont(QFont("Segoe UI Symbol", 20))
        layout.addWidget(self.icon_label)
        
        # Text label
        self.text_label = QLabel(self.text)
        self.text_label.setAlignment(Qt.AlignCenter)
        self.text_label.setFont(QFont("Segoe UI", 9))
        # FIX: Set minimum height and size policy for the text label
        self.text_label.setMinimumHeight(15)
        layout.addWidget(self.text_label)
        
        # FIX: Set size policy for the button itself
        self.setMinimumHeight(80)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        
        # Animation
        self.animation = QPropertyAnimation(self, b"geometry")
        self.animation.setDuration(200)
        self.animation.setEasingCurve(QEasingCurve.OutCubic)
        
        # Style - FIX: Remove QLabel styling from the button's stylesheet
        self.setup_style()
    
    def setup_style(self):
        """Setup button style"""
        self.setStyleSheet("""
            NavigationButton {
                background-color: transparent;
                border: none;
                border-radius: 8px;
                padding: 0px;
            }
            NavigationButton:hover {
                background-color: rgba(255, 255, 255, 0.1);
            }
            NavigationButton:checked {
                background-color: rgba(52, 152, 219, 0.2);
                border-left: 4px solid #3498db;
            }
        """)
        
        # FIX: Style the labels separately
        self.icon_label.setStyleSheet("""
            QLabel {
                color: #bdc3c7;
                background-color: transparent;
            }
        """)
        
        self.text_label.setStyleSheet("""
            QLabel {
                color: #bdc3c7;
                background-color: transparent;
                font-size: 9px;
            }
        """)
    
    def enterEvent(self, event):
        """Handle mouse enter event"""
        super().enterEvent(event)
        self.icon_label.setStyleSheet("color: #ecf0f1;")
        self.text_label.setStyleSheet("color: #ecf0f1; font-size: 9px;")
        self.animation.setStartValue(self.geometry())
        self.animation.setEndValue(self.geometry().adjusted(-2, -2, 2, 2))
        self.animation.start()
    
    def leaveEvent(self, event):
        """Handle mouse leave event"""
        super().leaveEvent(event)
        if not self.isChecked():
            self.icon_label.setStyleSheet("color: #bdc3c7;")
            self.text_label.setStyleSheet("color: #bdc3c7; font-size: 9px;")
        self.animation.setStartValue(self.geometry())
        self.animation.setEndValue(self.geometry().adjusted(2, 2, -2, -2))
        self.animation.start()
    
    def setChecked(self, checked):
        """Override setChecked to update label colors"""
        super().setChecked(checked)
        if checked:
            self.icon_label.setStyleSheet("color: #3498db; font-weight: bold;")
            self.text_label.setStyleSheet("color: #3498db; font-size: 9px; font-weight: bold;")
        else:
            self.icon_label.setStyleSheet("color: #bdc3c7;")
            self.text_label.setStyleSheet("color: #bdc3c7; font-size: 9px;")

class NavigationSidebar(QWidget):
    """Modern navigation sidebar"""
    
    # Signals
    dashboard_clicked = Signal()
    configuration_clicked = Signal()
    reports_clicked = Signal()
    settings_clicked = Signal()
    help_clicked = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Setup UI
        self.setup_ui()
        self.setup_style()
        
        # Set fixed width
        self.setFixedWidth(220)
    
    def setup_ui(self):
        """Setup navigation UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 20, 0, 20)
        layout.setSpacing(5)
        
        # Application header
        header = QLabel("ENERGY GRID")
        header.setAlignment(Qt.AlignCenter)
        header.setObjectName("headerLabel")
        header.setFont(QFont("Segoe UI", 18, QFont.Bold))
        layout.addWidget(header)
        
        # Divider
        divider = QFrame()
        divider.setFrameShape(QFrame.HLine)
        divider.setFrameShadow(QFrame.Sunken)
        divider.setObjectName("divider")
        layout.addWidget(divider)
        
        # Navigation buttons
        self.dashboard_btn = NavigationButton("Dashboard", "📊")
        self.dashboard_btn.setChecked(True)
        layout.addWidget(self.dashboard_btn)
        
        self.configuration_btn = NavigationButton("Configuration", "⚙️")
        layout.addWidget(self.configuration_btn)
        
        self.reports_btn = NavigationButton("Reports", "📈")
        layout.addWidget(self.reports_btn)
        
        # Spacer
        layout.addSpacerItem(QSpacerItem(20, 40, QSizePolicy.Minimum, QSizePolicy.Expanding))
        
        # Bottom buttons
        self.settings_btn = NavigationButton("Settings", "⚙️")
        layout.addWidget(self.settings_btn)
        
        self.help_btn = NavigationButton("Help & Support", "❓")
        layout.addWidget(self.help_btn)
        
        # Version label
        version_label = QLabel("v1.0.0")
        version_label.setAlignment(Qt.AlignCenter)
        version_label.setObjectName("versionLabel")
        layout.addWidget(version_label)
        
        # Connect signals
        self.dashboard_btn.clicked.connect(self.on_dashboard_clicked)
        self.configuration_btn.clicked.connect(self.on_configuration_clicked)
        self.reports_btn.clicked.connect(self.on_reports_clicked)
        self.settings_btn.clicked.connect(self.on_settings_clicked)
        self.help_btn.clicked.connect(self.on_help_clicked)
    
    def setup_style(self):
        """Setup navigation style"""
        self.setObjectName("navigationSidebar")
        self.setStyleSheet("""
            QWidget#navigationSidebar {
                background-color: #2c3e50;
                border: 1px solid #34495e;
                border-radius: 5px;
            }
            QLabel#headerLabel {
                color: #f39c12;
                padding: 10px;
            }
            QFrame#divider {
                background-color: #34495e;
                max-height: 1px;
                margin: 10px 20px;
            }
            QLabel#versionLabel {
                color: #7f8c8d;
                font-size: 10px;
                padding: 5px;
            }
        """)
    
    def on_dashboard_clicked(self):
        """Handle dashboard button click"""
        self.set_active_button(self.dashboard_btn)
        self.dashboard_clicked.emit()
    
    def on_configuration_clicked(self):
        """Handle configuration button click"""
        self.set_active_button(self.configuration_btn)
        self.configuration_clicked.emit()
    
    def on_reports_clicked(self):
        """Handle reports button click"""
        self.set_active_button(self.reports_btn)
        self.reports_clicked.emit()
    
    def on_settings_clicked(self):
        """Handle settings button click"""
        self.set_active_button(self.settings_btn)
        self.settings_clicked.emit()
    
    def on_help_clicked(self):
        """Handle help button click"""
        self.set_active_button(self.help_btn)
        self.help_clicked.emit()
    
    def set_active_button(self, active_button):
        """Set active navigation button"""
        # Uncheck all buttons
        for btn in [
            self.dashboard_btn, self.configuration_btn, 
            self.reports_btn, self.settings_btn, self.help_btn
        ]:
            btn.setChecked(False)
        
        # Check active button
        active_button.setChecked(True)
    
    def paintEvent(self, event):
        """Paint gradient background"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Create gradient
        gradient = QLinearGradient(0, 0, self.width(), 0)
        gradient.setColorAt(0, QColor(44, 62, 80))  # #2c3e50
        gradient.setColorAt(1, QColor(52, 73, 94))  # #34495e
        
        # Fill with gradient
        painter.fillRect(self.rect(), QBrush(gradient))
        
        super().paintEvent(event)