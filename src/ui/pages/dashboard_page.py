"""
Smart Grid Simulation Dashboard - Modern, Sophisticated UI with Comprehensive Visualization
Time management uses TimeSelectionManager as Single Source of Truth
Uses SimulationController for thread-safe operations
"""

import os
import sys
from datetime import datetime, timedelta
from typing import Dict
import numpy as np
import pandas as pd
import logging
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, 
    QFrame, QSizePolicy, QScrollArea, QPushButton, QComboBox, 
    QProgressBar, QTableWidget, QTableWidgetItem, QHeaderView,
    QSpinBox, QDoubleSpinBox, QDateEdit, QTimeEdit, QGroupBox,
    QCheckBox, QRadioButton, QButtonGroup, QStackedWidget,
    QSplitter, QTabWidget, QToolButton, QMenu, QLineEdit,
    QGraphicsDropShadowEffect, QMessageBox
)
from PySide6.QtCore import (
    Qt, QTimer, Signal, Slot, QSize, QPropertyAnimation, 
    QEasingCurve, QDateTime, QDate, QTime, QParallelAnimationGroup
)
from PySide6.QtGui import (
    QFont, QPixmap, QColor, QLinearGradient, QPainter, 
    QBrush, QPen, QPainterPath, QFontMetrics, QIcon,
    QPalette, QRadialGradient
)
from PySide6.QtCharts import (
    QChart, QChartView, QLineSeries, QValueAxis, 
    QDateTimeAxis, QSplineSeries, QAreaSeries,
    QBarSeries, QBarSet, QBarCategoryAxis, QPieSeries,
    QPieSlice
)

# Import controller instead of direct simulation
try:
    from src.controllers.simulation_controller import get_simulation_controller
    CONTROLLER_AVAILABLE = True
except ImportError as e:
    CONTROLLER_AVAILABLE = False
    print(f"Warning: Simulation controller not available: {e}")

from ..widgets.energy_flow_chart import EnergyFlowSimulationChart
from ..widgets.modern_card import ModernCard
from ..widgets.custom_button import CustomButton
from ..widgets.gauge_widget import CircularGauge
from ..widgets.sparkline import SparklineWidget
from .base_page import BasePage
from src.models.timeselection import get_time_selection_manager


