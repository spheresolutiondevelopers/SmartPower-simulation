"""
Chart widgets for data visualization
"""

from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame
from PySide6.QtCore import Qt, QTimer, QPointF, QRectF
from PySide6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QLinearGradient, QPainterPath
import random
import math
from datetime import datetime, timedelta

class EnergyChart(QWidget):
    """Energy flow chart widget"""
    
    def __init__(self, title="Energy Flow", parent=None):
        super().__init__(parent)
        self.title = title
        self.data = []
        self.labels = []
        self.colors = [
            QColor(231, 76, 60),    # Red - Consumption
            QColor(46, 204, 113),   # Green - Solar
            QColor(52, 152, 219),   # Blue - Grid
            QColor(155, 89, 182),   # Purple - Battery
        ]
        
        # Setup UI
        self.setup_ui()
        
        # Generate initial data
        self.generate_sample_data()
        
        # Update timer
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_data)
        self.update_timer.start(10000)  # Update every 10 seconds
        
        # Set minimum size
        self.setMinimumSize(400, 300)
    
    def setup_ui(self):
        """Setup chart UI"""
        # Main layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 15, 20, 15)
        main_layout.setSpacing(10)
        
        # Header
        header_layout = QHBoxLayout()
        
        # Title
        title_label = QLabel(self.title)
        title_label.setFont(QFont("Segoe UI", 14, QFont.Bold))
        title_label.setStyleSheet("color: #2c3e50;")
        header_layout.addWidget(title_label)
        
        # Spacer
        header_layout.addStretch()
        
        # Time range buttons
        time_ranges = ["24h", "7d", "30d", "1y"]
        for range_text in time_ranges:
            btn = QPushButton(range_text)
            btn.setFixedSize(40, 25)
            btn.setFont(QFont("Segoe UI", 9))
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #ecf0f1;
                    border: 1px solid #bdc3c7;
                    border-radius: 4px;
                    color: #2c3e50;
                }
                QPushButton:hover {
                    background-color: #3498db;
                    color: white;
                }
                QPushButton:checked {
                    background-color: #2980b9;
                    color: white;
                }
            """)
            btn.setCheckable(True)
            if range_text == "24h":
                btn.setChecked(True)
            header_layout.addWidget(btn)
        
        main_layout.addLayout(header_layout)
        
        # Legend
        self.setup_legend(main_layout)
        
        # Chart area will be drawn in paintEvent
    
    def setup_legend(self, parent_layout):
        """Setup chart legend"""
        legend_widget = QWidget()
        legend_layout = QHBoxLayout(legend_widget)
        legend_layout.setContentsMargins(0, 5, 0, 5)
        
        legend_items = [
            ("Consumption", self.colors[0]),
            ("Solar Generation", self.colors[1]),
            ("Grid Import", self.colors[2]),
            ("Battery", self.colors[3]),
        ]
        
        for name, color in legend_items:
            item_widget = QWidget()
            item_layout = QHBoxLayout(item_widget)
            item_layout.setContentsMargins(5, 0, 10, 0)
            
            # Color indicator
            color_label = QLabel("■")
            color_label.setFont(QFont("Segoe UI", 12))
            color_label.setStyleSheet(f"color: {color.name()};")
            item_layout.addWidget(color_label)
            
            # Name
            name_label = QLabel(name)
            name_label.setFont(QFont("Segoe UI", 9))
            name_label.setStyleSheet("color: #7f8c8d;")
            item_layout.addWidget(name_label)
            
            legend_layout.addWidget(item_widget)
        
        legend_layout.addStretch()
        parent_layout.addWidget(legend_widget)
    
    def generate_sample_data(self):
        """Generate sample data for the chart"""
        self.data = []
        self.labels = []
        
        # Generate 24 hours of data
        now = datetime.now()
        for i in range(24):
            hour = (now - timedelta(hours=23-i)).strftime("%H:00")
            self.labels.append(hour)
            
            # Generate random but realistic energy data
            consumption = 50 + random.uniform(-10, 30) + 20 * math.sin(2 * math.pi * i / 24)
            solar = max(0, 40 * math.sin(2 * math.pi * (i-6) / 24) + random.uniform(-5, 5))
            grid = consumption - solar
            battery = random.uniform(-10, 10)
            
            self.data.append([consumption, solar, grid, battery])
    
    def update_data(self):
        """Update chart data"""
        self.generate_sample_data()
        self.update()  # Trigger repaint
    
    def paintEvent(self, event):
        """Paint the chart"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Clear background
        painter.fillRect(self.rect(), QColor(255, 255, 255))
        
        if not self.data:
            return
        
        # Calculate chart area
        margin = 50
        chart_rect = QRectF(
            margin, margin,
            self.width() - 2 * margin,
            self.height() - 2 * margin
        )
        
        # Draw grid
        self._draw_grid(painter, chart_rect)
        
        # Draw data lines
        self._draw_data_lines(painter, chart_rect)
        
        # Draw axes
        self._draw_axes(painter, chart_rect)
        
        # Draw title
        painter.setFont(QFont("Segoe UI", 10))
        painter.setPen(QColor(44, 62, 80))
        painter.drawText(20, 25, self.title)
    
    def _draw_grid(self, painter, chart_rect):
        """Draw grid lines"""
        painter.setPen(QPen(QColor(236, 240, 241), 1, Qt.DashLine))
        
        # Horizontal grid lines
        for i in range(5):
            y = chart_rect.top() + (i / 4) * chart_rect.height()
            painter.drawLine(
                chart_rect.left(), y,
                chart_rect.right(), y
            )
    
    def _draw_data_lines(self, painter, chart_rect):
        """Draw data lines"""
        if not self.data:
            return
        
        num_points = len(self.data)
        if num_points < 2:
            return
        
        # Find min and max values for scaling
        all_values = [value for point in self.data for value in point]
        min_val = min(all_values)
        max_val = max(all_values)
        if max_val == min_val:
            max_val = min_val + 1
        
        # Draw each data series
        for series_idx in range(len(self.data[0])):
            color = self.colors[series_idx % len(self.colors)]
            pen = QPen(color, 2)
            pen.setCapStyle(Qt.RoundCap)
            pen.setJoinStyle(Qt.RoundJoin)
            painter.setPen(pen)
            
            # Create path for the line
            path = QPainterPath()
            
            for point_idx in range(num_points):
                x = chart_rect.left() + (point_idx / (num_points - 1)) * chart_rect.width()
                
                # Scale y value
                y_val = self.data[point_idx][series_idx]
                y = chart_rect.bottom() - ((y_val - min_val) / (max_val - min_val)) * chart_rect.height()
                
                if point_idx == 0:
                    path.moveTo(x, y)
                else:
                    path.lineTo(x, y)
            
            # Draw the line
            painter.drawPath(path)
            
            # Draw area under the line (for first series only)
            if series_idx == 0:  # Consumption
                area_path = QPainterPath(path)
                area_path.lineTo(chart_rect.right(), chart_rect.bottom())
                area_path.lineTo(chart_rect.left(), chart_rect.bottom())
                area_path.closeSubpath()
                
                gradient = QLinearGradient(0, chart_rect.top(), 0, chart_rect.bottom())
                gradient.setColorAt(0, QColor(231, 76, 60, 80))
                gradient.setColorAt(1, QColor(231, 76, 60, 20))
                
                painter.fillPath(area_path, QBrush(gradient))
    
    def _draw_axes(self, painter, chart_rect):
        """Draw axes and labels"""
        painter.setPen(QPen(QColor(189, 195, 199), 2))
        
        # Draw axes
        painter.drawLine(chart_rect.bottomLeft(), chart_rect.bottomRight())
        painter.drawLine(chart_rect.bottomLeft(), chart_rect.topLeft())
        
        # Draw x-axis labels (time)
        painter.setFont(QFont("Segoe UI", 8))
        painter.setPen(QColor(127, 140, 141))
        
        num_labels = min(8, len(self.labels))
        for i in range(0, len(self.labels), len(self.labels) // num_labels):
            if i < len(self.labels):
                x = chart_rect.left() + (i / (len(self.labels) - 1)) * chart_rect.width()
                label = self.labels[i]
                
                painter.drawText(
                    QRectF(x - 20, chart_rect.bottom() + 5, 40, 15),
                    Qt.AlignCenter, label
                )
        
        # Draw y-axis label
        painter.save()
        painter.translate(10, chart_rect.center().y())
        painter.rotate(-90)
        painter.drawText(0, 0, "Power (kW)")
        painter.restore()