"""
Modern card widget for displaying metrics
"""

from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame
from PySide6.QtCore import Qt, QPropertyAnimation, QEasingCurve, QRect
from PySide6.QtGui import QFont, QPainter, QColor, QLinearGradient, QBrush, QPen

class ModernCard(QWidget):
    """Modern card widget for displaying metrics with hover effects"""
    
    def __init__(self, title="Title", value="0", unit="", subtitle="", 
                 accent_color="#3498db", change="", trend="", description="", parent=None):
        super().__init__(parent)
        self.title = title
        self.value = value
        self.unit = unit
        self.subtitle = subtitle
        self.accent_color = accent_color
        self.change = change
        self.trend = trend
        self.description = description
        self._hover = False
        
        # Setup UI
        self.setup_ui()
        # ... rest of the code
        
        # Set minimum size
        self.setMinimumSize(200, 120)
        
        # Animation
        self._animation = QPropertyAnimation(self, b"geometry")
        self._animation.setDuration(150)
        self._animation.setEasingCurve(QEasingCurve.OutCubic)
    
    def setup_ui(self):
        """Setup card UI"""
        # Main layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 15, 20, 15)
        main_layout.setSpacing(8)
        
        # Title
        self.title_label = QLabel(self.title)
        self.title_label.setFont(QFont("Segoe UI", 11, QFont.Medium))
        self.title_label.setStyleSheet(f"color: {self.accent_color};")
        main_layout.addWidget(self.title_label)
        
        # Value (main metric)
        self.value_label = QLabel(self.value)
        self.value_label.setFont(QFont("Segoe UI", 28, QFont.Bold))
        self.value_label.setStyleSheet("color: #2c3e50;")
        main_layout.addWidget(self.value_label)

        # Change indicator (if provided)
        if self.change and self.trend:
            change_label = QLabel(f"{'↑' if self.trend == 'up' else '↓'} {self.change}")
            change_color = "#2ecc71" if self.trend == "up" else "#e74c3c"
            change_label.setStyleSheet(f"color: {change_color}; font-weight: bold;")
            main_layout.addWidget(change_label)

        # Description (if provided)
        if self.description:
            desc_label = QLabel(self.description)
            desc_label.setStyleSheet("color: #7f8c8d; font-size: 9px;")
            main_layout.addWidget(desc_label)
        
        # Subtitle/description
        self.subtitle_label = QLabel(self.subtitle)
        self.subtitle_label.setFont(QFont("Segoe UI", 9))
        self.subtitle_label.setStyleSheet("color: #7f8c8d;")
        main_layout.addWidget(self.subtitle_label)
        
        # Spacer
        main_layout.addStretch()
        
        # Apply initial style
        self._update_style()
    
    def set_value(self, value):
        """Set card value"""
        self.value = value
        self.value_label.setText(value)
    
    def set_subtitle(self, subtitle):
        """Set card subtitle"""
        self.subtitle = subtitle
        self.subtitle_label.setText(subtitle)
    
    def enterEvent(self, event):
        """Handle mouse enter event"""
        self._hover = True
        self._update_style()
        
        # Animation
        self._animation.stop()
        self._animation.setStartValue(self.geometry())
        self._animation.setEndValue(self.geometry().adjusted(-2, -2, 2, 2))
        self._animation.start()
        
        super().enterEvent(event)
    
    def leaveEvent(self, event):
        """Handle mouse leave event"""
        self._hover = False
        self._update_style()
        
        # Animation
        self._animation.stop()
        self._animation.setStartValue(self.geometry())
        self._animation.setEndValue(self.geometry().adjusted(2, 2, -2, -2))
        self._animation.start()
        
        super().leaveEvent(event)
    
    def _update_style(self):
        """Update card style"""
        # Create base style
        style = f"""
            ModernCard {{
                background-color: white;
                border-radius: 12px;
                border: 2px solid {self._get_border_color()};
            }}
        """
        
        # Add shadow on hover
        if self._hover:
            style += """
                ModernCard {
                    border: 2px solid rgba(52, 152, 219, 0.3);
                }
            """
        
        self.setStyleSheet(style)
    
    def _get_border_color(self):
        """Get border color based on hover state"""
        if self._hover:
            return self.accent_color
        else:
            return "#dfe6e9"  # Light gray
    
    def paintEvent(self, event):
        """Custom paint event for shadow effect"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Draw shadow
        if self._hover:
            shadow_color = QColor(0, 0, 0, 40)
            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(shadow_color))
            painter.drawRoundedRect(self.rect().adjusted(4, 4, -4, -4), 10, 10)
        
        # Draw card background (handled by stylesheet)
        super().paintEvent(event)
        
        # Draw accent line at top
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(QColor(self.accent_color)))
        painter.drawRoundedRect(0, 0, self.width(), 4, 2, 2)