class GradientProgressBar(QProgressBar):
    """Custom progress bar with gradient fill"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimum(0)
        self.setMaximum(100)
        self.setTextVisible(True)
        self.setStyleSheet("""
            QProgressBar {
                border: 2px solid #2c3e50;
                border-radius: 10px;
                text-align: center;
                font-weight: bold;
                font-size: 12px;
                color: #2c3e50;
                background-color: rgba(44, 62, 80, 0.1);
                height: 25px;
            }
            QProgressBar::chunk {
                border-radius: 8px;
                background-color: qlineargradient(
                    spread:pad, x1:0, y1:0.5, x2:1, y2:0.5,
                    stop:0 #3498db, stop:0.5 #2ecc71, stop:1 #9b59b6
                );
            }
        """)


class MetricCard(QWidget):
    """Enhanced metric card with animations and gradients"""
    def __init__(self, title="", value="", unit="", icon="", 
                 color="#3498db", change="", trend="up",
                 description="", parent=None):
        super().__init__(parent)
        self.title = title
        self.value = value
        self.unit = unit
        self.icon = icon
        self.color = color
        self.change = change
        self.trend = trend
        self.description = description
        
        self.setup_ui()
        self.add_shadow()
        self.setup_animations()
    
    def setup_ui(self):
        self.setMinimumHeight(120)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(12)
        
        # Header with icon and title
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(12)
        
        icon_label = QLabel(self.icon)
        icon_label.setStyleSheet(f"font-size: 24px; color: {self.color};")
        icon_label.setFixedWidth(40)
        
        title_label = QLabel(self.title)
        title_font = QFont()
        title_font.setPointSize(12)
        title_font.setWeight(QFont.Bold)
        title_label.setFont(title_font)
        title_label.setStyleSheet(f"color: {self.color};")
        
        spacer = QWidget()
        spacer.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        
        self.change_label = QLabel()
        self.update_change_display()
        
        header_layout.addWidget(icon_label)
        header_layout.addWidget(title_label)
        header_layout.addWidget(spacer)
        header_layout.addWidget(self.change_label)
        
        # Value display
        value_layout = QHBoxLayout()
        value_layout.setContentsMargins(0, 0, 0, 0)
        
        self.value_label = QLabel(self.value)
        value_font = QFont()
        value_font.setPointSize(28)
        value_font.setWeight(QFont.Bold)
        self.value_label.setFont(value_font)
        self.value_label.setStyleSheet("color: #2c3e50;")
        
        if self.unit:
            unit_label = QLabel(self.unit)
            unit_font = QFont()
            unit_font.setPointSize(14)
            unit_label.setFont(unit_font)
            unit_label.setStyleSheet("color: #7f8c8d;")
            value_layout.addWidget(unit_label)
        
        value_layout.addWidget(self.value_label, 1)
        
        # Description
        desc_label = QLabel(self.description)
        desc_label.setStyleSheet("color: #95a5a6; font-size: 11px;")
        desc_label.setWordWrap(True)
        
        # Add gradient background
        self.setAutoFillBackground(True)
        palette = self.palette()
        gradient = QLinearGradient(0, 0, 0, self.height())
        gradient.setColorAt(0, QColor(255, 255, 255, 230))
        gradient.setColorAt(1, QColor(240, 242, 245, 230))
        palette.setBrush(QPalette.Window, QBrush(gradient))
        self.setPalette(palette)
        
        main_layout.addLayout(header_layout)
        main_layout.addLayout(value_layout)
        main_layout.addWidget(desc_label)
        
        self.setStyleSheet("""
            QWidget {
                background-color: white;
                border-radius: 15px;
                border: 1px solid #e1e8ed;
            }
            QWidget:hover {
                border: 1px solid #3498db;
                background-color: #f8fafc;
            }
        """)
    
    def add_shadow(self):
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0, 40))
        shadow.setOffset(0, 3)
        self.setGraphicsEffect(shadow)
    
    def setup_animations(self):
        self.animation = QPropertyAnimation(self, b"geometry")
        self.animation.setDuration(200)
        self.animation.setEasingCurve(QEasingCurve.OutCubic)
    
    def update_change_display(self):
        if self.change:
            trend_icon = "📈" if self.trend == "up" else "📉"
            color = "#27ae60" if self.trend == "up" else "#e74c3c"
            self.change_label.setText(f"{trend_icon} {self.change}")
            self.change_label.setStyleSheet(f"""
                color: {color}; 
                font-weight: bold; 
                font-size: 12px;
                background-color: rgba({color[1:3]}, {color[3:5]}, {color[5:7]}, 0.1);
                padding: 3px 8px;
                border-radius: 10px;
            """)
    
    def update_value(self, new_value, new_change="", new_trend=""):
        self.value_label.setText(new_value)
        if new_change:
            self.change = new_change
            self.trend = new_trend
            self.update_change_display()


class TimeRangeSelector(QWidget):
    """Advanced time range selector - Gets ALL time data from TimeSelectionManager"""
    range_changed = Signal(dict)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.time_manager = get_time_selection_manager()
        self.setup_ui()
        self.initialize_from_manager()
        self.connect_signals()
    
    def setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)
        
        # Time icon
        time_icon = QLabel("⏰")
        time_icon.setStyleSheet("font-size: 20px;")
        time_icon.setFixedWidth(30)
        
        # Preset selector
        self.preset_combo = QComboBox()
        
        # Add tooltips to show what each preset does
        preset_tooltips = {
            "🔄 Current (Live)": "Real-time monitoring mode (shows last hour)",
            "📅 Today": "Full day from midnight to midnight",
            "📊 This Week": "From Monday at 00:00 to current time",
            "📈 Last 24 Hours": "Last 24 hours from now",
            "📉 Last 7 Days": "Last 7 days from now",
            "🗓️ Last 30 Days": "Last 30 days from now",
            "⚡ Next Week Forecast": "Next 7 days forecast (future simulation)",
            "🎯 Custom Range": "Select custom start and end dates/times"
        }

        preset_items = [
            "🔄 Current (Live)",
            "📅 Today",
            "📊 This Week",
            "📈 Last 24 Hours",
            "📉 Last 7 Days",
            "🗓️ Last 30 Days",
            "⚡ Next Week Forecast",
            "🎯 Custom Range"
        ]

        for item in preset_items:
            self.preset_combo.addItem(item)
            index = self.preset_combo.findText(item)
            if index >= 0:
                self.preset_combo.setItemData(index, preset_tooltips.get(item, ""), Qt.ToolTipRole)

        self.preset_combo.setMinimumWidth(180)
        
        # Set style to ensure text visibility
        self.preset_combo.setStyleSheet("""
            QComboBox {
                padding: 10px 15px;
                border: 2px solid #e0e6ed;
                border-radius: 10px;
                background-color: white;
                font-size: 14px;
                color: #2c3e50;
                font-weight: normal;
            }
            QComboBox QAbstractItemView {
                font-size: 14px;
                color: #2c3e50;
                background-color: white;
                selection-background-color: #3498db;
                selection-color: white;
            }
            QComboBox::drop-down {
                border: none;
                width: 30px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid #2c3e50;
                width: 0;
                height: 0;
                margin-right: 10px;
            }
            QComboBox:hover {
                border-color: #3498db;
            }
        """)
        
        # Custom range controls (initially hidden)
        self.custom_container = QWidget()
        custom_layout = QHBoxLayout(self.custom_container)
        custom_layout.setContentsMargins(0, 0, 0, 0)
        custom_layout.setSpacing(10)
        
        from_label = QLabel("From:")
        from_label.setStyleSheet("color: #7f8c8d; font-weight: bold;")
        
        self.start_date = QDateEdit()
        self.start_date.setCalendarPopup(True)
        self.start_date.setDisplayFormat("dd/MM/yyyy")
        
        self.start_time = QTimeEdit()
        self.start_time.setDisplayFormat("HH:mm")
        
        to_label = QLabel("To:")
        to_label.setStyleSheet("color: #7f8c8d; font-weight: bold;")
        
        self.end_date = QDateEdit()
        self.end_date.setCalendarPopup(True)
        self.end_date.setDisplayFormat("dd/MM/yyyy")
        
        self.end_time = QTimeEdit()
        self.end_time.setDisplayFormat("HH:mm")
        
        custom_layout.addWidget(from_label)
        custom_layout.addWidget(self.start_date)
        custom_layout.addWidget(self.start_time)
        custom_layout.addWidget(to_label)
        custom_layout.addWidget(self.end_date)
        custom_layout.addWidget(self.end_time)
        custom_layout.addStretch()
        
        self.custom_container.setVisible(False)
        
        # Apply button
        self.apply_btn = QPushButton("Apply")
        self.apply_btn.setFixedWidth(80)
        self.apply_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #21618c;
            }
        """)
        
        layout.addWidget(time_icon)
        layout.addWidget(self.preset_combo)
        layout.addWidget(self.custom_container, 1)
        layout.addWidget(self.apply_btn)
        
        # Additional styling
        self.setStyleSheet("""
            QDateEdit, QTimeEdit {
                padding: 8px 12px;
                border: 1px solid #d1d9e6;
                border-radius: 6px;
                background-color: white;
            }
            QDateEdit:hover, QTimeEdit:hover {
                border-color: #3498db;
            }
        """)
    
    def initialize_from_manager(self):
        """Initialize UI from TimeSelectionManager - Single Source of Truth"""
        try:
            # Get current time data from manager
            time_data = self.time_manager.get_ui_initialization_data()
            
            # Set preset
            current_preset = time_data['preset']
            index = self.preset_combo.findText(current_preset)
            if index >= 0:
                self.preset_combo.setCurrentIndex(index)
            
            # Set date/time fields (ALWAYS set them from manager)
            start_date = time_data['start_date']
            start_time = time_data['start_time']
            end_date = time_data['end_date']
            end_time = time_data['end_time']
            
            self.start_date.setDate(QDate(
                start_date.year, start_date.month, start_date.day
            ))
            self.start_time.setTime(QTime(
                start_time.hour, start_time.minute
            ))
            self.end_date.setDate(QDate(
                end_date.year, end_date.month, end_date.day
            ))
            self.end_time.setTime(QTime(
                end_time.hour, end_time.minute
            ))
            
            # Show custom controls if custom range
            is_custom = current_preset == "🎯 Custom Range"
            self.custom_container.setVisible(is_custom)
            
            logging.getLogger(__name__).info(
                f"Time selector initialized from TimeSelectionManager: {current_preset}"
            )
            logging.getLogger(__name__).info(
                f"  Start: {start_date} {start_time}"
            )
            logging.getLogger(__name__).info(
                f"  End: {end_date} {end_time}"
            )
            
        except Exception as e:
            logging.getLogger(__name__).error(f"Failed to initialize time selector from TimeSelectionManager: {e}")
            # Set default to "Last 7 Days" as fallback
            self.preset_combo.setCurrentText("📉 Last 7 Days")
    
    def connect_signals(self):
        self.preset_combo.currentTextChanged.connect(self.on_preset_changed)
        self.apply_btn.clicked.connect(self.on_apply)
    
    def on_preset_changed(self, preset):
        """Handle preset selection change - Update UI fields from TimeSelectionManager"""
        try:
            is_custom = preset == "🎯 Custom Range"
            self.custom_container.setVisible(is_custom)
            
            # Always update UI fields to show what TimeSelectionManager will calculate
            time_range = self.time_manager.calculate_preset_range(preset)
            
            # Update UI fields to show the calculated range
            self.start_date.setDate(QDate(
                time_range.start.year, 
                time_range.start.month, 
                time_range.start.day
            ))
            self.start_time.setTime(QTime(
                time_range.start.hour, 
                time_range.start.minute
            ))
            self.end_date.setDate(QDate(
                time_range.end.year, 
                time_range.end.month, 
                time_range.end.day
            ))
            self.end_time.setTime(QTime(
                time_range.end.hour, 
                time_range.end.minute
            ))
            
            logging.getLogger(__name__).debug(
                f"Preset changed to '{preset}': {time_range.start} to {time_range.end}"
            )
            
        except Exception as e:
            logging.getLogger(__name__).warning(f"Could not calculate preset range for '{preset}': {e}")
    
    def on_apply(self):
        """Apply time range selection - Updates TimeSelectionManager (Single Source of Truth)"""
        try:
            preset = self.preset_combo.currentText()
            
            # Get datetime from UI fields
            start_qdate = self.start_date.date()
            start_qtime = self.start_time.time()
            end_qdate = self.end_date.date()
            end_qtime = self.end_time.time()
            
            start_dt = datetime(
                start_qdate.year(), start_qdate.month(), start_qdate.day(),
                start_qtime.hour(), start_qtime.minute()
            )
            end_dt = datetime(
                end_qdate.year(), end_qdate.month(), end_qdate.day(),
                end_qtime.hour(), end_qtime.minute()
            )
            
            # Update TimeSelectionManager (Single Source of Truth)
            success = self.time_manager.update_from_ui(preset, start_dt, end_dt)
            
            if success:
                # Emit signal to notify dashboard
                range_data = {
                    "preset": preset,
                    "start": QDateTime(start_qdate, start_qtime),
                    "end": QDateTime(end_qdate, end_qtime),
                    "success": True,
                    "message": f"Time range updated: {preset}"
                }
                self.range_changed.emit(range_data)
                
                logging.getLogger(__name__).info(f"Time range applied via TimeSelectionManager: {preset}")
            else:
                QMessageBox.warning(
                    self, 
                    "Invalid Time Range",
                    "The selected time range is invalid. Please check that end time is after start time."
                )
                logging.getLogger(__name__).warning(f"Failed to apply time range: {preset}")
                
        except Exception as e:
            logging.getLogger(__name__).error(f"Failed to apply time range: {e}")
            QMessageBox.critical(
                self,
                "Error",
                f"Failed to apply time range: {str(e)}"
            )


