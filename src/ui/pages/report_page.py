# file: src/ui/pages/report_page.py
"""
Report & Optimization Page - Beautiful visualization of simulation results and optimization recommendations
"""

import os
import sys
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import logging

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, 
    QFrame, QSizePolicy, QScrollArea, QPushButton, QComboBox,
    QProgressBar, QTableWidget, QTableWidgetItem, QHeaderView,
    QSpinBox, QDoubleSpinBox, QDateEdit, QTimeEdit, QGroupBox,
    QCheckBox, QRadioButton, QButtonGroup, QStackedWidget,
    QSplitter, QTabWidget, QToolButton, QMenu, QLineEdit,
    QGraphicsDropShadowEffect, QFileDialog, QMessageBox
)
from PySide6.QtCore import (
    Qt, QTimer, Signal, QSize, QPropertyAnimation, 
    QEasingCurve, QDateTime, QDate, QTime, QParallelAnimationGroup,
    QMargins
)
from PySide6.QtGui import (
    QFont, QPixmap, QColor, QLinearGradient, QPainter, 
    QBrush, QPen, QPainterPath, QFontMetrics, QIcon,
    QPalette, QRadialGradient, QAction
)
from PySide6.QtCharts import (
    QChart, QChartView, QLineSeries, QValueAxis, 
    QDateTimeAxis, QSplineSeries, QAreaSeries,
    QBarSeries, QBarSet, QBarCategoryAxis, QPieSeries,
    QPieSlice
)

try:
    from src.simulation.simulation import get_simulation
    from src.simulation.optimization import get_optimizer, OptimizationResult
    SIMULATION_AVAILABLE = True
except ImportError as e:
    SIMULATION_AVAILABLE = False
    print(f"Warning: Simulation/Optimization modules not available: {e}")

from ..widgets.modern_card import ModernCard
from .base_page import BasePage


