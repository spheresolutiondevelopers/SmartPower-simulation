# file name: src/ui/tabs/configuration/house_tab.py
"""
House Configuration Tab - Enhanced with Color Scheme and CSV Integration
"""

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QSpinBox, QDoubleSpinBox, QCheckBox, QComboBox,
                               QGroupBox, QFormLayout, QScrollArea, QFrame,
                               QTableWidget, QTableWidgetItem, QHeaderView,
                               QPushButton, QLineEdit, QMessageBox)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QDoubleValidator, QColor
import sys
import os

# Add the models directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', 'models'))

from src.models.house_csv import get_house_csv_model, initialize_house_csv_system

class HouseTab(QWidget):
    """House configuration tab with enhanced color scheme and CSV integration"""
    
    configuration_changed = Signal(str, dict)
    save_requested = Signal()
    load_requested = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Initialize CSV model
        self.csv_model = initialize_house_csv_system()
        
        # Load initial data from CSV
        self.config = self.csv_model.get_full_config_for_ui()
        self.appliances = self.csv_model.get_appliances()
        
        self.setup_ui()
        self.load_from_csv()
        self.apply_color_scheme()
    
    def setup_ui(self):
        """Setup the house tab UI"""
        # Main layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(15)
        
        # Scroll area with gradient background
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("""
            QScrollArea {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #fef3c7, stop:1 #fefce8);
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
        
        # Household Characteristics - Orange theme
        household_group = self.create_colored_household_group()
        content_layout.addWidget(household_group)
        
        # Load Settings - Blue theme
        load_group = self.create_colored_load_group()
        content_layout.addWidget(load_group)
        
        # Appliances Management - Purple theme
        appliances_group = self.create_colored_appliances_group()
        content_layout.addWidget(appliances_group)
        
        # Electric Vehicles - Green theme
        ev_group = self.create_colored_ev_group()
        content_layout.addWidget(ev_group)
        
        # CSV Control Panel - Gray theme
        control_group = self.create_csv_control_group()
        content_layout.addWidget(control_group)
        
        # Spacer
        content_layout.addStretch()
        
        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll)
    
    def create_colored_household_group(self):
        """Create household characteristics group with orange theme"""
        group = QGroupBox("🏠 Household Characteristics")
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
        
        # Average occupants - Orange
        self.occupants_spin = self.create_colored_double_spinbox(2.5, "", "#f97316", 1, 10)
        self.occupants_spin.setDecimals(1)
        self.occupants_spin.setSingleStep(0.5)
        layout.addRow("Average Occupants:", self.occupants_spin)
        
        # Average floor area - Orange
        self.area_spin = self.create_colored_spinbox(120, " m²", "#f97316", 50, 500)
        layout.addRow("Average Floor Area:", self.area_spin)
        
        # House types distribution - Orange combo
        self.type_combo = self.create_colored_combobox(
            ["Uniform", "Mixed", "Custom"],
            "Uniform", "#f97316"
        )
        layout.addRow("House Types:", self.type_combo)
        
        # Occupancy patterns - Orange combo
        self.occupancy_combo = self.create_colored_combobox(
            ["Standard", "Working", "Retired", "Mixed"],
            "Standard", "#f97316"
        )
        layout.addRow("Occupancy Pattern:", self.occupancy_combo)
        
        group.setLayout(layout)
        return group
    
    def create_colored_load_group(self):
        """Create load settings group with blue theme"""
        group = QGroupBox("⚡ Load Settings")
        group.setStyleSheet("""
            QGroupBox {
                background: white;
                border: 1px solid #bae6fd;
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
                padding: 4px 12px 4px 12px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #0ea5e9, stop:1 #0284c7);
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
        
        # Base load mean - Blue
        self.base_load_mean_spin = self.create_colored_double_spinbox(0.5, " kW", "#0ea5e9", 0.1, 2.0)
        self.base_load_mean_spin.setDecimals(2)
        self.base_load_mean_spin.setSingleStep(0.1)
        layout.addRow("Base Load Mean:", self.base_load_mean_spin)
        
        # Base load std - Blue
        self.base_load_std_spin = self.create_colored_double_spinbox(0.1, " kW", "#0ea5e9", 0.01, 0.5)
        self.base_load_std_spin.setDecimals(2)
        self.base_load_std_spin.setSingleStep(0.01)
        layout.addRow("Base Load Std Dev:", self.base_load_std_spin)
        
        # HVAC penetration - Blue
        self.hvac_spin = self.create_colored_double_spinbox(80, " %", "#0ea5e9", 0, 100)
        self.hvac_spin.setDecimals(0)
        layout.addRow("HVAC Penetration:", self.hvac_spin)
        
        # Temperature sensitivity - Blue
        self.temp_sensitivity_spin = self.create_colored_double_spinbox(0.3, "", "#0ea5e9", 0, 1)
        self.temp_sensitivity_spin.setDecimals(2)
        self.temp_sensitivity_spin.setSingleStep(0.05)
        layout.addRow("Temperature Sensitivity:", self.temp_sensitivity_spin)
        
        group.setLayout(layout)
        return group
    
    def create_colored_appliances_group(self):
        """Create appliances management group with purple theme"""
        group = QGroupBox("🔌 Appliances Management")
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
        
        layout = QVBoxLayout()
        layout.setContentsMargins(12, 15, 12, 12)
        layout.setSpacing(10)
        
        # Appliances table with enhanced styling
        self.appliances_table = QTableWidget()
        self.appliances_table.setColumnCount(5)
        self.appliances_table.setHorizontalHeaderLabels([
            "📺 Appliance", "⚡ Power (kW)", "⏱️ Duration (hrs)", 
            "🕒 Start Hour", "🎯 Probability (%)"
        ])
        self.appliances_table.horizontalHeader().setStretchLastSection(True)
        self.appliances_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.appliances_table.setMinimumHeight(200)
        self.appliances_table.itemChanged.connect(self.on_appliance_changed)
        
        # Style the table
        self.appliances_table.setStyleSheet("""
            QTableWidget {
                background: white;
                border: 1px solid #e9d5ff;
                border-radius: 6px;
                gridline-color: #f3e8ff;
                alternate-background-color: #faf5ff;
                selection-background-color: #f3e8ff;
                selection-color: #7e22ce;
                font-size: 11px;
            }
            QTableWidget::item {
                padding: 6px 8px;
                border-bottom: 1px solid #f3e8ff;
            }
            QTableWidget::item:selected {
                background-color: #f3e8ff;
                color: #7e22ce;
                font-weight: 600;
            }
            QHeaderView::section {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #a855f7, stop:1 #9333ea);
                color: white;
                padding: 8px 8px;
                border: none;
                font-weight: 600;
                font-size: 11px;
            }
            QTableWidget QScrollBar:vertical {
                background-color: #faf5ff;
                width: 8px;
                border-radius: 4px;
            }
            QTableWidget QScrollBar::handle:vertical {
                background-color: #d8b4fe;
                border-radius: 4px;
                min-height: 20px;
            }
        """)
        
        layout.addWidget(self.appliances_table)
        
        # Colorful buttons for appliance management
        button_layout = QHBoxLayout()
        button_layout.setSpacing(8)
        
        # Add button - Green
        add_button = QPushButton("➕ Add Appliance")
        add_button.clicked.connect(self.add_appliance)
        add_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #10b981, stop:1 #059669);
                color: white;
                font-weight: 600;
                font-size: 11px;
                border-radius: 4px;
                border: none;
                padding: 6px 12px;
                min-height: 28px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #34d399, stop:1 #10b981);
            }
            QPushButton:pressed {
                background: #059669;
            }
        """)
        
        # Remove button - Red
        remove_button = QPushButton("🗑️ Remove Selected")
        remove_button.clicked.connect(self.remove_appliance)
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
                min-height: 28px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #f87171, stop:1 #ef4444);
            }
            QPushButton:pressed {
                background: #dc2626;
            }
        """)
        
        # Load from CSV button - Blue
        load_csv_button = QPushButton("📂 Load from CSV")
        load_csv_button.clicked.connect(self.load_from_csv)
        load_csv_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #3b82f6, stop:1 #2563eb);
                color: white;
                font-weight: 600;
                font-size: 11px;
                border-radius: 4px;
                border: none;
                padding: 6px 12px;
                min-height: 28px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #60a5fa, stop:1 #3b82f6);
            }
            QPushButton:pressed {
                background: #2563eb;
            }
        """)
        
        # Save to CSV button - Orange
        save_csv_button = QPushButton("💾 Save to CSV")
        save_csv_button.clicked.connect(self.save_to_csv)
        save_csv_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #f97316, stop:1 #ea580c);
                color: white;
                font-weight: 600;
                font-size: 11px;
                border-radius: 4px;
                border: none;
                padding: 6px 12px;
                min-height: 28px;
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
        button_layout.addWidget(load_csv_button)
        button_layout.addWidget(save_csv_button)
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        group.setLayout(layout)
        return group
    
    def create_colored_ev_group(self):
        """Create electric vehicles group with green theme"""
        group = QGroupBox("🚗 Electric Vehicles")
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
        
        # EV penetration - Green
        self.ev_penetration_spin = self.create_colored_double_spinbox(30, " %", "#22c55e", 0, 100)
        self.ev_penetration_spin.setDecimals(0)
        layout.addRow("EV Penetration:", self.ev_penetration_spin)
        
        # Average battery capacity - Green
        self.ev_capacity_spin = self.create_colored_spinbox(40, " kWh", "#22c55e", 20, 100)
        layout.addRow("Avg Battery Capacity:", self.ev_capacity_spin)
        
        # Charging power - Green
        self.charging_power_spin = self.create_colored_double_spinbox(7, " kW", "#22c55e", 3, 22)
        self.charging_power_spin.setDecimals(1)
        self.charging_power_spin.setSingleStep(0.5)
        layout.addRow("Charging Power:", self.charging_power_spin)
        
        # Charging hours - Green input
        self.charging_hours_edit = QLineEdit("18-24, 0-6")
        self.charging_hours_edit.setPlaceholderText("e.g., 18-24, 0-6")
        self.charging_hours_edit.textChanged.connect(self.on_config_changed)
        self.charging_hours_edit.setStyleSheet("""
            QLineEdit {
                background: white;
                border: 1px solid #86efac;
                border-radius: 4px;
                padding: 6px 10px;
                color: #166534;
                font-weight: 600;
                font-size: 12px;
                selection-background-color: #bbf7d0;
            }
            QLineEdit:hover {
                border: 2px solid #4ade80;
                padding: 5px 9px;
            }
            QLineEdit:focus {
                border: 2px solid #22c55e;
                padding: 5px 9px;
                background-color: #f0fdf4;
            }
            QLineEdit::placeholder {
                color: #9ca3af;
                font-weight: normal;
            }
        """)
        self.charging_hours_edit.setFixedHeight(30)
        layout.addRow("Charging Hours:", self.charging_hours_edit)
        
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
    
    def create_colored_spinbox(self, value, suffix, color, min_val, max_val):
        """Create a colored spinbox"""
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
        """Create a colored double spinbox"""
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
        """Create a colored combobox"""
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
            }}
        """)
        
        return combobox
    
    def apply_color_scheme(self):
        """Apply overall color scheme to the tab"""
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
    
    def load_from_csv(self):
        """Load configuration from CSV files"""
        try:
            # Reload data from CSV
            self.config = self.csv_model.get_full_config_for_ui()
            self.appliances = self.csv_model.get_appliances()
            
            # Update UI with loaded data
            self.update_ui_from_config()
            
            # Update appliances table
            self.update_appliances_table()
            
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
            
            print(f"✅ Loaded configuration from CSV: {len(self.config)} parameters, {len(self.appliances)} appliances")
            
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
                                  "Configuration saved to CSV files successfully!")
            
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
        
        # Update household characteristics
        self.occupants_spin.setValue(self.config.get('avg_occupants', 2.5))
        self.area_spin.setValue(self.config.get('avg_floor_area', 120))
        
        house_types = self.config.get('house_types', 'uniform')
        if house_types.lower() == 'uniform':
            self.type_combo.setCurrentText("Uniform")
        elif house_types.lower() == 'mixed':
            self.type_combo.setCurrentText("Mixed")
        elif house_types.lower() == 'custom':
            self.type_combo.setCurrentText("Custom")
        
        occupancy = self.config.get('occupancy_pattern', 'standard')
        if occupancy.lower() == 'standard':
            self.occupancy_combo.setCurrentText("Standard")
        elif occupancy.lower() == 'working':
            self.occupancy_combo.setCurrentText("Working")
        elif occupancy.lower() == 'retired':
            self.occupancy_combo.setCurrentText("Retired")
        elif occupancy.lower() == 'mixed':
            self.occupancy_combo.setCurrentText("Mixed")
        
        # Update load settings
        self.base_load_mean_spin.setValue(self.config.get('base_load_mean', 0.5))
        self.base_load_std_spin.setValue(self.config.get('base_load_std', 0.1))
        self.hvac_spin.setValue(self.config.get('hvac_penetration', 80))
        self.temp_sensitivity_spin.setValue(self.config.get('temp_sensitivity', 0.3))
        
        # Update EV settings
        self.ev_penetration_spin.setValue(self.config.get('ev_penetration', 30))
        self.ev_capacity_spin.setValue(self.config.get('ev_battery_capacity', 40))
        self.charging_power_spin.setValue(self.config.get('ev_charging_power', 7.0))
        self.charging_hours_edit.setText(self.config.get('ev_charging_hours', '18-24, 0-6'))
    
    def update_appliances_table(self):
        """Update appliances table with current data"""
        self.appliances_table.blockSignals(True)
        self.appliances_table.setRowCount(len(self.appliances))
        
        for row, appliance in enumerate(self.appliances):
            for col, value in enumerate(appliance):
                item = QTableWidgetItem(str(value))
                
                # Color code the cells based on column
                if col == 1:  # Power column
                    power = float(value)
                    if power >= 2.0:
                        item.setForeground(QColor("#ef4444"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                    elif power >= 1.0:
                        item.setForeground(QColor("#f97316"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                    else:
                        item.setForeground(QColor("#22c55e"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                elif col == 4:  # Probability column
                    prob = float(value)
                    if prob >= 80:
                        item.setForeground(QColor("#ef4444"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                    elif prob >= 50:
                        item.setForeground(QColor("#f97316"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                    else:
                        item.setForeground(QColor("#22c55e"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                elif col == 2:  # Duration column
                    duration = float(value)
                    if duration >= 10:
                        item.setForeground(QColor("#ef4444"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                    elif duration >= 5:
                        item.setForeground(QColor("#f97316"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                    else:
                        item.setForeground(QColor("#22c55e"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                
                self.appliances_table.setItem(row, col, item)
        
        self.appliances_table.blockSignals(False)
        self.on_config_changed()
    
    def add_appliance(self):
        """Add new appliance"""
        self.appliances.append(["New Appliance", 0.5, 1, 12, 50])
        self.update_appliances_table()
        self.on_config_changed()
    
    def remove_appliance(self):
        """Remove selected appliance"""
        selected = self.appliances_table.currentRow()
        if selected >= 0:
            self.appliances.pop(selected)
            self.update_appliances_table()
            self.on_config_changed()
    
    def on_appliance_changed(self, item):
        """Handle appliance table changes"""
        row = item.row()
        col = item.column()
        
        if 0 <= row < len(self.appliances):
            try:
                if col in [1, 2, 4]:  # Power, Duration, Probability
                    value = float(item.text())
                elif col == 3:  # Start hour
                    value = int(item.text())
                else:
                    value = item.text()
                
                self.appliances[row][col] = value
                self.on_config_changed()
            except:
                pass
    
    def on_config_changed(self):
        """Handle configuration changes"""
        self.config = self.get_config()
        self.configuration_changed.emit('house', self.config)
    
    def get_config(self):
        """Get current configuration from UI"""
        # Convert appliances to proper format
        appliance_configs = []
        for appliance in self.appliances:
            if len(appliance) >= 5:
                appliance_configs.append({
                    'name': appliance[0],
                    'power_kw': float(appliance[1]),
                    'duration_hours': float(appliance[2]),
                    'start_hour': int(appliance[3]),
                    'probability': float(appliance[4]) / 100.0
                })
        
        return {
            'avg_occupants': self.occupants_spin.value(),
            'avg_floor_area': self.area_spin.value(),
            'house_types': self.type_combo.currentText().lower(),
            'occupancy_pattern': self.occupancy_combo.currentText().lower(),
            'base_load_mean': self.base_load_mean_spin.value(),
            'base_load_std': self.base_load_std_spin.value(),
            'hvac_penetration': self.hvac_spin.value() / 100.0,
            'temp_sensitivity': self.temp_sensitivity_spin.value(),
            'ev_penetration': self.ev_penetration_spin.value() / 100.0,
            'ev_battery_capacity': self.ev_capacity_spin.value(),
            'ev_charging_power': self.charging_power_spin.value(),
            'ev_charging_hours': self.charging_hours_edit.text(),
            'appliances': appliance_configs
        }
    
    def update_from_config(self, config_data):
        """Update from configuration data (for external updates)"""
        house_config = config_data.get('house', {})
        
        if house_config:
            # Update household characteristics
            self.occupants_spin.setValue(house_config.get('avg_occupants', 2.5))
            self.area_spin.setValue(house_config.get('avg_floor_area', 120))
            
            house_types = house_config.get('house_types', 'uniform')
            if house_types == 'uniform':
                self.type_combo.setCurrentText("Uniform")
            elif house_types == 'mixed':
                self.type_combo.setCurrentText("Mixed")
            elif house_types == 'custom':
                self.type_combo.setCurrentText("Custom")
            
            occupancy = house_config.get('occupancy_pattern', 'standard')
            if occupancy == 'standard':
                self.occupancy_combo.setCurrentText("Standard")
            elif occupancy == 'working':
                self.occupancy_combo.setCurrentText("Working")
            elif occupancy == 'retired':
                self.occupancy_combo.setCurrentText("Retired")
            elif occupancy == 'mixed':
                self.occupancy_combo.setCurrentText("Mixed")
            
            # Update load settings
            self.base_load_mean_spin.setValue(house_config.get('base_load_mean', 0.5))
            self.base_load_std_spin.setValue(house_config.get('base_load_std', 0.1))
            self.hvac_spin.setValue(house_config.get('hvac_penetration', 0.8) * 100)
            self.temp_sensitivity_spin.setValue(house_config.get('temp_sensitivity', 0.3))
            
            # Update EV settings
            self.ev_penetration_spin.setValue(house_config.get('ev_penetration', 0.3) * 100)
            self.ev_capacity_spin.setValue(house_config.get('ev_battery_capacity', 40))
            self.charging_power_spin.setValue(house_config.get('ev_charging_power', 7.0))
            self.charging_hours_edit.setText(house_config.get('ev_charging_hours', '18-24, 0-6'))
            
            # Update appliances
            appliances = house_config.get('appliances', [])
            if appliances:
                self.appliances = []
                for appliance in appliances:
                    self.appliances.append([
                        appliance.get('name', 'Unknown'),
                        appliance.get('power_kw', 0.5),
                        appliance.get('duration_hours', 1),
                        appliance.get('start_hour', 12),
                        appliance.get('probability', 0.5) * 100
                    ])
                self.update_appliances_table()
            
            # Update internal config
            self.config = house_config
    
    def reset_to_defaults(self):
        """Reset configuration to defaults"""
        reply = QMessageBox.question(
            self, 
            "Reset to Defaults",
            "Are you sure you want to reset all house configuration to defaults?\n"
            "This will overwrite all current settings.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                # Reset CSV files
                self.csv_model.initialize_config_file()
                self.csv_model.initialize_appliances_file()
                
                # Reload defaults
                self.load_from_csv()
                
                QMessageBox.information(
                    self,
                    "Reset Complete",
                    "House configuration has been reset to defaults."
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
                    f"Configuration exported to:\n{export_path}"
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
                    f"Configuration backup created:\n{backup_path}"
                )
        except Exception as e:
            QMessageBox.critical(
                self,
                "Backup Error",
                f"Failed to create backup:\n{str(e)}"
            )