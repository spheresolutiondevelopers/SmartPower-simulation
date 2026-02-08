# file name: src/ui/tabs/configuration/grid_tab.py
"""
Grid Configuration Tab - Enhanced with Color Scheme and CSV Integration
"""

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QSpinBox, QDoubleSpinBox, QCheckBox, QComboBox,
                               QGroupBox, QFormLayout, QScrollArea, QFrame,
                               QPushButton, QLineEdit, QTableWidget, QTableWidgetItem,
                               QHeaderView, QSlider, QTimeEdit, QGridLayout,
                               QSizePolicy, QMessageBox)
from PySide6.QtCore import Qt, Signal, QTime
from PySide6.QtGui import QFont, QColor, QPalette
import sys
import os
from PySide6.QtCore import QTimer

# Add the models directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', 'models'))

from src.models.grid_csv import get_grid_csv_model, initialize_grid_csv_system

class GridTab(QWidget):
    """Grid configuration tab with enhanced multi-colored compact UI and CSV integration"""
    
    configuration_changed = Signal(str, dict)
    save_requested = Signal()
    load_requested = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
    
        # Initialize CSV model
        self.csv_model = initialize_grid_csv_system()
    
        # Load initial data from CSV
        self.config = {}
        self.tariffs = []
        
        # Initialize all widget attributes to None to prevent AttributeError
        self.voltage_combo = None
        self.connection_combo = None
        self.capacity_spin = None
        self.impedance_spin = None
        self.pf_min_spin = None
        self.pf_max_spin = None
        self.tou_check = None
        self.peak_price_spin = None
        self.offpeak_price_spin = None
        self.export_price_spin = None
        self.demand_charge_spin = None
        self.peak_start_time = None
        self.peak_end_time = None
        self.blackout_spin = None
        self.blackout_slider = None
        self.outage_spin = None
        self.saidi_spin = None
        self.saifi_spin = None
        self.voltage_margin_spin = None
        self.standard_combo = None
        self.freq_min_spin = None
        self.freq_max_spin = None
        self.voltage_min_spin = None
        self.voltage_max_spin = None
        self.islanding_check = None
        self.frt_check = None
        self.tariffs_table = None
        self.csv_status_label = None
        self.content_layout = None
    
        self.setup_ui()
    
        # Now load data from CSV after UI is created
        QTimer.singleShot(0, self.load_from_csv)  # Delay loading
    
    def setup_ui(self):
        """Setup the grid tab UI with enhanced multi-colored compact layout"""
        # Main layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(8, 8, 8, 8)
        main_layout.setSpacing(10)
        
        # Enhanced scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet("""
            QScrollArea {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #f0f9ff, stop:0.5 #f0fdf4, stop:1 #fef2f2);
                border-radius: 8px;
            }
        """)
        
        # Content widget
        content_widget = QWidget()
        self.content_layout = QVBoxLayout(content_widget)
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.content_layout.setSpacing(8)
        
        # Enhanced compact stats overview
        stats_widget = self.create_enhanced_stats_overview()
        self.content_layout.addWidget(stats_widget)
        
        # Grid Connection - Enhanced with colors
        connection_group = self.create_enhanced_connection_group()
        self.content_layout.addWidget(connection_group)
        
        # Pricing & Tariffs - Enhanced with colors
        pricing_group = self.create_enhanced_pricing_group()
        self.content_layout.addWidget(pricing_group)
        
        # Grid Stability - Enhanced with colors
        stability_group = self.create_enhanced_stability_group()
        self.content_layout.addWidget(stability_group)
        
        # Grid Codes - Enhanced with colors
        codes_group = self.create_enhanced_codes_group()
        self.content_layout.addWidget(codes_group)
        
        # Tariff Management - Enhanced with colors and CSV integration
        tariff_group = self.create_enhanced_tariff_group()
        self.content_layout.addWidget(tariff_group)
        
        # CSV Control Panel
        csv_control_group = self.create_csv_control_group()
        self.content_layout.addWidget(csv_control_group)
        
        # Spacer
        self.content_layout.addStretch()
        
        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll)
    
    def create_enhanced_stats_overview(self):
        """Create enhanced compact stats overview with colors"""
        stats_widget = QWidget()
        stats_widget.setFixedHeight(75)
        stats_widget.setStyleSheet("""
            QWidget {
                background: white;
                border: 1px solid #e0e7ff;
                border-radius: 8px;
            }
        """)
        
        layout = QHBoxLayout(stats_widget)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)
        
        # Colorful stat items (loaded from CSV)
        capacity = self.config.get('grid_capacity_kw', 1000)
        peak_price = self.config.get('peak_price', 0.25)
        export_price = self.config.get('export_price', 0.08)
        reliability = 99.9 - (self.config.get('blackout_probability', 0.01) * 100)
        
        stats = [
            ("🏭", f"{capacity}", "kW", "#3b82f6", "#dbeafe", "Capacity"),
            ("💰", f"{peak_price:.2f}", "$/kWh", "#10b981", "#d1fae5", "Peak Price"),
            ("📤", f"{export_price:.2f}", "$/kWh", "#8b5cf6", "#ede9fe", "Export"),
            ("🛡️", f"{reliability:.1f}", "%", "#ef4444", "#fee2e2", "Reliability")
        ]
        
        for icon, value, unit, color, bg_color, title in stats:
            stat_item = QWidget()
            stat_item.setStyleSheet(f"""
                QWidget {{
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                        stop:0 {bg_color}, stop:1 white);
                    border: 1px solid {color}40;
                    border-radius: 6px;
                    padding: 6px;
                    min-width: 90px;
                }}
                QWidget:hover {{
                    border: 2px solid {color};
                }}
            """)
            
            item_layout = QVBoxLayout(stat_item)
            item_layout.setContentsMargins(4, 4, 4, 4)
            item_layout.setSpacing(2)
            
            # Top row with icon and title
            top_layout = QHBoxLayout()
            top_layout.setContentsMargins(0, 0, 0, 0)
            top_layout.setSpacing(4)
            
            icon_label = QLabel(icon)
            icon_label.setStyleSheet(f"""
                QLabel {{
                    color: {color};
                    font-size: 14px;
                }}
            """)
            
            title_label = QLabel(title)
            title_label.setStyleSheet("""
                QLabel {
                    color: #475569;  # Darker gray - better contrast
                    font-size: 11px;  # Slightly larger
                    font-weight: 700;  # Bolder
                    text-transform: uppercase;
                }
            """)
            
            top_layout.addWidget(icon_label)
            top_layout.addWidget(title_label)
            top_layout.addStretch()
            
            # Value row
            value_layout = QHBoxLayout()
            value_layout.setContentsMargins(0, 0, 0, 0)
            value_layout.setSpacing(2)
            
            value_label = QLabel(value)
            value_label.setStyleSheet(f"""
                QLabel {{
                    color: {color};
                    font-size: 16px;
                    font-weight: bold;
                }}
            """)
            
            unit_label = QLabel(unit)
            unit_label.setStyleSheet(f"""
                QLabel {{
                    color: {color}cc;
                    font-size: 11px;
                    font-weight: 500;
                    margin-top: 2px;
                }}
            """)
            
            value_layout.addWidget(value_label)
            value_layout.addWidget(unit_label)
            value_layout.addStretch()
            
            item_layout.addLayout(top_layout)
            item_layout.addLayout(value_layout)
            
            layout.addWidget(stat_item)
        
        layout.addStretch()
        return stats_widget
    
    def create_enhanced_connection_group(self):
        """Create enhanced grid connection group with colors"""
        group = QGroupBox("🔌 Grid Connection")
        group.setStyleSheet("""
            QGroupBox {
                background: white;
                border: 1px solid #dbeafe;
                border-radius: 8px;
                margin-top: 6px;
                padding-top: 10px;
                font-weight: 600;
                color: #1e40af;
                font-size: 13px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 8px;
                padding: 3px 10px 3px 10px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #3b82f6, stop:1 #1d4ed8);
                color: white;
                border-radius: 4px;
                font-weight: 600;
                font-size: 12px;
            }
        """)
        
        layout = QFormLayout()
        layout.setVerticalSpacing(8)
        layout.setHorizontalSpacing(12)
        layout.setContentsMargins(10, 15, 10, 10)
        
        # Grid capacity with color
        capacity_layout = QHBoxLayout()
        self.capacity_spin = self.create_colored_spinbox(1000, " kW", "#3b82f6")
        self.capacity_spin.valueChanged.connect(self.on_config_changed)
        capacity_layout.addWidget(self.capacity_spin)
        capacity_layout.addStretch()
        layout.addRow("Capacity:", capacity_layout)
        
        # Voltage level with color
        self.voltage_combo = QComboBox()
        self.voltage_combo.addItems([
            "⚡ Low (400V)",
            "⚡ Medium (11kV)", 
            "⚡ High (33kV)",
            "⚡ Transmission (132kV+)"
        ])
        self.voltage_combo.currentTextChanged.connect(self.on_config_changed)
        self.voltage_combo.setStyleSheet("""
            QComboBox {
                background: white;
                border: 1px solid #93c5fd;
                border-radius: 4px;
                padding: 5px;
                font-size: 12px;
                color: #1e40af;
            }
            QComboBox::drop-down {
                border-color: #93c5fd;
            }
            QComboBox::down-arrow {
                image: url(arrow.png);
                width: 12px;
                height: 12px;
            }
        """)
        layout.addRow("Voltage:", self.voltage_combo)
        
        # Connection type with color
        self.connection_combo = QComboBox()
        self.connection_combo.addItems([
            "🔌 Single-phase",
            "🔌 Three-phase", 
            "🔌 Split-phase",
            "🔋 DC Microgrid"
        ])
        self.connection_combo.currentTextChanged.connect(self.on_config_changed)
        self.connection_combo.setStyleSheet("""
            QComboBox {
                background: white;
                border: 1px solid #93c5fd;
                border-radius: 4px;
                padding: 5px;
                font-size: 12px;
                color: #1e40af;
            }
        """)
        layout.addRow("Connection:", self.connection_combo)
        
        # Grid impedance with color
        self.impedance_spin = self.create_colored_spinbox(2.5, " %", "#f59e0b")
        self.impedance_spin.valueChanged.connect(self.on_impedance_changed)
        layout.addRow("Impedance:", self.impedance_spin)
        
        # Power factor limits with colored inputs
        pf_layout = QHBoxLayout()
        pf_layout.setSpacing(8)
        
        min_label = QLabel("Min:")
        min_label.setStyleSheet("color: #059669; font-weight: 600;")
        
        self.pf_min_spin = self.create_colored_spinbox(0.9, "", "#10b981", 0.8, 1.0)
        self.pf_min_spin.valueChanged.connect(self.on_config_changed)
        
        max_label = QLabel("Max:")
        max_label.setStyleSheet("color: #059669; font-weight: 600;")
        
        self.pf_max_spin = self.create_colored_spinbox(1.0, "", "#10b981", 0.9, 1.0)
        self.pf_max_spin.valueChanged.connect(self.on_config_changed)
        
        pf_layout.addWidget(min_label)
        pf_layout.addWidget(self.pf_min_spin)
        pf_layout.addWidget(max_label)
        pf_layout.addWidget(self.pf_max_spin)
        pf_layout.addStretch()
        
        layout.addRow("Power Factor:", pf_layout)
        
        group.setLayout(layout)
        return group
    
    def create_enhanced_pricing_group(self):
        """Create enhanced pricing group with colors"""
        group = QGroupBox("💰 Pricing & Tariffs")
        group.setStyleSheet("""
            QGroupBox {
                background: white;
                border: 1px solid #d1fae5;
                border-radius: 8px;
                margin-top: 6px;
                padding-top: 10px;
                font-weight: 600;
                color: #047857;
                font-size: 13px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 8px;
                padding: 3px 10px 3px 10px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #10b981, stop:1 #059669);
                color: white;
                border-radius: 4px;
                font-weight: 600;
                font-size: 12px;
            }
        """)
        
        layout = QFormLayout()
        layout.setVerticalSpacing(8)
        layout.setHorizontalSpacing(12)
        layout.setContentsMargins(10, 15, 10, 10)
        
        # TOU checkbox with color
        self.tou_check = QCheckBox("⚡ Enable Time-of-Use Pricing")
        self.tou_check.stateChanged.connect(self.on_tou_changed)
        self.tou_check.setStyleSheet("""
            QCheckBox {
                font-weight: 600;
                color: #047857;
                font-size: 12px;
            }
            QCheckBox::indicator {
                width: 16px;
                height: 16px;
                border: 2px solid #10b981;
                border-radius: 3px;
            }
            QCheckBox::indicator:checked {
                background-color: #10b981;
                border-color: #10b981;
                image: url(data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10" viewBox="0 0 10 10"><path fill="white" d="M8.5 2.5L4 7 2.5 5.5a.75.75 0 00-1.06 1.06l2.25 2.25a.75.75 0 001.06 0l5-5a.75.75 0 00-1.06-1.06z"/></svg>);
            }
        """)
        layout.addRow("", self.tou_check)
        
        # Colorful price grid
        price_grid = QGridLayout()
        price_grid.setHorizontalSpacing(10)
        price_grid.setVerticalSpacing(6)
        
        # Peak price - Red
        peak_label = QLabel("🌅 Peak:")
        peak_label.setStyleSheet("color: #dc2626; font-weight: 600;")
        price_grid.addWidget(peak_label, 0, 0)
        self.peak_price_spin = self.create_colored_spinbox(0.25, " $/kWh", "#ef4444", 0.01, 2.0)
        self.peak_price_spin.setPrefix("")
        price_grid.addWidget(self.peak_price_spin, 0, 1)
        
        # Off-peak price - Blue
        offpeak_label = QLabel("🌙 Off-Peak:")
        offpeak_label.setStyleSheet("color: #2563eb; font-weight: 600;")
        price_grid.addWidget(offpeak_label, 1, 0)
        self.offpeak_price_spin = self.create_colored_spinbox(0.15, " $/kWh", "#3b82f6", 0.01, 2.0)
        self.offpeak_price_spin.setPrefix("")
        price_grid.addWidget(self.offpeak_price_spin, 1, 1)
        
        # Export price - Purple
        export_label = QLabel("📤 Export:")
        export_label.setStyleSheet("color: #7c3aed; font-weight: 600;")
        price_grid.addWidget(export_label, 0, 2)
        self.export_price_spin = self.create_colored_spinbox(0.08, " $/kWh", "#8b5cf6", 0.0, 1.0)
        self.export_price_spin.setPrefix("")
        price_grid.addWidget(self.export_price_spin, 0, 3)
        
        # Demand charge - Orange
        demand_label = QLabel("📈 Demand:")
        demand_label.setStyleSheet("color: #d97706; font-weight: 600;")
        price_grid.addWidget(demand_label, 1, 2)
        self.demand_charge_spin = self.create_colored_spinbox(15.0, " $/kW-m", "#f59e0b", 0, 50)
        self.demand_charge_spin.setPrefix("")
        price_grid.addWidget(self.demand_charge_spin, 1, 3)
        
        layout.addRow("Prices:", price_grid)
        
        # Peak hours with colored time inputs
        peak_layout = QHBoxLayout()
        peak_layout.setSpacing(8)
        
        from_label = QLabel("🌅 From:")
        from_label.setStyleSheet("color: #d97706; font-weight: 600;")
        peak_layout.addWidget(from_label)
        
        self.peak_start_time = QTimeEdit()
        self.peak_start_time.setTime(QTime(17, 0))
        self.peak_start_time.timeChanged.connect(self.on_config_changed)
        self.peak_start_time.setFixedWidth(75)
        self.peak_start_time.setStyleSheet("""
            QTimeEdit {
                background: white;
                border: 1px solid #fbbf24;
                border-radius: 4px;
                padding: 5px;
                color: #b45309;
                font-weight: 500;
            }
            QTimeEdit::up-button, QTimeEdit::down-button {
                background-color: #fbbf24;
                border: none;
                border-radius: 2px;
            }
        """)
        peak_layout.addWidget(self.peak_start_time)
        
        to_label = QLabel("🌙 To:")
        to_label.setStyleSheet("color: #d97706; font-weight: 600;")
        peak_layout.addWidget(to_label)
        
        self.peak_end_time = QTimeEdit()
        self.peak_end_time.setTime(QTime(21, 0))
        self.peak_end_time.timeChanged.connect(self.on_config_changed)
        self.peak_end_time.setFixedWidth(75)
        self.peak_end_time.setStyleSheet("""
            QTimeEdit {
                background: white;
                border: 1px solid #fbbf24;
                border-radius: 4px;
                padding: 5px;
                color: #b45309;
                font-weight: 500;
            }
        """)
        peak_layout.addWidget(self.peak_end_time)
        
        peak_layout.addStretch()
        layout.addRow("Peak Hours:", peak_layout)
        
        group.setLayout(layout)
        return group
    
    def create_enhanced_stability_group(self):
        """Create enhanced stability group with colors"""
        group = QGroupBox("🛡️ Grid Stability")
        group.setStyleSheet("""
            QGroupBox {
                background: white;
                border: 1px solid #fee2e2;
                border-radius: 8px;
                margin-top: 6px;
                padding-top: 10px;
                font-weight: 600;
                color: #dc2626;
                font-size: 13px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 8px;
                padding: 3px 10px 3px 10px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #ef4444, stop:1 #dc2626);
                color: white;
                border-radius: 4px;
                font-weight: 600;
                font-size: 12px;
            }
        """)
        
        layout = QFormLayout()
        layout.setVerticalSpacing(8)
        layout.setHorizontalSpacing(12)
        layout.setContentsMargins(10, 15, 10, 10)
        
        # Blackout probability with colored slider
        blackout_layout = QHBoxLayout()
        blackout_layout.setSpacing(8)
        
        self.blackout_spin = self.create_colored_spinbox(1.0, " %", "#ef4444", 0, 10)
        self.blackout_spin.setDecimals(2)
        self.blackout_spin.valueChanged.connect(self.on_config_changed)
        
        self.blackout_slider = QSlider(Qt.Horizontal)
        self.blackout_slider.setRange(0, 1000)
        self.blackout_slider.setValue(100)
        self.blackout_slider.valueChanged.connect(self.on_blackout_slider_changed)
        self.blackout_slider.setStyleSheet("""
            QSlider::groove:horizontal {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #10b981, stop:0.5 #fbbf24, stop:1 #ef4444);
                height: 6px;
                border-radius: 3px;
            }
            QSlider::handle:horizontal {
                background: white;
                border: 2px solid #ef4444;
                width: 16px;
                height: 16px;
                border-radius: 8px;
                margin: -5px 0;
            }
        """)
        
        blackout_layout.addWidget(self.blackout_spin)
        blackout_layout.addWidget(self.blackout_slider)
        layout.addRow("Blackout Risk:", blackout_layout)
        
        # Colorful reliability metrics
        metrics_grid = QGridLayout()
        metrics_grid.setHorizontalSpacing(10)
        metrics_grid.setVerticalSpacing(6)
        
        # Outage duration - Orange
        outage_label = QLabel("⏱️ Outage:")
        outage_label.setStyleSheet("color: #d97706; font-weight: 600;")
        metrics_grid.addWidget(outage_label, 0, 0)
        self.outage_spin = self.create_colored_spinbox(2.0, " h", "#f59e0b", 0.1, 24)
        self.outage_spin.setDecimals(1)
        metrics_grid.addWidget(self.outage_spin, 0, 1)
        
        # SAIDI - Purple
        saidi_label = QLabel("📊 SAIDI:")
        saidi_label.setStyleSheet("color: #7c3aed; font-weight: 600;")
        metrics_grid.addWidget(saidi_label, 0, 2)
        self.saidi_spin = self.create_colored_spinbox(120, " min/y", "#8b5cf6", 0, 1000)
        metrics_grid.addWidget(self.saidi_spin, 0, 3)
        
        # SAIFI - Blue
        saifi_label = QLabel("📈 SAIFI:")
        saifi_label.setStyleSheet("color: #2563eb; font-weight: 600;")
        metrics_grid.addWidget(saifi_label, 1, 0)
        self.saifi_spin = self.create_colored_spinbox(1.2, "/y", "#3b82f6", 0, 100)
        self.saifi_spin.setDecimals(2)
        metrics_grid.addWidget(self.saifi_spin, 1, 1)
        
        # Voltage margin - Green
        margin_label = QLabel("⚡ V Margin:")
        margin_label.setStyleSheet("color: #059669; font-weight: 600;")
        metrics_grid.addWidget(margin_label, 1, 2)
        self.voltage_margin_spin = self.create_colored_spinbox(10, " %", "#10b981", 1, 20)
        self.voltage_margin_spin.setDecimals(1)
        metrics_grid.addWidget(self.voltage_margin_spin, 1, 3)
        
        layout.addRow("Reliability:", metrics_grid)
        
        group.setLayout(layout)
        return group
    
    def create_enhanced_codes_group(self):
        """Create enhanced grid codes group with colors"""
        group = QGroupBox("📜 Grid Codes")
        group.setStyleSheet("""
            QGroupBox {
                background: white;
                border: 1px solid #ede9fe;
                border-radius: 8px;
                margin-top: 6px;
                padding-top: 10px;
                font-weight: 600;
                color: #6d28d9;
                font-size: 13px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 8px;
                padding: 3px 10px 3px 10px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #8b5cf6, stop:1 #6d28d9);
                color: white;
                border-radius: 4px;
                font-weight: 600;
                font-size: 12px;
            }
        """)
        
        layout = QFormLayout()
        layout.setVerticalSpacing(8)
        layout.setHorizontalSpacing(12)
        layout.setContentsMargins(10, 15, 10, 10)
        
        # Grid code standard with flags
        self.standard_combo = QComboBox()
        self.standard_combo.addItems([
            "🇺🇸 IEEE 1547 (USA)",
            "🌍 IEC 61727 (Intl)",
            "🇩🇪 VDE-AR-N 4105 (DE)",
            "🇦🇺 AS/NZS 4777 (AU)",
            "🇬🇧 G98/G99 (UK)",
            "🇮🇹 CEI 0-21 (IT)",
            "🇯🇵 JIS C 4412 (JP)",
            "⚙️ Custom"
        ])
        self.standard_combo.currentTextChanged.connect(self.on_standard_changed)
        self.standard_combo.setStyleSheet("""
            QComboBox {
                background: white;
                border: 1px solid #c4b5fd;
                border-radius: 4px;
                padding: 5px;
                font-size: 12px;
                color: #6d28d9;
            }
        """)
        layout.addRow("Standard:", self.standard_combo)
        
        # Frequency range with colored inputs
        freq_layout = QHBoxLayout()
        freq_layout.setSpacing(8)
        
        min_label = QLabel("📡 Min:")
        min_label.setStyleSheet("color: #3b82f6; font-weight: 600;")
        freq_layout.addWidget(min_label)
        
        self.freq_min_spin = self.create_colored_spinbox(59.3, " Hz", "#3b82f6", 47, 50)
        self.freq_min_spin.setDecimals(1)
        
        max_label = QLabel("📡 Max:")
        max_label.setStyleSheet("color: #3b82f6; font-weight: 600;")
        freq_layout.addWidget(max_label)
        
        self.freq_max_spin = self.create_colored_spinbox(60.5, " Hz", "#3b82f6", 50, 52)
        self.freq_max_spin.setDecimals(1)
        
        freq_layout.addWidget(self.freq_min_spin)
        freq_layout.addWidget(self.freq_max_spin)
        freq_layout.addStretch()
        layout.addRow("Frequency:", freq_layout)
        
        # Voltage range with colored inputs
        volt_layout = QHBoxLayout()
        volt_layout.setSpacing(8)
        
        vmin_label = QLabel("⚡ Min:")
        vmin_label.setStyleSheet("color: #f59e0b; font-weight: 600;")
        volt_layout.addWidget(vmin_label)
        
        self.voltage_min_spin = self.create_colored_spinbox(88, " %", "#f59e0b", 80, 100)
        
        vmax_label = QLabel("⚡ Max:")
        vmax_label.setStyleSheet("color: #f59e0b; font-weight: 600;")
        volt_layout.addWidget(vmax_label)
        
        self.voltage_max_spin = self.create_colored_spinbox(110, " %", "#f59e0b", 100, 120)
        
        volt_layout.addWidget(self.voltage_min_spin)
        volt_layout.addWidget(self.voltage_max_spin)
        volt_layout.addStretch()
        layout.addRow("Voltage:", volt_layout)
        
        # Protection features with colored checkboxes
        protection_layout = QHBoxLayout()
        protection_layout.setSpacing(15)
        
        self.islanding_check = QCheckBox("🛡️ Anti-islanding")
        self.islanding_check.stateChanged.connect(self.on_config_changed)
        self.islanding_check.setStyleSheet("""
            QCheckBox {
                color: #059669;
                font-weight: 600;
                font-size: 12px;
            }
            QCheckBox::indicator {
                width: 16px;
                height: 16px;
                border: 2px solid #10b981;
                border-radius: 3px;
            }
            QCheckBox::indicator:checked {
                background-color: #10b981;
                border-color: #10b981;
            }
        """)
        
        self.frt_check = QCheckBox("⚡ Fault Ride-Through")
        self.frt_check.stateChanged.connect(self.on_config_changed)
        self.frt_check.setStyleSheet("""
            QCheckBox {
                color: #2563eb;
                font-weight: 600;
                font-size: 12px;
            }
            QCheckBox::indicator {
                width: 16px;
                height: 16px;
                border: 2px solid #3b82f6;
                border-radius: 3px;
            }
            QCheckBox::indicator:checked {
                background-color: #3b82f6;
                border-color: #3b82f6;
            }
        """)
        
        protection_layout.addWidget(self.islanding_check)
        protection_layout.addWidget(self.frt_check)
        protection_layout.addStretch()
        layout.addRow("Protection:", protection_layout)
        
        group.setLayout(layout)
        return group
    
    def create_enhanced_tariff_group(self):
        """Create enhanced tariff management group with colors"""
        group = QGroupBox("📊 Tariff Management")
        group.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        group.setStyleSheet("""
            QGroupBox {
                background: white;
                border: 1px solid #f0f9ff;
                border-radius: 8px;
                margin-top: 6px;
                padding-top: 10px;
                font-weight: 600;
                color: #0369a1;
                font-size: 13px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 8px;
                padding: 3px 10px 3px 10px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #0ea5e9, stop:1 #0284c7);
                color: white;
                border-radius: 4px;
                font-weight: 600;
                font-size: 12px;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(10, 15, 10, 10)
        layout.setSpacing(8)
        
        # Enhanced tariffs table
        self.tariffs_table = QTableWidget()
        self.tariffs_table.setColumnCount(6)
        self.tariffs_table.setHorizontalHeaderLabels([
            "📋 Tariff", "🎯 Type", "💰 Peak", "🌙 Off-Peak", 
            "📈 Demand", "🕒 Hours"
        ])
        self.tariffs_table.horizontalHeader().setStretchLastSection(True)
        self.tariffs_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tariffs_table.setMinimumHeight(150)
        self.tariffs_table.setMaximumHeight(200)
        self.tariffs_table.itemSelectionChanged.connect(self.on_tariff_selected)
        self.tariffs_table.setStyleSheet("""
            QTableWidget {
                background: white;
                border: 1px solid #e0f2fe;
                border-radius: 6px;
                font-size: 11px;
                alternate-background-color: #f8fafc;
                selection-background-color: #e0f2fe;
                selection-color: #0369a1;
            }
            QTableWidget::item {
                padding: 5px 8px;
                border-bottom: 1px solid #f1f5f9;
            }
            QHeaderView::section {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #0ea5e9, stop:1 #0284c7);
                color: white;
                padding: 6px 8px;
                border: none;
                font-weight: 600;
            }
        """)
        
        layout.addWidget(self.tariffs_table)
        
        # Enhanced colorful button row
        button_layout = QHBoxLayout()
        button_layout.setSpacing(6)
        
        # Colorful buttons
        buttons = [
            ("➕ Add", self.add_tariff, "#10b981"),
            ("🗑️ Remove", self.remove_tariff, "#ef4444"),
            ("📋 Apply", self.apply_selected_tariff, "#3b82f6"),
            ("📂 Load CSV", self.load_from_csv, "#8b5cf6"),
            ("💾 Save CSV", self.save_to_csv, "#f59e0b"),
        ]
        
        for text, callback, color in buttons:
            button = QPushButton(text)
            button.clicked.connect(callback)
            button.setFixedHeight(28)
            button.setFixedWidth(100)
            button.setStyleSheet(f"""
                QPushButton {{
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 {color}, stop:1 {self.darken_color(color)});
                    color: white;
                    font-weight: 600;
                    font-size: 11px;
                    border-radius: 4px;
                    border: none;
                }}
                QPushButton:hover {{
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 {self.lighten_color(color)}, stop:1 {color});
                }}
                QPushButton:pressed {{
                    background: {self.darken_color(color)};
                }}
            """)
            button_layout.addWidget(button)
        
        button_layout.addStretch()
        layout.addLayout(button_layout)
        
        group.setLayout(layout)
        return group
    
    def create_csv_control_group(self):
        """Create CSV control panel group with gray theme"""
        group = QGroupBox("📊 CSV Data Management")
        group.setStyleSheet("""
            QGroupBox {
                background: white;
                border: 1px solid #e5e7eb;
                border-radius: 8px;
                margin-top: 6px;
                padding-top: 10px;
                font-weight: 600;
                color: #374151;
                font-size: 13px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 8px;
                padding: 4px 12px 4px 12px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #6b7280, stop:1 #4b5563);
                color: white;
                border-radius: 4px;
                font-weight: 600;
                font-size: 12px;
            }
        """)
        
        layout = QHBoxLayout()
        layout.setContentsMargins(12, 15, 12, 12)
        layout.setSpacing(10)
        
        # Status label
        self.csv_status_label = QLabel("CSV: Ready")
        self.csv_status_label.setStyleSheet("""
            QLabel {
                color: #059669;
                font-weight: 600;
                font-size: 12px;
                padding: 8px 12px;
                background-color: #f0fdf4;
                border: 1px solid #bbf7d0;
                border-radius: 4px;
                min-width: 120px;
                text-align: center;
            }
        """)
        
        # Reset to defaults button
        reset_button = QPushButton("🔄 Reset to Defaults")
        reset_button.clicked.connect(self.reset_to_defaults)
        reset_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #8b5cf6, stop:1 #7c3aed);
                color: white;
                font-weight: 600;
                font-size: 11px;
                border-radius: 4px;
                border: none;
                padding: 8px 16px;
                min-height: 32px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #a78bfa, stop:1 #8b5cf6);
            }
            QPushButton:pressed {
                background: #7c3aed;
            }
        """)
        
        # Export to JSON button
        export_button = QPushButton("📤 Export to JSON")
        export_button.clicked.connect(self.export_to_json)
        export_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #3b82f6, stop:1 #2563eb);
                color: white;
                font-weight: 600;
                font-size: 11px;
                border-radius: 4px;
                border: none;
                padding: 8px 16px;
                min-height: 32px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #60a5fa, stop:1 #3b82f6);
            }
            QPushButton:pressed {
                background: #2563eb;
            }
        """)
        
        # Backup button
        backup_button = QPushButton("💾 Create Backup")
        backup_button.clicked.connect(self.create_backup)
        backup_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #f59e0b, stop:1 #d97706);
                color: white;
                font-weight: 600;
                font-size: 11px;
                border-radius: 4px;
                border: none;
                padding: 8px 16px;
                min-height: 32px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #fbbf24, stop:1 #f59e0b);
            }
            QPushButton:pressed {
                background: #d97706;
            }
        """)
        
        layout.addWidget(self.csv_status_label)
        layout.addWidget(reset_button)
        layout.addWidget(export_button)
        layout.addWidget(backup_button)
        layout.addStretch()
        
        group.setLayout(layout)
        return group
    
    def create_colored_spinbox(self, value, suffix, color, min_val=None, max_val=None):
        """Create a colored spinbox"""
        spinbox = QDoubleSpinBox()
        if min_val is not None:
            spinbox.setMinimum(min_val)
        if max_val is not None:
            spinbox.setMaximum(max_val)
        spinbox.setValue(value)
        spinbox.setSuffix(suffix)
        spinbox.valueChanged.connect(self.on_config_changed)
        spinbox.setFixedHeight(28)
        
        # Adjust decimals based on value
        if suffix == " $/kWh":
            spinbox.setDecimals(3)
            spinbox.setSingleStep(0.01)
        elif suffix == " %":
            spinbox.setDecimals(2)
            spinbox.setSingleStep(0.1)
        else:
            spinbox.setDecimals(1)
            spinbox.setSingleStep(1)
        
        spinbox.setStyleSheet(f"""
            QDoubleSpinBox {{
                background: white;
                border: 1px solid {color}80;
                border-radius: 4px;
                padding: 4px 8px;
                color: {color};
                font-weight: 600;
                font-size: 12px;
                selection-background-color: {color}30;
            }}
            QDoubleSpinBox:hover {{
                border: 2px solid {color};
                padding: 3px 7px;
            }}
            QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {{
                background-color: {color}30;
                border: none;
                border-radius: 2px;
                width: 18px;
            }}
            QDoubleSpinBox::up-button:hover, QDoubleSpinBox::down-button:hover {{
                background-color: {color}50;
            }}
        """)
        
        return spinbox
    
    def darken_color(self, color):
        """Darken a hex color"""
        color_map = {
            "#10b981": "#059669",
            "#ef4444": "#dc2626",
            "#3b82f6": "#2563eb",
            "#8b5cf6": "#7c3aed",
            "#f59e0b": "#d97706",
        }
        return color_map.get(color, color)
    
    def lighten_color(self, color):
        """Lighten a hex color"""
        color_map = {
            "#10b981": "#34d399",
            "#ef4444": "#f87171",
            "#3b82f6": "#60a5fa",
            "#8b5cf6": "#a78bfa",
            "#f59e0b": "#fbbf24",
        }
        return color_map.get(color, color)
    
    def load_from_csv(self):
        """Load configuration from CSV files"""
        try:
            # Reload data from CSV
            self.config = self.csv_model.get_full_config_for_ui()
            self.tariffs = self.csv_model.get_tariffs()
            
            # Update UI with loaded data
            self.update_ui_from_config()
            
            # Update tariffs table
            self.update_tariffs_table()
            
            # Update stats
            self.update_stats_overview()
            
            # Update status
            self.csv_status_label.setText("CSV: Loaded ✓")
            self.csv_status_label.setStyleSheet("""
                QLabel {
                    color: #059669;
                    font-weight: 600;
                    font-size: 12px;
                    padding: 8px 12px;
                    background-color: #f0fdf4;
                    border: 1px solid #bbf7d0;
                    border-radius: 4px;
                    min-width: 120px;
                    text-align: center;
                }
            """)
            
            print(f"✅ Loaded grid configuration from CSV: {len(self.config)} parameters, {len(self.tariffs)} tariffs")
            
        except Exception as e:
            print(f"❌ Error loading from CSV: {e}")
            QMessageBox.critical(self, "CSV Load Error", f"Failed to load from CSV:\n{str(e)}")
            
            self.csv_status_label.setText("CSV: Error!")
            self.csv_status_label.setStyleSheet("""
                QLabel {
                    color: #dc2626;
                    font-weight: 600;
                    font-size: 12px;
                    padding: 8px 12px;
                    background-color: #fef2f2;
                    border: 1px solid #fecaca;
                    border-radius: 4px;
                    min-width: 120px;
                    text-align: center;
                }
            """)
    
    def save_to_csv(self):
        """Save current configuration to CSV files"""
        try:
            # Get current configuration from UI
            current_config = self.get_config()
            
            # Save to CSV
            self.csv_model.update_from_ui_config(current_config)
            
            # Update status
            self.csv_status_label.setText("CSV: Saved ✓")
            self.csv_status_label.setStyleSheet("""
                QLabel {
                    color: #059669;
                    font-weight: 600;
                    font-size: 12px;
                    padding: 8px 12px;
                    background-color: #f0fdf4;
                    border: 1px solid #bbf7d0;
                    border-radius: 4px;
                    min-width: 120px;
                    text-align: center;
                }
            """)
            
            QMessageBox.information(self, "Save Successful", 
                                  "Grid configuration saved to CSV files successfully!")
            
        except Exception as e:
            print(f"❌ Error saving to CSV: {e}")
            QMessageBox.critical(self, "CSV Save Error", f"Failed to save to CSV:\n{str(e)}")
            
            self.csv_status_label.setText("CSV: Error!")
            self.csv_status_label.setStyleSheet("""
                QLabel {
                    color: #dc2626;
                    font-weight: 600;
                    font-size: 12px;
                    padding: 8px 12px;
                    background-color: #fef2f2;
                    border: 1px solid #fecaca;
                    border-radius: 4px;
                    min-width: 120px;
                    text-align: center;
                }
            """)
    
    def update_ui_from_config(self):
        """Update UI widgets from loaded configuration"""
        # Check if widgets are initialized before accessing them
        if self.voltage_combo is None:
            print("Warning: Widgets not initialized yet, skipping UI update")
            return
        
        # Update grid connection
        self.capacity_spin.setValue(self.config.get('grid_capacity_kw', 1000))
        
        voltage = self.config.get('voltage_level', 'low')
        if voltage == 'low':
            self.voltage_combo.setCurrentText("⚡ Low (400V)")
        elif voltage == 'medium':
            self.voltage_combo.setCurrentText("⚡ Medium (11kV)")
        elif voltage == 'high':
            self.voltage_combo.setCurrentText("⚡ High (33kV)")
        elif voltage == 'transmission':
            self.voltage_combo.setCurrentText("⚡ Transmission (132kV+)")
        
        connection = self.config.get('connection_type', 'three_phase')
        if connection == 'single_phase':
            self.connection_combo.setCurrentText("🔌 Single-phase")
        elif connection == 'three_phase':
            self.connection_combo.setCurrentText("🔌 Three-phase")
        elif connection == 'split_phase':
            self.connection_combo.setCurrentText("🔌 Split-phase")
        elif connection == 'dc':
            self.connection_combo.setCurrentText("🔋 DC Microgrid")
        
        self.impedance_spin.setValue(self.config.get('grid_impedance', 2.5))
        self.pf_min_spin.setValue(self.config.get('power_factor_min', 0.9))
        self.pf_max_spin.setValue(self.config.get('power_factor_max', 1.0))
        
        # Update pricing
        self.tou_check.setChecked(self.config.get('tou_pricing', True))
        self.peak_price_spin.setValue(self.config.get('peak_price', 0.25))
        self.offpeak_price_spin.setValue(self.config.get('offpeak_price', 0.15))
        self.export_price_spin.setValue(self.config.get('export_price', 0.08))
        self.demand_charge_spin.setValue(self.config.get('demand_charge', 15.0))
        
        # Update peak hours
        peak_start = self.config.get('peak_hours_start', 17.0)
        peak_end = self.config.get('peak_hours_end', 21.0)
        
        start_hour = int(peak_start)
        start_minute = int((peak_start - start_hour) * 60)
        self.peak_start_time.setTime(QTime(start_hour, start_minute))
        
        end_hour = int(peak_end)
        end_minute = int((peak_end - end_hour) * 60)
        self.peak_end_time.setTime(QTime(end_hour, end_minute))
        
        # Update stability
        blackout_prob = self.config.get('blackout_probability', 0.01) * 100
        self.blackout_spin.setValue(blackout_prob)
        self.blackout_slider.setValue(int(blackout_prob * 1000))
        
        self.outage_spin.setValue(self.config.get('avg_outage_duration', 2.0))
        self.saidi_spin.setValue(self.config.get('saidi', 120.0))
        self.saifi_spin.setValue(self.config.get('saifi', 1.2))
        self.voltage_margin_spin.setValue(self.config.get('voltage_stability_margin', 10.0))
        
        # Update grid codes
        standard = self.config.get('grid_standard', 'ieee_1547')
        standard_map = {
            'ieee_1547': "🇺🇸 IEEE 1547 (USA)",
            'iec_61727': "🌍 IEC 61727 (Intl)",
            'vde_ar_n_4105': "🇩🇪 VDE-AR-N 4105 (DE)",
            'as_nzs_4777': "🇦🇺 AS/NZS 4777 (AU)",
            'g98_g99': "🇬🇧 G98/G99 (UK)",
            'cei_0_21': "🇮🇹 CEI 0-21 (IT)",
            'jis_c_4412': "🇯🇵 JIS C 4412 (JP)",
            'custom': "⚙️ Custom"
        }
        
        if standard in standard_map:
            self.standard_combo.setCurrentText(standard_map[standard])
        
        self.freq_min_spin.setValue(self.config.get('frequency_min', 59.3))
        self.freq_max_spin.setValue(self.config.get('frequency_max', 60.5))
        self.voltage_min_spin.setValue(self.config.get('voltage_min', 88.0))
        self.voltage_max_spin.setValue(self.config.get('voltage_max', 110.0))
        self.islanding_check.setChecked(self.config.get('anti_islanding', True))
        self.frt_check.setChecked(self.config.get('fault_ride_through', True))
    
    def update_tariffs_table(self):
        """Update tariffs table with current data"""
        if self.tariffs_table is None:
            return
            
        self.tariffs_table.blockSignals(True)
        self.tariffs_table.setRowCount(len(self.tariffs))
        
        type_colors = {
            "TOU": "#3b82f6",
            "Flat": "#10b981",
            "Net": "#8b5cf6",
            "CPP": "#ef4444",
            "Dynamic": "#f59e0b"
        }
        
        for row, tariff in enumerate(self.tariffs):
            for col, value in enumerate(tariff):
                item = QTableWidgetItem(str(value))
                item.setForeground(QColor("#1e293b"))  # <-- ADD THIS LINE
                
                # Color code based on column
                if col == 1:  # Type column
                    color = type_colors.get(str(value), "#64748b")
                    item.setForeground(QColor(color))
                    item.setFont(QFont("Arial", 10, QFont.Bold))
                elif col in [2, 3, 4]:  # Price columns
                    try:
                        price = float(value)
                        if price > 0:
                            if col == 2:  # Peak price
                                color = "#ef4444" if price > 0.3 else "#dc2626"
                            elif col == 3:  # Off-peak price
                                color = "#10b981"
                            else:  # Demand charge
                                color = "#f59e0b" if price > 20 else "#d97706"
                            item.setForeground(QColor(color))
                            item.setFont(QFont("Arial", 10, QFont.Bold))
                    except:
                        pass
                elif col == 5:  # Hours column
                    if "N/A" not in str(value):
                        item.setForeground(QColor("#7c3aed"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                
                self.tariffs_table.setItem(row, col, item)
        
        self.tariffs_table.blockSignals(False)
    
    def update_stats_overview(self):
        """Update the stats overview widget"""
        # This would require more complex widget manipulation
        # For now, we'll just update the config and let it refresh on next load
        pass
    
    def add_tariff(self):
        """Add new tariff"""
        self.tariffs.append(["New Tariff", "TOU", "0.20", "0.12", "10", "17-21"])
        self.update_tariffs_table()
        self.on_config_changed()
    
    def remove_tariff(self):
        """Remove selected tariff"""
        selected = self.tariffs_table.currentRow()
        if selected >= 0:
            self.tariffs.pop(selected)
            self.update_tariffs_table()
            self.on_config_changed()
    
    def on_tariff_selected(self):
        """Handle tariff selection from table"""
        selected = self.tariffs_table.currentRow()
        if selected >= 0 and selected < len(self.tariffs):
            tariff = self.tariffs[selected]
            
            # Update pricing
            try:
                peak_price = float(tariff[2])
                self.peak_price_spin.setValue(peak_price)
            except:
                pass
            
            try:
                offpeak_price = float(tariff[3])
                self.offpeak_price_spin.setValue(offpeak_price)
            except:
                pass
            
            try:
                demand_charge = float(tariff[4])
                self.demand_charge_spin.setValue(demand_charge)
            except:
                pass
    
    def apply_selected_tariff(self):
        """Apply selected tariff"""
        self.on_tariff_selected()
        self.on_config_changed()
    
    def on_impedance_changed(self, value):
        """Handle impedance value change"""
        self.on_config_changed()
    
    def on_blackout_slider_changed(self, value):
        """Handle blackout slider change"""
        self.blackout_spin.setValue(value / 1000)
        self.on_config_changed()
    
    def on_tou_changed(self, state):
        """Handle TOU pricing toggle"""
        enabled = (state == Qt.Checked)
        self.peak_price_spin.setEnabled(enabled)
        self.offpeak_price_spin.setEnabled(enabled)
        self.peak_start_time.setEnabled(enabled)
        self.peak_end_time.setEnabled(enabled)
        self.on_config_changed()
    
    def on_standard_changed(self, standard):
        """Handle grid standard change"""
        standard_defaults = {
            "🇺🇸 IEEE 1547 (USA)": {"freq_min": 59.3, "freq_max": 60.5, "volt_min": 88, "volt_max": 110},
            "🌍 IEC 61727 (Intl)": {"freq_min": 49.0, "freq_max": 51.0, "volt_min": 85, "volt_max": 110},
            "🇩🇪 VDE-AR-N 4105 (DE)": {"freq_min": 47.5, "freq_max": 50.2, "volt_min": 85, "volt_max": 110},
            "🇦🇺 AS/NZS 4777 (AU)": {"freq_min": 47.0, "freq_max": 52.0, "volt_min": 85, "volt_max": 110},
            "🇬🇧 G98/G99 (UK)": {"freq_min": 47.5, "freq_max": 50.5, "volt_min": 85, "volt_max": 110},
            "🇮🇹 CEI 0-21 (IT)": {"freq_min": 49.0, "freq_max": 51.0, "volt_min": 85, "volt_max": 110},
            "🇯🇵 JIS C 4412 (JP)": {"freq_min": 49.0, "freq_max": 51.0, "volt_min": 85, "volt_max": 110}
        }
        
        # Extract base name for lookup
        clean_standard = " ".join(standard.split(" ")[1:]) if " " in standard else standard
        
        if clean_standard in standard_defaults:
            defaults = standard_defaults[clean_standard]
            self.freq_min_spin.setValue(defaults["freq_min"])
            self.freq_max_spin.setValue(defaults["freq_max"])
            self.voltage_min_spin.setValue(defaults["volt_min"])
            self.voltage_max_spin.setValue(defaults["volt_max"])
        
        self.on_config_changed()
    
    def on_config_changed(self):
        """Handle configuration changes"""
        # Only emit signal if widgets are initialized
        if self.voltage_combo is not None:
            self.config = self.get_config()
            self.configuration_changed.emit('grid', self.config)
    
    def get_config(self):
        """Get current configuration"""
        # Check if widgets are initialized
        if self.voltage_combo is None:
            return self.config  # Return current config without updating
        
        # Map voltage level (remove emoji)
        voltage_text = self.voltage_combo.currentText()
        clean_voltage = voltage_text.split(" ", 1)[1] if " " in voltage_text else voltage_text
        voltage_map = {
            "Low (400V)": "low",
            "Medium (11kV)": "medium",
            "High (33kV)": "high",
            "Transmission (132kV+)": "transmission"
        }
        
        # Map connection type (remove emoji)
        connection_text = self.connection_combo.currentText()
        clean_connection = connection_text.split(" ", 1)[1] if " " in connection_text else connection_text
        connection_map = {
            "Single-phase": "single_phase",
            "Three-phase": "three_phase",
            "Split-phase": "split_phase",
            "DC Microgrid": "dc"
        }
        
        # Map grid standard
        standard_text = self.standard_combo.currentText()
        standard_base = standard_text.split(" ")[1] if " " in standard_text else standard_text
        standard_map = {
            "IEEE": "ieee_1547",
            "IEC": "iec_61727",
            "VDE-AR-N": "vde_ar_n_4105",
            "AS/NZS": "as_nzs_4777",
            "G98/G99": "g98_g99",
            "CEI": "cei_0_21",
            "JIS": "jis_c_4412",
            "Custom": "custom"
        }
        
        # Parse peak hours
        peak_start = self.peak_start_time.time()
        peak_end = self.peak_end_time.time()
        
        return {
            'grid_capacity_kw': self.capacity_spin.value(),
            'voltage_level': voltage_map.get(clean_voltage.split(" ")[0], 'low'),
            'connection_type': connection_map.get(clean_connection, 'three_phase'),
            'grid_impedance': self.impedance_spin.value(),
            'power_factor_min': self.pf_min_spin.value(),
            'power_factor_max': self.pf_max_spin.value(),
            'tou_pricing': self.tou_check.isChecked(),
            'peak_price': self.peak_price_spin.value(),
            'offpeak_price': self.offpeak_price_spin.value(),
            'export_price': self.export_price_spin.value(),
            'demand_charge': self.demand_charge_spin.value(),
            'peak_hours_start': peak_start.hour() + peak_start.minute() / 60,
            'peak_hours_end': peak_end.hour() + peak_end.minute() / 60,
            'blackout_probability': self.blackout_spin.value() / 100,
            'avg_outage_duration': self.outage_spin.value(),
            'saidi': self.saidi_spin.value(),
            'saifi': self.saifi_spin.value(),
            'voltage_stability_margin': self.voltage_margin_spin.value(),
            'grid_standard': standard_map.get(standard_base, 'ieee_1547'),
            'frequency_min': self.freq_min_spin.value(),
            'frequency_max': self.freq_max_spin.value(),
            'voltage_min': self.voltage_min_spin.value(),
            'voltage_max': self.voltage_max_spin.value(),
            'anti_islanding': self.islanding_check.isChecked(),
            'fault_ride_through': self.frt_check.isChecked(),
            'tariffs': self.tariffs
        }
    
    def update_from_config(self, config_data):
        """Update from configuration data (for external updates)"""
        grid_config = config_data.get('grid', {})
        
        if grid_config:
            # Update grid connection
            self.capacity_spin.setValue(grid_config.get('grid_capacity_kw', 1000))
            
            voltage = grid_config.get('voltage_level', 'low')
            voltage_map_reverse = {v: k for k, v in {
                "Low (400V)": "low",
                "Medium (11kV)": "medium",
                "High (33kV)": "high",
                "Transmission (132kV+)": "transmission"
            }.items()}
            
            if voltage in voltage_map_reverse:
                self.voltage_combo.setCurrentText("⚡ " + voltage_map_reverse[voltage])
            
            connection = grid_config.get('connection_type', 'three_phase')
            connection_map_reverse = {v: k for k, v in {
                "Single-phase": "single_phase",
                "Three-phase": "three_phase",
                "Split-phase": "split_phase",
                "DC Microgrid": "dc"
            }.items()}
            
            if connection in connection_map_reverse:
                self.connection_combo.setCurrentText("🔌 " + connection_map_reverse[connection])
            
            self.impedance_spin.setValue(grid_config.get('grid_impedance', 2.5))
            self.pf_min_spin.setValue(grid_config.get('power_factor_min', 0.9))
            self.pf_max_spin.setValue(grid_config.get('power_factor_max', 1.0))
            
            # Update pricing
            self.tou_check.setChecked(grid_config.get('tou_pricing', True))
            self.peak_price_spin.setValue(grid_config.get('peak_price', 0.25))
            self.offpeak_price_spin.setValue(grid_config.get('offpeak_price', 0.15))
            self.export_price_spin.setValue(grid_config.get('export_price', 0.08))
            self.demand_charge_spin.setValue(grid_config.get('demand_charge', 15))
            
            # Update peak hours
            peak_start = grid_config.get('peak_hours_start', 17)
            peak_end = grid_config.get('peak_hours_end', 21)
            
            start_hour = int(peak_start)
            start_minute = int((peak_start - start_hour) * 60)
            self.peak_start_time.setTime(QTime(start_hour, start_minute))
            
            end_hour = int(peak_end)
            end_minute = int((peak_end - end_hour) * 60)
            self.peak_end_time.setTime(QTime(end_hour, end_minute))
            
            # Update stability
            blackout_prob = grid_config.get('blackout_probability', 0.01) * 100
            self.blackout_spin.setValue(blackout_prob)
            self.blackout_slider.setValue(int(blackout_prob * 1000))
            
            self.outage_spin.setValue(grid_config.get('avg_outage_duration', 2))
            self.saidi_spin.setValue(grid_config.get('saidi', 120))
            self.saifi_spin.setValue(grid_config.get('saifi', 1.2))
            self.voltage_margin_spin.setValue(grid_config.get('voltage_stability_margin', 10))
            
            # Update grid codes
            standard = grid_config.get('grid_standard', 'ieee_1547')
            standard_map_reverse = {v: k for k, v in {
                "IEEE 1547 (USA)": "ieee_1547",
                "IEC 61727 (Intl)": "iec_61727",
                "VDE-AR-N 4105 (DE)": "vde_ar_n_4105",
                "AS/NZS 4777 (AU)": "as_nzs_4777",
                "G98/G99 (UK)": "g98_g99",
                "CEI 0-21 (IT)": "cei_0_21",
                "JIS C 4412 (JP)": "jis_c_4412",
                "Custom": "custom"
            }.items()}
            
            if standard in standard_map_reverse:
                self.standard_combo.setCurrentText(standard_map_reverse[standard])
            
            self.freq_min_spin.setValue(grid_config.get('frequency_min', 59.3))
            self.freq_max_spin.setValue(grid_config.get('frequency_max', 60.5))
            self.voltage_min_spin.setValue(grid_config.get('voltage_min', 88))
            self.voltage_max_spin.setValue(grid_config.get('voltage_max', 110))
            self.islanding_check.setChecked(grid_config.get('anti_islanding', True))
            self.frt_check.setChecked(grid_config.get('fault_ride_through', True))
            
            # Update tariffs
            tariffs = grid_config.get('tariffs', [])
            if tariffs:
                self.tariffs = tariffs
                self.update_tariffs_table()
            
            # Update internal config
            self.config = grid_config
    
    def reset_to_defaults(self):
        """Reset configuration to defaults"""
        reply = QMessageBox.question(
            self, 
            "Reset to Defaults",
            "Are you sure you want to reset all grid configuration to defaults?\n"
            "This will overwrite all current settings.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                # Reset CSV files
                self.csv_model.initialize_config_file()
                self.csv_model.initialize_tariffs_file()
                
                # Reload defaults
                self.load_from_csv()
                
                QMessageBox.information(
                    self,
                    "Reset Complete",
                    "Grid configuration has been reset to defaults."
                )
                
            except Exception as e:
                QMessageBox.critical(
                    self,
                    "Reset Error",
                    f"Failed to reset to defaults:\n{str(e)}"
                )
    
    def export_to_json(self):
        """Export configuration to JSON file"""
        try:
            export_path = self.csv_model.export_to_json()
            if export_path:
                QMessageBox.information(
                    self,
                    "Export Successful",
                    f"Grid configuration exported to:\n{export_path}"
                )
        except Exception as e:
            QMessageBox.critical(
                self,
                "Export Error",
                f"Failed to export configuration:\n{str(e)}"
            )
    
    def create_backup(self):
        """Create a backup of current configuration"""
        try:
            backup_path = self.csv_model.backup_configuration()
            if backup_path:
                QMessageBox.information(
                    self,
                    "Backup Created",
                    f"Grid configuration backup created:\n{backup_path}"
                )
        except Exception as e:
            QMessageBox.critical(
                self,
                "Backup Error",
                f"Failed to create backup:\n{str(e)}"
            )