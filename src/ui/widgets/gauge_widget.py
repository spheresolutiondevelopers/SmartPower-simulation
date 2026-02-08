"""
Circular Gauge Widget - Custom circular gauge with animations
"""

from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QRectF
from PySide6.QtGui import QPainter, QPen, QBrush, QColor, QLinearGradient, QFont
from PySide6.QtCharts import QChart, QChartView, QPieSeries, QPieSlice
import math


class CircularGauge(QWidget):
    """Custom circular gauge widget with smooth animations"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.value = 0
        self.target_value = 0
        self.min_value = 0
        self.max_value = 100
        self.gauge_size = 200
        self.thickness = 15
        self.start_angle = 225  # Start at 225 degrees (7 o'clock)
        self.span_angle = 270   # Span 270 degrees (to 1 o'clock)
        
        # Colors
        self.bg_color = QColor(240, 242, 245)
        self.progress_color = QColor(52, 152, 219)  # Blue
        self.text_color = QColor(44, 62, 80)
        self.unit_color = QColor(127, 140, 141)
        
        # Animation
        self.animation = QPropertyAnimation(self, b"value")
        self.animation.setDuration(1000)
        self.animation.setEasingCurve(QPropertyAnimation.OutCubic)
        
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setAlignment(Qt.AlignCenter)
        
        self.setMinimumSize(self.gauge_size, self.gauge_size)
        
    def set_range(self, min_val, max_val):
        self.min_value = min_val
        self.max_value = max_val
    
    def set_value(self, value, animate=True):
        """Set gauge value with optional animation"""
        value = max(self.min_value, min(self.max_value, value))
        self.target_value = value
        
        if animate:
            self.animation.stop()
            self.animation.setStartValue(self.value)
            self.animation.setEndValue(value)
            self.animation.start()
        else:
            self.value = value
            self.update()
    
    def set_progress_color(self, color):
        """Set progress bar color"""
        if isinstance(color, str):
            self.progress_color = QColor(color)
        else:
            self.progress_color = color
        self.update()
    
    def set_thickness(self, thickness):
        """Set gauge thickness"""
        self.thickness = thickness
        self.update()
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Calculate center and radius
        center_x = self.width() // 2
        center_y = self.height() // 2
        radius = min(center_x, center_y) - 10
        
        # Draw background circle
        painter.setPen(QPen(self.bg_color, self.thickness))
        painter.setBrush(Qt.NoBrush)
        painter.drawArc(
            center_x - radius,
            center_y - radius,
            radius * 2,
            radius * 2,
            self.start_angle * 16,
            self.span_angle * 16
        )
        
        # Draw progress arc
        if self.value > self.min_value:
            # Create gradient for progress
            gradient = QLinearGradient(0, 0, self.width(), 0)
            gradient.setColorAt(0, self.progress_color.lighter(120))
            gradient.setColorAt(1, self.progress_color.darker(120))
            
            painter.setPen(QPen(QBrush(gradient), self.thickness))
            painter.setBrush(Qt.NoBrush)
            
            # Calculate progress angle
            progress_ratio = (self.value - self.min_value) / (self.max_value - self.min_value)
            progress_angle = int(self.span_angle * progress_ratio)
            
            painter.drawArc(
                center_x - radius,
                center_y - radius,
                radius * 2,
                radius * 2,
                self.start_angle * 16,
                -progress_angle * 16  # Negative for clockwise
            )
        
        # Draw center value
        painter.setPen(self.text_color)
        font = QFont()
        font.setPointSize(int(radius * 0.3))
        font.setBold(True)
        painter.setFont(font)
        
        value_text = f"{self.value:.0f}"
        if hasattr(self, 'unit'):
            value_text += self.unit
        
        painter.drawText(
            QRectF(center_x - radius, center_y - radius * 0.3, 
                   radius * 2, radius * 0.6),
            Qt.AlignCenter,
            value_text
        )
        
        # Draw label if set
        if hasattr(self, 'label'):
            painter.setPen(self.unit_color)
            font.setPointSize(int(radius * 0.15))
            font.setBold(False)
            painter.setFont(font)
            
            painter.drawText(
                QRectF(center_x - radius, center_y + radius * 0.2, 
                       radius * 2, radius * 0.3),
                Qt.AlignCenter,
                self.label
            )
    
    def set_label(self, text):
        """Set gauge label"""
        self.label = text
        self.update()
    
    def set_unit(self, unit):
        """Set value unit"""
        self.unit = unit
        self.update()


class MiniGauge(CircularGauge):
    """Mini version of circular gauge for performance matrix"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.gauge_size = 100
        self.thickness = 8
        self.setMinimumSize(100, 100)


class SpeedGauge(CircularGauge):
    """Gauge with speedometer style"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.start_angle = 180  # Start at 180 degrees (9 o'clock)
        self.span_angle = 180   # Span 180 degrees (to 3 o'clock)
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        center_x = self.width() // 2
        center_y = self.height() // 2 + 10  # Offset for speedometer style
        radius = min(center_x, center_y) - 10
        
        # Draw background
        painter.setPen(QPen(self.bg_color, self.thickness))
        painter.setBrush(Qt.NoBrush)
        painter.drawArc(
            center_x - radius,
            center_y - radius,
            radius * 2,
            radius * 2,
            self.start_angle * 16,
            self.span_angle * 16
        )
        
        # Draw progress
        if self.value > self.min_value:
            gradient = QLinearGradient(0, 0, self.width(), 0)
            gradient.setColorAt(0, self.progress_color.lighter(120))
            gradient.setColorAt(1, self.progress_color.darker(120))
            
            painter.setPen(QPen(QBrush(gradient), self.thickness))
            progress_ratio = (self.value - self.min_value) / (self.max_value - self.min_value)
            progress_angle = int(self.span_angle * progress_ratio)
            
            painter.drawArc(
                center_x - radius,
                center_y - radius,
                radius * 2,
                radius * 2,
                self.start_angle * 16,
                -progress_angle * 16
            )
        
        # Draw value
        painter.setPen(self.text_color)
        font = QFont()
        font.setPointSize(int(radius * 0.25))
        font.setBold(True)
        painter.setFont(font)
        
        value_text = f"{self.value:.0f}"
        if hasattr(self, 'unit'):
            value_text += self.unit
        
        painter.drawText(
            QRectF(center_x - radius, center_y - radius * 0.2, 
                   radius * 2, radius * 0.4),
            Qt.AlignCenter,
            value_text
        )
        
        # Draw label
        if hasattr(self, 'label'):
            painter.setPen(self.unit_color)
            font.setPointSize(int(radius * 0.12))
            font.setBold(False)
            painter.setFont(font)
            
            painter.drawText(
                QRectF(center_x - radius, center_y + radius * 0.3, 
                       radius * 2, radius * 0.3),
                Qt.AlignCenter,
                self.label
            )