class SimulationGraph(QWidget):
    """Energy Flow Simulation Chart Container"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.chart = EnergyFlowSimulationChart()
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(0)
        layout.addWidget(self.chart)
    
    def update_with_simulation(self, simulation_state: dict, simulation_history=None):
        """Update chart with simulation data"""
        self.chart.update_with_simulation(simulation_state, simulation_history)
    
    def clear(self):
        """Clear chart data"""
        self.chart.clear()


class OptimizationPanel(QWidget):
    """Optimization recommendations panel"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Header
        header = QHBoxLayout()
        
        title = QLabel("🔮 Optimization Insights")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setWeight(QFont.Bold)
        title.setFont(title_font)
        title.setStyleSheet("color: #2c3e50;")
        
        self.auto_optimize = QPushButton("🤖 Auto-Optimize")
        self.auto_optimize.setFixedWidth(120)
        
        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.auto_optimize)
        
        # Recommendations grid
        grid = QGridLayout()
        grid.setSpacing(15)
        
        recommendations = [
            {
                "icon": "⚡",
                "title": "Peak Shaving",
                "description": "Reduce load during peak hours (14:00-18:00)",
                "savings": "$125/day",
                "priority": "high",
                "action": "Schedule battery discharge"
            },
            {
                "icon": "🌞",
                "title": "Solar Maximization",
                "description": "Increase solar panel efficiency by 7%",
                "savings": "$45/day",
                "priority": "medium",
                "action": "Adjust panel tilt"
            },
            {
                "icon": "🔋",
                "title": "Battery Optimization",
                "description": "Optimize charge/discharge cycles",
                "savings": "$68/day",
                "priority": "high",
                "action": "Update schedule"
            },
            {
                "icon": "🏭",
                "title": "Grid Arbitrage",
                "description": "Buy low, sell high - price differential detected",
                "savings": "$92/day",
                "priority": "medium",
                "action": "Enable trading"
            }
        ]
        
        for i, rec in enumerate(recommendations):
            card = self.create_recommendation_card(rec)
            grid.addWidget(card, i // 2, i % 2)
        
        # Savings summary
        summary = QWidget()
        summary.setStyleSheet("""
            QWidget {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 #3498db, stop:1 #2ecc71
                );
                border-radius: 12px;
                padding: 20px;
            }
        """)
        
        summary_layout = QHBoxLayout(summary)
        summary_layout.setContentsMargins(20, 15, 20, 15)
        
        total_savings = QLabel("💰 Total Potential Savings: <b>$330/day</b>")
        total_savings.setStyleSheet("color: white; font-size: 16px;")
        
        apply_all = QPushButton("Apply All Optimizations")
        apply_all.setStyleSheet("""
            QPushButton {
                background-color: white;
                color: #2c3e50;
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #f8f9fa;
            }
        """)
        
        summary_layout.addWidget(total_savings)
        summary_layout.addStretch()
        summary_layout.addWidget(apply_all)
        
        layout.addLayout(header)
        layout.addLayout(grid, 1)
        layout.addWidget(summary)
        
        self.setStyleSheet("""
            QPushButton {
                padding: 8px 15px;
                border: 1px solid #d1d9e6;
                border-radius: 8px;
                background-color: white;
                font-size: 14px;
            }
            QPushButton:hover {
                border-color: #3498db;
                background-color: #f8fafc;
            }
        """)
    
    def create_recommendation_card(self, data):
        card = QWidget()
        card.setMinimumHeight(120)
        
        layout = QVBoxLayout(card)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)
        
        # Header
        header = QHBoxLayout()
        
        icon = QLabel(data["icon"])
        icon.setStyleSheet("font-size: 24px;")
        
        title = QLabel(data["title"])
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setWeight(QFont.Bold)
        title.setFont(title_font)
        title.setStyleSheet("color: #2c3e50;")
        
        priority = QLabel("🔴" if data["priority"] == "high" else "🟡")
        priority.setToolTip("High priority" if data["priority"] == "high" else "Medium priority")
        
        header.addWidget(icon)
        header.addWidget(title, 1)
        header.addWidget(priority)
        
        # Description
        desc = QLabel(data["description"])
        desc.setStyleSheet("color: #7f8c8d; font-size: 13px;")
        desc.setWordWrap(True)
        
        # Footer
        footer = QHBoxLayout()
        
        savings = QLabel(f"💵 {data['savings']}")
        savings.setStyleSheet("color: #27ae60; font-weight: bold;")
        
        action_btn = QPushButton(data["action"])
        action_btn.setFixedWidth(120)
        action_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 6px 12px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        
        footer.addWidget(savings)
        footer.addStretch()
        footer.addWidget(action_btn)
        
        layout.addLayout(header)
        layout.addWidget(desc, 1)
        layout.addLayout(footer)
        
        card.setStyleSheet("""
            QWidget {
                background-color: white;
                border-radius: 12px;
                border: 1px solid #e1e8ed;
            }
            QWidget:hover {
                border-color: #3498db;
                background-color: #f8fafc;
            }
        """)
        
        # Add shadow
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(15)
        shadow.setColor(QColor(0, 0, 0, 30))
        shadow.setOffset(0, 2)
        card.setGraphicsEffect(shadow)
        
        return card


