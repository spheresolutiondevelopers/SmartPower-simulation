"""
Sparkline Widget - Minimal inline charts for showing trends
"""

from PySide6.QtWidgets import QWidget
from PySide6.QtCore import Qt, QRectF, QTimer
from PySide6.QtGui import QPainter, QPen, QBrush, QColor, QLinearGradient, QFont
import numpy as np


class SparklineWidget(QWidget):
    """Minimal sparkline chart for showing trends"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.data = []
        self.min_value = 0
        self.max_value = 100
        self.line_color = QColor(52, 152, 219)  # Blue
        self.fill_color = QColor(52, 152, 219, 50)
        self.show_points = False
        self.animate = True
        self.animation_progress = 0
        
        # Animation timer
        self.animation_timer = QTimer()
        self.animation_timer.timeout.connect(self.update_animation)
        self.animation_timer.start(30)  # 30ms
        
        self.setMinimumHeight(30)
        self.setSizePolicy(QWidget.Expanding, QWidget.Fixed)
    
    def set_data(self, data, animate=True):
        """Set sparkline data"""
        if not data:
            self.data = []
            return
        
        self.data = data
        self.min_value = min(data)
        self.max_value = max(data)
        
        if animate:
            self.animation_progress = 0
            self.animate = True
        else:
            self.animation_progress = 1.0
            self.animate = False
        
        self.update()
    
    def set_line_color(self, color):
        """Set line color"""
        if isinstance(color, str):
            self.line_color = QColor(color)
        else:
            self.line_color = color
        self.update()
    
    def set_fill_color(self, color):
        """Set fill color"""
        if isinstance(color, str):
            self.fill_color = QColor(color)
        else:
            self.fill_color = color
        self.update()
    
    def set_show_points(self, show):
        """Show/Hide data points"""
        self.show_points = show
        self.update()
    
    def update_animation(self):
        """Update animation progress"""
        if self.animate and self.animation_progress < 1.0:
            self.animation_progress += 0.05
            if self.animation_progress >= 1.0:
                self.animation_progress = 1.0
                self.animate = False
            self.update()
    
    def paintEvent(self, event):
        if not self.data or len(self.data) < 2:
            return
        
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        width = self.width()
        height = self.height()
        padding = 5
        
        # Calculate positions
        draw_width = width - 2 * padding
        draw_height = height - 2 * padding
        
        # Normalize data
        data_range = self.max_value - self.min_value
        if data_range == 0:
            data_range = 1
        
        # Apply animation
        visible_points = int(len(self.data) * self.animation_progress)
        visible_data = self.data[:visible_points]
        
        # Calculate points
        points = []
        for i, value in enumerate(visible_data):
            x = padding + (i / (len(self.data) - 1)) * draw_width
            y = padding + draw_height - ((value - self.min_value) / data_range) * draw_height
            points.append((x, y))
        
        if len(points) < 2:
            return
        
        # Draw filled area
        if self.fill_color.alpha() > 0:
            path = painter.path()
            path.moveTo(points[0][0], height - padding)
            for x, y in points:
                path.lineTo(x, y)
            path.lineTo(points[-1][0], height - padding)
            path.closeSubpath()
            
            gradient = QLinearGradient(0, 0, 0, height)
            gradient.setColorAt(0, self.fill_color)
            gradient.setColorAt(1, self.fill_color.lighter(150))
            
            painter.fillPath(path, QBrush(gradient))
        
        # Draw line
        pen = QPen(self.line_color)
        pen.setWidth(2)
        if self.animation_progress < 1.0:
            pen.setWidth(1)
        painter.setPen(pen)
        
        for i in range(len(points) - 1):
            x1, y1 = points[i]
            x2, y2 = points[i + 1]
            painter.drawLine(x1, y1, x2, y2)
        
        # Draw points
        if self.show_points and self.animation_progress == 1.0:
            painter.setBrush(self.line_color)
            painter.setPen(Qt.NoPen)
            
            point_radius = 3
            for x, y in points:
                painter.drawEllipse(x - point_radius, y - point_radius, 
                                   point_radius * 2, point_radius * 2)


class BarSparkline(SparklineWidget):
    """Bar chart version of sparkline"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.bar_color = QColor(52, 152, 219)
        self.bar_spacing = 2
    
    def set_bar_color(self, color):
        """Set bar color"""
        if isinstance(color, str):
            self.bar_color = QColor(color)
        else:
            self.bar_color = color
        self.update()
    
    def paintEvent(self, event):
        if not self.data:
            return
        
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        width = self.width()
        height = self.height()
        padding = 5
        
        draw_width = width - 2 * padding
        draw_height = height - 2 * padding
        
        # Normalize data
        data_range = self.max_value - self.min_value
        if data_range == 0:
            data_range = 1
        
        # Calculate bar width
        bar_width = (draw_width - (len(self.data) - 1) * self.bar_spacing) / len(self.data)
        bar_width = max(2, bar_width)
        
        # Apply animation
        visible_points = int(len(self.data) * self.animation_progress)
        visible_data = self.data[:visible_points]
        
        # Draw bars
        for i, value in enumerate(visible_data):
            x = padding + i * (bar_width + self.bar_spacing)
            bar_height = ((value - self.min_value) / data_range) * draw_height
            
            # Create gradient for bar
            gradient = QLinearGradient(0, 0, 0, height)
            gradient.setColorAt(0, self.bar_color.lighter(120))
            gradient.setColorAt(1, self.bar_color.darker(120))
            
            painter.fillRect(
                x, height - padding - bar_height,
                bar_width, bar_height,
                QBrush(gradient)
            )


