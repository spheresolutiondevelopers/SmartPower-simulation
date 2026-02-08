# file: src/ui/widgets/energy_flow_chart.py
"""Energy Flow Simulation Chart - Shows all simulation data in one view"""

from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QSizePolicy
from PySide6.QtCore import Qt, QTimer, QMargins
from PySide6.QtGui import QPainter, QColor, QPen
from PySide6.QtCharts import QChart, QChartView, QLineSeries, QValueAxis, QDateTimeAxis
import pandas as pd
from datetime import datetime, timedelta

class EnergyFlowSimulationChart(QWidget):
    """Single comprehensive chart showing all simulation energy flows"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.series = {}
        self.current_data = {
            'solar': 0.0,
            'battery': 0.0,
            'grid': 0.0,
            'load': 0.0
        }
        self.history_buffer = []
        self.max_history_points = 100
        
        self.setup_ui()
        self.setup_chart()
        self.setup_update_timer()
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)
        
        # Header
        header = QHBoxLayout()
        
        title = QLabel("⚡ Energy Flow Simulation")
        title.setStyleSheet("""
            QLabel {
                font-size: 18px; 
                font-weight: bold; 
                color: #2c3e50;
            }
        """)
        
        self.time_label = QLabel("Ready • Waiting for simulation...")
        self.time_label.setStyleSheet("color: #7f8c8d; font-size: 14px;")
        
        self.status_label = QLabel("● Stopped")
        self.status_label.setStyleSheet("""
            QLabel {
                color: #e74c3c;
                font-weight: bold;
                font-size: 14px;
                background-color: #fdeaea;
                padding: 3px 10px;
                border-radius: 10px;
            }
        """)
        
        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.time_label)
        header.addWidget(self.status_label)
        
        # Chart container
        self.chart_view = QChartView()
        self.chart_view.setRenderHint(QPainter.Antialiasing)
        self.chart_view.setStyleSheet("""
            QChartView {
                background-color: white;
                border-radius: 15px;
                border: 1px solid #e1e8ed;
            }
        """)
        self.chart_view.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        # Legend (simple horizontal)
        legend_layout = QHBoxLayout()
        legend_layout.setSpacing(20)
        
        self.legend_widgets = {}
        legend_config = [
            ("☀️ Solar", "#f39c12", "solar"),
            ("🔋 Battery", "#9b59b6", "battery"),
            ("🏭 Grid", "#3498db", "grid"),
            ("⚡ Load", "#e74c3c", "load")
        ]
        
        for text, color, key in legend_config:
            widget = QWidget()
            hbox = QHBoxLayout(widget)
            hbox.setContentsMargins(0, 0, 0, 0)
            hbox.setSpacing(5)
            
            # Color dot
            dot = QLabel("●")
            dot.setStyleSheet(f"color: {color}; font-size: 20px;")
            
            # Label
            label = QLabel(text)
            label.setStyleSheet("color: #2c3e50; font-size: 12px;")
            
            # Value
            value_label = QLabel("0.0 kW")
            value_label.setStyleSheet(f"""
                QLabel {{
                    color: {color};
                    font-size: 12px;
                    font-weight: bold;
                    min-width: 60px;
                }}
            """)
            
            hbox.addWidget(dot)
            hbox.addWidget(label)
            hbox.addWidget(value_label)
            
            legend_layout.addWidget(widget)
            self.legend_widgets[key] = value_label
        
        legend_layout.addStretch()
        
        layout.addLayout(header)
        layout.addWidget(self.chart_view, 1)
        layout.addLayout(legend_layout)
        
    def setup_chart(self):
        self.chart = QChart()
        self.chart.setTheme(QChart.ChartThemeLight)
        self.chart.setAnimationOptions(QChart.SeriesAnimations)
        self.chart.legend().setVisible(False)
        self.chart.setBackgroundBrush(QColor(255, 255, 255, 230))
        self.chart.setMargins(QMargins(10, 10, 10, 10))
        
        # Create series for each energy flow
        series_config = [
            ("solar", "Solar", QColor(241, 196, 15), 2.5),
            ("load", "Load", QColor(231, 76, 60), 2.0),
            ("battery", "Battery", QColor(155, 89, 182), 2.0),
            ("grid", "Grid", QColor(52, 152, 219), 2.0)
        ]
        
        for name, label, color, width in series_config:
            series = QLineSeries()
            series.setName(label)
            series.setPen(QPen(color, width))
            self.series[name] = series
            self.chart.addSeries(series)
        
        # Setup axes
        self.setup_axes()
        self.chart_view.setChart(self.chart)
    
    def setup_axes(self):
        # Time axis (X)
        self.time_axis = QDateTimeAxis()
        self.time_axis.setFormat("HH:mm")
        self.time_axis.setTitleText("Time")
        self.time_axis.setTitleBrush(QColor(44, 62, 80))
        self.time_axis.setLabelsColor(QColor(44, 62, 80))
        self.time_axis.setGridLineColor(QColor(230, 230, 230))
        self.time_axis.setRange(
            datetime.now() - timedelta(hours=1),
            datetime.now() + timedelta(hours=1)
        )
        self.chart.addAxis(self.time_axis, Qt.AlignBottom)
        
        # Power axis (Y)
        self.power_axis = QValueAxis()
        self.power_axis.setTitleText("Power (kW)")
        self.power_axis.setTitleBrush(QColor(44, 62, 80))
        self.power_axis.setLabelsColor(QColor(44, 62, 80))
        self.power_axis.setGridLineColor(QColor(230, 230, 230))
        self.power_axis.setRange(-50, 100)  # Allow negative for battery/grid
        self.chart.addAxis(self.power_axis, Qt.AlignLeft)
        
        # Attach axes
        for series in self.series.values():
            series.attachAxis(self.time_axis)
            series.attachAxis(self.power_axis)
    
    def setup_update_timer(self):
        """Timer for updating time display"""
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_time_display)
        self.update_timer.start(1000)
    
    def update_time_display(self):
        """Update time label"""
        current_time = datetime.now().strftime("%H:%M:%S")
        if hasattr(self, 'time_label'):
            self.time_label.setText(f"Time: {current_time}")
    
    def update_with_simulation(self, simulation_state: dict, simulation_history=None):
        """Update chart with simulation data"""
        if not simulation_state:
            return
        
        # Update status label
        if simulation_state.get('is_running', False):
            if simulation_state.get('is_paused', False):
                self.status_label.setText("⏸️ Paused")
                self.status_label.setStyleSheet("""
                    QLabel {
                        color: #f39c12;
                        font-weight: bold;
                        font-size: 14px;
                        background-color: #fef5e7;
                        padding: 3px 10px;
                        border-radius: 10px;
                    }
                """)
            else:
                sim_time = simulation_state.get('timestamp', datetime.now())
                if isinstance(sim_time, datetime):
                    time_str = sim_time.strftime("%H:%M:%S")
                else:
                    time_str = str(sim_time)
                self.status_label.setText(f"▶️ Running • {time_str}")
                self.status_label.setStyleSheet("""
                    QLabel {
                        color: #27ae60;
                        font-weight: bold;
                        font-size: 14px;
                        background-color: #e8f8f0;
                        padding: 3px 10px;
                        border-radius: 10px;
                    }
                """)
        else:
            self.status_label.setText("● Stopped")
            self.status_label.setStyleSheet("""
                QLabel {
                    color: #e74c3c;
                    font-weight: bold;
                    font-size: 14px;
                    background-color: #fdeaea;
                    padding: 3px 10px;
                    border-radius: 10px;
                }
            """)
        
        # Update legend values
        self.update_legend(simulation_state)
        
        # Update chart data
        if simulation_history is not None and len(simulation_history) > 0:
            # We have historical data - use it
            self.update_from_history(simulation_history)
        else:
            # Live update - add current point
            self.add_live_point(simulation_state)
    
    def update_legend(self, state: dict):
        """Update legend with current values"""
        values = {
            'solar': state.get('solar_generation', 0),
            'battery': state.get('battery_power', 0),
            'grid': state.get('grid_power', 0),
            'load': state.get('load_power', 0)
        }
        
        for key, value in values.items():
            if key in self.legend_widgets:
                sign = '+' if value >= 0 else ''
                self.legend_widgets[key].setText(f"{sign}{value:.1f} kW")
    
    def update_from_history(self, history_df: pd.DataFrame):
        """Update chart from historical simulation data"""
        if history_df.empty:
            return
        
        # Clear existing data
        for series in self.series.values():
            series.clear()
        
        # Add data from history
        timestamps = pd.to_datetime(history_df['timestamp'])
        
        # Map series to data columns
        mapping = {
            'solar': 'solar_generation',
            'load': 'load_power',
            'battery': 'battery_power',
            'grid': 'grid_power'
        }
        
        for series_name, data_col in mapping.items():
            if data_col in history_df.columns and series_name in self.series:
                series = self.series[series_name]
                values = history_df[data_col]
                
                for ts, val in zip(timestamps, values):
                    if pd.notna(val):
                        msecs = int(ts.timestamp() * 1000)
                        series.append(msecs, float(val))
        
        # Update axis ranges
        self.update_axis_ranges(history_df)
    
    def add_live_point(self, state: dict):
        """Add a live data point to the chart"""
        current_time = state.get('timestamp', datetime.now())
        if not isinstance(current_time, datetime):
            current_time = datetime.now()
        
        msecs = int(current_time.timestamp() * 1000)
        
        # Add point to each series
        data_points = {
            'solar': state.get('solar_generation', 0),
            'load': state.get('load_power', 0),
            'battery': state.get('battery_power', 0),
            'grid': state.get('grid_power', 0)
        }
        
        for series_name, value in data_points.items():
            if series_name in self.series:
                series = self.series[series_name]
                
                # Limit history points for performance
                if series.count() > self.max_history_points:
                    series.removePoints(0, series.count() - self.max_history_points)
                
                series.append(msecs, float(value))
        
        # Update time axis to show last hour
        self.time_axis.setRange(
            current_time - timedelta(minutes=30),
            current_time + timedelta(minutes=30)
        )
    
    def update_axis_ranges(self, history_df: pd.DataFrame):
        """Update axis ranges based on data"""
        if history_df.empty:
            return
        
        # Time range
        timestamps = pd.to_datetime(history_df['timestamp'])
        if len(timestamps) > 0:
            start_time = timestamps.min()
            end_time = timestamps.max()
            
            # Add padding
            padding = timedelta(minutes=30)
            self.time_axis.setRange(start_time - padding, end_time + padding)
        
        # Power range - find min/max across all series
        all_values = []
        for col in ['solar_generation', 'load_power', 'battery_power', 'grid_power']:
            if col in history_df.columns:
                values = history_df[col].dropna()
                if len(values) > 0:
                    all_values.extend(values.tolist())
        
        if all_values:
            min_val = min(all_values) * 1.1
            max_val = max(all_values) * 1.1
            self.power_axis.setRange(min(-50, min_val), max(100, max_val))
    
    def clear(self):
        """Clear all chart data"""
        for series in self.series.values():
            series.clear()
        
        # Reset legend
        for label in self.legend_widgets.values():
            label.setText("0.0 kW")
        
        self.status_label.setText("● Stopped")
        self.status_label.setStyleSheet("""
            QLabel {
                color: #e74c3c;
                font-weight: bold;
                font-size: 14px;
                background-color: #fdeaea;
                padding: 3px 10px;
                border-radius: 10px;
            }
        """)