class PerformanceMatrix(QWidget):
    """Performance metrics with gauges and progress bars"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Header
        title = QLabel("📊 System Performance")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setWeight(QFont.Bold)
        title.setFont(title_font)
        title.setStyleSheet("color: #2c3e50;")
        
        # Performance grid
        grid = QGridLayout()
        grid.setSpacing(20)
        
        metrics = [
            {
                "name": "Renewable Penetration",
                "value": 82,
                "target": 85,
                "unit": "%",
                "color": "#27ae60",
                "icon": "🌿",
                "trend": "+4.2%"
            },
            {
                "name": "Self-Consumption",
                "value": 58,
                "target": 65,
                "unit": "%",
                "color": "#3498db",
                "icon": "⚡",
                "trend": "-1.8%"
            },
            {
                "name": "Cost Savings",
                "value": 78,
                "target": 80,
                "unit": "%",
                "color": "#9b59b6",
                "icon": "💰",
                "trend": "+12.5%"
            },
            {
                "name": "Carbon Reduction",
                "value": 92,
                "target": 90,
                "unit": "%",
                "color": "#1abc9c",
                "icon": "🌱",
                "trend": "+8.3%"
            }
        ]
        
        for i, metric in enumerate(metrics):
            widget = self.create_metric_widget(metric)
            grid.addWidget(widget, i // 2, i % 2)
        
        # Efficiency gauges
        gauges_title = QLabel("⚙️ System Efficiency")
        gauges_title.setStyleSheet("color: #2c3e50; font-weight: bold; font-size: 14px; margin-top: 10px;")
        
        gauges_layout = QHBoxLayout()
        gauges_layout.setSpacing(20)
        
        gauge_data = [
            {"label": "Overall", "value": 89, "color": "#3498db"},
            {"label": "Solar", "value": 92, "color": "#f39c12"},
            {"label": "Battery", "value": 85, "color": "#9b59b6"},
            {"label": "Grid", "value": 78, "color": "#2ecc71"}
        ]
        
        for gauge in gauge_data:
            gauge_widget = self.create_gauge_widget(gauge)
            gauges_layout.addWidget(gauge_widget)
        
        gauges_layout.addStretch()
        
        layout.addWidget(title)
        layout.addLayout(grid, 1)
        layout.addWidget(gauges_title)
        layout.addLayout(gauges_layout)
    
    def create_metric_widget(self, metric):
        widget = QWidget()
        widget.setMinimumHeight(100)
        
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)
        
        # Header
        header = QHBoxLayout()
        
        icon = QLabel(metric["icon"])
        icon.setStyleSheet("font-size: 20px;")
        
        name = QLabel(metric["name"])
        name.setStyleSheet("color: #2c3e50; font-weight: bold; font-size: 13px;")
        
        trend = QLabel(metric["trend"])
        color = "#27ae60" if metric["trend"].startswith("+") else "#e74c3c"
        trend.setStyleSheet(f"color: {color}; font-size: 12px;")
        
        header.addWidget(icon)
        header.addWidget(name, 1)
        header.addWidget(trend)
        
        # Progress bar
        progress = QProgressBar()
        progress.setMinimum(0)
        progress.setMaximum(100)
        progress.setValue(metric["value"])
        progress.setTextVisible(False)
        
        # Style the progress bar
        progress.setStyleSheet(f"""
            QProgressBar {{
                border: 1px solid #d1d9e6;
                border-radius: 6px;
                height: 10px;
                background-color: #f8f9fa;
            }}
            QProgressBar::chunk {{
                border-radius: 5px;
                background-color: {metric['color']};
            }}
        """)
        
        # Value and target
        footer = QHBoxLayout()
        
        value = QLabel(f"{metric['value']}{metric['unit']}")
        value_font = QFont()
        value_font.setPointSize(16)
        value_font.setWeight(QFont.Bold)
        value.setFont(value_font)
        value.setStyleSheet(f"color: {metric['color']};")
        
        target = QLabel(f"Target: {metric['target']}{metric['unit']}")
        target.setStyleSheet("color: #95a5a6; font-size: 12px;")
        
        footer.addWidget(value)
        footer.addStretch()
        footer.addWidget(target)
        
        layout.addLayout(header)
        layout.addWidget(progress)
        layout.addLayout(footer)
        
        widget.setStyleSheet("""
            QWidget {
                background-color: white;
                border-radius: 12px;
                border: 1px solid #e1e8ed;
            }
        """)
        
        return widget
    
    def create_gauge_widget(self, gauge):
        widget = QWidget()
        widget.setFixedSize(100, 120)
        
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)
        
        # Circular gauge placeholder
        gauge_circle = QLabel(f"{gauge['value']}%")
        gauge_circle.setAlignment(Qt.AlignCenter)
        gauge_circle.setFixedSize(80, 80)
        gauge_circle.setStyleSheet(f"""
            QLabel {{
                background-color: qradialgradient(
                    cx:0.5, cy:0.5, radius:0.5,
                    fx:0.5, fy:0.5,
                    stop:0 {gauge['color']}20,
                    stop:1 {gauge['color']}80
                );
                border: 3px solid {gauge['color']};
                border-radius: 40px;
                color: {gauge['color']};
                font-size: 18px;
                font-weight: bold;
            }}
        """)
        
        label = QLabel(gauge["label"])
        label.setAlignment(Qt.AlignCenter)
        label.setStyleSheet("color: #7f8c8d; font-size: 12px;")
        
        layout.addWidget(gauge_circle, 0, Qt.AlignHCenter)
        layout.addWidget(label)
        
        return widget


class AlertsPanel(QWidget):
    """System alerts and notifications panel"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.alerts = []
        self.setup_ui()
        self.load_sample_alerts()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Header with badge
        header = QHBoxLayout()
        
        title = QLabel("⚠️ System Alerts")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setWeight(QFont.Bold)
        title.setFont(title_font)
        title.setStyleSheet("color: #2c3e50;")
        
        self.alert_count = QLabel("3")
        self.alert_count.setAlignment(Qt.AlignCenter)
        self.alert_count.setFixedSize(24, 24)
        self.alert_count.setStyleSheet("""
            QLabel {
                background-color: #e74c3c;
                color: white;
                border-radius: 12px;
                font-weight: bold;
                font-size: 12px;
            }
        """)
        
        filter_btn = QPushButton("Filter")
        filter_btn.setFixedWidth(80)
        
        clear_btn = QPushButton("Clear All")
        clear_btn.setFixedWidth(80)
        
        header.addWidget(title)
        header.addWidget(self.alert_count)
        header.addStretch()
        header.addWidget(filter_btn)
        header.addWidget(clear_btn)
        
        # Alerts container
        self.alerts_container = QVBoxLayout()
        self.alerts_container.setSpacing(10)
        
        # Add scroll area for many alerts
        scroll_widget = QWidget()
        scroll_widget.setLayout(self.alerts_container)
        
        scroll_area = QScrollArea()
        scroll_area.setWidget(scroll_widget)
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
            QScrollBar:vertical {
                border: none;
                background-color: #f8f9fa;
                width: 8px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background-color: #d1d9e6;
                border-radius: 4px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #3498db;
            }
        """)
        
        layout.addLayout(header)
        layout.addWidget(scroll_area, 1)
        
        self.setStyleSheet("""
            QPushButton {
                padding: 6px 12px;
                border: 1px solid #d1d9e6;
                border-radius: 6px;
                background-color: white;
                font-size: 12px;
            }
            QPushButton:hover {
                border-color: #3498db;
                background-color: #f8fafc;
            }
        """)
    
    def load_sample_alerts(self):
        sample_alerts = [
            {
                "level": "critical",
                "icon": "🔥",
                "title": "Generator Overheating",
                "message": "Generator #2 temperature reached 92°C",
                "time": "10:45 AM",
                "action": "Reduce load or schedule maintenance"
            },
            {
                "level": "warning",
                "icon": "🔋",
                "title": "Low Battery State",
                "message": "Battery SOC will drop below 20% in 2 hours",
                "time": "10:30 AM",
                "action": "Enable charging or reduce discharge"
            },
            {
                "level": "info",
                "icon": "🌞",
                "title": "Solar Forecast Updated",
                "message": "Solar generation forecast accuracy improved by 15%",
                "time": "09:15 AM",
                "action": "Review generation schedule"
            }
        ]
        
        for alert in sample_alerts:
            self.add_alert(alert)
    
    def add_alert(self, alert_data):
        alert_widget = self.create_alert_widget(alert_data)
        self.alerts_container.insertWidget(0, alert_widget)
        self.alerts.append(alert_data)
        self.update_alert_count()
    
    def create_alert_widget(self, alert):
        widget = QWidget()
        widget.setMinimumHeight(90)
        
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(8)
        
        # Determine colors based on level
        colors = {
            "critical": {"bg": "#e74c3c", "text": "#c0392b", "light": "#fddfe1"},
            "warning": {"bg": "#f39c12", "text": "#d68910", "light": "#fef5e7"},
            "info": {"bg": "#3498db", "text": "#2980b9", "light": "#e8f4fc"}
        }
        color = colors.get(alert["level"], colors["info"])
        
        # Header
        header = QHBoxLayout()
        
        level_indicator = QLabel(f"{alert['icon']} {alert['level'].upper()}")
        level_indicator.setStyleSheet(f"""
            color: {color['text']};
            font-weight: bold;
            font-size: 12px;
            padding: 3px 10px;
            background-color: {color['light']};
            border-radius: 10px;
        """)
        
        time_label = QLabel(alert["time"])
        time_label.setStyleSheet("color: #95a5a6; font-size: 11px;")
        
        header.addWidget(level_indicator)
        header.addStretch()
        header.addWidget(time_label)
        
        # Title
        title = QLabel(alert["title"])
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setWeight(QFont.Bold)
        title.setFont(title_font)
        title.setStyleSheet(f"color: {color['text']};")
        
        # Message
        message = QLabel(alert["message"])
        message.setStyleSheet("color: #2c3e50; font-size: 13px;")
        message.setWordWrap(True)
        
        # Action
        action = QHBoxLayout()
        
        action_label = QLabel(f"💡 {alert['action']}")
        action_label.setStyleSheet("color: #7f8c8d; font-size: 11px; font-style: italic;")
        
        dismiss_btn = QPushButton("Dismiss")
        dismiss_btn.setFixedWidth(80)
        dismiss_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {color['bg']};
                color: white;
                border: none;
                border-radius: 6px;
                padding: 4px 8px;
                font-size: 11px;
            }}
            QPushButton:hover {{
                background-color: {color['text']};
            }}
        """)
        
        action.addWidget(action_label, 1)
        action.addWidget(dismiss_btn)
        
        layout.addLayout(header)
        layout.addWidget(title)
        layout.addWidget(message, 1)
        layout.addLayout(action)
        
        widget.setStyleSheet(f"""
            QWidget {{
                background-color: white;
                border-radius: 12px;
                border-left: 4px solid {color['bg']};
                border-right: 1px solid #e1e8ed;
                border-top: 1px solid #e1e8ed;
                border-bottom: 1px solid #e1e8ed;
            }}
            QWidget:hover {{
                background-color: {color['light']}10;
                border-color: {color['bg']};
            }}
        """)
        
        # Connect dismiss button
        dismiss_btn.clicked.connect(lambda: self.dismiss_alert(widget))
        
        return widget
    
    def dismiss_alert(self, widget):
        # Fade out animation
        animation = QPropertyAnimation(widget, b"windowOpacity")
        animation.setDuration(300)
        animation.setStartValue(1.0)
        animation.setEndValue(0.0)
        animation.finished.connect(lambda: self.remove_alert(widget))
        animation.start()
    
    def remove_alert(self, widget):
        for i in range(self.alerts_container.count()):
            if self.alerts_container.itemAt(i).widget() == widget:
                self.alerts_container.removeWidget(widget)
                widget.deleteLater()
                self.update_alert_count()
                break
    
    def update_alert_count(self):
        count = self.alerts_container.count()
        self.alert_count.setText(str(count))
        self.alert_count.setVisible(count > 0)


