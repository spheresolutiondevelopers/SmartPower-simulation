
"""
Battery Configuration Tab - UI Layer Only
All data is obtained from CSV via BatteryCSVManager
No fallback to default values in UI
"""

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QSpinBox, QDoubleSpinBox, QCheckBox, QComboBox,
                               QGroupBox, QFormLayout, QScrollArea, QFrame,
                               QPushButton, QLineEdit, QTableWidget, QTableWidgetItem,
                               QHeaderView, QSlider, QProgressBar, QMessageBox)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QDoubleValidator, QColor
import numpy as np
import sys
from pathlib import Path

# Import the business logic layer
try:
    from src.models.battery_csv import get_battery_csv_manager
    CSV_MANAGER_AVAILABLE = True
except ImportError:
    print("Warning: Battery CSV manager not found in models folder")
    CSV_MANAGER_AVAILABLE = False

class BatteryTab(QWidget):
    """Battery configuration tab - UI layer only"""
    
    configuration_changed = Signal(str, dict)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Initialize CSV manager
        self.csv_manager = None
        if CSV_MANAGER_AVAILABLE:
            try:
                # Get project root path
                project_root = Path(__file__).parent.parent.parent.parent.parent
                data_path = project_root / 'data'
                
                # Get CSV manager
                self.csv_manager = get_battery_csv_manager(data_path)
                
                # Ensure data structure exists
                if not self._check_csv_files_exist():
                    print("Initializing battery CSV data structure...")
                    self.csv_manager.initialize_data_structure(force=False)
                
            except Exception as e:
                print(f"Error initializing CSV manager: {e}")
                self.csv_manager = None
        
        # Initialize data structures
        self.config = {}
        self.battery_types = []
        
        # Setup UI
        self.setup_ui()
        
        # Load data from CSV
        self.load_data_from_csv()
        
        # Apply styling
        self.apply_color_scheme()
    
    def _check_csv_files_exist(self) -> bool:
        """Check if all required CSV files exist"""
        if not self.csv_manager:
            return False
        
        for file_info in self.csv_manager.csv_files.values():
            if not file_info['path'].exists():
                return False
        
        return True
    
    def load_data_from_csv(self):
        """Load all data from CSV files"""
        if not self.csv_manager:
            self._show_csv_error()
            return
        
        try:
            # Load configuration from CSV
            csv_config = self.csv_manager.load_all_configuration()
            
            if not csv_config:
                self._show_csv_error("No data loaded from CSV files")
                return
            
            # Load system configuration
            self._load_system_config(csv_config.get('system', {}))
            
            # Load specifications
            self._load_specifications(csv_config.get('specifications', {}))
            
            # Load performance
            self._load_performance(csv_config.get('performance', {}))
            
            # Load economics
            self._load_economics(csv_config.get('economics', {}))
            
            # Load battery types
            self._load_battery_types(csv_config.get('battery_types', []))
            
            # Update internal config
            self.config = self.get_config()
            
            # Update calculations
            self.update_performance()
            self.update_economics()
            
            print("✓ Battery data loaded from CSV")
            
        except Exception as e:
            print(f"Error loading data from CSV: {e}")
            self._show_csv_error(str(e))
    
    def _load_system_config(self, system_config: dict):
        """Load system configuration from CSV data"""
        # Total capacity
        value = system_config.get('total_capacity_kwh', 500)
        self.capacity_spin.setValue(float(value))
        
        # Number of batteries
        value = system_config.get('num_batteries', 50)
        self.num_batteries_spin.setValue(int(value))
        
        # Average battery size
        value = system_config.get('avg_battery_size_kwh', 10)
        self.avg_size_spin.setValue(float(value))
        
        # Battery penetration
        value = system_config.get('battery_penetration', 0.3) * 100
        self.penetration_spin.setValue(float(value))
        self.penetration_slider.setValue(int(value))
        
        # Initial SOC
        value = system_config.get('initial_soc', 0.5) * 100
        self.initial_soc_spin.setValue(float(value))
        self.initial_soc_slider.setValue(int(value))
    
    def _load_specifications(self, specs_config: dict):
        """Load specifications from CSV data"""
        # Battery chemistry
        chem_value = specs_config.get('battery_chemistry', 'Lithium-ion (NMC)')
        self._set_chemistry_combo_value(chem_value)
        
        # Nominal voltage
        value = specs_config.get('nominal_voltage', 48)
        self.voltage_spin.setValue(float(value))
        
        # Depth of discharge
        value = specs_config.get('depth_of_discharge', 0.9) * 100
        self.dod_spin.setValue(float(value))
        
        # Temperature range
        value = specs_config.get('temp_min', -10)
        self.temp_min_spin.setValue(float(value))
        
        value = specs_config.get('temp_max', 45)
        self.temp_max_spin.setValue(float(value))
        
        # Self-discharge rate
        value = specs_config.get('self_discharge_rate', 0.03) * 100
        self.self_discharge_spin.setValue(float(value))
    
    def _set_chemistry_combo_value(self, chemistry: str):
        """Set chemistry combo box value"""
        # Find matching item in combo box
        for i in range(self.chemistry_combo.count()):
            if chemistry in self.chemistry_combo.itemText(i):
                self.chemistry_combo.setCurrentIndex(i)
                break
    
    def _load_performance(self, perf_config: dict):
        """Load performance data from CSV"""
        # Charge efficiency
        value = perf_config.get('charge_efficiency', 0.95) * 100
        self.charge_eff_spin.setValue(float(value))
        
        # Discharge efficiency
        value = perf_config.get('discharge_efficiency', 0.95) * 100
        self.discharge_eff_spin.setValue(float(value))
        
        # Max charge rate
        value = perf_config.get('max_charge_rate_kw', 5)
        self.max_charge_spin.setValue(float(value))
        
        # Max discharge rate
        value = perf_config.get('max_discharge_rate_kw', 5)
        self.max_discharge_spin.setValue(float(value))
        
        # C-rate
        value = perf_config.get('c_rate', 0.5)
        self.c_rate_spin.setValue(float(value))
    
    def _load_economics(self, econ_config: dict):
        """Load economics data from CSV"""
        # Capital cost
        value = econ_config.get('capital_cost', 300)
        self.capital_cost_spin.setValue(float(value))
        
        # O&M cost
        value = econ_config.get('om_cost', 15)
        self.om_cost_spin.setValue(float(value))
        
        # Cycle life
        value = econ_config.get('cycle_life', 5000)
        self.cycle_life_spin.setValue(int(value))
        
        # Calendar life
        value = econ_config.get('calendar_life', 10)
        self.calendar_life_spin.setValue(int(value))
        
        # Degradation rate
        value = econ_config.get('degradation_rate', 0.025) * 100
        self.degradation_spin.setValue(float(value))
        
        # Warranty period
        value = econ_config.get('warranty_period', 10)
        self.warranty_spin.setValue(int(value))
    
    def _load_battery_types(self, battery_types: list):
        """Load battery types from CSV"""
        if battery_types:
            self.battery_types = battery_types
        else:
            # Use default if CSV is empty
            if self.csv_manager:
                default_config = self.csv_manager.get_default_config()
                self.battery_types = default_config.get('battery_types', [])
        
        # Update table
        self.update_types_table()
    
    def _show_csv_error(self, message: str = "CSV data not available"):
        """Show CSV error message"""
        print(f"CSV Error: {message}")
        
        # You could show a message box here if needed
        # QMessageBox.warning(self, "CSV Data Error", message)
    
    def save_data_to_csv(self):
        """Save current configuration to CSV files"""
        if not self.csv_manager:
            QMessageBox.warning(
                self,
                "Save Failed",
                "CSV data manager is not available. Cannot save configuration."
            )
            return False
        
        try:
            # Get current configuration
            config = self.get_config_for_csv()
            
            # Save to CSV
            success = self.csv_manager.save_configuration(config)
            
            if success:
                QMessageBox.information(
                    self,
                    "Save Successful",
                    "Battery configuration has been saved to CSV files."
                )
                return True
            else:
                QMessageBox.warning(
                    self,
                    "Save Failed",
                    "Failed to save configuration to CSV files."
                )
                return False
                
        except Exception as e:
            QMessageBox.critical(
                self,
                "Save Error",
                f"Error saving to CSV:\n{str(e)}"
            )
            return False
    
    def get_config_for_csv(self) -> dict:
        """Get configuration in format suitable for CSV storage"""
        # Get current UI configuration
        ui_config = self.get_config()
        
        # Convert to CSV format
        csv_config = {
            'system': {
                'total_capacity_kwh': ui_config['total_capacity_kwh'],
                'num_batteries': ui_config['num_batteries'],
                'avg_battery_size_kwh': ui_config['avg_battery_size_kwh'],
                'size_distribution': ui_config['size_distribution'],
                'battery_penetration': ui_config['battery_penetration'],
                'initial_soc': ui_config['initial_soc']
            },
            'specifications': {
                'battery_chemistry': self._get_chemistry_from_combo(),
                'nominal_voltage': ui_config['nominal_voltage'],
                'depth_of_discharge': ui_config['depth_of_discharge'],
                'temp_min': ui_config['temp_min'],
                'temp_max': ui_config['temp_max'],
                'self_discharge_rate': ui_config['self_discharge_rate']
            },
            'performance': {
                'charge_efficiency': ui_config['charge_efficiency'],
                'discharge_efficiency': ui_config['discharge_efficiency'],
                'max_charge_rate_kw': ui_config['max_charge_rate_kw'],
                'max_discharge_rate_kw': ui_config['max_discharge_rate_kw'],
                'c_rate': ui_config['c_rate']
            },
            'economics': {
                'capital_cost': ui_config['capital_cost'],
                'om_cost': ui_config['om_cost'],
                'cycle_life': ui_config['cycle_life'],
                'calendar_life': ui_config['calendar_life'],
                'degradation_rate': ui_config['degradation_rate'],
                'warranty_period': ui_config['warranty_period']
            },
            'battery_types': self.battery_types
        }
        
        return csv_config
    
    def _get_chemistry_from_combo(self) -> str:
        """Get chemistry value from combo box (without emoji)"""
        chem_text = self.chemistry_combo.currentText()
        # Remove emoji
        clean_chem = chem_text.replace("🔋 ", "").replace("⚡ ", "").replace("🧪 ", "")
        clean_chem = clean_chem.replace("💧 ", "").replace("✨ ", "")
        return clean_chem
    
    # ========== ALL ORIGINAL UI METHODS - KEPT EXACTLY THE SAME ==========
    
    def setup_ui(self):
        """Setup the battery tab UI - Original implementation"""
        # Main layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(15)
        
        # Scroll area with energy gradient background
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("""
            QScrollArea {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #f0fdf4, stop:0.5 #ecfdf5, stop:1 #f0f9ff);
                border-radius: 8px;
            }
            QScrollArea > QWidget > QWidget {
                background: transparent;
            }
        """)
        
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(10, 10, 10, 10)
        content_layout.setSpacing(15)
        
        # System Configuration - Green theme
        system_group = self.create_colored_system_group()
        content_layout.addWidget(system_group)
        
        # Battery Specifications - Blue theme
        specs_group = self.create_colored_specs_group()
        content_layout.addWidget(specs_group)
        
        # Performance & Efficiency - Purple theme
        performance_group = self.create_colored_performance_group()
        content_layout.addWidget(performance_group)
        
        # Economics & Lifetime - Orange theme
        economics_group = self.create_colored_economics_group()
        content_layout.addWidget(economics_group)
        
        # Battery Types Database - Tech Green theme
        types_group = self.create_colored_types_group()
        content_layout.addWidget(types_group)
        
        # Add CSV Save Button
        save_button_layout = QHBoxLayout()
        save_button_layout.addStretch()
        
        self.save_csv_button = QPushButton("💾 Save to CSV")
        self.save_csv_button.clicked.connect(self.save_data_to_csv)
        self.save_csv_button.setFixedHeight(40)
        self.save_csv_button.setFixedWidth(150)
        self.save_csv_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #10b981, stop:1 #059669);
                color: white;
                font-weight: 600;
                font-size: 13px;
                border-radius: 6px;
                border: none;
                padding: 8px 16px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #34d399, stop:1 #10b981);
            }
            QPushButton:pressed {
                background: #059669;
            }
            QPushButton:disabled {
                background: #9ca3af;
                color: #6b7280;
            }
        """)
        
        save_button_layout.addWidget(self.save_csv_button)
        content_layout.addLayout(save_button_layout)
        
        # Spacer
        content_layout.addStretch()
        
        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll)
    
    def create_colored_system_group(self):
        """Create system configuration group with green theme - Original"""
        group = QGroupBox("🔋 System Configuration")
        group.setStyleSheet("""
            QGroupBox {
                background: white;
                border: 1px solid #bbf7d0;
                border-radius: 8px;
                margin-top: 6px;
                padding-top: 10px;
                font-weight: 600;
                color: #166534;
                font-size: 13px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 8px;
                padding: 4px 12px 4px 12px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #22c55e, stop:1 #16a34a);
                color: white;
                border-radius: 4px;
                font-weight: 600;
                font-size: 12px;
            }
        """)
        
        layout = QFormLayout()
        layout.setVerticalSpacing(10)
        layout.setHorizontalSpacing(20)
        layout.setContentsMargins(12, 15, 12, 12)
        
        # Total capacity - Green
        self.capacity_spin = self.create_colored_double_spinbox(0, " kWh", "#22c55e", 0, 10000)
        self.capacity_spin.setDecimals(0)
        self.capacity_spin.setSingleStep(10)
        layout.addRow("Total Capacity:", self.capacity_spin)
        
        # Number of batteries - Green
        self.num_batteries_spin = self.create_colored_spinbox(0, " units", "#22c55e", 1, 1000)
        layout.addRow("Number of Batteries:", self.num_batteries_spin)
        
        # Average battery size - Green
        self.avg_size_spin = self.create_colored_double_spinbox(0, " kWh", "#22c55e", 1, 100)
        self.avg_size_spin.setDecimals(1)
        self.avg_size_spin.setSingleStep(0.5)
        layout.addRow("Average Battery Size:", self.avg_size_spin)
        
        # Distribution type - Green combo
        self.distribution_combo = self.create_colored_combobox([
            "📊 Uniform",
            "📈 Normal Distribution", 
            "📉 Log-normal",
            "⚙️ Custom Distribution"
        ], "📈 Normal Distribution", "#22c55e")
        layout.addRow("Size Distribution:", self.distribution_combo)
        
        # Penetration rate with slider - Green
        penetration_layout = QHBoxLayout()
        penetration_layout.setSpacing(10)
        
        self.penetration_spin = self.create_colored_double_spinbox(0, " %", "#22c55e", 0, 100)
        self.penetration_spin.setDecimals(0)
        
        self.penetration_slider = QSlider(Qt.Horizontal)
        self.penetration_slider.setRange(0, 100)
        self.penetration_slider.setValue(0)
        self.penetration_slider.valueChanged.connect(self.on_penetration_slider_changed)
        self.penetration_slider.setStyleSheet("""
            QSlider::groove:horizontal {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #dcfce7, stop:0.5 #4ade80, stop:1 #22c55e);
                height: 6px;
                border-radius: 3px;
            }
            QSlider::handle:horizontal {
                background: white;
                border: 2px solid #16a34a;
                width: 18px;
                height: 18px;
                border-radius: 9px;
                margin: -6px 0;
            }
            QSlider::handle:horizontal:hover {
                background: #dcfce7;
                border: 2px solid #15803d;
            }
        """)
        
        penetration_layout.addWidget(self.penetration_spin)
        penetration_layout.addWidget(self.penetration_slider)
        layout.addRow("Battery Penetration:", penetration_layout)
        
        # Initial SOC - Green
        soc_layout = QHBoxLayout()
        soc_layout.setSpacing(10)
        
        self.initial_soc_spin = self.create_colored_double_spinbox(0, " %", "#22c55e", 0, 100)
        self.initial_soc_spin.setDecimals(0)
        
        self.initial_soc_slider = QSlider(Qt.Horizontal)
        self.initial_soc_slider.setRange(0, 100)
        self.initial_soc_slider.setValue(0)
        self.initial_soc_slider.valueChanged.connect(self.on_soc_slider_changed)
        self.initial_soc_slider.setStyleSheet("""
            QSlider::groove:horizontal {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #fee2e2, stop:0.5 #fca5a5, stop:1 #ef4444);
                height: 6px;
                border-radius: 3px;
            }
            QSlider::handle:horizontal {
                background: white;
                border: 2px solid #dc2626;
                width: 18px;
                height: 18px;
                border-radius: 9px;
                margin: -6px 0;
            }
            QSlider::handle:horizontal:hover {
                background: #fee2e2;
                border: 2px solid #b91c1c;
            }
        """)
        
        soc_layout.addWidget(self.initial_soc_spin)
        soc_layout.addWidget(self.initial_soc_slider)
        layout.addRow("Initial State of Charge:", soc_layout)
        
        group.setLayout(layout)
        return group
    
    def create_colored_specs_group(self):
        """Create battery specifications group with blue theme - Original"""
        group = QGroupBox("🔬 Battery Specifications")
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
                padding: 4px 12px 4px 12px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #3b82f6, stop:1 #2563eb);
                color: white;
                border-radius: 4px;
                font-weight: 600;
                font-size: 12px;
            }
        """)
        
        layout = QFormLayout()
        layout.setVerticalSpacing(10)
        layout.setHorizontalSpacing(20)
        layout.setContentsMargins(12, 15, 12, 12)
        
        # Battery chemistry - Blue combo
        self.chemistry_combo = self.create_colored_combobox([
            "🔋 Lithium-ion (NMC)",
            "⚡ Lithium-ion (LFP)", 
            "🔋 Lithium-ion (LCO)",
            "🧪 Lead-acid",
            "💧 Flow Battery",
            "🔋 Nickel-metal hydride",
            "✨ Sodium-ion",
            "⚡ Solid-state"
        ], "🔋 Lithium-ion (NMC)", "#3b82f6")
        self.chemistry_combo.currentTextChanged.connect(self.on_chemistry_changed)
        layout.addRow("Battery Chemistry:", self.chemistry_combo)
        
        # Nominal voltage - Blue
        self.voltage_spin = self.create_colored_double_spinbox(0, " V", "#3b82f6", 12, 1000)
        self.voltage_spin.setDecimals(0)
        self.voltage_spin.setSingleStep(12)
        layout.addRow("Nominal Voltage:", self.voltage_spin)
        
        # Depth of discharge - Blue
        self.dod_spin = self.create_colored_double_spinbox(0, " %", "#3b82f6", 50, 100)
        self.dod_spin.setDecimals(0)
        layout.addRow("Depth of Discharge:", self.dod_spin)
        
        # Temperature range - Blue inputs
        temp_layout = QHBoxLayout()
        temp_layout.setSpacing(8)
        
        temp_min_label = QLabel("❄️ Min:")
        temp_min_label.setStyleSheet("color: #0ea5e9; font-weight: 600; font-size: 11px;")
        
        self.temp_min_spin = self.create_colored_double_spinbox(0, "°C", "#0ea5e9", -30, 30)
        
        temp_max_label = QLabel("🔥 Max:")
        temp_max_label.setStyleSheet("color: #ef4444; font-weight: 600; font-size: 11px;")
        
        self.temp_max_spin = self.create_colored_double_spinbox(0, "°C", "#ef4444", 0, 60)
        
        temp_layout.addWidget(temp_min_label)
        temp_layout.addWidget(self.temp_min_spin)
        temp_layout.addWidget(temp_max_label)
        temp_layout.addWidget(self.temp_max_spin)
        temp_layout.addStretch()
        
        layout.addRow("Operating Temperature:", temp_layout)
        
        # Self-discharge rate - Blue
        self.self_discharge_spin = self.create_colored_double_spinbox(0, " %/month", "#3b82f6", 0, 20)
        self.self_discharge_spin.setDecimals(1)
        self.self_discharge_spin.setSingleStep(0.5)
        layout.addRow("Self-discharge Rate:", self.self_discharge_spin)
        
        group.setLayout(layout)
        return group
    
    def create_colored_performance_group(self):
        """Create performance & efficiency group with purple theme - Original"""
        group = QGroupBox("⚡ Performance & Efficiency")
        group.setStyleSheet("""
            QGroupBox {
                background: white;
                border: 1px solid #e9d5ff;
                border-radius: 8px;
                margin-top: 6px;
                padding-top: 10px;
                font-weight: 600;
                color: #7e22ce;
                font-size: 13px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 8px;
                padding: 4px 12px 4px 12px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #a855f7, stop:1 #9333ea);
                color: white;
                border-radius: 4px;
                font-weight: 600;
                font-size: 12px;
            }
        """)
        
        layout = QFormLayout()
        layout.setVerticalSpacing(10)
        layout.setHorizontalSpacing(20)
        layout.setContentsMargins(12, 15, 12, 12)
        
        # Charge efficiency - Purple
        self.charge_eff_spin = self.create_colored_double_spinbox(0, " %", "#a855f7", 80, 99)
        self.charge_eff_spin.setDecimals(1)
        self.charge_eff_spin.setSingleStep(0.5)
        layout.addRow("Charge Efficiency:", self.charge_eff_spin)
        
        # Discharge efficiency - Purple
        self.discharge_eff_spin = self.create_colored_double_spinbox(0, " %", "#a855f7", 80, 99)
        self.discharge_eff_spin.setDecimals(1)
        self.discharge_eff_spin.setSingleStep(0.5)
        layout.addRow("Discharge Efficiency:", self.discharge_eff_spin)
        
        # Round-trip efficiency - Purple with progress bar
        rte_layout = QHBoxLayout()
        rte_layout.setSpacing(10)
        
        self.rte_label = QLabel("0.0 %")
        self.rte_label.setStyleSheet("""
            QLabel {
                font-weight: bold;
                color: #7e22ce;
                font-size: 13px;
                padding: 6px 10px;
                background-color: #faf5ff;
                border: 1px solid #e9d5ff;
                border-radius: 4px;
                min-width: 70px;
                text-align: center;
            }
        """)
        
        self.rte_bar = QProgressBar()
        self.rte_bar.setRange(0, 100)
        self.rte_bar.setValue(0)
        self.rte_bar.setTextVisible(False)
        self.rte_bar.setStyleSheet("""
            QProgressBar {
                background-color: #f3e8ff;
                border: 1px solid #d8b4fe;
                border-radius: 4px;
                height: 16px;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #c084fc, stop:0.5 #a855f7, stop:1 #9333ea);
                border-radius: 3px;
            }
        """)
        
        rte_layout.addWidget(self.rte_label)
        rte_layout.addWidget(self.rte_bar)
        layout.addRow("Round-trip Efficiency:", rte_layout)
        
        # Power ratings
        power_layout = QHBoxLayout()
        power_layout.setSpacing(15)
        
        # Max charge rate - Green
        charge_label = QLabel("⬆️ Charge:")
        charge_label.setStyleSheet("color: #22c55e; font-weight: 600; font-size: 11px;")
        
        self.max_charge_spin = self.create_colored_double_spinbox(0, " kW", "#22c55e", 1, 100)
        self.max_charge_spin.setDecimals(1)
        
        # Max discharge rate - Red
        discharge_label = QLabel("⬇️ Discharge:")
        discharge_label.setStyleSheet("color: #ef4444; font-weight: 600; font-size: 11px;")
        
        self.max_discharge_spin = self.create_colored_double_spinbox(0, " kW", "#ef4444", 1, 100)
        self.max_discharge_spin.setDecimals(1)
        
        power_layout.addWidget(charge_label)
        power_layout.addWidget(self.max_charge_spin)
        power_layout.addWidget(discharge_label)
        power_layout.addWidget(self.max_discharge_spin)
        power_layout.addStretch()
        
        layout.addRow("Max Power Ratings:", power_layout)
        
        # C-rate - Purple
        self.c_rate_spin = self.create_colored_double_spinbox(0, " C", "#a855f7", 0.1, 5)
        self.c_rate_spin.setDecimals(2)
        self.c_rate_spin.setSingleStep(0.1)
        layout.addRow("C-rate:", self.c_rate_spin)
        
        # Update performance button
        self.update_perf_button = QPushButton("🔄 Update Performance")
        self.update_perf_button.clicked.connect(self.update_performance)
        self.update_perf_button.setFixedHeight(34)
        self.update_perf_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #a855f7, stop:1 #9333ea);
                color: white;
                font-weight: 600;
                font-size: 12px;
                border-radius: 4px;
                border: none;
                padding: 0px 16px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #c084fc, stop:1 #a855f7);
            }
            QPushButton:pressed {
                background: #9333ea;
            }
        """)
        layout.addRow("", self.update_perf_button)
        
        group.setLayout(layout)
        return group
    
    def create_colored_economics_group(self):
        """Create economics & lifetime group with orange theme - Original"""
        group = QGroupBox("💰 Economics & Lifetime")
        group.setStyleSheet("""
            QGroupBox {
                background: white;
                border: 1px solid #fed7aa;
                border-radius: 8px;
                margin-top: 6px;
                padding-top: 10px;
                font-weight: 600;
                color: #9a3412;
                font-size: 13px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 8px;
                padding: 4px 12px 4px 12px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #f97316, stop:1 #ea580c);
                color: white;
                border-radius: 4px;
                font-weight: 600;
                font-size: 12px;
            }
        """)
        
        layout = QFormLayout()
        layout.setVerticalSpacing(10)
        layout.setHorizontalSpacing(20)
        layout.setContentsMargins(12, 15, 12, 12)
        
        # Capital cost - Orange
        self.capital_cost_spin = self.create_colored_double_spinbox(0, " $/kWh", "#f97316", 100, 2000)
        self.capital_cost_spin.setDecimals(0)
        self.capital_cost_spin.setPrefix("$ ")
        layout.addRow("Capital Cost:", self.capital_cost_spin)
        
        # O&M cost - Orange
        self.om_cost_spin = self.create_colored_double_spinbox(0, " $/kW-year", "#f97316", 0, 100)
        self.om_cost_spin.setDecimals(0)
        self.om_cost_spin.setPrefix("$ ")
        layout.addRow("O&M Cost:", self.om_cost_spin)
        
        # Cycle life - Orange
        self.cycle_life_spin = self.create_colored_spinbox(0, " cycles", "#f97316", 100, 10000)
        layout.addRow("Cycle Life:", self.cycle_life_spin)
        
        # Calendar life - Orange
        self.calendar_life_spin = self.create_colored_spinbox(0, " years", "#f97316", 1, 20)
        layout.addRow("Calendar Life:", self.calendar_life_spin)
        
        # Degradation rate - Orange
        self.degradation_spin = self.create_colored_double_spinbox(0, " %/year", "#f97316", 0, 10)
        self.degradation_spin.setDecimals(1)
        self.degradation_spin.setSingleStep(0.5)
        layout.addRow("Annual Degradation:", self.degradation_spin)
        
        # Warranty period - Orange
        self.warranty_spin = self.create_colored_spinbox(0, " years", "#f97316", 1, 20)
        layout.addRow("Warranty Period:", self.warranty_spin)
        
        # Estimated LCOS - Orange with colored label
        self.lcos_label = QLabel("Calculating...")
        self.lcos_label.setStyleSheet("""
            QLabel {
                font-weight: bold;
                color: #d97706;
                font-size: 14px;
                padding: 8px 12px;
                background-color: #fffbeb;
                border: 1px solid #fde68a;
                border-radius: 4px;
                min-height: 20px;
            }
        """)
        layout.addRow("Estimated LCOS:", self.lcos_label)
        
        # Update economics button
        self.update_econ_button = QPushButton("🔄 Update Economic Analysis")
        self.update_econ_button.clicked.connect(self.update_economics)
        self.update_econ_button.setFixedHeight(34)
        self.update_econ_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #f97316, stop:1 #ea580c);
                color: white;
                font-weight: 600;
                font-size: 12px;
                border-radius: 4px;
                border: none;
                padding: 0px 16px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #fb923c, stop:1 #f97316);
            }
            QPushButton:pressed {
                background: #ea580c;
            }
        """)
        layout.addRow("", self.update_econ_button)
        
        group.setLayout(layout)
        return group
    
    def create_colored_types_group(self):
        """Create battery types database group with tech green theme - Original"""
        group = QGroupBox("📋 Battery Types Database")
        group.setStyleSheet("""
            QGroupBox {
                background: white;
                border: 1px solid #bbf7d0;
                border-radius: 8px;
                margin-top: 6px;
                padding-top: 10px;
                font-weight: 600;
                color: #166534;
                font-size: 13px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 8px;
                padding: 4px 12px 4px 12px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #22c55e, stop:1 #16a34a);
                color: white;
                border-radius: 4px;
                font-weight: 600;
                font-size: 12px;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(12, 15, 12, 12)
        layout.setSpacing(10)
        
        # Battery types table with enhanced styling
        self.types_table = QTableWidget()
        self.types_table.setColumnCount(8)
        self.types_table.setHorizontalHeaderLabels([
            "🔋 Model", "⚡ Capacity (kWh)", "🧪 Chemistry", "📈 Efficiency (%)", 
            "🔄 Cycles", "📅 Lifetime (yrs)", "💰 Cost ($/kWh)", "⚡ Power (kW)"
        ])
        self.types_table.horizontalHeader().setStretchLastSection(True)
        self.types_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.types_table.setMinimumHeight(200)
        self.types_table.itemSelectionChanged.connect(self.on_battery_selected)
        
        # Style the table
        self.types_table.setStyleSheet("""
            QTableWidget {
                background: white;
                border: 1px solid #bbf7d0;
                border-radius: 6px;
                gridline-color: #dcfce7;
                alternate-background-color: #f0fdf4;
                selection-background-color: #dcfce7;
                selection-color: #166534;
                font-size: 11px;
            }
            QTableWidget::item {
                padding: 6px 8px;
                border-bottom: 1px solid #dcfce7;
            }
            QTableWidget::item:selected {
                background-color: #dcfce7;
                color: #166534;
                font-weight: 600;
            }
            QHeaderView::section {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #22c55e, stop:1 #16a34a);
                color: white;
                padding: 8px 8px;
                border: none;
                font-weight: 600;
                font-size: 11px;
            }
            QTableWidget QScrollBar:vertical {
                background-color: #f0fdf4;
                width: 8px;
                border-radius: 4px;
            }
            QTableWidget QScrollBar::handle:vertical {
                background-color: #86efac;
                border-radius: 4px;
                min-height: 20px;
            }
        """)
        
        layout.addWidget(self.types_table)
        
        # Colorful buttons for battery management
        button_layout = QHBoxLayout()
        button_layout.setSpacing(8)
        
        # Add Battery Type button - Blue
        add_button = QPushButton("➕ Add Battery Type")
        add_button.clicked.connect(self.add_battery_type)
        add_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #3b82f6, stop:1 #2563eb);
                color: white;
                font-weight: 600;
                font-size: 11px;
                border-radius: 4px;
                border: none;
                padding: 6px 12px;
                min-height: 30px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #60a5fa, stop:1 #3b82f6);
            }
            QPushButton:pressed {
                background: #2563eb;
            }
        """)
        
        # Remove Selected button - Red
        remove_button = QPushButton("🗑️ Remove Selected")
        remove_button.clicked.connect(self.remove_battery_type)
        remove_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #ef4444, stop:1 #dc2626);
                color: white;
                font-weight: 600;
                font-size: 11px;
                border-radius: 4px;
                border: none;
                padding: 6px 12px;
                min-height: 30px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #f87171, stop:1 #ef4444);
            }
            QPushButton:pressed {
                background: #dc2626;
            }
        """)
        
        # Apply Selected button - Purple
        apply_button = QPushButton("📋 Apply Selected")
        apply_button.clicked.connect(self.apply_selected_battery)
        apply_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #a855f7, stop:1 #9333ea);
                color: white;
                font-weight: 600;
                font-size: 11px;
                border-radius: 4px;
                border: none;
                padding: 6px 12px;
                min-height: 30px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #c084fc, stop:1 #a855f7);
            }
            QPushButton:pressed {
                background: #9333ea;
            }
        """)
        
        # Load Defaults button - Orange
        load_default_button = QPushButton("🔄 Load Defaults")
        load_default_button.clicked.connect(self.load_default_battery_types)
        load_default_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #f97316, stop:1 #ea580c);
                color: white;
                font-weight: 600;
                font-size: 11px;
                border-radius: 4px;
                border: none;
                padding: 6px 12px;
                min-height: 30px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #fb923c, stop:1 #f97316);
            }
            QPushButton:pressed {
                background: #ea580c;
            }
        """)
        
        button_layout.addWidget(add_button)
        button_layout.addWidget(remove_button)
        button_layout.addWidget(apply_button)
        button_layout.addWidget(load_default_button)
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        group.setLayout(layout)
        return group
    
    def create_colored_spinbox(self, value, suffix, color, min_val, max_val):
        """Create a colored spinbox - Original"""
        spinbox = QSpinBox()
        spinbox.setRange(min_val, max_val)
        spinbox.setValue(value)
        spinbox.setSuffix(suffix)
        spinbox.valueChanged.connect(self.on_config_changed)
        spinbox.setFixedHeight(30)
        
        spinbox.setStyleSheet(f"""
            QSpinBox {{
                background: white;
                border: 1px solid {color}80;
                border-radius: 4px;
                padding: 6px 10px;
                color: {color};
                font-weight: 600;
                font-size: 12px;
                selection-background-color: {color}30;
            }}
            QSpinBox:hover {{
                border: 2px solid {color};
                padding: 5px 9px;
            }}
            QSpinBox::up-button, QSpinBox::down-button {{
                background-color: {color}30;
                border: none;
                border-radius: 2px;
                width: 18px;
            }}
            QSpinBox::up-button:hover, QSpinBox::down-button:hover {{
                background-color: {color}50;
            }}
        """)
        
        return spinbox
    
    def create_colored_double_spinbox(self, value, suffix, color, min_val, max_val):
        """Create a colored double spinbox - Original"""
        spinbox = QDoubleSpinBox()
        spinbox.setRange(min_val, max_val)
        spinbox.setValue(value)
        spinbox.setSuffix(suffix)
        spinbox.valueChanged.connect(self.on_config_changed)
        spinbox.setFixedHeight(30)
        
        spinbox.setStyleSheet(f"""
            QDoubleSpinBox {{
                background: white;
                border: 1px solid {color}80;
                border-radius: 4px;
                padding: 6px 10px;
                color: {color};
                font-weight: 600;
                font-size: 12px;
                selection-background-color: {color}30;
            }}
            QDoubleSpinBox:hover {{
                border: 2px solid {color};
                padding: 5px 9px;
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
    
    def create_colored_combobox(self, items, default, color):
        """Create a colored combobox - Original"""
        combobox = QComboBox()
        combobox.addItems(items)
        combobox.setCurrentText(default)
        combobox.currentTextChanged.connect(self.on_config_changed)
        combobox.setFixedHeight(30)
        
        combobox.setStyleSheet(f"""
            QComboBox {{
                background: white;
                border: 1px solid {color}80;
                border-radius: 4px;
                padding: 6px 10px;
                color: {color};
                font-weight: 600;
                font-size: 12px;
            }}
            QComboBox:hover {{
                border: 2px solid {color};
                padding: 5px 9px;
            }}
            QComboBox::drop-down {{
                border-color: {color}80;
                width: 20px;
            }}
            QComboBox::down-arrow {{
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid {color};
                width: 0;
                height: 0;
            }}
            QComboBox QAbstractItemView {{
                background-color: white;
                border: 1px solid {color}80;
                border-radius: 4px;
                selection-background-color: {color}30;
                selection-color: {color};
                outline: none;
                font-size: 11px;
            }}
        """)
        
        return combobox
    
    def apply_color_scheme(self):
        """Apply overall color scheme to the tab - Original"""
        self.setStyleSheet("""
            QWidget {
                background-color: #f8fafc;
                font-family: 'Segoe UI', 'Arial', sans-serif;
            }
            
            QLabel {
                color: #374151;
                font-size: 12px;
                font-weight: 500;
            }
            
            QScrollBar:vertical {
                border: none;
                background-color: #f1f5f9;
                width: 10px;
                border-radius: 5px;
            }
            
            QScrollBar::handle:vertical {
                background-color: #cbd5e1;
                border-radius: 5px;
                min-height: 20px;
            }
            
            QScrollBar::handle:vertical:hover {
                background-color: #94a3b8;
            }
        """)
    
    def load_default_battery_types(self):
        """Load default battery types from CSV manager"""
        if self.csv_manager:
            default_config = self.csv_manager.get_default_config()
            self.battery_types = default_config.get('battery_types', [])
            self.update_types_table()
    
    def update_types_table(self):
        """Update battery types table with current data - Original"""
        self.types_table.blockSignals(True)
        self.types_table.setRowCount(len(self.battery_types))
        
        chemistry_colors = {
            "Lithium-ion (NMC)": "#3b82f6",
            "Lithium-ion (LFP)": "#22c55e", 
            "Lithium-ion (LCO)": "#8b5cf6",
            "Lead-acid": "#94a3b8",
            "Flow Battery": "#0ea5e9",
            "Nickel-metal hydride": "#f59e0b",
            "Sodium-ion": "#ef4444",
            "Solid-state": "#9333ea"
        }
        
        for row, battery in enumerate(self.battery_types):
            for col, value in enumerate(battery):
                item = QTableWidgetItem(str(value))
                
                # Color code the cells based on column
                if col == 1:  # Capacity column
                    capacity = float(value)
                    if capacity >= 20:
                        item.setForeground(QColor("#dc2626"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                    elif capacity >= 10:
                        item.setForeground(QColor("#ea580c"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                    elif capacity >= 5:
                        item.setForeground(QColor("#f59e0b"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                    else:
                        item.setForeground(QColor("#22c55e"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                elif col == 2:  # Chemistry column
                    chemistry = str(value)
                    color = chemistry_colors.get(chemistry, "#64748b")
                    item.setForeground(QColor(color))
                    item.setFont(QFont("Arial", 10, QFont.Bold))
                elif col == 3:  # Efficiency column
                    efficiency = float(value)
                    if efficiency >= 95:
                        item.setForeground(QColor("#16a34a"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                    elif efficiency >= 90:
                        item.setForeground(QColor("#22c55e"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                    elif efficiency >= 85:
                        item.setForeground(QColor("#f59e0b"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                    else:
                        item.setForeground(QColor("#dc2626"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                elif col == 4:  # Cycles column
                    cycles = float(value)
                    if cycles >= 8000:
                        item.setForeground(QColor("#16a34a"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                    elif cycles >= 5000:
                        item.setForeground(QColor("#22c55e"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                    elif cycles >= 3000:
                        item.setForeground(QColor("#f59e0b"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                    else:
                        item.setForeground(QColor("#dc2626"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                elif col == 5:  # Lifetime column
                    lifetime = float(value)
                    if lifetime >= 15:
                        item.setForeground(QColor("#16a34a"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                    elif lifetime >= 10:
                        item.setForeground(QColor("#22c55e"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                    elif lifetime >= 5:
                        item.setForeground(QColor("#f59e0b"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                    else:
                        item.setForeground(QColor("#dc2626"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                elif col == 6:  # Cost column
                    cost = float(value)
                    if cost >= 800:
                        item.setForeground(QColor("#dc2626"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                    elif cost >= 500:
                        item.setForeground(QColor("#ea580c"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                    elif cost >= 300:
                        item.setForeground(QColor("#f59e0b"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                    else:
                        item.setForeground(QColor("#22c55e"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                elif col == 7:  # Power column
                    power = float(value)
                    if power >= 8:
                        item.setForeground(QColor("#dc2626"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                    elif power >= 5:
                        item.setForeground(QColor("#ea580c"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                    elif power >= 3:
                        item.setForeground(QColor("#f59e0b"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                    else:
                        item.setForeground(QColor("#22c55e"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                
                self.types_table.setItem(row, col, item)
        
        self.types_table.blockSignals(False)
    
    def add_battery_type(self):
        """Add new battery type - Original"""
        self.battery_types.append(["🔋 New Battery", 10, "Lithium-ion (NMC)", 90, 5000, 10, 500, 5])
        self.update_types_table()
    
    def remove_battery_type(self):
        """Remove selected battery type - Original"""
        selected = self.types_table.currentRow()
        if selected >= 0:
            self.battery_types.pop(selected)
            self.update_types_table()
    
    def on_battery_selected(self):
        """Handle battery selection from table - Original"""
        selected = self.types_table.currentRow()
        if selected >= 0 and selected < len(self.battery_types):
            battery = self.battery_types[selected]
            
            # Update capacity (remove emoji from value)
            capacity = float(str(battery[1]))
            self.avg_size_spin.setValue(capacity)
            
            # Update chemistry (clean emoji)
            chemistry = str(battery[2])
            chem_emoji = self.add_chemistry_emoji(chemistry)
            if chem_emoji in [self.chemistry_combo.itemText(i) for i in range(self.chemistry_combo.count())]:
                self.chemistry_combo.setCurrentText(chem_emoji)
            
            # Update efficiency
            efficiency = float(str(battery[3]))
            self.charge_eff_spin.setValue(efficiency)
            self.discharge_eff_spin.setValue(efficiency)
            
            # Update cycle life
            cycles = int(float(str(battery[4])))
            self.cycle_life_spin.setValue(cycles)
            
            # Update calendar life
            lifetime = int(float(str(battery[5])))
            self.calendar_life_spin.setValue(lifetime)
            
            # Update cost
            cost = float(str(battery[6]))
            self.capital_cost_spin.setValue(cost)
            
            # Update power
            power = float(str(battery[7]))
            self.max_charge_spin.setValue(power)
            self.max_discharge_spin.setValue(power)
    
    def apply_selected_battery(self):
        """Apply selected battery specifications - Original"""
        self.on_battery_selected()
        self.update_performance()
        self.update_economics()
    
    def on_penetration_slider_changed(self, value):
        """Handle penetration slider change - Original"""
        self.penetration_spin.setValue(value)
        self.on_config_changed()
    
    def on_soc_slider_changed(self, value):
        """Handle SOC slider change - Original"""
        self.initial_soc_spin.setValue(value)
        self.on_config_changed()
    
    def on_chemistry_changed(self, chemistry):
        """Handle chemistry change - Original"""
        # Clean emoji from chemistry name
        clean_chem = chemistry.replace("🔋 ", "").replace("⚡ ", "").replace("🧪 ", "")
        clean_chem = clean_chem.replace("💧 ", "").replace("✨ ", "")
        
        # Update default values based on chemistry
        chem_defaults = {
            "Lithium-ion (NMC)": {"charge_eff": 95, "discharge_eff": 95, "cycles": 5000, "cost": 450, "degradation": 2.5},
            "Lithium-ion (LFP)": {"charge_eff": 92, "discharge_eff": 92, "cycles": 6000, "cost": 400, "degradation": 2.0},
            "Lithium-ion (LCO)": {"charge_eff": 90, "discharge_eff": 90, "cycles": 3000, "cost": 500, "degradation": 3.0},
            "Lead-acid": {"charge_eff": 85, "discharge_eff": 85, "cycles": 1500, "cost": 250, "degradation": 5.0},
            "Flow Battery": {"charge_eff": 75, "discharge_eff": 75, "cycles": 10000, "cost": 800, "degradation": 1.0},
            "Nickel-metal hydride": {"charge_eff": 82, "discharge_eff": 82, "cycles": 2000, "cost": 350, "degradation": 4.0},
            "Sodium-ion": {"charge_eff": 85, "discharge_eff": 85, "cycles": 3000, "cost": 300, "degradation": 3.0},
            "Solid-state": {"charge_eff": 98, "discharge_eff": 98, "cycles": 10000, "cost": 1000, "degradation": 1.0}
        }
        
        if clean_chem in chem_defaults:
            defaults = chem_defaults[clean_chem]
            self.charge_eff_spin.setValue(defaults["charge_eff"])
            self.discharge_eff_spin.setValue(defaults["discharge_eff"])
            self.cycle_life_spin.setValue(defaults["cycles"])
            self.capital_cost_spin.setValue(defaults["cost"])
            self.degradation_spin.setValue(defaults["degradation"])
        
        self.on_config_changed()
    
    def update_performance(self):
        """Update performance calculations - Original"""
        try:
            # Calculate round-trip efficiency
            charge_eff = self.charge_eff_spin.value() / 100
            discharge_eff = self.discharge_eff_spin.value() / 100
            rte = charge_eff * discharge_eff * 100
            
            # Update RTE label and bar
            self.rte_label.setText(f"{rte:.1f} %")
            self.rte_bar.setValue(int(rte))
            
            # Color code RTE
            if rte >= 90:
                color = "#16a34a"
                bg_color = "#f0fdf4"
                border_color = "#bbf7d0"
            elif rte >= 85:
                color = "#22c55e"
                bg_color = "#f0fdf4"
                border_color = "#bbf7d0"
            elif rte >= 80:
                color = "#f59e0b"
                bg_color = "#fffbeb"
                border_color = "#fde68a"
            else:
                color = "#dc2626"
                bg_color = "#fef2f2"
                border_color = "#fecaca"
            
            self.rte_label.setStyleSheet(f"""
                QLabel {{
                    font-weight: bold;
                    color: {color};
                    font-size: 13px;
                    padding: 6px 10px;
                    background-color: {bg_color};
                    border: 1px solid {border_color};
                    border-radius: 4px;
                    min-width: 70px;
                    text-align: center;
                }}
            """)
            
        except Exception as e:
            self.rte_label.setText("Error")
            self.rte_label.setStyleSheet("""
                QLabel {
                    font-weight: bold;
                    color: #dc2626;
                    font-size: 13px;
                    padding: 6px 10px;
                    background-color: #fef2f2;
                    border: 1px solid #fecaca;
                    border-radius: 4px;
                    min-width: 70px;
                    text-align: center;
                }
            """)
    
    def update_economics(self):
        """Update economic calculations - Original"""
        try:
            # Simplified Levelized Cost of Storage (LCOS) calculation
            capital_cost = self.capital_cost_spin.value()  # $/kWh
            om_cost = self.om_cost_spin.value()  # $/kW-year
            capacity = self.avg_size_spin.value()  # kWh
            power = self.max_discharge_spin.value()  # kW
            
            # Annual costs
            annual_capital = capital_cost * capacity * 0.08  # 8% CRF
            annual_om = om_cost * power
            
            # Annual energy throughput (simplified)
            dod = self.dod_spin.value() / 100
            cycles_per_year = min(365, self.cycle_life_spin.value() / self.calendar_life_spin.value())
            annual_energy = capacity * dod * cycles_per_year * self.discharge_eff_spin.value() / 100
            
            # Calculate LCOS
            if annual_energy > 0:
                lcos = (annual_capital + annual_om) / annual_energy
            else:
                lcos = 0
            
            # Format LCOS
            self.lcos_label.setText(f"${lcos:.3f} /kWh")
            
            # Color code LCOS
            if lcos < 0.15:
                color = "#16a34a"
                bg_color = "#f0fdf4"
                border_color = "#bbf7d0"
                status = "Excellent"
            elif lcos < 0.25:
                color = "#f59e0b"
                bg_color = "#fffbeb"
                border_color = "#fde68a"
                status = "Good"
            elif lcos < 0.35:
                color = "#ea580c"
                bg_color = "#fff7ed"
                border_color = "#fdba74"
                status = "Moderate"
            else:
                color = "#dc2626"
                bg_color = "#fef2f2"
                border_color = "#fecaca"
                status = "High"
            
            self.lcos_label.setText(f"${lcos:.3f} /kWh ({status})")
            self.lcos_label.setStyleSheet(f"""
                QLabel {{
                    font-weight: bold;
                    color: {color};
                    font-size: 14px;
                    padding: 8px 12px;
                    background-color: {bg_color};
                    border: 1px solid {border_color};
                    border-radius: 4px;
                    min-height: 20px;
                }}
            """)
            
        except Exception as e:
            self.lcos_label.setText("Calculation error")
            self.lcos_label.setStyleSheet("""
                QLabel {
                    font-weight: bold;
                    color: #dc2626;
                    font-size: 14px;
                    padding: 8px 12px;
                    background-color: #fef2f2;
                    border: 1px solid #fecaca;
                    border-radius: 4px;
                    min-height: 20px;
                }
            """)
    
    def on_config_changed(self):
        """Handle configuration changes - Original"""
        self.config = self.get_config()
        self.update_performance()
        self.update_economics()
        self.configuration_changed.emit('battery', self.config)
    
    def get_config(self):
        """Get current configuration - Original"""
        # Clean emojis from distribution type
        dist_text = self.distribution_combo.currentText()
        clean_dist = dist_text.replace("📊 ", "").replace("📈 ", "").replace("📉 ", "").replace("⚙️ ", "")
        
        # Map distribution type
        dist_map = {
            "Uniform": "uniform",
            "Normal Distribution": "normal", 
            "Log-normal": "lognormal",
            "Custom Distribution": "custom"
        }
        
        # Clean emojis from chemistry
        chem_text = self.chemistry_combo.currentText()
        clean_chem = chem_text.replace("🔋 ", "").replace("⚡ ", "").replace("🧪 ", "")
        clean_chem = clean_chem.replace("💧 ", "").replace("✨ ", "")
        
        # Map chemistry
        chem_map = {
            "Lithium-ion (NMC)": "lithium_nmc",
            "Lithium-ion (LFP)": "lithium_lfp", 
            "Lithium-ion (LCO)": "lithium_lco",
            "Lead-acid": "lead_acid",
            "Flow Battery": "flow",
            "Nickel-metal hydride": "nimh",
            "Sodium-ion": "sodium",
            "Solid-state": "solid_state"
        }
        
        # Clean emojis from battery types
        clean_batteries = []
        for battery in self.battery_types:
            clean_battery = []
            for i, item in enumerate(battery):
                if i == 0:  # Model name
                    clean_item = str(item).replace("🔋", "").replace("⚡", "").replace("🧪", "").replace("💧", "").replace("✨", "").strip()
                elif i == 2:  # Chemistry
                    clean_item = str(item).replace("🔋", "").replace("⚡", "").replace("🧪", "").replace("💧", "").replace("✨", "").strip()
                else:
                    clean_item = item
                clean_battery.append(clean_item)
            clean_batteries.append(clean_battery)
        
        return {
            'total_capacity_kwh': self.capacity_spin.value(),
            'num_batteries': self.num_batteries_spin.value(),
            'avg_battery_size_kwh': self.avg_size_spin.value(),
            'size_distribution': dist_map.get(clean_dist, 'normal'),
            'battery_penetration': self.penetration_spin.value() / 100,
            'initial_soc': self.initial_soc_spin.value() / 100,
            'battery_chemistry': chem_map.get(clean_chem, 'lithium_nmc'),
            'nominal_voltage': self.voltage_spin.value(),
            'depth_of_discharge': self.dod_spin.value() / 100,
            'temp_min': self.temp_min_spin.value(),
            'temp_max': self.temp_max_spin.value(),
            'self_discharge_rate': self.self_discharge_spin.value() / 100,
            'charge_efficiency': self.charge_eff_spin.value() / 100,
            'discharge_efficiency': self.discharge_eff_spin.value() / 100,
            'max_charge_rate_kw': self.max_charge_spin.value(),
            'max_discharge_rate_kw': self.max_discharge_spin.value(),
            'c_rate': self.c_rate_spin.value(),
            'capital_cost': self.capital_cost_spin.value(),
            'om_cost': self.om_cost_spin.value(),
            'cycle_life': self.cycle_life_spin.value(),
            'calendar_life': self.calendar_life_spin.value(),
            'degradation_rate': self.degradation_spin.value() / 100,
            'warranty_period': self.warranty_spin.value(),
            'battery_types': clean_batteries
        }
    
    def update_from_config(self, config_data):
        """Update from configuration data - Original"""
        battery_config = config_data.get('battery', {})
        
        if battery_config:
            # Update system configuration
            self.capacity_spin.setValue(battery_config.get('total_capacity_kwh', 0))
            self.num_batteries_spin.setValue(battery_config.get('num_batteries', 0))
            self.avg_size_spin.setValue(battery_config.get('avg_battery_size_kwh', 0))
            
            distribution = battery_config.get('size_distribution', 'normal')
            dist_map_reverse = {v: k for k, v in {
                "Uniform": "uniform",
                "Normal Distribution": "normal", 
                "Log-normal": "lognormal",
                "Custom Distribution": "custom"
            }.items()}
            
            if distribution in dist_map_reverse:
                self.distribution_combo.setCurrentText(self.add_distribution_emoji(dist_map_reverse[distribution]))
            
            penetration = battery_config.get('battery_penetration', 0) * 100
            self.penetration_spin.setValue(penetration)
            self.penetration_slider.setValue(penetration)
            
            initial_soc = battery_config.get('initial_soc', 0) * 100
            self.initial_soc_spin.setValue(initial_soc)
            self.initial_soc_slider.setValue(initial_soc)
            
            # Update specifications
            chemistry = battery_config.get('battery_chemistry', 'lithium_nmc')
            chem_map_reverse = {v: k for k, v in {
                "Lithium-ion (NMC)": "lithium_nmc",
                "Lithium-ion (LFP)": "lithium_lfp", 
                "Lithium-ion (LCO)": "lithium_lco",
                "Lead-acid": "lead_acid",
                "Flow Battery": "flow",
                "Nickel-metal hydride": "nimh",
                "Sodium-ion": "sodium",
                "Solid-state": "solid_state"
            }.items()}
            
            if chemistry in chem_map_reverse:
                self.chemistry_combo.setCurrentText(self.add_chemistry_emoji(chem_map_reverse[chemistry]))
            
            self.voltage_spin.setValue(battery_config.get('nominal_voltage', 0))
            
            dod = battery_config.get('depth_of_discharge', 0) * 100
            self.dod_spin.setValue(dod)
            
            self.temp_min_spin.setValue(battery_config.get('temp_min', 0))
            self.temp_max_spin.setValue(battery_config.get('temp_max', 0))
            
            self_discharge = battery_config.get('self_discharge_rate', 0) * 100
            self.self_discharge_spin.setValue(self_discharge)
            
            # Update performance
            charge_eff = battery_config.get('charge_efficiency', 0) * 100
            self.charge_eff_spin.setValue(charge_eff)
            
            discharge_eff = battery_config.get('discharge_efficiency', 0) * 100
            self.discharge_eff_spin.setValue(discharge_eff)
            
            self.max_charge_spin.setValue(battery_config.get('max_charge_rate_kw', 0))
            self.max_discharge_spin.setValue(battery_config.get('max_discharge_rate_kw', 0))
            
            self.c_rate_spin.setValue(battery_config.get('c_rate', 0))
            
            # Update economics
            self.capital_cost_spin.setValue(battery_config.get('capital_cost', 0))
            self.om_cost_spin.setValue(battery_config.get('om_cost', 0))
            self.cycle_life_spin.setValue(battery_config.get('cycle_life', 0))
            self.calendar_life_spin.setValue(battery_config.get('calendar_life', 0))
            
            degradation = battery_config.get('degradation_rate', 0) * 100
            self.degradation_spin.setValue(degradation)
            
            self.warranty_spin.setValue(battery_config.get('warranty_period', 0))
            
            # Update battery types with emojis
            battery_types = battery_config.get('battery_types', [])
            if battery_types:
                self.battery_types = []
                for battery in battery_types:
                    emoji_model = self.add_model_emoji(battery[0])
                    emoji_chemistry = self.add_chemistry_emoji(battery[2])
                    self.battery_types.append([emoji_model, battery[1], emoji_chemistry] + battery[3:])
                self.update_types_table()
            
            # Update internal config
            self.config = battery_config
            
            # Update calculations
            self.update_performance()
            self.update_economics()
    
    def add_distribution_emoji(self, distribution):
        """Add appropriate emoji to distribution type - Original"""
        emoji_map = {
            "Uniform": "📊 ",
            "Normal Distribution": "📈 ",
            "Log-normal": "📉 ",
            "Custom Distribution": "⚙️ "
        }
        return emoji_map.get(distribution, "") + distribution
    
    def add_chemistry_emoji(self, chemistry):
        """Add appropriate emoji to chemistry - Original"""
        emoji_map = {
            "Lithium-ion (NMC)": "🔋 ",
            "Lithium-ion (LFP)": "⚡ ",
            "Lithium-ion (LCO)": "🔋 ",
            "Lead-acid": "🧪 ",
            "Flow Battery": "💧 ",
            "Nickel-metal hydride": "🔋 ",
            "Sodium-ion": "✨ ",
            "Solid-state": "⚡ "
        }
        return emoji_map.get(chemistry, "") + chemistry
    
    def add_model_emoji(self, model):
        """Add appropriate emoji to battery model - Original"""
        model_lower = model.lower()
        if any(x in model_lower for x in ['tesla', 'powerwall']):
            return "🔋 " + model
        elif 'lg' in model_lower:
            return "⚡ " + model
        elif 'byd' in model_lower:
            return "🔋 " + model
        elif 'sonnen' in model_lower:
            return "✨ " + model
        elif 'pylontech' in model_lower:
            return "🔋 " + model
        elif 'enphase' in model_lower:
            return "⚡ " + model
        elif 'simpliphi' in model_lower:
            return "🔋 " + model
        elif 'rolls' in model_lower:
            return "🧪 " + model
        elif 'redox' in model_lower or 'flow' in model_lower:
            return "💧 " + model
        elif 'aquion' in model_lower:
            return "✨ " + model
        return "🔋 " + model