class AreaSparkline(SparklineWidget):
    """Area chart version of sparkline"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.area_color = QColor(52, 152, 219, 100)
        self.line_color = QColor(52, 152, 219)
    
    def paintEvent(self, event):
        if not self.data or len(self.data) < 2:
            return
        
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        width = self.width()
        height = self.height()
        padding = 5
        
        draw_width = width - 2 * padding
        draw_height = height - 2 * padding
        
        # Normalize data
        data_range = self.max_value - self.min_value
        if data_range == 0:
            data_range = 1
        
        # Apply animation
        visible_points = int(len(self.data) * self.animation_progress)
        visible_data = self.data[:visible_points]
        
        # Calculate points
        points = []
        for i, value in enumerate(visible_data):
            x = padding + (i / (len(self.data) - 1)) * draw_width
            y = padding + draw_height - ((value - self.min_value) / data_range) * draw_height
            points.append((x, y))
        
        if len(points) < 2:
            return
        
        # Draw filled area with gradient
        path = painter.path()
        path.moveTo(points[0][0], height - padding)
        for x, y in points:
            path.lineTo(x, y)
        path.lineTo(points[-1][0], height - padding)
        path.closeSubpath()
        
        gradient = QLinearGradient(0, padding, 0, height - padding)
        gradient.setColorAt(0, self.area_color.lighter(150))
        gradient.setColorAt(1, self.area_color)
        
        painter.fillPath(path, QBrush(gradient))
        
        # Draw line
        pen = QPen(self.line_color)
        pen.setWidth(2)
        painter.setPen(pen)
        
        for i in range(len(points) - 1):
            x1, y1 = points[i]
            x2, y2 = points[i + 1]
            painter.drawLine(x1, y1, x2, y2)


class DonutSparkline(SparklineWidget):
    """Donut chart sparkline for showing proportions"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.slices = []  # List of (value, color)
        self.hole_size = 0.6  # 0-1, where 1 is full circle
    
    def set_slices(self, slices):
        """Set donut slices: [(value1, color1), (value2, color2), ...]"""
        self.slices = slices
        self.update()
    
    def set_hole_size(self, size):
        """Set hole size (0-1)"""
        self.hole_size = max(0, min(1, size))
        self.update()
    
    def paintEvent(self, event):
        if not self.slices:
            return
        
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        width = self.width()
        height = self.height()
        size = min(width, height) - 10
        
        center_x = width // 2
        center_y = height // 2
        outer_radius = size // 2
        inner_radius = int(outer_radius * self.hole_size)
        
        # Calculate total value
        total = sum(slice[0] for slice in self.slices)
        if total == 0:
            return
        
        # Draw slices
        start_angle = 0
        for value, color in self.slices:
            if isinstance(color, str):
                color = QColor(color)
            
            span_angle = int(360 * 16 * (value / total))
            
            # Draw outer ring
            painter.setBrush(color)
            painter.setPen(Qt.NoPen)
            painter.drawPie(
                center_x - outer_radius,
                center_y - outer_radius,
                outer_radius * 2,
                outer_radius * 2,
                start_angle,
                span_angle
            )
            
            # Draw inner hole (cut out)
            painter.setBrush(self.palette().window())
            painter.drawEllipse(
                center_x - inner_radius,
                center_y - inner_radius,
                inner_radius * 2,
                inner_radius * 2
            )
            
            start_angle += span_angle