class RecentActivityPanel(QWidget):
    """Recent activities and events panel"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.activities = []
        self.setup_ui()
        self.load_sample_activities()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Header
        header = QHBoxLayout()
        
        title = QLabel("📝 Recent Activities")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setWeight(QFont.Bold)
        title.setFont(title_font)
        title.setStyleSheet("color: #2c3e50;")
        
        refresh_btn = QPushButton("🔄")
        refresh_btn.setFixedSize(30, 30)
        
        export_btn = QPushButton("📥")
        export_btn.setFixedSize(30, 30)
        
        header.addWidget(title)
        header.addStretch()
        header.addWidget(refresh_btn)
        header.addWidget(export_btn)
        
        # Timeline
        self.timeline_layout = QVBoxLayout()
        self.timeline_layout.setSpacing(5)
        
        # Add scroll area
        scroll_widget = QWidget()
        scroll_widget.setLayout(self.timeline_layout)
        
        scroll_area = QScrollArea()
        scroll_area.setWidget(scroll_widget)
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
        """)
        
        layout.addLayout(header)
        layout.addWidget(scroll_area, 1)
        
        # Style buttons
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #f8f9fa;
                border: 1px solid #d1d9e6;
                border-radius: 15px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #e9ecef;
                border-color: #3498db;
            }
        """)
        export_btn.setStyleSheet(refresh_btn.styleSheet())
    
    def load_sample_activities(self):
        activities = [
            {"time": "10:30", "icon": "🔋", "action": "Battery charging started", "value": "50 kW", "status": "success"},
            {"time": "10:15", "icon": "⚡", "action": "Peak load detected", "value": "2.8 MW", "status": "warning"},
            {"time": "09:45", "icon": "☀️", "action": "Solar generation peak", "value": "2.1 MW", "status": "success"},
            {"time": "09:30", "icon": "🏭", "action": "Grid import reduced", "value": "0.4 MW", "status": "info"},
            {"time": "08:45", "icon": "🔧", "action": "Maintenance scheduled", "value": "Generator #2", "status": "info"},
            {"time": "08:15", "icon": "📊", "action": "Daily report generated", "value": "View", "status": "success"},
            {"time": "07:30", "icon": "⚡", "action": "Morning load peak", "value": "2.8 MW", "status": "warning"},
            {"time": "06:45", "icon": "⛽", "action": "Generator #1 started", "value": "Backup mode", "status": "info"},
            {"time": "05:30", "icon": "🌙", "action": "Night optimization", "value": "Completed", "status": "success"},
            {"time": "00:15", "icon": "💤", "action": "System entered low-power", "value": "Standby", "status": "info"}
        ]
        
        for activity in activities:
            self.add_activity(activity)
    
    def add_activity(self, activity):
        widget = self.create_activity_widget(activity)
        self.timeline_layout.addWidget(widget)
        self.activities.append(activity)
    
    def create_activity_widget(self, activity):
        widget = QWidget()
        widget.setMinimumHeight(60)
        
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(10, 5, 10, 5)
        layout.setSpacing(15)
        
        # Time
        time_label = QLabel(activity["time"])
        time_label.setFixedWidth(50)
        time_label.setAlignment(Qt.AlignCenter)
        time_label.setStyleSheet("""
            QLabel {
                color: #3498db;
                font-weight: bold;
                font-size: 12px;
                background-color: #e8f4fc;
                border-radius: 10px;
                padding: 5px;
            }
        """)
        
        # Icon
        icon_label = QLabel(activity["icon"])
        icon_label.setFixedWidth(30)
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setStyleSheet("font-size: 18px;")
        
        # Content
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(2)
        
        action_label = QLabel(activity["action"])
        action_label.setStyleSheet("color: #2c3e50; font-size: 13px;")
        
        value_label = QLabel(activity["value"])
        value_label.setStyleSheet("color: #7f8c8d; font-size: 11px;")
        
        content_layout.addWidget(action_label)
        content_layout.addWidget(value_label)
        
        # Status indicator
        status_colors = {
            "success": "#27ae60",
            "warning": "#f39c12",
            "info": "#3498db",
            "error": "#e74c3c"
        }
        color = status_colors.get(activity["status"], "#95a5a6")
        
        status_indicator = QLabel("●")
        status_indicator.setFixedWidth(20)
        status_indicator.setAlignment(Qt.AlignCenter)
        status_indicator.setStyleSheet(f"color: {color}; font-size: 16px;")
        
        layout.addWidget(time_label)
        layout.addWidget(icon_label)
        layout.addWidget(content_widget, 1)
        layout.addWidget(status_indicator)
        
        widget.setStyleSheet("""
            QWidget {
                background-color: white;
                border-radius: 10px;
                border: 1px solid #f1f3f4;
            }
            QWidget:hover {
                background-color: #f8fafc;
                border-color: #e1e8ed;
            }
        """)
        
        return widget


class DashboardPage(BasePage):
    """Main dashboard with simulation integration using SimulationController"""
    
    refresh_requested = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.logger = logging.getLogger(__name__)
        
        # Initialize controller
        self.controller = None
        self.simulation_running = False
        
        self.setup_dashboard()
        self.setup_animations()
        self.connect_to_controller()
        self.start_update_timer()
    
    def connect_to_controller(self):
        """Connect to simulation controller"""
        if CONTROLLER_AVAILABLE:
            try:
                self.controller = get_simulation_controller()
                
                # Connect controller signals to UI slots
                self._connect_controller_signals()
                
                # Initialize UI with current state
                self.update_ui_from_state(self.controller.get_current_state())
                
                self.logger.info("Connected to simulation controller")
                
            except Exception as e:
                self.logger.error(f"Failed to connect to controller: {e}")
                self.controller = None
                self.show_controller_error("Simulation controller unavailable")
        else:
            self.logger.warning("Simulation controller not available, using demo mode")
            self.show_controller_error("Simulation controller module not available")
    
    def _connect_controller_signals(self):
        """Connect all controller signals to UI slots"""
        if not self.controller:
            return
        
        # Connect controller signals
        self.controller.simulation_state_updated.connect(self.update_ui_from_state)
        self.controller.simulation_progress_updated.connect(self.on_progress_update)
        self.controller.simulation_started.connect(self.on_simulation_started)
        self.controller.simulation_paused.connect(self.on_simulation_paused)
        self.controller.simulation_resumed.connect(self.on_simulation_resumed)
        self.controller.simulation_stopped.connect(self.on_simulation_stopped)
        self.controller.simulation_error.connect(self.on_simulation_error)
    
    def show_controller_error(self, message: str):
        """Show controller error in UI"""
        self.logger.error(message)
        if hasattr(self, 'sim_status'):
            self.sim_status.setText("❌ Controller Error")
            self.sim_status.setStyleSheet("""
                QLabel {
                    color: #e74c3c;
                    font-weight: bold;
                    font-size: 14px;
                    background-color: #fdeaea;
                    padding: 5px 15px;
                    border-radius: 15px;
                }
            """)
    
    def setup_dashboard(self):
        """Setup the complete dashboard UI"""
        content_widget = self.get_content_widget()
        
        # Main layout with margins
        main_layout = QVBoxLayout(content_widget)
        main_layout.setContentsMargins(25, 25, 25, 25)
        main_layout.setSpacing(25)
        
        # Set background gradient
        content_widget.setAutoFillBackground(True)
        palette = content_widget.palette()
        gradient = QLinearGradient(0, 0, 0, content_widget.height())
        gradient.setColorAt(0, QColor(248, 250, 252))
        gradient.setColorAt(1, QColor(241, 243, 245))
        palette.setBrush(QPalette.Window, QBrush(gradient))
        content_widget.setPalette(palette)
        
        # PART 1: Simulation Controls & Visualization
        part1_widget = self.create_part1()
        main_layout.addWidget(part1_widget)
        
        # PART 2: Analytics & Monitoring
        part2_widget = self.create_part2()
        main_layout.addWidget(part2_widget)
        
        self.set_content_layout(main_layout)
    
    def on_time_range_changed(self, range_data: dict):
        """Handle time range changes from UI"""
        try:
            # Forward to controller
            if self.controller:
                self.controller.request_update_time_range.emit(range_data)
            
            self.logger.info(f"Time range updated: {range_data.get('preset', 'Unknown')}")
            
        except Exception as e:
            self.logger.error(f"Failed to update time range: {e}")
            QMessageBox.warning(
                self,
                "Time Range Error",
                f"Failed to update time range: {str(e)}"
            )
    
    def create_part1(self):
        """Create Part 1: Simulation Controls & Visualization"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)
        
        # SECTION 1: Time & Simulation Controls
        section1 = QWidget()
        section1_layout = QVBoxLayout(section1)
        section1_layout.setContentsMargins(20, 20, 20, 20)
        section1_layout.setSpacing(15)
        
        # Control header
        control_header = QHBoxLayout()
        
        control_title = QLabel("⏰ Simulation Controls")
        control_title_font = QFont()
        control_title_font.setPointSize(16)
        control_title_font.setWeight(QFont.Bold)
        control_title.setFont(control_title_font)
        control_title.setStyleSheet("color: #2c3e50;")
        
        self.sim_status = QLabel("● Stopped")
        self.sim_status.setStyleSheet("""
            QLabel {
                color: #e74c3c;
                font-weight: bold;
                font-size: 14px;
                background-color: #fdeaea;
                padding: 5px 15px;
                border-radius: 15px;
            }
        """)
        
        control_header.addWidget(control_title)
        control_header.addStretch()
        control_header.addWidget(self.sim_status)
        
        # Time range selector
        self.time_selector = TimeRangeSelector()
        self.time_selector.range_changed.connect(self.on_time_range_changed)
        
        # Action buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(15)
        
        self.refresh_btn = QPushButton("🔄 Refresh Dashboard")
        self.refresh_btn.setIconSize(QSize(20, 20))
        self.refresh_btn.setMinimumHeight(45)
        
        self.simulate_btn = QPushButton("🚀 Start Simulation")
        self.simulate_btn.setIconSize(QSize(20, 20))
        self.simulate_btn.setMinimumHeight(45)
        
        self.load_btn = QPushButton("📂 Load Scenario")
        self.load_btn.setIconSize(QSize(20, 20))
        self.load_btn.setMinimumHeight(45)
        
        self.save_btn = QPushButton("💾 Save Scenario")
        self.save_btn.setIconSize(QSize(20, 20))
        self.save_btn.setMinimumHeight(45)
        
        # Style buttons
        button_style = """
            QPushButton {
                border: none;
                border-radius: 10px;
                padding: 12px 24px;
                font-weight: bold;
                font-size: 14px;
            }
        """
        
        self.refresh_btn.setStyleSheet(button_style + """
            QPushButton {
                background-color: #f8f9fa;
                color: #2c3e50;
                border: 2px solid #e9ecef;
            }
            QPushButton:hover {
                background-color: #e9ecef;
                border-color: #3498db;
            }
        """)
        
        self.simulate_btn.setStyleSheet(button_style + """
            QPushButton {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 #3498db, stop:1 #2ecc71
                );
                color: white;
            }
            QPushButton:hover {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 #2980b9, stop:1 #27ae60
                );
            }
        """)
        
        self.load_btn.setStyleSheet(button_style + """
            QPushButton {
                background-color: #f39c12;
                color: white;
            }
            QPushButton:hover {
                background-color: #d68910;
            }
        """)
        
        self.save_btn.setStyleSheet(button_style + """
            QPushButton {
                background-color: #9b59b6;
                color: white;
            }
            QPushButton:hover {
                background-color: #8e44ad;
            }
        """)
        
        button_layout.addWidget(self.refresh_btn)
        button_layout.addWidget(self.simulate_btn)
        button_layout.addWidget(self.load_btn)
        button_layout.addWidget(self.save_btn)
        button_layout.addStretch()
        
        section1_layout.addLayout(control_header)
        section1_layout.addWidget(self.time_selector)
        section1_layout.addLayout(button_layout)
        
        # SECTION 2: Progress Cards & Analytics
        section2 = QWidget()
        section2_layout = QVBoxLayout(section2)
        section2_layout.setContentsMargins(20, 20, 20, 20)
        section2_layout.setSpacing(15)
        
        progress_title = QLabel("📊 Real-time Metrics")
        progress_title_font = QFont()
        progress_title_font.setPointSize(16)
        progress_title_font.setWeight(QFont.Bold)
        progress_title.setFont(progress_title_font)
        progress_title.setStyleSheet("color: #2c3e50;")
        
        # Progress cards grid
        cards_grid = QGridLayout()
        cards_grid.setSpacing(20)
        
        # Create metric cards dictionary for easy updates
        self.metric_cards = {}
        
        # Create progress cards with real IDs
        cards_data = [
            {
                "title": "Battery Charge",
                "value": "62",
                "unit": "%",
                "icon": "🔋",
                "color": "#9b59b6",
                "change": "+8.7",
                "trend": "up",
                "description": "Total battery state of charge"
            },
            {
                "title": "Solar Intensity",
                "value": "85",
                "unit": "%",
                "icon": "☀️",
                "color": "#f39c12",
                "change": "+5.3",
                "trend": "up",
                "description": "Current solar radiation level"
            },
            {
                "title": "Solar Generation",
                "value": "2.4",
                "unit": "MW",
                "icon": "⚡",
                "color": "#2ecc71",
                "change": "-0.2",
                "trend": "down",
                "description": "Active solar power generation"
            },
            {
                "title": "Power Consumption",
                "value": "1.8",
                "unit": "MW",
                "icon": "🏠",
                "color": "#1abc9c",
                "change": "-5.2",
                "trend": "down",
                "description": "Current load consumption rate"
            },
            {
                "title": "Grid Power",
                "value": "0.4",
                "unit": "MW",
                "icon": "🏭",
                "color": "#3498db",
                "change": "+0.1",
                "trend": "up",
                "description": "Grid import/export power"
            },
            {
                "title": "Generator Fuel",
                "value": "78",
                "unit": "%",
                "icon": "⛽",
                "color": "#e74c3c",
                "change": "-12.4",
                "trend": "down",
                "description": "Remaining fuel capacity"
            }
        ]

        card_ids = ["battery_card", "solar_card", "generation_card", "load_card", "grid_card", "fuel_card"]
        
        for i, card_data in enumerate(cards_data):
            row = i // 3
            col = i % 3
            card = MetricCard(**card_data)
            self.metric_cards[card_ids[i]] = card
            cards_grid.addWidget(card, row, col)
        
        section2_layout.addWidget(progress_title)
        section2_layout.addLayout(cards_grid)
        
        # SECTION 3: Main Simulation Graph
        section3 = QWidget()
        section3_layout = QVBoxLayout(section3)
        section3_layout.setContentsMargins(0, 0, 0, 0)
        section3_layout.setSpacing(0)
        
        self.simulation_graph = SimulationGraph()
        section3_layout.addWidget(self.simulation_graph)
        
        # Add sections to part 1
        layout.addWidget(section1)
        layout.addWidget(section2)
        layout.addWidget(section3, 1)
        
        # Style sections
        sections = [section1, section2, section3]
        for section in sections:
            section.setStyleSheet("""
                QWidget {
                    background-color: white;
                    border-radius: 20px;
                    border: 1px solid #e1e8ed;
                }
            """)
            # Add shadow
            shadow = QGraphicsDropShadowEffect()
            shadow.setBlurRadius(30)
            shadow.setColor(QColor(0, 0, 0, 20))
            shadow.setOffset(0, 5)
            section.setGraphicsEffect(shadow)
        
        # Connect signals
        self.refresh_btn.clicked.connect(self.refresh_dashboard)
        self.simulate_btn.clicked.connect(self.toggle_simulation)
        
        return widget
    
    def create_part2(self):
        """Create Part 2: Analytics & Monitoring"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)
        
        # ROW 1: Optimization & Performance
        row1 = QWidget()
        row1_layout = QHBoxLayout(row1)
        row1_layout.setContentsMargins(0, 0, 0, 0)
        row1_layout.setSpacing(20)
        
        # Column 1: Optimization
        col1 = QWidget()
        col1_layout = QVBoxLayout(col1)
        col1_layout.setContentsMargins(0, 0, 0, 0)
        col1_layout.setSpacing(0)
        
        self.optimization_panel = OptimizationPanel()
        col1_layout.addWidget(self.optimization_panel)
        
        # Column 2: Performance
        col2 = QWidget()
        col2_layout = QVBoxLayout(col2)
        col2_layout.setContentsMargins(0, 0, 0, 0)
        col2_layout.setSpacing(0)
        
        self.performance_matrix = PerformanceMatrix()
        col2_layout.addWidget(self.performance_matrix)
        
        row1_layout.addWidget(col1, 1)
        row1_layout.addWidget(col2, 1)
        
        # ROW 2: Alerts & Activities
        row2 = QWidget()
        row2_layout = QHBoxLayout(row2)
        row2_layout.setContentsMargins(0, 0, 0, 0)
        row2_layout.setSpacing(20)
        
        # Column 1: Alerts
        col3 = QWidget()
        col3_layout = QVBoxLayout(col3)
        col3_layout.setContentsMargins(0, 0, 0, 0)
        col3_layout.setSpacing(0)
        
        self.alerts_panel = AlertsPanel()
        col3_layout.addWidget(self.alerts_panel)
        
        # Column 2: Activities
        col4 = QWidget()
        col4_layout = QVBoxLayout(col4)
        col4_layout.setContentsMargins(0, 0, 0, 0)
        col4_layout.setSpacing(0)
        
        self.activity_panel = RecentActivityPanel()
        col4_layout.addWidget(self.activity_panel)
        
        row2_layout.addWidget(col3, 1)
        row2_layout.addWidget(col4, 1)
        
        # Add rows to layout
        layout.addWidget(row1)
        layout.addWidget(row2)
        
        # Style all panels
        panels = [col1, col2, col3, col4]
        for panel in panels:
            panel.setStyleSheet("""
                QWidget {
                    background-color: white;
                    border-radius: 20px;
                    border: 1px solid #e1e8ed;
                }
            """)
            # Add shadow
            shadow = QGraphicsDropShadowEffect()
            shadow.setBlurRadius(25)
            shadow.setColor(QColor(0, 0, 0, 15))
            shadow.setOffset(0, 3)
            panel.setGraphicsEffect(shadow)
        
        return widget
    
    def setup_animations(self):
        """Setup animations for dashboard elements"""
        self.animations = QParallelAnimationGroup()
    
    def start_update_timer(self):
        """Start timer for periodic updates"""
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_dashboard)
        self.update_timer.start(1000)
    
    def toggle_simulation(self):
        """Toggle simulation state using controller"""
        if not self.controller:
            self.show_controller_error("Controller not available")
            return
        
        if self.simulation_running:
            if self.controller.is_paused:
                self.resume_simulation()
            else:
                self.pause_simulation()
        else:
            self.start_simulation()
    
    def start_simulation(self):
        """Start simulation via controller"""
        if not self.controller:
            self.show_controller_error("Controller not available")
            return
        
        # Get speed (you might want to add a speed control widget)
        speed = 100.0  # Fast speed by default
        
        # Request simulation start via controller
        self.controller.request_start_simulation.emit(speed)
    
    def stop_simulation(self):
        """Stop simulation via controller"""
        if self.controller:
            self.controller.request_stop_simulation.emit()
    
    def pause_simulation(self):
        """Pause simulation via controller"""
        if self.controller:
            self.controller.request_pause_simulation.emit()
    
    def resume_simulation(self):
        """Resume simulation via controller"""
        if self.controller:
            self.controller.request_resume_simulation.emit()
    
    def on_simulation_started(self):
        """Handle simulation started from controller"""
        self.simulation_running = True
        self.simulate_btn.setText("⏸️ Pause Simulation")
        self.sim_status.setText("▶️ Running...")
        self.sim_status.setStyleSheet("""
            QLabel {
                color: #27ae60;
                font-weight: bold;
                font-size: 14px;
                background-color: #e8f8f0;
                padding: 5px 15px;
                border-radius: 15px;
            }
        """)
        self.logger.info("Simulation started via controller")
    
    def on_simulation_paused(self):
        """Handle simulation paused from controller"""
        self.simulate_btn.setText("▶️ Resume Simulation")
        self.sim_status.setText("⏸️ Paused")
        self.sim_status.setStyleSheet("""
            QLabel {
                color: #f39c12;
                font-weight: bold;
                font-size: 14px;
                background-color: #fef5e7;
                padding: 5px 15px;
                border-radius: 15px;
            }
        """)
        self.logger.info("Simulation paused")
    
    def on_simulation_resumed(self):
        """Handle simulation resumed from controller"""
        self.simulate_btn.setText("⏸️ Pause Simulation")
        self.sim_status.setText("▶️ Running")
        self.sim_status.setStyleSheet("""
            QLabel {
                color: #27ae60;
                font-weight: bold;
                font-size: 14px;
                background-color: #e8f8f0;
                padding: 5px 15px;
                border-radius: 15px;
            }
        """)
        self.logger.info("Simulation resumed")
    
    def on_simulation_stopped(self, results: dict):
        """Handle simulation stopped from controller"""
        self.simulation_running = False
        self.simulate_btn.setText("🚀 Start Simulation")
        self.sim_status.setText("● Stopped")
        self.sim_status.setStyleSheet("""
            QLabel {
                color: #e74c3c;
                font-weight: bold;
                font-size: 14px;
                background-color: #fdeaea;
                padding: 5px 15px;
                border-radius: 15px;
            }
        """)
        
        # Display results
        hours = results.get('total_hours_simulated', 0)
        self.logger.info(f"Simulation complete: {hours} hours simulated")
        
        # Update UI with results if needed
        if hours > 0:
            QMessageBox.information(
                self,
                "Simulation Complete",
                f"Simulation completed successfully!\n\n"
                f"Hours simulated: {hours}\n"
                f"Total energy consumed: {results.get('total_energy_consumed_kwh', 0):.1f} kWh\n"
                f"Total solar generated: {results.get('total_solar_generated_kwh', 0):.1f} kWh\n"
                f"Grid dependency: {results.get('grid_dependency_rate', 0):.1f}%"
            )
    
    def on_simulation_error(self, error_msg: str):
        """Handle simulation error from controller"""
        self.logger.error(f"Simulation error: {error_msg}")
        
        # Reset UI state
        self.simulation_running = False
        self.simulate_btn.setText("🚀 Start Simulation")
        self.sim_status.setText("❌ Error")
        self.sim_status.setStyleSheet("""
            QLabel {
                color: #e74c3c;
                font-weight: bold;
                font-size: 14px;
                background-color: #fdeaea;
                padding: 5px 15px;
                border-radius: 15px;
            }
        """)
        
        # Show error message
        QMessageBox.critical(self, "Simulation Error", error_msg)
    
    def on_progress_update(self, progress: dict):
        """Handle progress updates from controller"""
        if hasattr(self, 'sim_status'):
            percent = progress.get('progress_percent', 0)
            current = progress.get('current_hour', 0)
            total = progress.get('total_hours', 1)
            current_time = progress.get('current_time', datetime.now())
            
            # Format time if it's a datetime
            if isinstance(current_time, datetime):
                time_str = current_time.strftime("%H:%M:%S")
            else:
                time_str = str(current_time)
            
            # Update status label
            self.sim_status.setText(
                f"▶️ Running • {percent:.1f}% ({current}/{total} hours) • {time_str}"
            )
    
    def update_ui_from_state(self, state: dict):
        """Update UI from simulation state (called from main thread via controller signal)"""
        try:
            # Update simulation graph
            if hasattr(self, 'simulation_graph'):
                # Get history data via controller
                history_df = None
                if self.controller:
                    history_df = self.controller.get_history_dataframe()
                self.simulation_graph.update_with_simulation(state, history_df)
            
            # Update metric cards with real data
            if hasattr(self, 'metric_cards'):
                # Battery card
                battery_soc = state.get('battery_soc', 0.0)
                battery_charging = state.get('battery_charging', False)
                
                battery_trend = "up" if battery_charging else "down"
                battery_change = f"+{np.random.uniform(0.1, 1.5):.1f}%" if battery_charging else f"-{np.random.uniform(0.1, 1.5):.1f}%"
                
                if 'battery_card' in self.metric_cards:
                    self.metric_cards['battery_card'].update_value(
                        f"{battery_soc:.1f}",
                        battery_change,
                        battery_trend
                    )
                
                # Solar card
                solar_irradiance = state.get('solar_irradiance', 0.0)
                solar_generation = state.get('solar_generation', 0.0)
                
                if solar_irradiance > 0:
                    solar_trend = "up" if solar_irradiance > 500 else "steady"
                    solar_change = f"+{np.random.uniform(1, 10):.1f}%" if solar_irradiance > 500 else "±0.0%"
                else:
                    solar_trend = "down"
                    solar_change = "0.0%"
                
                if 'solar_card' in self.metric_cards:
                    self.metric_cards['solar_card'].update_value(
                        f"{solar_irradiance:.0f}",
                        solar_change,
                        solar_trend
                    )
                
                # Generation card
                if 'generation_card' in self.metric_cards:
                    self.metric_cards['generation_card'].update_value(
                        f"{solar_generation:.1f}",
                        f"+{np.random.uniform(0.1, 0.5):.1f}",
                        "up" if solar_generation > 0 else "down"
                    )
                
                # Load card
                load_power = state.get('load_power', 0.0)
                if 'load_card' in self.metric_cards:
                    self.metric_cards['load_card'].update_value(
                        f"{load_power:.1f}",
                        f"-{np.random.uniform(0.1, 0.5):.1f}",
                        "down" if load_power < 120 else "up"
                    )
                
                # Grid card
                grid_power = state.get('grid_power', 0.0)
                if 'grid_card' in self.metric_cards:
                    self.metric_cards['grid_card'].update_value(
                        f"{grid_power:.1f}",
                        f"+{np.random.uniform(0.1, 0.3):.1f}" if grid_power > 0 else "0.0",
                        "up" if grid_power > 0 else "steady"
                    )
                    
        except Exception as e:
            self.logger.error(f"Error updating UI from state: {e}")
    
    def refresh_dashboard(self):
        """Refresh all dashboard data"""
        self.refresh_btn.setText("🔄 Refreshing...")
        self.refresh_btn.setEnabled(False)
        
        if self.controller:
            # Get latest state
            state = self.controller.get_current_state()
            self.update_ui_from_state(state)
        
        # Simulate refresh delay
        QTimer.singleShot(1500, self.complete_refresh)
        self.refresh_requested.emit()
    
    def complete_refresh(self):
        """Complete the refresh operation"""
        self.refresh_btn.setText("🔄 Refresh Dashboard")
        self.refresh_btn.setEnabled(True)
    
    def update_dashboard(self):
        """Update dashboard with live data"""
        # Update time display if simulation is not running
        if not self.simulation_running:
            current_time = datetime.now().strftime("%H:%M:%S")
            if hasattr(self, 'sim_status'):
                # Keep the stopped status but update time
                if "● Stopped" in self.sim_status.text():
                    self.sim_status.setText(f"● Stopped • {current_time}")
    
    def cleanup(self):
        """Cleanup resources"""
        if self.controller:
            self.controller.cleanup()
        if hasattr(self, 'update_timer'):
            self.update_timer.stop()
        super().cleanup()


# Export the dashboard page
__all__ = ['DashboardPage']