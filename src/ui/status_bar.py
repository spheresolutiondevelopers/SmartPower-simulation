"""
Modern status bar
"""

from PySide6.QtWidgets import (
    QSpacerItem, QWidget, QHBoxLayout, QLabel, QProgressBar, 
    QSizePolicy, QFrame
)
from PySide6.QtCore import Qt, QTimer, QDateTime
from PySide6.QtGui import QFont

class StatusBar(QWidget):
    """Modern status bar with system information"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Setup UI
        self.setup_ui()
        self.setup_style()
        
        # Set fixed height
        self.setFixedHeight(30)
        
        # Setup timer for clock
        self.clock_timer = QTimer()
        self.clock_timer.timeout.connect(self.update_clock)
        self.clock_timer.start(1000)  # Update every second
        
        # Initial clock update
        self.update_clock()
    
    def setup_ui(self):
        """Setup status bar UI"""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 0, 10, 0)
        layout.setSpacing(10)
        
        # Status message
        self.status_label = QLabel("Ready")
        self.status_label.setObjectName("statusLabel")
        layout.addWidget(self.status_label)
        
        # Spacer
        layout.addSpacerItem(QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum))
        
        # Connection status
        self.connection_label = QLabel("🌐 Connected")
        self.connection_label.setObjectName("connectionLabel")
        layout.addWidget(self.connection_label)
        
        # Divider
        divider = QFrame()
        divider.setFrameShape(QFrame.VLine)
        divider.setFrameShadow(QFrame.Sunken)
        divider.setObjectName("divider")
        layout.addWidget(divider)
        
        # System time
        self.time_label = QLabel()
        self.time_label.setObjectName("timeLabel")
        layout.addWidget(self.time_label)
        
        # Divider
        divider2 = QFrame()
        divider2.setFrameShape(QFrame.VLine)
        divider2.setFrameShadow(QFrame.Sunken)
        divider2.setObjectName("divider")
        layout.addWidget(divider2)
        
        # Memory usage (simulated)
        self.memory_label = QLabel("RAM: 45%")
        self.memory_label.setObjectName("memoryLabel")
        layout.addWidget(self.memory_label)
    
    def setup_style(self):
        """Setup status bar style"""
        self.setObjectName("statusBar")
        self.setStyleSheet("""
            QWidget#statusBar {
                background-color: #34495e;
            }
            QLabel {
                color: #bdc3c7;
                font-size: 11px;
            }
            QLabel#statusLabel {
                font-weight: bold;
                color: #ecf0f1;
            }
            QLabel#connectionLabel {
                color: #2ecc71;
            }
            QLabel#timeLabel {
                color: #3498db;
            }
            QLabel#memoryLabel {
                color: #e74c3c;
            }
            QFrame#divider {
                background-color: #4a6572;
                max-width: 1px;
                margin: 5px 0;
            }
        """)
    
    def update_clock(self):
        """Update clock display"""
        current_time = QDateTime.currentDateTime()
        time_str = current_time.toString("HH:mm:ss")
        date_str = current_time.toString("ddd, MMM dd")
        self.time_label.setText(f"🕒 {time_str} | {date_str}")
    
    def show_message(self, message, duration=3000):
        """Show status message"""
        self.status_label.setText(message)
        
        # Clear message after duration
        if duration > 0:
            QTimer.singleShot(duration, lambda: self.clear_message())
    
    def clear_message(self):
        """Clear status message"""
        self.status_label.setText("Ready")
    
    def set_connection_status(self, connected=True):
        """Set connection status"""
        if connected:
            self.connection_label.setText("🌐 Connected")
            self.connection_label.setStyleSheet("color: #2ecc71;")
        else:
            self.connection_label.setText("🌐 Disconnected")
            self.connection_label.setStyleSheet("color: #e74c3c;")
    
    def set_memory_usage(self, percent):
        """Set memory usage display"""
        color = "#2ecc71" if percent < 70 else "#f39c12" if percent < 90 else "#e74c3c"
        self.memory_label.setText(f"RAM: {percent}%")
        self.memory_label.setStyleSheet(f"color: {color};")