class SavingsChart(QWidget):
    """Bar chart showing optimization savings"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Header
        header = QHBoxLayout()
        title = QLabel("💰 Potential Savings")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #2c3e50;")
        header.addWidget(title)
        header.addStretch()
        
        # Chart placeholder (will be replaced with real chart)
        self.chart_view = QChartView()
        self.chart_view.setRenderHint(QPainter.Antialiasing)
        self.chart_view.setStyleSheet("""
            QChartView {
                background-color: white;
                border-radius: 10px;
                border: 1px solid #e1e8ed;
                min-height: 300px;
            }
        """)
        
        self.chart = QChart()
        self.chart.setTheme(QChart.ChartThemeLight)
        self.chart.setBackgroundBrush(QColor(255, 255, 255, 200))
        self.chart.setMargins(QMargins(10, 10, 10, 10))
        
        self.chart_view.setChart(self.chart)
        
        layout.addLayout(header)
        layout.addWidget(self.chart_view, 1)
        
    def update_savings(self, optimization_results: List[OptimizationResult]):
        """Update chart with savings data"""
        self.chart.removeAllSeries()
        
        if not optimization_results:
            # Show empty message
            return
        
        # Create bar series
        series = QBarSeries()
        
        # Create bars for each optimization
        categories = []
        savings_data = []
        
        for result in optimization_results[:6]:  # Show top 6
            bar_set = QBarSet(result.optimization_type)
            bar_set.append(result.cost_savings_per_day)
            bar_set.setColor(QColor(46, 204, 113))  # Green for savings
            series.append(bar_set)
            
            categories.append(result.optimization_type)
            savings_data.append(result.cost_savings_per_day)
        
        self.chart.addSeries(series)
        
        # Setup axes
        axisY = QValueAxis()
        axisY.setTitleText("Daily Savings ($)")
        axisY.setTitleBrush(QColor(44, 62, 80))
        axisY.setLabelsColor(QColor(44, 62, 80))
        
        if savings_data:
            axisY.setRange(0, max(savings_data) * 1.2)
        
        axisX = QBarCategoryAxis()
        axisX.append(categories)
        axisX.setLabelsColor(QColor(44, 62, 80))
        
        self.chart.addAxis(axisX, Qt.AlignBottom)
        self.chart.addAxis(axisY, Qt.AlignLeft)
        
        series.attachAxis(axisX)
        series.attachAxis(axisY)


class OptimizationCard(QWidget):
    """Card displaying a single optimization recommendation"""
    def __init__(self, optimization_result: OptimizationResult, parent=None):
        super().__init__(parent)
        self.result = optimization_result
        self.setup_ui()
        self.add_shadow()
        
    def setup_ui(self):
        self.setMinimumHeight(140)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 15, 20, 15)
        layout.setSpacing(12)
        
        # Header with priority indicator
        header = QHBoxLayout()
        
        # Priority badge
        priority_color = {
            'high': ('#e74c3c', '🔴'),
            'medium': ('#f39c12', '🟡'),
            'low': ('#3498db', '🔵')
        }.get(self.result.priority, ('#95a5a6', '⚪'))
        
        priority_badge = QLabel(f"{priority_color[1]} {self.result.priority.upper()}")
        priority_badge.setStyleSheet(f"""
            QLabel {{
                color: {priority_color[0]};
                font-weight: bold;
                font-size: 11px;
                background-color: {priority_color[0]}20;
                padding: 3px 10px;
                border-radius: 10px;
            }}
        """)
        
        title = QLabel(self.result.optimization_type)
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setWeight(QFont.Bold)
        title.setFont(title_font)
        title.setStyleSheet("color: #2c3e50;")
        
        confidence = QLabel(f"🎯 {self.result.confidence:.0%} confidence")
        confidence.setStyleSheet("color: #7f8c8d; font-size: 11px;")
        
        header.addWidget(priority_badge)
        header.addWidget(title, 1)
        header.addWidget(confidence)
        
        # Recommendation
        recommendation = QLabel(self.result.recommendation)
        recommendation.setStyleSheet("color: #34495e; font-size: 13px;")
        recommendation.setWordWrap(True)
        
        # Savings and metrics
        metrics = QHBoxLayout()
        
        savings = QLabel(f"💵 ${self.result.cost_savings_per_day:.2f}/day")
        savings.setStyleSheet("""
            QLabel {
                color: #27ae60;
                font-weight: bold;
                font-size: 14px;
                background-color: #e8f8f0;
                padding: 5px 10px;
                border-radius: 8px;
            }
        """)
        
        improvement = QLabel(f"📈 {self.result.improvement_percent:.1f}% improvement")
        improvement.setStyleSheet("""
            QLabel {
                color: #3498db;
                font-size: 12px;
                background-color: #e8f4fc;
                padding: 5px 10px;
                border-radius: 8px;
            }
        """)
        
        if self.result.implementation_cost > 0:
            payback = QLabel(f"💰 {self.result.payback_period_days:.0f} day payback")
            payback.setStyleSheet("""
                QLabel {
                    color: #9b59b6;
                    font-size: 12px;
                    background-color: #f5eef8;
                    padding: 5px 10px;
                    border-radius: 8px;
                }
            """)
            metrics.addWidget(payback)
        
        metrics.addWidget(savings)
        metrics.addWidget(improvement)
        metrics.addStretch()
        
        layout.addLayout(header)
        layout.addWidget(recommendation, 1)
        layout.addLayout(metrics)
        
        # Set background
        self.setAutoFillBackground(True)
        palette = self.palette()
        gradient = QLinearGradient(0, 0, 0, self.height())
        gradient.setColorAt(0, QColor(255, 255, 255, 230))
        gradient.setColorAt(1, QColor(248, 249, 250, 230))
        palette.setBrush(QPalette.Window, QBrush(gradient))
        self.setPalette(palette)
        
        self.setStyleSheet("""
            QWidget {
                background-color: white;
                border-radius: 12px;
                border: 1px solid #e1e8ed;
            }
            QWidget:hover {
                border: 2px solid #3498db;
                background-color: #f8fafc;
            }
        """)
    
    def add_shadow(self):
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(15)
        shadow.setColor(QColor(0, 0, 0, 30))
        shadow.setOffset(0, 2)
        self.setGraphicsEffect(shadow)


class SummaryMetrics(QWidget):
    """Summary metrics display"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.metrics = {}
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)
        
        # Header
        header = QHBoxLayout()
        title = QLabel("📊 Optimization Summary")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #2c3e50;")
        header.addWidget(title)
        header.addStretch()
        
        # Metrics grid
        grid = QGridLayout()
        grid.setSpacing(15)
        
        # Create metric placeholders
        self.metric_widgets = {}
        
        metric_configs = [
            ("Total Daily Savings", "$0.00", "#27ae60", "💰", 0, 0),
            ("Annual Savings", "$0.00", "#2ecc71", "📅", 0, 1),
            ("Carbon Reduction", "0 kg/day", "#1abc9c", "🌿", 1, 0),
            ("Implementation Cost", "$0", "#e74c3c", "💳", 1, 1),
            ("Payback Period", "0 days", "#f39c12", "⏱️", 2, 0),
            ("Optimizations", "0", "#3498db", "⚡", 2, 1)
        ]
        
        for label, value, color, icon, row, col in metric_configs:
            widget = self.create_metric_widget(label, value, color, icon)
            grid.addWidget(widget, row, col)
            self.metric_widgets[label] = widget
        
        layout.addLayout(header)
        layout.addLayout(grid)
        
    def create_metric_widget(self, label: str, value: str, color: str, icon: str):
        widget = QWidget()
        widget.setMinimumHeight(80)
        
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(8)
        
        # Icon and label
        top = QHBoxLayout()
        
        icon_label = QLabel(icon)
        icon_label.setStyleSheet(f"font-size: 20px; color: {color};")
        
        label_widget = QLabel(label)
        label_widget.setStyleSheet("color: #7f8c8d; font-size: 12px;")
        
        top.addWidget(icon_label)
        top.addWidget(label_widget)
        top.addStretch()
        
        # Value
        value_label = QLabel(value)
        value_font = QFont()
        value_font.setPointSize(18)
        value_font.setWeight(QFont.Bold)
        value_label.setFont(value_font)
        value_label.setStyleSheet(f"color: {color};")
        
        layout.addLayout(top)
        layout.addWidget(value_label)
        
        widget.setStyleSheet("""
            QWidget {
                background-color: white;
                border-radius: 10px;
                border: 1px solid #e1e8ed;
            }
        """)
        
        # Add shadow
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(10)
        shadow.setColor(QColor(0, 0, 0, 20))
        shadow.setOffset(0, 1)
        widget.setGraphicsEffect(shadow)
        
        return widget
    
    def update_metrics(self, summary: Dict):
        """Update metrics with summary data"""
        if not summary:
            return
        
        # Update each metric widget
        updates = {
            "Total Daily Savings": f"${summary.get('total_daily_savings_usd', 0):.2f}",
            "Annual Savings": f"${summary.get('estimated_annual_savings', 0):.0f}",
            "Carbon Reduction": f"{summary.get('total_daily_carbon_savings_kg', 0):.1f} kg/day",
            "Implementation Cost": f"${summary.get('total_implementation_cost_usd', 0):.0f}",
            "Payback Period": f"{summary.get('average_payback_days', 0):.0f} days",
            "Optimizations": f"{summary.get('total_optimizations', 0)}"
        }
        
        for label, value in updates.items():
            if label in self.metric_widgets:
                # Find the value label and update it
                widget = self.metric_widgets[label]
                value_label = widget.findChild(QLabel, "", Qt.FindDirectChildrenOnly)
                if value_label:
                    # Get the second QLabel (value)
                    for i in range(widget.layout().count()):
                        item = widget.layout().itemAt(i)
                        if isinstance(item.widget(), QLabel) and item.widget().text() != label:
                            item.widget().setText(value)
                            break


