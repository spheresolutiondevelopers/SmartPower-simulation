"""
Generator Configuration Tab - Enhanced Multi-Colored UI with CSV Data Integration
"""

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QSpinBox, QDoubleSpinBox, QCheckBox, QComboBox,
                               QGroupBox, QFormLayout, QScrollArea, QFrame,
                               QPushButton, QLineEdit, QTableWidget, QTableWidgetItem,
                               QHeaderView, QSlider, QMessageBox, QHBoxLayout)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QDoubleValidator, QColor
import sys
from pathlib import Path
import traceback

# Add models to path
sys.path.insert(0, str(Path(__file__).parents[3]))
from models.generator_csv import get_generator_model


class GeneratorTab(QWidget):
    """Generator configuration tab with enhanced multi-colored UI and CSV integration"""
    
    configuration_changed = Signal(str, dict)
    save_requested = Signal()
    load_requested = Signal()
    
    def __init__(self, parent=None, data_dir: str = None):
        super().__init__(parent)
        self.config = {}
        self.generator_types = []
        
        # Initialize CSV model
        try:
            self.csv_model = get_generator_model(data_dir)
        except Exception as e:
            print(f"Warning: Could not initialize CSV model: {e}")
            self.csv_model = None
        
        self.setup_ui()
        self.load_csv_data()
        self.apply_enhanced_styling()
    
    def apply_enhanced_styling(self):
        """Apply enhanced multi-colored styling"""
        self.setStyleSheet("""
            /* Base styling */
            QWidget {
                background-color: #f8fafc;
                font-family: 'Segoe UI', Arial, sans-serif;
            }
            
            QGroupBox {
                background-color: white;
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                margin-top: 6px;
                padding-top: 10px;
                font-weight: 600;
                color: #1e293b;
                font-size: 13px;
            }
            
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 8px;
                padding: 3px 10px 3px 10px;
                background-color: #d97706;
                color: white;
                border-radius: 4px;
                font-weight: 600;
                font-size: 12px;
            }
            
            QLabel {
                color: #374151;
                font-size: 12px;
                font-weight: 500;
            }
            
            QDoubleSpinBox, QSpinBox, QLineEdit, QComboBox {
                background-color: white;
                border: 1px solid #cbd5e1;
                border-radius: 4px;
                padding: 5px 8px;
                font-size: 12px;
                min-height: 26px;
                color: #1e293b;
            }
            
            QDoubleSpinBox:hover, QSpinBox:hover, QLineEdit:hover, QComboBox:hover {
                border-color: #f59e0b;
            }
            
            QDoubleSpinBox:focus, QSpinBox:focus, QLineEdit:focus, QComboBox:focus {
                border: 1px solid #d97706;
                border-top-color: #fbbf24;
                border-left-color: #fbbf24;
                border-right-color: #b45309;
                border-bottom-color: #b45309;
                background-color: #fffbeb;
            }
            
            QCheckBox {
                spacing: 6px;
                font-size: 12px;
                font-weight: 500;
                color: #374151;
            }
            
            QCheckBox::indicator {
                width: 16px;
                height: 16px;
                border: 2px solid #cbd5e1;
                border-radius: 3px;
            }
            
            QCheckBox::indicator:checked {
                background-color: #d97706;
                border-color: #d97706;
            }
            
            QPushButton {
                background-color: #d97706;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 6px 12px;
                font-weight: 600;
                font-size: 12px;
                min-height: 28px;
            }
            
            QPushButton:hover {
                background-color: #b45309;
            }
            
            QPushButton:pressed {
                background-color: #92400e;
            }
            
            QTableWidget {
                background-color: white;
                border: 1px solid #e2e8f0;
                border-radius: 6px;
                gridline-color: #e2e8f0;
                alternate-background-color: #f8fafc;
                selection-background-color: #fef3c7;
                selection-color: #92400e;
                font-size: 11px;
            }
            
            QTableWidget::item {
                padding: 5px 8px;
                border-bottom: 1px solid #f1f5f9;
            }
            
            QHeaderView::section {
                background-color: #d97706;
                color: white;
                padding: 6px 8px;
                border: none;
                font-weight: 600;
                font-size: 11px;
            }
            
            QSlider::groove:horizontal {
                background-color: #e2e8f0;
                height: 6px;
                border-radius: 3px;
            }
            
            QSlider::handle:horizontal {
                background-color: #d97706;
                width: 18px;
                height: 18px;
                border-radius: 9px;
                margin: -6px 0;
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
            
            /* Custom color classes */
            .capacity-label {
                color: #d97706;
                font-weight: 600;
                font-size: 13px;
            }
            
            .fuel-label {
                color: #059669;
                font-weight: 600;
                font-size: 13px;
            }
            
            .cost-label {
                color: #dc2626;
                font-weight: 600;
                font-size: 13px;
            }
            
            .efficiency-label {
                color: #3b82f6;
                font-weight: 600;
                font-size: 13px;
            }
            
            .emission-label {
                color: #7c3aed;
                font-weight: 600;
                font-size: 13px;
            }
        """)
    
    def setup_ui(self):
        """Setup the generator tab UI"""
        # Main layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(15)
        
        # Scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(5, 5, 5, 5)
        content_layout.setSpacing(15)
        
        # Generator Configuration - Orange theme
        config_group = self.create_colored_config_group()
        content_layout.addWidget(config_group)
        
        # Fuel Settings - Green theme
        fuel_group = self.create_colored_fuel_group()
        content_layout.addWidget(fuel_group)
        
        # Operational Settings - Blue theme
        operational_group = self.create_colored_operational_group()
        content_layout.addWidget(operational_group)
        
        # Economic Settings - Purple theme
        economic_group = self.create_colored_economic_group()
        content_layout.addWidget(economic_group)
        
        # Generator Types - Multi-colored
        types_group = self.create_colored_types_group()
        content_layout.addWidget(types_group)
        
        # CSV Control Buttons - New section
        csv_group = self.create_csv_control_group()
        content_layout.addWidget(csv_group)
        
        # Spacer
        content_layout.addStretch()
        
        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll)
    
    def create_csv_control_group(self):
        """Create CSV control buttons group"""
        group = QGroupBox("💾 CSV Data Management")
        group.setStyleSheet("""
            QGroupBox {
                background-color: white;
                border: 2px solid #4f46e5;
                border-radius: 8px;
                margin-top: 6px;
                padding-top: 10px;
                font-weight: 600;
                color: #3730a3;
                font-size: 13px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 8px;
                padding: 3px 10px 3px 10px;
                background-color: #4f46e5;
                color: white;
                border-radius: 4px;
                font-weight: 600;
                font-size: 12px;
            }
        """)
        
        layout = QHBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(12, 15, 12, 12)
        
        # Load from CSV button
        load_button = QPushButton("📂 Load from CSV")
        load_button.clicked.connect(self.load_csv_data)
        load_button.setToolTip("Reload data from CSV files")
        load_button.setStyleSheet("""
            QPushButton {
                background-color: #3b82f6;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-weight: 600;
                font-size: 12px;
                min-height: 32px;
            }
            QPushButton:hover {
                background-color: #2563eb;
            }
            QPushButton:pressed {
                background-color: #1d4ed8;
            }
        """)
        
        # Save to CSV button
        save_button = QPushButton("💾 Save to CSV")
        save_button.clicked.connect(self.save_to_csv)
        save_button.setToolTip("Save current configuration to CSV files")
        save_button.setStyleSheet("""
            QPushButton {
                background-color: #10b981;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-weight: 600;
                font-size: 12px;
                min-height: 32px;
            }
            QPushButton:hover {
                background-color: #059669;
            }
            QPushButton:pressed {
                background-color: #047857;
            }
        """)
        
        # Export to JSON button
        export_button = QPushButton("📤 Export to JSON")
        export_button.clicked.connect(self.export_to_json)
        export_button.setToolTip("Export all data to JSON format")
        export_button.setStyleSheet("""
            QPushButton {
                background-color: #f59e0b;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-weight: 600;
                font-size: 12px;
                min-height: 32px;
            }
            QPushButton:hover {
                background-color: #d97706;
            }
            QPushButton:pressed {
                background-color: #b45309;
            }
        """)
        
        # Refresh Data button
        refresh_button = QPushButton("🔄 Refresh Data")
        refresh_button.clicked.connect(self.refresh_data)
        refresh_button.setToolTip("Reload and refresh all data")
        refresh_button.setStyleSheet("""
            QPushButton {
                background-color: #8b5cf6;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-weight: 600;
                font-size: 12px;
                min-height: 32px;
            }
            QPushButton:hover {
                background-color: #7c3aed;
            }
            QPushButton:pressed {
                background-color: #6d28d9;
            }
        """)
        
        layout.addWidget(load_button)
        layout.addWidget(save_button)
        layout.addWidget(export_button)
        layout.addWidget(refresh_button)
        layout.addStretch()
        
        group.setLayout(layout)
        return group
    
    def create_colored_config_group(self):
        """Create generator configuration group with colors"""
        group = QGroupBox("⚡ Generator Configuration")
        layout = QFormLayout()
        layout.setVerticalSpacing(10)
        layout.setHorizontalSpacing(20)
        
        # Number of generators - Orange
        self.num_generators_spin = self.create_colored_spinbox(3, " units", "#d97706", 0, 50)
        layout.addRow("Number of Generators:", self.num_generators_spin)
        
        # Total capacity - Orange
        self.total_capacity_spin = self.create_colored_double_spinbox(500, " kW", "#d97706", 0, 10000)
        self.total_capacity_spin.setDecimals(0)
        layout.addRow("Total Capacity:", self.total_capacity_spin)
        
        # Average generator size - Orange
        self.avg_size_spin = self.create_colored_double_spinbox(166.7, " kW", "#d97706", 10, 5000, 1)
        layout.addRow("Average Generator Size:", self.avg_size_spin)
        
        # Generator type - Orange
        self.type_combo = self.create_colored_combobox([
            "Diesel",
            "Natural Gas",
            "Biogas",
            "Propane",
            "Dual Fuel",
            "Microturbine",
            "Fuel Cell"
        ], "Diesel", "#d97706")
        self.type_combo.currentTextChanged.connect(self.on_type_changed)
        layout.addRow("Generator Type:", self.type_combo)
        
        # Operating mode - Orange
        self.mode_combo = self.create_colored_combobox([
            "Peak Shaving",
            "Base Load",
            "Standby/Backup",
            "Grid Support",
            "Island Mode",
            "Load Following"
        ], "Peak Shaving", "#d97706")
        layout.addRow("Operating Mode:", self.mode_combo)
        
        group.setLayout(layout)
        return group
    
    def create_colored_fuel_group(self):
        """Create fuel settings group with colors"""
        group = QGroupBox("⛽ Fuel Settings")
        layout = QFormLayout()
        layout.setVerticalSpacing(10)
        layout.setHorizontalSpacing(20)
        
        # Fuel type - Green
        self.fuel_combo = self.create_colored_combobox([
            "Diesel",
            "Natural Gas",
            "Propane",
            "Biogas",
            "Hydrogen",
            "Biodiesel",
            "Kerosene"
        ], "Diesel", "#059669")
        self.fuel_combo.currentTextChanged.connect(self.on_fuel_changed)
        layout.addRow("Fuel Type:", self.fuel_combo)
        
        # Fuel consumption rate - Green
        self.consumption_spin = self.create_colored_double_spinbox(0.25, " L/kWh", "#059669", 0.1, 10, 3)
        layout.addRow("Fuel Consumption:", self.consumption_spin)
        
        # Fuel cost - Red
        self.fuel_cost_spin = self.create_colored_double_spinbox(1.2, " $/L", "#dc2626", 0.1, 5, 2)
        self.fuel_cost_spin.setPrefix("$ ")
        layout.addRow("Fuel Cost:", self.fuel_cost_spin)
        
        # Fuel storage capacity - Green
        self.storage_spin = self.create_colored_double_spinbox(5000, " L", "#059669", 100, 100000, 0)
        layout.addRow("Fuel Storage:", self.storage_spin)
        
        # CO2 emissions factor - Purple
        self.co2_spin = self.create_colored_double_spinbox(2.6, " kg CO₂/kWh", "#7c3aed", 0, 5, 2)
        layout.addRow("CO₂ Emissions:", self.co2_spin)
        
        group.setLayout(layout)
        return group
    
    def create_colored_operational_group(self):
        """Create operational settings group with colors"""
        group = QGroupBox("🔄 Operational Settings")
        layout = QFormLayout()
        layout.setVerticalSpacing(10)
        layout.setHorizontalSpacing(20)
        
        # Minimum load - Blue
        min_load_layout = QHBoxLayout()
        self.min_load_spin = self.create_colored_double_spinbox(30, " %", "#3b82f6", 0, 100, 0)
        min_load_layout.addWidget(self.min_load_spin)
        
        self.min_load_slider = QSlider(Qt.Horizontal)
        self.min_load_slider.setRange(0, 100)
        self.min_load_slider.setValue(30)
        self.min_load_slider.valueChanged.connect(self.on_min_load_slider_changed)
        self.min_load_slider.setStyleSheet("""
            QSlider::groove:horizontal {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #60a5fa, stop:1 #3b82f6);
                height: 6px;
                border-radius: 3px;
            }
            QSlider::handle:horizontal {
                background: white;
                border: 2px solid #3b82f6;
                width: 18px;
                height: 18px;
                border-radius: 9px;
                margin: -6px 0;
            }
        """)
        min_load_layout.addWidget(self.min_load_slider)
        layout.addRow("Minimum Load:", min_load_layout)
        
        # Ramp rate - Blue
        self.ramp_spin = self.create_colored_double_spinbox(20, " %/minute", "#3b82f6", 1, 100, 0)
        layout.addRow("Ramp Rate:", self.ramp_spin)
        
        # Startup time - Blue
        self.startup_spin = self.create_colored_double_spinbox(5, " minutes", "#3b82f6", 0, 60, 1)
        layout.addRow("Startup Time:", self.startup_spin)
        
        # Minimum runtime - Blue
        self.min_runtime_spin = self.create_colored_double_spinbox(1, " hours", "#3b82f6", 0, 24, 1)
        layout.addRow("Minimum Runtime:", self.min_runtime_spin)
        
        # Maintenance interval - Blue
        self.maintenance_spin = self.create_colored_spinbox(500, " hours", "#3b82f6", 100, 10000)
        layout.addRow("Maintenance Interval:", self.maintenance_spin)
        
        group.setLayout(layout)
        return group
    
    def create_colored_economic_group(self):
        """Create economic settings group with colors"""
        group = QGroupBox("💰 Economic Settings")
        layout = QFormLayout()
        layout.setVerticalSpacing(10)
        layout.setHorizontalSpacing(20)
        
        # Capital cost - Purple
        self.capital_spin = self.create_colored_double_spinbox(800, " $/kW", "#8b5cf6", 100, 5000, 0)
        self.capital_spin.setPrefix("$ ")
        layout.addRow("Capital Cost:", self.capital_spin)
        
        # O&M cost - Purple
        self.om_spin = self.create_colored_double_spinbox(0.05, " $/kWh", "#8b5cf6", 0.01, 1, 3)
        self.om_spin.setPrefix("$ ")
        layout.addRow("O&M Cost:", self.om_spin)
        
        # Lifetime - Purple
        self.lifetime_spin = self.create_colored_spinbox(15, " years", "#8b5cf6", 1, 50)
        layout.addRow("Lifetime:", self.lifetime_spin)
        
        # Efficiency - Blue
        self.efficiency_spin = self.create_colored_double_spinbox(35, " %", "#3b82f6", 10, 50, 1)
        layout.addRow("Efficiency:", self.efficiency_spin)
        
        # Estimated LCOE - Special colored label
        self.lcoe_label = QLabel("Calculating...")
        self.lcoe_label.setStyleSheet("""
            QLabel {
                color: #d97706;
                font-weight: bold;
                font-size: 14px;
                background-color: #fef3c7;
                padding: 5px 10px;
                border-radius: 4px;
                border: 1px solid #f59e0b;
            }
        """)
        layout.addRow("Estimated LCOE:", self.lcoe_label)
        
        # Update economics button - Orange
        self.update_econ_button = QPushButton("📊 Update Economic Analysis")
        self.update_econ_button.clicked.connect(self.update_economic_analysis)
        self.update_econ_button.setStyleSheet("""
            QPushButton {
                background-color: #d97706;
                color: white;
                font-weight: bold;
                border-radius: 4px;
                padding: 8px 16px;
            }
            QPushButton:hover {
                background-color: #b45309;
            }
        """)
        layout.addRow("", self.update_econ_button)
        
        group.setLayout(layout)
        return group
    
    def create_colored_types_group(self):
        """Create generator types group with colors"""
        group = QGroupBox("📋 Generator Types Database")
        layout = QVBoxLayout()
        
        # Generator types table with colored headers
        self.types_table = QTableWidget()
        self.types_table.setColumnCount(7)
        self.types_table.setHorizontalHeaderLabels([
            "📝 Model", "⚡ Capacity (kW)", "⛽ Fuel", "📈 Efficiency (%)", 
            "💰 Capital ($/kW)", "💼 O&M ($/kWh)", "📅 Lifetime (years)"
        ])
        self.types_table.horizontalHeader().setStretchLastSection(True)
        self.types_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.types_table.setMinimumHeight(150)
        self.types_table.itemSelectionChanged.connect(self.on_generator_selected)
        
        layout.addWidget(self.types_table)
        
        # Colorful buttons for generator management
        button_layout = QHBoxLayout()
        
        add_button = QPushButton("➕ Add Generator Type")
        add_button.clicked.connect(self.add_generator_type)
        add_button.setStyleSheet("""
            QPushButton {
                background-color: #059669;
                color: white;
                font-weight: bold;
                border-radius: 4px;
                padding: 6px 12px;
            }
            QPushButton:hover {
                background-color: #047857;
            }
        """)
        
        remove_button = QPushButton("🗑️ Remove Selected")
        remove_button.clicked.connect(self.remove_generator_type)
        remove_button.setStyleSheet("""
            QPushButton {
                background-color: #dc2626;
                color: white;
                font-weight: bold;
                border-radius: 4px;
                padding: 6px 12px;
            }
            QPushButton:hover {
                background-color: #b91c1c;
            }
        """)
        
        apply_button = QPushButton("📋 Apply Selected")
        apply_button.clicked.connect(self.apply_selected_generator)
        apply_button.setStyleSheet("""
            QPushButton {
                background-color: #3b82f6;
                color: white;
                font-weight: bold;
                border-radius: 4px;
                padding: 6px 12px;
            }
            QPushButton:hover {
                background-color: #2563eb;
            }
        """)
        
        load_default_button = QPushButton("🔄 Load Defaults")
        load_default_button.clicked.connect(self.load_csv_data)
        load_default_button.setStyleSheet("""
            QPushButton {
                background-color: #8b5cf6;
                color: white;
                font-weight: bold;
                border-radius: 4px;
                padding: 6px 12px;
            }
            QPushButton:hover {
                background-color: #7c3aed;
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
        """Create a colored spinbox"""
        spinbox = QSpinBox()
        spinbox.setRange(min_val, max_val)
        spinbox.setValue(value)
        spinbox.setSuffix(suffix)
        spinbox.valueChanged.connect(self.on_config_changed)
        
        spinbox.setStyleSheet(f"""
            QSpinBox {{
                background-color: white;
                border: 1px solid {color};
                border-radius: 4px;
                padding: 5px;
                color: {color};
                font-weight: 600;
            }}
            QSpinBox::up-button, QSpinBox::down-button {{
                background-color: {color}20;
                border: none;
                border-radius: 2px;
                width: 18px;
            }}
            QSpinBox::up-button:hover, QSpinBox::down-button:hover {{
                background-color: {color}40;
            }}
        """)
        
        return spinbox
    
    def create_colored_double_spinbox(self, value, suffix, color, min_val, max_val, decimals=0):
        """Create a colored double spinbox"""
        spinbox = QDoubleSpinBox()
        spinbox.setRange(min_val, max_val)
        spinbox.setValue(value)
        spinbox.setSuffix(suffix)
        spinbox.setDecimals(decimals)
        spinbox.valueChanged.connect(self.on_config_changed)
        
        spinbox.setStyleSheet(f"""
            QDoubleSpinBox {{
                background-color: white;
                border: 1px solid {color};
                border-radius: 4px;
                padding: 5px;
                color: {color};
                font-weight: 600;
            }}
            QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {{
                background-color: {color}20;
                border: none;
                border-radius: 2px;
                width: 18px;
            }}
            QDoubleSpinBox::up-button:hover, QDoubleSpinBox::down-button:hover {{
                background-color: {color}40;
            }}
        """)
        
        return spinbox
    
    def create_colored_combobox(self, items, default, color):
        """Create a colored combobox"""
        combobox = QComboBox()
        combobox.addItems(items)
        combobox.setCurrentText(default)
        combobox.currentTextChanged.connect(self.on_config_changed)
        
        combobox.setStyleSheet(f"""
            QComboBox {{
                background-color: white;
                border: 1px solid {color};
                border-radius: 4px;
                padding: 5px;
                color: {color};
                font-weight: 600;
            }}
            QComboBox::drop-down {{
                border-color: {color};
            }}
            QComboBox::down-arrow {{
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid {color};
                width: 0;
                height: 0;
            }}
        """)
        
        return combobox
    
    def load_csv_data(self):
        """Load data from CSV files"""
        if self.csv_model is None:
            print("CSV model not available, using default values")
            self.set_defaults()
            self.load_generator_types()
            return
        
        try:
            # Load configuration from CSV
            csv_config = self.csv_model.load_configuration()
            
            if csv_config:
                self.config = csv_config
                
                # Update UI with CSV data
                self.num_generators_spin.setValue(int(csv_config.get('num_generators', 3)))
                self.total_capacity_spin.setValue(float(csv_config.get('total_capacity_kw', 500)))
                self.avg_size_spin.setValue(float(csv_config.get('avg_generator_size_kw', 166.7)))
                
                # Set generator type
                gen_type = csv_config.get('generator_type', 'diesel')
                self.set_combo_by_value(self.type_combo, gen_type, self.type_map_reverse())
                
                # Set operating mode
                mode = csv_config.get('operating_mode', 'peak_shaving')
                self.set_combo_by_value(self.mode_combo, mode, self.mode_map_reverse())
                
                # Set fuel type
                fuel = csv_config.get('fuel_type', 'diesel')
                self.set_combo_by_value(self.fuel_combo, fuel, self.fuel_map_reverse())
                
                # Update other fields
                self.consumption_spin.setValue(float(csv_config.get('fuel_consumption', 0.25)))
                self.fuel_cost_spin.setValue(float(csv_config.get('fuel_cost_per_liter', 1.2)))
                self.storage_spin.setValue(float(csv_config.get('fuel_storage_liters', 5000)))
                self.co2_spin.setValue(float(csv_config.get('co2_emissions', 2.6)))
                
                min_load = float(csv_config.get('minimum_load', 0.3)) * 100
                self.min_load_spin.setValue(min_load)
                self.min_load_slider.setValue(min_load)
                
                self.ramp_spin.setValue(float(csv_config.get('ramp_rate', 20)))
                self.startup_spin.setValue(float(csv_config.get('startup_time', 5)))
                self.min_runtime_spin.setValue(float(csv_config.get('minimum_runtime', 1)))
                self.maintenance_spin.setValue(int(csv_config.get('maintenance_interval', 500)))
                
                self.capital_spin.setValue(float(csv_config.get('capital_cost', 800)))
                self.om_spin.setValue(float(csv_config.get('om_cost', 0.05)))
                self.lifetime_spin.setValue(int(csv_config.get('lifetime', 15)))
                
                efficiency = float(csv_config.get('efficiency', 0.35)) * 100
                self.efficiency_spin.setValue(efficiency)
                
                print(f"✅ Loaded configuration from CSV: {len(csv_config)} parameters")
            else:
                print("⚠ No configuration found in CSV, using defaults")
                self.set_defaults()
            
            # Load generator types from CSV
            self.generator_types = self.csv_model.load_generator_types()
            self.update_types_table()
            
            # Update economic analysis
            self.update_economic_analysis()
            
            # Emit configuration changed signal
            self.configuration_changed.emit('generator', self.config)
            
        except Exception as e:
            print(f"❌ Error loading data from CSV: {e}")
            traceback.print_exc()
            self.set_defaults()
            self.load_generator_types()
    
    def set_combo_by_value(self, combo, value, value_map):
        """Set combo box by mapped value"""
        if value in value_map:
            display_text = value_map[value]
            for i in range(combo.count()):
                if combo.itemText(i) == display_text:
                    combo.setCurrentIndex(i)
                    break
    
    def type_map_reverse(self):
        """Reverse type mapping"""
        return {
            "diesel": "Diesel",
            "natural_gas": "Natural Gas",
            "biogas": "Biogas",
            "propane": "Propane",
            "dual_fuel": "Dual Fuel",
            "microturbine": "Microturbine",
            "fuel_cell": "Fuel Cell"
        }
    
    def mode_map_reverse(self):
        """Reverse mode mapping"""
        return {
            "peak_shaving": "Peak Shaving",
            "base_load": "Base Load",
            "standby": "Standby/Backup",
            "grid_support": "Grid Support",
            "island": "Island Mode",
            "load_following": "Load Following"
        }
    
    def fuel_map_reverse(self):
        """Reverse fuel mapping"""
        return {
            "diesel": "Diesel",
            "natural_gas": "Natural Gas",
            "propane": "Propane",
            "biogas": "Biogas",
            "hydrogen": "Hydrogen",
            "biodiesel": "Biodiesel",
            "kerosene": "Kerosene"
        }
    
    def set_defaults(self):
        """Set default values"""
        self.config = {
            'num_generators': 3,
            'total_capacity_kw': 500,
            'avg_generator_size_kw': 166.7,
            'generator_type': 'diesel',
            'operating_mode': 'peak_shaving',
            'fuel_type': 'diesel',
            'fuel_consumption': 0.25,
            'fuel_cost_per_liter': 1.2,
            'fuel_storage_liters': 5000,
            'co2_emissions': 2.6,
            'minimum_load': 0.3,
            'ramp_rate': 20,
            'startup_time': 5,
            'minimum_runtime': 1,
            'maintenance_interval': 500,
            'capital_cost': 800,
            'om_cost': 0.05,
            'lifetime': 15,
            'efficiency': 0.35
        }
    
    def save_to_csv(self):
        """Save current configuration to CSV"""
        if self.csv_model is None:
            QMessageBox.warning(self, "CSV Model Error", "CSV model not initialized")
            return
        
        try:
            # Get current configuration
            current_config = self.get_config()
            
            # Validate configuration
            validation = self.csv_model.validate_configuration(current_config)
            
            if validation['errors']:
                error_msg = "Cannot save configuration due to errors:\n\n"
                error_msg += "\n".join(f"• {error}" for error in validation['errors'])
                QMessageBox.warning(self, "Validation Error", error_msg)
                return
            
            # Save configuration
            config_success = self.csv_model.save_configuration(current_config)
            
            # Save generator types
            types_success = self.csv_model.save_generator_types(self.generator_types)
            
            if config_success and types_success:
                # Show warnings if any
                if validation['warnings']:
                    warning_msg = "Configuration saved with warnings:\n\n"
                    warning_msg += "\n".join(f"⚠ {warning}" for warning in validation['warnings'])
                    QMessageBox.warning(self, "Save Completed with Warnings", warning_msg)
                else:
                    QMessageBox.information(self, "Save Successful", 
                                          f"✅ Configuration saved to CSV files\n\n"
                                          f"📁 Configuration: {self.csv_model.config_csv.name}\n"
                                          f"📊 Generator Types: {self.csv_model.types_csv.name}\n"
                                          f"📈 {len(self.generator_types)} generator types saved")
            else:
                QMessageBox.critical(self, "Save Error", 
                                   "Failed to save configuration to CSV files")
                
        except Exception as e:
            error_details = traceback.format_exc()
            QMessageBox.critical(self, "Save Error", 
                               f"Error saving data to CSV:\n\n{str(e)}\n\n"
                               f"Details:\n{error_details}")
    
    def export_to_json(self):
        """Export data to JSON"""
        if self.csv_model is None:
            QMessageBox.warning(self, "CSV Model Error", "CSV model not initialized")
            return
        
        try:
            success = self.csv_model.export_to_json()
            if success:
                QMessageBox.information(self, "Export Successful", 
                                      "✅ All generator data exported to JSON format")
            else:
                QMessageBox.critical(self, "Export Error", 
                                   "Failed to export data to JSON")
        except Exception as e:
            QMessageBox.critical(self, "Export Error", 
                               f"Error exporting data:\n\n{str(e)}")
    
    def refresh_data(self):
        """Refresh all data from CSV"""
        reply = QMessageBox.question(self, "Refresh Data", 
                                    "This will reload all data from CSV files.\n"
                                    "Any unsaved changes will be lost.\n\n"
                                    "Continue?",
                                    QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            self.load_csv_data()
    
    def load_generator_types(self):
        """Load generator types from CSV"""
        if self.csv_model is None:
            # Use hardcoded defaults if CSV model is not available
            default_generators = [
                ["Cummins C225D5", 200, "Diesel", 34.5, 750, 0.045, 20],
                ["Caterpillar CG170", 170, "Natural Gas", 33.2, 850, 0.038, 25],
                ["Generac QT025", 25, "Diesel", 32.0, 900, 0.055, 15],
                ["Kohler 200REOZ", 200, "Diesel", 35.0, 780, 0.042, 18],
                ["MTU 12V4000", 1160, "Diesel", 38.5, 650, 0.035, 30],
                ["GE Jenbacher J420", 1420, "Natural Gas", 42.3, 1200, 0.030, 25],
                ["Capstone C200", 200, "Natural Gas", 33.0, 1100, 0.025, 20],
                ["Himoinsa HMW-340", 340, "Diesel", 36.0, 720, 0.048, 15],
                ["FG Wilson P125-4", 125, "Diesel", 33.5, 820, 0.050, 15],
                ["Perkins 4016-61TRS1", 1500, "Diesel", 39.0, 680, 0.040, 25]
            ]
            
            self.generator_types = default_generators.copy()
            self.update_types_table()
            return
        
        try:
            self.generator_types = self.csv_model.load_generator_types()
            if not self.generator_types:
                QMessageBox.information(self, "No Data", 
                                       "No generator types found in CSV. Using defaults.")
                # Use hardcoded defaults
                default_generators = [
                    ["Cummins C225D5", 200, "Diesel", 34.5, 750, 0.045, 20],
                    ["Caterpillar CG170", 170, "Natural Gas", 33.2, 850, 0.038, 25],
                    ["Generac QT025", 25, "Diesel", 32.0, 900, 0.055, 15],
                    ["Kohler 200REOZ", 200, "Diesel", 35.0, 780, 0.042, 18],
                    ["MTU 12V4000", 1160, "Diesel", 38.5, 650, 0.035, 30]
                ]
                self.generator_types = default_generators
            
            self.update_types_table()
        except Exception as e:
            QMessageBox.critical(self, "Load Error", 
                               f"Error loading generator types:\n\n{str(e)}")
            self.generator_types = []
            self.update_types_table()
    
    def update_types_table(self):
        """Update generator types table with colored rows"""
        self.types_table.blockSignals(True)
        self.types_table.setRowCount(len(self.generator_types))
        
        # Color mapping for fuel types
        fuel_colors = {
            "Diesel": "#d97706",
            "Natural Gas": "#059669",
            "Biogas": "#10b981",
            "Propane": "#3b82f6",
            "Hydrogen": "#8b5cf6",
            "Biodiesel": "#dc2626",
            "Kerosene": "#f59e0b"
        }
        
        for row, generator in enumerate(self.generator_types):
            for col, value in enumerate(generator):
                item = QTableWidgetItem(str(value))
                
                # Apply colors based on column
                if col == 2:  # Fuel type column
                    fuel_color = fuel_colors.get(str(value), "#64748b")
                    item.setForeground(QColor(fuel_color))
                    item.setFont(QFont("Arial", 10, QFont.Bold))
                elif col == 1:  # Capacity column
                    capacity = float(value) if isinstance(value, (int, float)) else float(str(value))
                    if capacity > 1000:
                        item.setForeground(QColor("#dc2626"))
                    elif capacity > 500:
                        item.setForeground(QColor("#d97706"))
                    else:
                        item.setForeground(QColor("#059669"))
                    item.setFont(QFont("Arial", 10, QFont.Bold))
                elif col == 3:  # Efficiency column
                    efficiency = float(value) if isinstance(value, (int, float)) else float(str(value))
                    if efficiency > 40:
                        item.setForeground(QColor("#059669"))
                    elif efficiency > 35:
                        item.setForeground(QColor("#d97706"))
                    else:
                        item.setForeground(QColor("#dc2626"))
                    item.setFont(QFont("Arial", 10, QFont.Bold))
                elif col in [4, 5]:  # Cost columns
                    cost = float(value) if isinstance(value, (int, float)) else float(str(value))
                    if col == 4:  # Capital cost
                        if cost > 1000:
                            item.setForeground(QColor("#dc2626"))
                        elif cost > 800:
                            item.setForeground(QColor("#d97706"))
                        else:
                            item.setForeground(QColor("#059669"))
                    else:  # O&M cost
                        if cost > 0.05:
                            item.setForeground(QColor("#dc2626"))
                        elif cost > 0.03:
                            item.setForeground(QColor("#d97706"))
                        else:
                            item.setForeground(QColor("#059669"))
                    item.setFont(QFont("Arial", 10, QFont.Bold))
                
                self.types_table.setItem(row, col, item)
        
        self.types_table.blockSignals(False)
    
    def add_generator_type(self):
        """Add new generator type"""
        if self.csv_model is None:
            # Add to local list only
            self.generator_types.append(["New Generator", 100, "Diesel", 35.0, 800, 0.05, 15])
            self.update_types_table()
            QMessageBox.warning(self, "CSV Model Error", 
                              "CSV model not initialized. Added to local list only.")
            return
        
        new_generator = ["New Generator", 100, "Diesel", 35.0, 800, 0.05, 15]
        if self.csv_model.add_generator_type(new_generator):
            self.generator_types.append(new_generator)
            self.update_types_table()
            QMessageBox.information(self, "Success", "Generator type added to CSV")
        else:
            QMessageBox.critical(self, "Error", "Failed to add generator type to CSV")
    
    def remove_generator_type(self):
        """Remove selected generator type"""
        selected = self.types_table.currentRow()
        if selected >= 0:
            if self.csv_model is None:
                # Remove from local list only
                self.generator_types.pop(selected)
                self.update_types_table()
                QMessageBox.warning(self, "CSV Model Error", 
                                  "CSV model not initialized. Removed from local list only.")
                return
            
            reply = QMessageBox.question(self, "Confirm Delete", 
                                        f"Delete generator type: {self.generator_types[selected][0]}?",
                                        QMessageBox.Yes | QMessageBox.No)
            
            if reply == QMessageBox.Yes:
                if self.csv_model.remove_generator_type(selected):
                    self.generator_types.pop(selected)
                    self.update_types_table()
                    QMessageBox.information(self, "Success", "Generator type removed from CSV")
                else:
                    QMessageBox.critical(self, "Error", "Failed to remove generator type from CSV")
        else:
            QMessageBox.warning(self, "No Selection", "Please select a generator type to remove")
    
    def on_generator_selected(self):
        """Handle generator selection from table"""
        selected = self.types_table.currentRow()
        if selected >= 0 and selected < len(self.generator_types):
            generator = self.generator_types[selected]
            
            # Update capacity
            capacity = generator[1]
            self.avg_size_spin.setValue(capacity)
            
            # Update fuel type
            fuel = generator[2]
            if fuel in [self.fuel_combo.itemText(i) for i in range(self.fuel_combo.count())]:
                self.fuel_combo.setCurrentText(fuel)
            
            # Update efficiency
            efficiency = generator[3]
            self.efficiency_spin.setValue(efficiency)
            
            # Update capital cost
            capital = generator[4]
            self.capital_spin.setValue(capital)
            
            # Update O&M cost
            om = generator[5]
            self.om_spin.setValue(om)
            
            # Update lifetime
            lifetime = generator[6]
            self.lifetime_spin.setValue(lifetime)
    
    def apply_selected_generator(self):
        """Apply selected generator specifications"""
        self.on_generator_selected()
        self.update_economic_analysis()
    
    def on_min_load_slider_changed(self, value):
        """Handle minimum load slider change"""
        self.min_load_spin.setValue(value)
        self.on_config_changed()
    
    def on_type_changed(self, gen_type):
        """Handle generator type change"""
        # Update default values based on generator type
        type_defaults = {
            "Diesel": {"fuel": "Diesel", "efficiency": 35, "capital": 800},
            "Natural Gas": {"fuel": "Natural Gas", "efficiency": 40, "capital": 1000},
            "Biogas": {"fuel": "Biogas", "efficiency": 38, "capital": 1200},
            "Propane": {"fuel": "Propane", "efficiency": 33, "capital": 900},
            "Dual Fuel": {"fuel": "Diesel", "efficiency": 36, "capital": 1100},
            "Microturbine": {"fuel": "Natural Gas", "efficiency": 30, "capital": 1500},
            "Fuel Cell": {"fuel": "Hydrogen", "efficiency": 50, "capital": 3000}
        }
        
        if gen_type in type_defaults:
            defaults = type_defaults[gen_type]
            self.fuel_combo.setCurrentText(defaults["fuel"])
            self.efficiency_spin.setValue(defaults["efficiency"])
            self.capital_spin.setValue(defaults["capital"])
        
        self.on_config_changed()
    
    def on_fuel_changed(self, fuel):
        """Handle fuel type change"""
        # Update default values based on fuel type
        fuel_defaults = {
            "Diesel": {"consumption": 0.25, "cost": 1.2, "co2": 2.6},
            "Natural Gas": {"consumption": 0.3, "cost": 0.4, "co2": 1.8},
            "Propane": {"consumption": 0.27, "cost": 0.8, "co2": 2.3},
            "Biogas": {"consumption": 0.35, "cost": 0.3, "co2": 0.1},
            "Hydrogen": {"consumption": 0.02, "cost": 8.0, "co2": 0.0},
            "Biodiesel": {"consumption": 0.26, "cost": 1.4, "co2": 0.5},
            "Kerosene": {"consumption": 0.28, "cost": 1.1, "co2": 2.8}
        }
        
        if fuel in fuel_defaults:
            defaults = fuel_defaults[fuel]
            self.consumption_spin.setValue(defaults["consumption"])
            self.fuel_cost_spin.setValue(defaults["cost"])
            self.co2_spin.setValue(defaults["co2"])
        
        self.on_config_changed()
    
    def update_economic_analysis(self):
        """Update economic analysis with colored result"""
        try:
            # Simplified LCOE calculation
            capital = self.capital_spin.value()
            om = self.om_spin.value()
            fuel_cost = self.fuel_cost_spin.value()
            consumption = self.consumption_spin.value()
            efficiency = self.efficiency_spin.value() / 100
            lifetime = self.lifetime_spin.value()
            
            # Calculate fuel cost per kWh
            fuel_cost_per_kwh = (fuel_cost * consumption) / efficiency
            
            # Simplified LCOE calculation
            discount_rate = 0.08
            capacity_factor = 0.2
            
            # Annual energy production per kW
            annual_energy = 8760 * capacity_factor  # kWh/kW-year
            
            # Capital recovery factor
            crf = discount_rate / (1 - (1 + discount_rate) ** -lifetime)
            
            # LCOE components
            capital_cost = (capital * crf) / annual_energy
            om_cost = om
            total_fuel_cost = fuel_cost_per_kwh
            
            lcoe = capital_cost + om_cost + total_fuel_cost
            
            # Color code based on LCOE value
            if lcoe < 0.15:
                color = "#059669"
                status = "Excellent"
            elif lcoe < 0.25:
                color = "#d97706"
                status = "Good"
            else:
                color = "#dc2626"
                status = "High"
            
            self.lcoe_label.setText(f"${lcoe:.3f} /kWh ({status})")
            self.lcoe_label.setStyleSheet(f"""
                QLabel {{
                    color: {color};
                    font-weight: bold;
                    font-size: 14px;
                    background-color: {color}20;
                    padding: 5px 10px;
                    border-radius: 4px;
                    border: 1px solid {color};
                }}
            """)
            
        except:
            self.lcoe_label.setText("Calculation error")
            self.lcoe_label.setStyleSheet("""
                QLabel {
                    color: #dc2626;
                    font-weight: bold;
                    font-size: 14px;
                    background-color: #fee2e2;
                    padding: 5px 10px;
                    border-radius: 4px;
                    border: 1px solid #ef4444;
                }
            """)
    
    def on_config_changed(self):
        """Handle configuration changes"""
        self.config = self.get_config()
        self.update_economic_analysis()
        self.configuration_changed.emit('generator', self.config)
    
    def get_config(self):
        """Get current configuration"""
        # Map generator type
        type_map = {
            "Diesel": "diesel",
            "Natural Gas": "natural_gas",
            "Biogas": "biogas",
            "Propane": "propane",
            "Dual Fuel": "dual_fuel",
            "Microturbine": "microturbine",
            "Fuel Cell": "fuel_cell"
        }
        
        # Map operating mode
        mode_map = {
            "Peak Shaving": "peak_shaving",
            "Base Load": "base_load",
            "Standby/Backup": "standby",
            "Grid Support": "grid_support",
            "Island Mode": "island",
            "Load Following": "load_following"
        }
        
        # Map fuel type
        fuel_map = {
            "Diesel": "diesel",
            "Natural Gas": "natural_gas",
            "Propane": "propane",
            "Biogas": "biogas",
            "Hydrogen": "hydrogen",
            "Biodiesel": "biodiesel",
            "Kerosene": "kerosene"
        }
        
        return {
            'num_generators': self.num_generators_spin.value(),
            'total_capacity_kw': self.total_capacity_spin.value(),
            'avg_generator_size_kw': self.avg_size_spin.value(),
            'generator_type': type_map.get(self.type_combo.currentText(), 'diesel'),
            'operating_mode': mode_map.get(self.mode_combo.currentText(), 'peak_shaving'),
            'fuel_type': fuel_map.get(self.fuel_combo.currentText(), 'diesel'),
            'fuel_consumption': self.consumption_spin.value(),
            'fuel_cost_per_liter': self.fuel_cost_spin.value(),
            'fuel_storage_liters': self.storage_spin.value(),
            'co2_emissions': self.co2_spin.value(),
            'minimum_load': self.min_load_spin.value() / 100,
            'ramp_rate': self.ramp_spin.value(),
            'startup_time': self.startup_spin.value(),
            'minimum_runtime': self.min_runtime_spin.value(),
            'maintenance_interval': self.maintenance_spin.value(),
            'capital_cost': self.capital_spin.value(),
            'om_cost': self.om_spin.value(),
            'lifetime': self.lifetime_spin.value(),
            'efficiency': self.efficiency_spin.value() / 100,
            'generator_types': self.generator_types
        }
    
    def update_from_config(self, config_data):
        """Update from configuration data"""
        generator_config = config_data.get('generator', {})
        
        if generator_config:
            # Update generator configuration
            self.num_generators_spin.setValue(generator_config.get('num_generators', 3))
            self.total_capacity_spin.setValue(generator_config.get('total_capacity_kw', 500))
            self.avg_size_spin.setValue(generator_config.get('avg_generator_size_kw', 166.7))
            
            gen_type = generator_config.get('generator_type', 'diesel')
            type_map_reverse = {v: k for k, v in {
                "Diesel": "diesel",
                "Natural Gas": "natural_gas",
                "Biogas": "biogas",
                "Propane": "propane",
                "Dual Fuel": "dual_fuel",
                "Microturbine": "microturbine",
                "Fuel Cell": "fuel_cell"
            }.items()}
            
            if gen_type in type_map_reverse:
                self.type_combo.setCurrentText(type_map_reverse[gen_type])
            
            mode = generator_config.get('operating_mode', 'peak_shaving')
            mode_map_reverse = {v: k for k, v in {
                "Peak Shaving": "peak_shaving",
                "Base Load": "base_load",
                "Standby/Backup": "standby",
                "Grid Support": "grid_support",
                "Island Mode": "island",
                "Load Following": "load_following"
            }.items()}
            
            if mode in mode_map_reverse:
                self.mode_combo.setCurrentText(mode_map_reverse[mode])
            
            # Update fuel settings
            fuel = generator_config.get('fuel_type', 'diesel')
            fuel_map_reverse = {v: k for k, v in {
                "Diesel": "diesel",
                "Natural Gas": "natural_gas",
                "Propane": "propane",
                "Biogas": "biogas",
                "Hydrogen": "hydrogen",
                "Biodiesel": "biodiesel",
                "Kerosene": "kerosene"
            }.items()}
            
            if fuel in fuel_map_reverse:
                self.fuel_combo.setCurrentText(fuel_map_reverse[fuel])
            
            self.consumption_spin.setValue(generator_config.get('fuel_consumption', 0.25))
            self.fuel_cost_spin.setValue(generator_config.get('fuel_cost_per_liter', 1.2))
            self.storage_spin.setValue(generator_config.get('fuel_storage_liters', 5000))
            self.co2_spin.setValue(generator_config.get('co2_emissions', 2.6))
            
            # Update operational settings
            min_load = generator_config.get('minimum_load', 0.3) * 100
            self.min_load_spin.setValue(min_load)
            self.min_load_slider.setValue(min_load)
            
            self.ramp_spin.setValue(generator_config.get('ramp_rate', 20))
            self.startup_spin.setValue(generator_config.get('startup_time', 5))
            self.min_runtime_spin.setValue(generator_config.get('minimum_runtime', 1))
            self.maintenance_spin.setValue(generator_config.get('maintenance_interval', 500))
            
            # Update economic settings
            self.capital_spin.setValue(generator_config.get('capital_cost', 800))
            self.om_spin.setValue(generator_config.get('om_cost', 0.05))
            self.lifetime_spin.setValue(generator_config.get('lifetime', 15))
            
            efficiency = generator_config.get('efficiency', 0.35) * 100
            self.efficiency_spin.setValue(efficiency)
            
            # Update generator types
            generator_types = generator_config.get('generator_types', [])
            if generator_types:
                self.generator_types = generator_types
                self.update_types_table()
            
            # Update internal config
            self.config = generator_config
            
            # Update economic analysis
            self.update_economic_analysis()