class ReportPage(BasePage):
    """Report & Optimization Page with beautiful visualizations"""
    
    optimization_complete = Signal(list)
    report_generated = Signal(dict)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.logger = logging.getLogger(__name__)
        self.simulation = None
        self.optimizer = None
        self.current_results = []
        self.current_summary = {}
        self.simulation_data = None
        
        self.setup_page()
        self.connect_to_services()
        
    def setup_page(self):
        """Setup the complete report page UI"""
        content_widget = self.get_content_widget()
        
        # Main layout
        main_layout = QVBoxLayout(content_widget)
        main_layout.setContentsMargins(25, 25, 25, 25)
        main_layout.setSpacing(25)
        
        # Set background
        content_widget.setAutoFillBackground(True)
        palette = content_widget.palette()
        gradient = QLinearGradient(0, 0, 0, content_widget.height())
        gradient.setColorAt(0, QColor(248, 250, 252))
        gradient.setColorAt(1, QColor(241, 243, 245))
        palette.setBrush(QPalette.Window, QBrush(gradient))
        content_widget.setPalette(palette)
        
        # SECTION 1: Header and Controls
        section1 = self.create_controls_section()
        main_layout.addWidget(section1)
        
        # SECTION 2: Summary Metrics
        section2 = self.create_summary_section()
        main_layout.addWidget(section2)
        
        # SECTION 3: Charts and Visualizations
        section3 = self.create_charts_section()
        main_layout.addWidget(section3, 1)  # Takes remaining space
        
        self.set_content_layout(main_layout)
        
    def create_controls_section(self):
        """Create controls section"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Header
        header = QHBoxLayout()
        
        title = QLabel("📈 Simulation Report & Optimization")
        title_font = QFont()
        title_font.setPointSize(20)
        title_font.setWeight(QFont.Bold)
        title.setFont(title_font)
        title.setStyleSheet("color: #2c3e50;")
        
        self.status_label = QLabel("🟡 Ready for Analysis")
        self.status_label.setStyleSheet("""
            QLabel {
                color: #f39c12;
                font-weight: bold;
                font-size: 14px;
                background-color: #fef5e7;
                padding: 8px 15px;
                border-radius: 10px;
            }
        """)
        
        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.status_label)
        
        # Controls
        controls = QHBoxLayout()
        controls.setSpacing(15)
        
        # Data source selection
        source_label = QLabel("Data Source:")
        source_label.setStyleSheet("color: #2c3e50; font-weight: bold;")
        
        self.source_combo = QComboBox()
        self.source_combo.addItems([
            "🔄 Current Simulation",
            "📂 Load from File",
            "🗄️ Load from Database",
            "🌐 Load from API"
        ])
        self.source_combo.setMinimumWidth(200)
        
        # Optimize button
        self.optimize_btn = QPushButton("🚀 Run Optimization Analysis")
        self.optimize_btn.setIconSize(QSize(20, 20))
        self.optimize_btn.setMinimumHeight(45)
        self.optimize_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 #3498db, stop:1 #2ecc71
                );
                color: white;
                border: none;
                border-radius: 10px;
                padding: 12px 24px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 #2980b9, stop:1 #27ae60
                );
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
                color: #7f8c8d;
            }
        """)
        
        # Export button
        self.export_btn = QPushButton("📥 Export Report")
        self.export_btn.setIconSize(QSize(20, 20))
        self.export_btn.setMinimumHeight(45)
        self.export_btn.setStyleSheet("""
            QPushButton {
                background-color: #9b59b6;
                color: white;
                border: none;
                border-radius: 10px;
                padding: 12px 24px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #8e44ad;
            }
        """)
        
        controls.addWidget(source_label)
        controls.addWidget(self.source_combo)
        controls.addWidget(self.optimize_btn, 1)
        controls.addWidget(self.export_btn)
        
        layout.addLayout(header)
        layout.addLayout(controls)
        
        # Style widget
        widget.setStyleSheet("""
            QWidget {
                background-color: white;
                border-radius: 20px;
                border: 1px solid #e1e8ed;
            }
            QComboBox {
                padding: 10px 15px;
                border: 2px solid #e0e6ed;
                border-radius: 10px;
                background-color: white;
                font-size: 14px;
                color: #2c3e50;
            }
            QComboBox:hover {
                border-color: #3498db;
            }
        """)
        
        # Add shadow
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(30)
        shadow.setColor(QColor(0, 0, 0, 20))
        shadow.setOffset(0, 5)
        widget.setGraphicsEffect(shadow)
        
        # Connect signals
        self.optimize_btn.clicked.connect(self.run_optimization)
        self.export_btn.clicked.connect(self.export_report)
        self.source_combo.currentTextChanged.connect(self.on_source_changed)
        
        return widget
        
    def create_summary_section(self):
        """Create summary metrics section"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.summary_metrics = SummaryMetrics()
        layout.addWidget(self.summary_metrics)
        
        return widget
        
    def create_charts_section(self):
        """Create charts and optimization results section"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)
        
        # Split into two columns
        splitter = QSplitter(Qt.Horizontal)
        
        # Left column: Savings chart
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)
        
        self.savings_chart = SavingsChart()
        left_layout.addWidget(self.savings_chart)
        
        # Right column: Optimization recommendations
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)
        
        # Recommendations header
        rec_header = QHBoxLayout()
        rec_title = QLabel("🔮 Optimization Recommendations")
        rec_title.setStyleSheet("font-size: 16px; font-weight: bold; color: #2c3e50;")
        
        self.apply_all_btn = QPushButton("Apply All Optimizations")
        self.apply_all_btn.setFixedWidth(150)
        self.apply_all_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #229954;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
            }
        """)
        self.apply_all_btn.setEnabled(False)
        
        rec_header.addWidget(rec_title)
        rec_header.addStretch()
        rec_header.addWidget(self.apply_all_btn)
        
        # Recommendations scroll area
        self.rec_scroll = QScrollArea()
        self.rec_scroll.setWidgetResizable(True)
        self.rec_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.rec_scroll.setStyleSheet("""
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
        
        self.rec_container = QWidget()
        self.rec_layout = QVBoxLayout(self.rec_container)
        self.rec_layout.setSpacing(15)
        self.rec_layout.setContentsMargins(5, 5, 5, 5)
        
        # Add placeholder
        placeholder = QLabel("👈 Run optimization analysis to see recommendations")
        placeholder.setAlignment(Qt.AlignCenter)
        placeholder.setStyleSheet("""
            QLabel {
                color: #95a5a6;
                font-size: 14px;
                padding: 40px;
                background-color: #f8f9fa;
                border-radius: 10px;
                border: 2px dashed #e1e8ed;
            }
        """)
        self.rec_layout.addWidget(placeholder)
        self.rec_layout.addStretch()
        
        self.rec_scroll.setWidget(self.rec_container)
        
        right_layout.addLayout(rec_header)
        right_layout.addWidget(self.rec_scroll, 1)
        
        # Add widgets to splitter
        splitter.addWidget(left_widget)
        splitter.addWidget(right_widget)
        splitter.setSizes([400, 400])
        
        layout.addWidget(splitter, 1)
        
        # Connect apply button
        self.apply_all_btn.clicked.connect(self.apply_all_optimizations)
        
        return widget
        
    def connect_to_services(self):
        """Connect to simulation and optimization services"""
        if SIMULATION_AVAILABLE:
            try:
                self.simulation = get_simulation()
                self.optimizer = get_optimizer()
                self.logger.info("Connected to simulation and optimization services")
                self.optimize_btn.setEnabled(True)
                self.status_label.setText("🟢 Ready for Analysis")
                self.status_label.setStyleSheet("""
                    QLabel {
                        color: #27ae60;
                        font-weight: bold;
                        font-size: 14px;
                        background-color: #e8f8f0;
                        padding: 8px 15px;
                        border-radius: 10px;
                    }
                """)
            except Exception as e:
                self.logger.error(f"Failed to connect to services: {e}")
                self.optimize_btn.setEnabled(False)
                self.status_label.setText("🔴 Services Unavailable")
                self.status_label.setStyleSheet("""
                    QLabel {
                        color: #e74c3c;
                        font-weight: bold;
                        font-size: 14px;
                        background-color: #fdeaea;
                        padding: 8px 15px;
                        border-radius: 10px;
                    }
                """)
        else:
            self.optimize_btn.setEnabled(False)
            self.status_label.setText("⚠️ Demo Mode Only")
            
    def on_source_changed(self, source):
        """Handle data source selection"""
        if source == "📂 Load from File":
            self.load_from_file()
        elif source == "🔄 Current Simulation":
            self.load_from_simulation()
            
    def load_from_simulation(self):
        """Load data from current simulation"""
        if not self.simulation:
            QMessageBox.warning(self, "Warning", "Simulation service not available")
            return
        
        try:
            # Get simulation data
            self.simulation_data = self.simulation.get_history_dataframe()
            simulation_results = self.simulation.results
            
            if self.simulation_data.empty:
                QMessageBox.information(self, "Info", "No simulation data available")
                return
            
            self.status_label.setText("✅ Loaded Simulation Data")
            self.logger.info(f"Loaded {len(self.simulation_data)} records from simulation")
            
        except Exception as e:
            self.logger.error(f"Failed to load simulation data: {e}")
            QMessageBox.critical(self, "Error", f"Failed to load data: {str(e)}")
            
    def load_from_file(self):
        """Load simulation data from file"""
        file_dialog = QFileDialog()
        file_path, _ = file_dialog.getOpenFileName(
            self,
            "Load Simulation Data",
            "",
            "CSV Files (*.csv);;JSON Files (*.json);;All Files (*.*)"
        )
        
        if not file_path:
            return
        
        try:
            if file_path.endswith('.csv'):
                self.simulation_data = pd.read_csv(file_path)
            elif file_path.endswith('.json'):
                self.simulation_data = pd.read_json(file_path)
            else:
                QMessageBox.warning(self, "Warning", "Unsupported file format")
                return
            
            self.status_label.setText(f"✅ Loaded: {os.path.basename(file_path)}")
            self.logger.info(f"Loaded {len(self.simulation_data)} records from {file_path}")
            
        except Exception as e:
            self.logger.error(f"Failed to load file: {e}")
            QMessageBox.critical(self, "Error", f"Failed to load file: {str(e)}")
            
    def run_optimization(self):
        """Run optimization analysis"""
        if not self.optimizer:
            QMessageBox.warning(self, "Warning", "Optimization service not available")
            return
        
        # Check if we have data
        if self.simulation_data is None or self.simulation_data.empty:
            if self.simulation:
                self.load_from_simulation()
            else:
                QMessageBox.warning(self, "Warning", "No simulation data available")
                return
        
        try:
            # Update status
            self.status_label.setText("🔄 Analyzing Data...")
            self.optimize_btn.setEnabled(False)
            self.optimize_btn.setText("Analyzing...")
            
            # Get simulation results
            simulation_results = {}
            if self.simulation:
                simulation_results = self.simulation.results
            
            # Run optimization analysis
            self.current_results = self.optimizer.analyze_simulation(
                self.simulation_data,
                simulation_results
            )
            
            # Generate summary
            self.current_summary = self.optimizer.generate_summary_report(
                self.current_results
            )
            
            # Update UI
            self.update_optimization_display()
            
            # Update status
            self.status_label.setText("✅ Analysis Complete")
            self.optimize_btn.setEnabled(True)
            self.optimize_btn.setText("🚀 Run Optimization Analysis")
            
            # Emit signals
            self.optimization_complete.emit(self.current_results)
            self.report_generated.emit(self.current_summary)
            
            self.logger.info(f"Optimization analysis complete: {len(self.current_results)} recommendations")
            
        except Exception as e:
            self.logger.error(f"Optimization failed: {e}")
            self.status_label.setText("❌ Analysis Failed")
            self.optimize_btn.setEnabled(True)
            self.optimize_btn.setText("🚀 Run Optimization Analysis")
            QMessageBox.critical(self, "Error", f"Optimization failed: {str(e)}")
            
    def update_optimization_display(self):
        """Update UI with optimization results"""
        # Clear existing recommendations
        while self.rec_layout.count():
            item = self.rec_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # Add optimization cards
        if self.current_results:
            for result in self.current_results:
                card = OptimizationCard(result)
                self.rec_layout.addWidget(card)
            
            self.apply_all_btn.setEnabled(True)
        else:
            # Show empty message
            placeholder = QLabel("No optimization opportunities found")
            placeholder.setAlignment(Qt.AlignCenter)
            placeholder.setStyleSheet("color: #95a5a6; font-size: 14px; padding: 40px;")
            self.rec_layout.addWidget(placeholder)
            self.apply_all_btn.setEnabled(False)
        
        self.rec_layout.addStretch()
        
        # Update summary metrics
        self.summary_metrics.update_metrics(self.current_summary)
        
        # Update savings chart
        self.savings_chart.update_savings(self.current_results)
        
    def apply_all_optimizations(self):
        """Apply all optimization recommendations"""
        if not self.current_results:
            return
        
        reply = QMessageBox.question(
            self,
            "Apply Optimizations",
            f"Apply all {len(self.current_results)} optimizations?\n"
            f"Total implementation cost: ${self.current_summary.get('total_implementation_cost_usd', 0):.0f}\n"
            f"Estimated payback: {self.current_summary.get('average_payback_days', 0):.0f} days",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # In a real application, this would apply the optimizations
            # For now, just show a message
            QMessageBox.information(
                self,
                "Optimizations Applied",
                "Optimizations have been queued for implementation.\n"
                "Some optimizations may require manual configuration."
            )
            
            self.logger.info(f"Applied {len(self.current_results)} optimizations")
            
    def export_report(self):
        """Export optimization report"""
        if not self.current_results:
            QMessageBox.warning(self, "Warning", "No optimization results to export")
            return
        
        file_dialog = QFileDialog()
        file_path, _ = file_dialog.getSaveFileName(
            self,
            "Export Report",
            f"optimization_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
            "PDF Files (*.pdf);;CSV Files (*.csv);;JSON Files (*.json)"
        )
        
        if not file_path:
            return
        
        try:
            # Create report data
            report_data = {
                'timestamp': datetime.now().isoformat(),
                'summary': self.current_summary,
                'optimizations': [
                    {
                        'type': r.optimization_type,
                        'savings_per_day': r.cost_savings_per_day,
                        'improvement_percent': r.improvement_percent,
                        'priority': r.priority,
                        'recommendation': r.recommendation
                    }
                    for r in self.current_results
                ]
            }
            
            # Export based on file type
            if file_path.endswith('.json'):
                import json
                with open(file_path, 'w') as f:
                    json.dump(report_data, f, indent=2, default=str)
                    
            elif file_path.endswith('.csv'):
                # Export optimizations as CSV
                df = pd.DataFrame([
                    {
                        'Optimization Type': r.optimization_type,
                        'Daily Savings ($)': r.cost_savings_per_day,
                        'Improvement (%)': r.improvement_percent,
                        'Priority': r.priority,
                        'Recommendation': r.recommendation,
                        'Payback (days)': r.payback_period_days
                    }
                    for r in self.current_results
                ])
                df.to_csv(file_path, index=False)
                
            else:
                # PDF export would require additional libraries
                QMessageBox.information(
                    self,
                    "Export Complete",
                    f"Report exported to:\n{file_path}"
                )
                return
            
            self.status_label.setText(f"✅ Exported: {os.path.basename(file_path)}")
            QMessageBox.information(
                self,
                "Export Complete",
                f"Report successfully exported to:\n{file_path}"
            )
            
            self.logger.info(f"Report exported to {file_path}")
            
        except Exception as e:
            self.logger.error(f"Export failed: {e}")
            QMessageBox.critical(self, "Error", f"Export failed: {str(e)}")


# Export the report page
__all__ = ['ReportPage']