"""
Weather Configuration Tab - Enhanced with Business Logic Integration
All default data and fallback logic moved to weather_csv.py
"""

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QSpinBox, QDoubleSpinBox, QCheckBox, QComboBox,
                               QGroupBox, QFormLayout, QScrollArea, QFrame,
                               QPushButton, QLineEdit, QTextEdit, QRadioButton,
                               QButtonGroup, QProgressBar, QFileDialog, QMessageBox)
from PySide6.QtCore import Qt, Signal, QThread, QTimer
from PySide6.QtGui import QFont, QDoubleValidator, QColor
import sys
from pathlib import Path
import json

# Import business logic
from src.models.weather_csv import get_weather_csv_manager, WeatherDataSource
from src.models.location_csv import get_location_csv_manager


class WeatherTab(QWidget):
    """Weather configuration tab with business logic integration"""
    
    configuration_changed = Signal(str, dict)
    save_requested = Signal()
    load_requested = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
    
        # Initialize managers
        self.weather_manager = get_weather_csv_manager()
        self.location_manager = get_location_csv_manager()
    
        # Load configuration
        self.config = self.weather_manager.load_weather_config()
        self.weather_api_connected = False
        self.test_thread = None
    
        # Initialize CSV files if they don't exist
        self.weather_manager.initialize_all_csvs()
    
        # Add a flag to block signals during initialization
        self._initializing = True
    
        self.setup_ui()
        self.apply_color_scheme()
    
        # Load configuration into UI
        self.update_from_config(self.config)
    
        # Done with initialization, now allow signals
        self._initializing = False
    
        # Don't test connection immediately - let UI load first
        QTimer.singleShot(1000, self.test_weather_connection)
    
    def setup_ui(self):
        """Setup the weather tab UI"""
        # Main layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(15)
        
        # Scroll area with sky gradient background
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("""
            QScrollArea {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #e0f2fe, stop:0.5 #f0f9ff, stop:1 #dbeafe);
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
        
        # Data Source - Sky Blue theme
        source_group = self.create_colored_source_group()
        content_layout.addWidget(source_group)
        
        # Location Settings - Earth Brown theme
        location_group = self.create_colored_location_group()
        content_layout.addWidget(location_group)
        
        # API Settings - Tech Blue theme
        api_group = self.create_colored_api_group()
        content_layout.addWidget(api_group)
        
        # Data Settings - Weather Purple theme
        data_group = self.create_colored_data_group()
        content_layout.addWidget(data_group)
        
        # Weather Preview - Forecast theme
        preview_group = self.create_colored_preview_group()
        content_layout.addWidget(preview_group)
        
        # Control Buttons - Save/Load
        control_group = self.create_control_buttons_group()
        content_layout.addWidget(control_group)
        
        # Spacer
        content_layout.addStretch()
        
        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll)
    def create_colored_radiobutton(self, text, checked, color):
        """Create a colored radiobutton"""
        radio = QRadioButton(text)
        radio.setChecked(checked)
        radio.toggled.connect(self.on_source_changed)
        
        radio.setStyleSheet(f"""
            QRadioButton {{
                spacing: 8px;
                font-size: 12px;
                font-weight: 500;
                color: {color};
                padding: 4px 0px;
            }}
            QRadioButton::indicator {{
                width: 18px;
                height: 18px;
                border: 2px solid {color}80;
                border-radius: 9px;
                background-color: white;
            }}
            QRadioButton::indicator:hover {{
                border: 2px solid {color};
            }}
            QRadioButton::indicator:checked {{
                background-color: {color};
                border-color: {color};
                image: url(data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" width="8" height="8" viewBox="0 0 8 8"><circle cx="4" cy="4" r="3" fill="white"/></svg>);
            }}
            QRadioButton::indicator:disabled {{
                border-color: #cbd5e1;
                background-color: #f1f5f9;
            }}
        """)
        
        return radio
    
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
                font-size: 11px;
            }}
        """)
        
        return combobox
    
    def create_colored_checkbox(self, text, checked, color):
        """Create a colored checkbox"""
        checkbox = QCheckBox(text)
        checkbox.setChecked(checked)
        checkbox.stateChanged.connect(self.on_config_changed)
        
        checkbox.setStyleSheet(f"""
            QCheckBox {{
                spacing: 8px;
                font-size: 12px;
                font-weight: 500;
                color: {color};
            }}
            QCheckBox::indicator {{
                width: 18px;
                height: 18px;
                border: 2px solid {color}80;
                border-radius: 3px;
                background-color: white;
            }}
            QCheckBox::indicator:hover {{
                border: 2px solid {color};
            }}
            QCheckBox::indicator:checked {{
                background-color: {color};
                border-color: {color};
                image: url(data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" width="12" height="12" viewBox="0 0 12 12"><path fill="white" d="M10.3 3.3L5 8.6 2.7 6.3a.75.75 0 00-1.06 1.06l3 3a.75.75 0 001.06 0l6-6a.75.75 0 00-1.06-1.06z"/></svg>);
            }}
            QCheckBox::indicator:disabled {{
                border-color: #cbd5e1;
                background-color: #f1f5f9;
            }}
        """)
        
        return checkbox
    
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
    
    def create_control_buttons_group(self):
        """Create save/load control buttons group"""
        group = QGroupBox("💾 Configuration Management")
        group.setStyleSheet("""
            QGroupBox {
                background: white;
                border: 1px solid #d9f99d;
                border-radius: 8px;
                margin-top: 6px;
                padding-top: 10px;
                font-weight: 600;
                color: #3f6212;
                font-size: 13px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 8px;
                padding: 4px 12px 4px 12px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #84cc16, stop:1 #65a30d);
                color: white;
                border-radius: 4px;
                font-weight: 600;
                font-size: 12px;
            }
        """)
        
        layout = QHBoxLayout()
        layout.setContentsMargins(12, 15, 12, 12)
        layout.setSpacing(10)
        
        # Save to CSV button
        self.save_button = QPushButton("💾 Save to CSV")
        self.save_button.clicked.connect(self.save_configuration)
        self.save_button.setFixedHeight(36)
        self.save_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #22c55e, stop:1 #16a34a);
                color: white;
                font-weight: 600;
                font-size: 12px;
                border-radius: 4px;
                border: none;
                padding: 0px 20px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #4ade80, stop:1 #22c55e);
            }
            QPushButton:pressed {
                background: #16a34a;
            }
            QPushButton:disabled {
                background: #cbd5e1;
                color: #94a3b8;
            }
        """)
        
        # Load from CSV button
        self.load_button = QPushButton("📂 Load from CSV")
        self.load_button.clicked.connect(self.load_configuration)
        self.load_button.setFixedHeight(36)
        self.load_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #3b82f6, stop:1 #1d4ed8);
                color: white;
                font-weight: 600;
                font-size: 12px;
                border-radius: 4px;
                border: none;
                padding: 0px 20px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #60a5fa, stop:1 #3b82f6);
            }
            QPushButton:pressed {
                background: #1d4ed8;
            }
            QPushButton:disabled {
                background: #cbd5e1;
                color: #94a3b8;
            }
        """)
        
        # Export to JSON button
        self.export_button = QPushButton("📤 Export to JSON")
        self.export_button.clicked.connect(self.export_configuration)
        self.export_button.setFixedHeight(36)
        self.export_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #8b5cf6, stop:1 #7c3aed);
                color: white;
                font-weight: 600;
                font-size: 12px;
                border-radius: 4px;
                border: none;
                padding: 0px 20px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #a78bfa, stop:1 #8b5cf6);
            }
            QPushButton:pressed {
                background: #7c3aed;
            }
            QPushButton:disabled {
                background: #cbd5e1;
                color: #94a3b8;
            }
        """)
        
        # Import from JSON button
        self.import_button = QPushButton("📥 Import from JSON")
        self.import_button.clicked.connect(self.import_configuration)
        self.import_button.setFixedHeight(36)
        self.import_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #f59e0b, stop:1 #d97706);
                color: white;
                font-weight: 600;
                font-size: 12px;
                border-radius: 4px;
                border: none;
                padding: 0px 20px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #fbbf24, stop:1 #f59e0b);
            }
            QPushButton:pressed {
                background: #d97706;
            }
            QPushButton:disabled {
                background: #cbd5e1;
                color: #94a3b8;
            }
        """)
        
        layout.addWidget(self.save_button)
        layout.addWidget(self.load_button)
        layout.addWidget(self.export_button)
        layout.addWidget(self.import_button)
        layout.addStretch()
        
        group.setLayout(layout)
        return group
    
    def create_colored_source_group(self):
        """Create data source group with sky blue theme"""
        group = QGroupBox("🌤️ Data Source")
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
                    stop:0 #38bdf8, stop:1 #0ea5e9);
                color: white;
                border-radius: 4px;
                font-weight: 600;
                font-size: 12px;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(12, 15, 12, 12)
        layout.setSpacing(12)
        
        # Radio buttons for source selection
        self.source_button_group = QButtonGroup(self)
        
        # Real Weather Data - Blue
        self.real_data_radio = self.create_colored_radiobutton("Real Weather Data (API)", True, "#0ea5e9")
        self.source_button_group.addButton(self.real_data_radio)
        
        # Simulated Weather Data - Gray
        self.simulated_data_radio = self.create_colored_radiobutton("Simulated Weather Data", False, "#94a3b8")
        self.source_button_group.addButton(self.simulated_data_radio)
        
        # Historical Weather Data - Green
        self.historical_data_radio = self.create_colored_radiobutton("Historical Weather Data", False, "#10b981")
        self.source_button_group.addButton(self.historical_data_radio)
        
        layout.addWidget(self.real_data_radio)
        layout.addWidget(self.simulated_data_radio)
        layout.addWidget(self.historical_data_radio)
        
        # Connection status with modern styling
        status_layout = QHBoxLayout()
        status_layout.setSpacing(10)
        
        # Status label with icon
        self.connection_label = QLabel("🌡️ API Status: Checking...")
        self.connection_label.setStyleSheet("""
            QLabel {
                color: #f59e0b;
                font-weight: 600;
                font-size: 12px;
                padding: 6px 10px;
                background-color: #fffbeb;
                border: 1px solid #fcd34d;
                border-radius: 4px;
            }
        """)
        
        # Test button with modern styling
        self.test_button = QPushButton("🔗 Test Connection")
        self.test_button.clicked.connect(self.test_weather_connection)
        self.test_button.setFixedHeight(32)
        self.test_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #3b82f6, stop:1 #1d4ed8);
                color: white;
                font-weight: 600;
                font-size: 11px;
                border-radius: 4px;
                border: none;
                padding: 0px 16px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #60a5fa, stop:1 #3b82f6);
            }
            QPushButton:pressed {
                background: #1d4ed8;
            }
            QPushButton:disabled {
                background: #cbd5e1;
                color: #94a3b8;
            }
        """)
        
        status_layout.addWidget(self.connection_label)
        status_layout.addStretch()
        status_layout.addWidget(self.test_button)
        
        layout.addLayout(status_layout)
        
        group.setLayout(layout)
        return group
    
    def create_colored_location_group(self):
        """Create location settings group with earth brown theme"""
        group = QGroupBox("📍 Location Settings")
        group.setStyleSheet("""
            QGroupBox {
                background: white;
                border: 1px solid #fde68a;
                border-radius: 8px;
                margin-top: 6px;
                padding-top: 10px;
                font-weight: 600;
                color: #92400e;
                font-size: 13px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 8px;
                padding: 4px 12px 4px 12px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #f59e0b, stop:1 #d97706);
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
        
        # Latitude - Earth color
        self.latitude_spin = self.create_colored_double_spinbox(40.7128, "°", "#d97706", -90, 90)
        self.latitude_spin.setDecimals(4)
        self.latitude_spin.setSingleStep(0.1)
        layout.addRow("Latitude:", self.latitude_spin)
        
        # Longitude - Earth color
        self.longitude_spin = self.create_colored_double_spinbox(-74.0060, "°", "#d97706", -180, 180)
        self.longitude_spin.setDecimals(4)
        self.longitude_spin.setSingleStep(0.1)
        layout.addRow("Longitude:", self.longitude_spin)
        
        # City selector - Earth color combo (populated from location CSV)
        self.city_combo = self.create_colored_combobox([], "🗽 New York, USA", "#d97706")
        self.populate_city_combo()
        self.city_combo.currentTextChanged.connect(self.on_city_changed)
        layout.addRow("Preset Cities:", self.city_combo)
        
        # Timezone - Earth color combo (populated from location CSV)
        self.timezone_combo = self.create_colored_combobox([], "🌍 Auto-detect", "#d97706")
        self.populate_timezone_combo()
        layout.addRow("Timezone:", self.timezone_combo)
        
        group.setLayout(layout)
        return group
    
    def create_colored_api_group(self):
        """Create API settings group with tech blue theme"""
        group = QGroupBox("🔌 API Settings")
        group.setStyleSheet("""
            QGroupBox {
                background: white;
                border: 1px solid #c7d2fe;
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
                padding: 4px 12px 4px 12px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #6366f1, stop:1 #4f46e5);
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
        
        # API provider - Tech blue combo (populated from weather CSV)
        self.api_combo = self.create_colored_combobox([], "🌤️ Open-Meteo (Free)", "#6366f1")
        self.populate_api_combo()
        self.api_combo.currentTextChanged.connect(self.on_api_changed)
        layout.addRow("API Provider:", self.api_combo)
        
        # API Key with toggle visibility
        api_key_layout = QHBoxLayout()
        api_key_layout.setSpacing(8)
        
        self.api_key_edit = QLineEdit()
        self.api_key_edit.setPlaceholderText("Enter API key (not required for Open-Meteo)")
        self.api_key_edit.setEchoMode(QLineEdit.Password)
        self.api_key_edit.textChanged.connect(self.on_config_changed)
        self.api_key_edit.setStyleSheet("""
            QLineEdit {
                background: white;
                border: 1px solid #a5b4fc;
                border-radius: 4px;
                padding: 6px 10px;
                color: #3730a3;
                font-weight: 600;
                font-size: 12px;
                selection-background-color: #c7d2fe;
            }
            QLineEdit:hover {
                border: 2px solid #818cf8;
                padding: 5px 9px;
            }
            QLineEdit:focus {
                border: 2px solid #6366f1;
                padding: 5px 9px;
                background-color: #eef2ff;
            }
            QLineEdit::placeholder {
                color: #9ca3af;
                font-weight: normal;
            }
        """)
        self.api_key_edit.setFixedHeight(30)
        
        self.show_key_button = QPushButton("👁️")
        self.show_key_button.setCheckable(True)
        self.show_key_button.toggled.connect(self.toggle_api_key_visibility)
        self.show_key_button.setFixedSize(40, 30)
        self.show_key_button.setStyleSheet("""
            QPushButton {
                background: #c7d2fe;
                color: #3730a3;
                font-weight: 600;
                font-size: 12px;
                border-radius: 4px;
                border: 1px solid #a5b4fc;
            }
            QPushButton:hover {
                background: #a5b4fc;
                border: 2px solid #818cf8;
            }
            QPushButton:checked {
                background: #818cf8;
                color: white;
                border: 1px solid #6366f1;
            }
        """)
        
        api_key_layout.addWidget(self.api_key_edit)
        api_key_layout.addWidget(self.show_key_button)
        layout.addRow("API Key:", api_key_layout)
        
        # Update frequency - Tech blue combo
        self.frequency_combo = self.create_colored_combobox([
            "⏱️ Every 15 minutes",
            "⏱️ Every 30 minutes",
            "⏱️ Every hour",
            "⏱️ Every 3 hours",
            "⏱️ Every 6 hours",
            "🔄 Manual update only"
        ], "⏱️ Every hour", "#6366f1")
        layout.addRow("Update Frequency:", self.frequency_combo)
        
        # Cache settings
        cache_layout = QHBoxLayout()
        cache_layout.setSpacing(10)
        
        self.cache_check = self.create_colored_checkbox("Enable cache", True, "#6366f1")
        self.cache_check.stateChanged.connect(self.on_cache_changed)
        
        self.cache_days_spin = self.create_colored_spinbox(7, " days", "#6366f1", 1, 30)
        
        cache_layout.addWidget(self.cache_check)
        cache_layout.addWidget(self.cache_days_spin)
        cache_layout.addStretch()
        layout.addRow("Cache Settings:", cache_layout)
        
        group.setLayout(layout)
        return group
    
    def create_colored_data_group(self):
        """Create data settings group with weather purple theme"""
        group = QGroupBox("📊 Data Settings")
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
        
        # Weather parameters checkboxes in grid layout
        params_grid = QHBoxLayout()
        params_grid.setSpacing(15)
        
        # Left column
        left_params = QVBoxLayout()
        left_params.setSpacing(8)
        
        self.temperature_check = self.create_colored_checkbox("🌡️ Temperature", True, "#ef4444")
        self.humidity_check = self.create_colored_checkbox("💧 Humidity", True, "#3b82f6")
        self.solar_check = self.create_colored_checkbox("☀️ Solar Irradiance", True, "#f59e0b")
        self.cloud_check = self.create_colored_checkbox("☁️ Cloud Cover", True, "#94a3b8")
        
        left_params.addWidget(self.temperature_check)
        left_params.addWidget(self.humidity_check)
        left_params.addWidget(self.solar_check)
        left_params.addWidget(self.cloud_check)
        
        # Right column
        right_params = QVBoxLayout()
        right_params.setSpacing(8)
        
        self.wind_check = self.create_colored_checkbox("💨 Wind Speed", True, "#22c55e")
        self.precipitation_check = self.create_colored_checkbox("🌧️ Precipitation", False, "#0ea5e9")
        self.wind_direction_check = self.create_colored_checkbox("🧭 Wind Direction", False, "#8b5cf6")
        self.pressure_check = self.create_colored_checkbox("📊 Atmospheric Pressure", False, "#ec4899")
        
        right_params.addWidget(self.wind_check)
        right_params.addWidget(self.precipitation_check)
        right_params.addWidget(self.wind_direction_check)
        right_params.addWidget(self.pressure_check)
        
        params_grid.addLayout(left_params)
        params_grid.addLayout(right_params)
        
        layout.addRow("Weather Parameters:", params_grid)
        
        # Forecast days - Purple
        self.forecast_spin = self.create_colored_spinbox(7, " days", "#a855f7", 1, 14)
        layout.addRow("📈 Forecast Days:", self.forecast_spin)
        
        # Historical data days - Purple
        self.historical_spin = self.create_colored_spinbox(30, " days", "#a855f7", 1, 365)
        layout.addRow("📜 Historical Data:", self.historical_spin)
        
        group.setLayout(layout)
        return group
    
    def create_colored_preview_group(self):
        """Create weather preview group with forecast theme"""
        group = QGroupBox("🌤️ Weather Preview")
        group.setStyleSheet("""
            QGroupBox {
                background: white;
                border: 1px solid #bae6fd;
                border-radius: 8px;
                margin-top: 6px;
                padding-top: 10px;
                font-weight: 600;
                color: #0c4a6e;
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
        
        layout = QVBoxLayout()
        layout.setContentsMargins(12, 15, 12, 12)
        layout.setSpacing(10)
        
        # Preview text with weather-themed styling
        self.preview_text = QTextEdit()
        self.preview_text.setMaximumHeight(140)
        self.preview_text.setReadOnly(True)
        self.preview_text.setPlaceholderText("🌤️ Weather data preview will appear here after connection test...")
        self.preview_text.setStyleSheet("""
            QTextEdit {
                background: #f0f9ff;
                border: 1px solid #7dd3fc;
                border-radius: 6px;
                padding: 12px;
                color: #0c4a6e;
                font-family: 'Consolas', 'Monaco', monospace;
                font-size: 11px;
                line-height: 1.4;
            }
            QTextEdit:focus {
                border: 2px solid #0ea5e9;
                padding: 11px;
            }
            QScrollBar:vertical {
                background: #e0f2fe;
                width: 8px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background: #7dd3fc;
                border-radius: 4px;
                min-height: 20px;
            }
        """)
        
        # Update preview button with weather icon
        self.preview_button = QPushButton("🔄 Update Weather Preview")
        self.preview_button.clicked.connect(self.update_weather_preview)
        self.preview_button.setFixedHeight(34)
        self.preview_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #22c55e, stop:1 #16a34a);
                color: white;
                font-weight: 600;
                font-size: 12px;
                border-radius: 4px;
                border: none;
                padding: 0px 16px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #4ade80, stop:1 #22c55e);
            }
            QPushButton:pressed {
                background: #16a34a;
            }
            QPushButton:disabled {
                background: #cbd5e1;
                color: #94a3b8;
            }
        """)
        
        layout.addWidget(self.preview_text)
        layout.addWidget(self.preview_button)
        
        group.setLayout(layout)
        return group
    
    # Helper methods for creating styled widgets (create_colored_radiobutton, 
    # create_colored_spinbox, create_colored_double_spinbox, create_colored_combobox,
    # create_colored_checkbox, apply_color_scheme) remain the same as before...
    # [Include all the helper methods from the original weather_tab.py]
    
    def populate_city_combo(self):
        """Populate city combo from location CSV"""
        try:
            if self.location_manager:
                locations = self.location_manager.load_locations_database()
                
                city_items = []
                for location in locations:
                    if 'city' in location and 'country' in location:
                        city_name = location.get('location_name', location['city'])
                        city_items.append(city_name)
                
                # Add custom location option
                city_items.append("📍 Custom Location...")
                
                self.city_combo.clear()
                self.city_combo.addItems(city_items)
                
                # Set default if not already set
                if self.city_combo.currentIndex() == -1 and city_items:
                    self.city_combo.setCurrentText(city_items[0])
        except Exception as e:
            print(f"Error populating city combo: {e}")
            # Fallback to default cities
            default_cities = [
                "🗽 New York, USA",
                "🏰 London, UK",
                "🗼 Tokyo, Japan",
                "🎡 Sydney, Australia",
                "🇩🇪 Berlin, Germany",
                "📍 Custom Location..."
            ]
            self.city_combo.clear()
            self.city_combo.addItems(default_cities)
    
    def populate_timezone_combo(self):
        """Populate timezone combo from location CSV"""
        try:
            if self.location_manager:
                timezones = self.location_manager.load_timezones()
                
                timezone_items = ["🌍 Auto-detect"]
                for tz in timezones:
                    if 'timezone_display' in tz:
                        timezone_items.append(tz['timezone_display'])
                
                self.timezone_combo.clear()
                self.timezone_combo.addItems(timezone_items)
        except Exception as e:
            print(f"Error populating timezone combo: {e}")
            # Fallback to default timezones
            default_timezones = [
                "🌍 Auto-detect",
                "🇺🇸 America/New_York",
                "🇬🇧 Europe/London",
                "🇯🇵 Asia/Tokyo",
                "🇦🇺 Australia/Sydney",
                "🇩🇪 Europe/Berlin"
            ]
            self.timezone_combo.clear()
            self.timezone_combo.addItems(default_timezones)
    
    def populate_api_combo(self):
        """Populate API combo from weather CSV"""
        try:
            api_providers = self.weather_manager.load_api_providers()
            
            api_items = []
            for provider in api_providers:
                if 'display_name' in provider:
                    api_items.append(provider['display_name'])
            
            self.api_combo.clear()
            self.api_combo.addItems(api_items)
            
            # Set default if not already set
            if self.api_combo.currentIndex() == -1 and api_items:
                self.api_combo.setCurrentText(api_items[0])
        except Exception as e:
            print(f"Error populating API combo: {e}")
            # Fallback to default APIs
            default_apis = [
                "🌤️ Open-Meteo (Free)",
                "☁️ OpenWeatherMap",
                "🌦️ WeatherAPI",
                "🌍 Visual Crossing",
                "⚙️ Custom API"
            ]
            self.api_combo.clear()
            self.api_combo.addItems(default_apis)
    
    def on_source_changed(self):
        """Handle data source changes"""
        source = WeatherDataSource.SIMULATED.value
        if self.real_data_radio.isChecked():
            source = WeatherDataSource.REAL_API.value
        elif self.historical_data_radio.isChecked():
            source = WeatherDataSource.HISTORICAL.value
        
        self.config['data_source'] = source
        self.config['use_real_data'] = (source != WeatherDataSource.SIMULATED.value)
        self.on_config_changed()
        
        # Enable/disable API settings based on source
        api_enabled = self.real_data_radio.isChecked()
        self.api_combo.setEnabled(api_enabled)
        self.api_key_edit.setEnabled(api_enabled)
        self.frequency_combo.setEnabled(api_enabled)
        self.cache_check.setEnabled(api_enabled)
        self.cache_days_spin.setEnabled(api_enabled and self.cache_check.isChecked())
    
    def on_city_changed(self, city):
        """Handle city selection changes"""
        if "Custom Location..." in city:
            # Allow manual input
            self.latitude_spin.setEnabled(True)
            self.longitude_spin.setEnabled(True)
        else:
            # Get location data from location CSV
            if self.location_manager:
                locations = self.location_manager.load_locations_database()
                
                for location in locations:
                    if location.get('location_name') == city:
                        lat = float(location.get('latitude', 40.7128))
                        lon = float(location.get('longitude', -74.0060))
                        
                        self.latitude_spin.blockSignals(True)
                        self.longitude_spin.blockSignals(True)
                        self.latitude_spin.setValue(lat)
                        self.longitude_spin.setValue(lon)
                        self.latitude_spin.blockSignals(False)
                        self.longitude_spin.blockSignals(False)
                        
                        # Disable manual editing for presets
                        self.latitude_spin.setEnabled(False)
                        self.longitude_spin.setEnabled(False)
                        break
        
        self.on_config_changed()
    
    def on_api_changed(self, api):
        """Handle API provider changes"""
        # Extract base name for mapping
        clean_api = api.replace("🌤️ ", "").replace("☁️ ", "").replace("🌦️ ", "").replace("🌍 ", "").replace("⚙️ ", "")
        api_map = {
            "Open-Meteo (Free)": "open_meteo",
            "OpenWeatherMap": "openweathermap",
            "WeatherAPI": "weatherapi",
            "Visual Crossing": "visualcrossing",
            "Custom API": "custom"
        }
        
        self.config['api_provider'] = api_map.get(clean_api, 'open_meteo')
        
        # Show/hide API key field based on provider requirements
        provider_info = self.weather_manager.get_api_provider(self.config['api_provider'])
        if provider_info:
            show_api_key = provider_info.get('requires_key', True)
            self.api_key_edit.setEnabled(show_api_key)
            if not show_api_key:
                self.api_key_edit.clear()
        
        self.on_config_changed()
    
    def on_cache_changed(self, state):
        """Handle cache checkbox changes"""
        self.cache_days_spin.setEnabled(state == Qt.Checked)
        self.on_config_changed()
    
    def toggle_api_key_visibility(self, show):
        """Toggle API key visibility"""
        if show:
            self.api_key_edit.setEchoMode(QLineEdit.Normal)
            self.show_key_button.setText("🙈")
        else:
            self.api_key_edit.setEchoMode(QLineEdit.Password)
            self.show_key_button.setText("👁️")
    
    def test_weather_connection(self):
        """Test weather API connection"""
        self.connection_label.setText("🌡️ API Status: Testing...")
        self.connection_label.setStyleSheet("""
            QLabel {
                color: #f59e0b;
                font-weight: 600;
                font-size: 12px;
                padding: 6px 10px;
                background-color: #fffbeb;
                border: 1px solid #fcd34d;
                border-radius: 4px;
            }
        """)
        self.test_button.setEnabled(False)
        
        # Simulate connection test (replace with actual API test)
        QTimer.singleShot(1500, self.simulate_connection_test)
    
    def simulate_connection_test(self):
        """Simulate connection test (replace with actual API test)"""
        try:
            # Try to import and use weather fetcher
            import sys
            from pathlib import Path
            
            # Add src to path
            src_path = Path(__file__).parent.parent.parent.parent.parent
            sys.path.append(str(src_path))
            
            from src.data.weather_fetcher import WeatherDataFetcher
            
            fetcher = WeatherDataFetcher(
                latitude=self.latitude_spin.value(),
                longitude=self.longitude_spin.value()
            )
            
            # Test with minimal data fetch
            df = fetcher.fetch_weather_data(
                period_type="live",
                use_cache=False
            )
            
            if not df.empty:
                self.weather_api_connected = True
                self.connection_label.setText("✅ API Status: Connected")
                self.connection_label.setStyleSheet("""
                    QLabel {
                        color: #22c55e;
                        font-weight: 600;
                        font-size: 12px;
                        padding: 6px 10px;
                        background-color: #f0fdf4;
                        border: 1px solid #bbf7d0;
                        border-radius: 4px;
                    }
                """)
                
                message = f"✅ Weather API Connected Successfully!\n\n"
                message += f"📍 Location: {self.latitude_spin.value():.4f}°, {self.longitude_spin.value():.4f}°\n"
                message += f"📊 Data Points: {len(df)}\n"
                message += f"🌡️ Temperature: {df['temperature'].iloc[-1]:.1f}°C\n"
                message += f"💧 Humidity: {df['humidity'].iloc[-1]:.1f}%\n"
                message += f"🕒 Latest: {df['timestamp'].iloc[-1].strftime('%Y-%m-%d %H:%M')}"
                self.preview_text.setText(message)
            else:
                raise Exception("No data returned")
                
        except Exception as e:
            self.weather_api_connected = False
            self.connection_label.setText("❌ API Status: Failed")
            self.connection_label.setStyleSheet("""
                QLabel {
                    color: #ef4444;
                    font-weight: 600;
                    font-size: 12px;
                    padding: 6px 10px;
                    background-color: #fef2f2;
                    border: 1px solid #fecaca;
                    border-radius: 4px;
                }
            """)
            
            message = f"❌ Weather API Connection Failed\n\n"
            message += f"⚠️ Error: {str(e)}\n\n"
            message += f"💡 Using simulated weather data instead."
            self.preview_text.setText(message)
        
        self.test_button.setEnabled(True)
    
    def update_weather_preview(self):
        """Update weather preview"""
        self.test_weather_connection()
    
    def on_config_changed(self):
        """Handle configuration changes"""
        # Don't emit signals during initialization
        if getattr(self, '_initializing', False):
            return
        
        self.config = self.get_config()
        self.configuration_changed.emit('weather', self.config)
    
    def get_config(self):
        """Get current configuration from UI"""
        # Determine data source
        source = WeatherDataSource.SIMULATED.value
        if self.real_data_radio.isChecked():
            source = WeatherDataSource.REAL_API.value
        elif self.historical_data_radio.isChecked():
            source = WeatherDataSource.HISTORICAL.value
        
        # Parse update frequency
        freq_text = self.frequency_combo.currentText()
        freq_minutes = 60  # default
        if "15" in freq_text:
            freq_minutes = 15
        elif "30" in freq_text:
            freq_minutes = 30
        elif "hour" in freq_text and "Every" in freq_text:
            freq_minutes = 60
        elif "3" in freq_text:
            freq_minutes = 180
        elif "6" in freq_text:
            freq_minutes = 360
        elif "Manual" in freq_text:
            freq_minutes = 0
        
        # Clean API provider name
        clean_api = self.api_combo.currentText()
        clean_api = clean_api.replace("🌤️ ", "").replace("☁️ ", "").replace("🌦️ ", "").replace("🌍 ", "").replace("⚙️ ", "")
        
        # Map API provider
        api_map = {
            "Open-Meteo (Free)": "open_meteo",
            "OpenWeatherMap": "openweathermap",
            "WeatherAPI": "weatherapi",
            "Visual Crossing": "visualcrossing",
            "Custom API": "custom"
        }
        
        # Clean city name
        city = self.city_combo.currentText()
        clean_city = city.replace("🗽 ", "").replace("🏰 ", "").replace("🗼 ", "").replace("🎡 ", "")
        clean_city = clean_city.replace("🇩🇪 ", "").replace("🏛️ ", "").replace("🇧🇷 ", "").replace("🐫 ", "").replace("📍 ", "")
        
        # Clean timezone
        timezone = self.timezone_combo.currentText()
        clean_timezone = timezone.replace("🌍 ", "").replace("🇺🇸 ", "").replace("🇬🇧 ", "")
        clean_timezone = clean_timezone.replace("🇯🇵 ", "").replace("🇦🇺 ", "").replace("🇩🇪 ", "")
        clean_timezone = clean_timezone.replace("🇮🇳 ", "").replace("🇧🇷 ", "").replace("🇪🇬 ", "")
        
        return {
            'data_source': source,
            'use_real_data': self.real_data_radio.isChecked(),
            'location_lat': self.latitude_spin.value(),
            'location_lon': self.longitude_spin.value(),
            'city': clean_city,
            'timezone': 'auto' if clean_timezone == 'Auto-detect' else clean_timezone,
            'api_provider': api_map.get(clean_api, 'open_meteo'),
            'api_key': self.api_key_edit.text(),
            'update_frequency': freq_minutes,
            'cache_enabled': self.cache_check.isChecked(),
            'cache_days': self.cache_days_spin.value() if self.cache_check.isChecked() else 0,
            'parameters': {
                'temperature': self.temperature_check.isChecked(),
                'humidity': self.humidity_check.isChecked(),
                'solar_irradiance': self.solar_check.isChecked(),
                'cloud_cover': self.cloud_check.isChecked(),
                'wind_speed': self.wind_check.isChecked(),
                'precipitation': self.precipitation_check.isChecked(),
                'wind_direction': self.wind_direction_check.isChecked(),
                'pressure': self.pressure_check.isChecked()
            },
            'forecast_days': self.forecast_spin.value(),
            'historical_days': self.historical_spin.value()
        }
    
    def update_from_config(self, config_data):
        """Update UI from configuration data"""
        try:
            # Update data source
            data_source = config_data.get('data_source', WeatherDataSource.REAL_API.value)
            use_real_data = config_data.get('use_real_data', True)
            
            if data_source == WeatherDataSource.REAL_API.value or use_real_data:
                self.real_data_radio.setChecked(True)
            elif data_source == WeatherDataSource.HISTORICAL.value:
                self.historical_data_radio.setChecked(True)
            else:
                self.simulated_data_radio.setChecked(True)
            
            # Update location
            self.latitude_spin.setValue(float(config_data.get('location_lat', 40.7128)))
            self.longitude_spin.setValue(float(config_data.get('location_lon', -74.0060)))
            
            city = config_data.get('city', 'New York, USA')
            city_with_emoji = self.add_city_emoji(city)
            
            # Find city in combo box
            city_index = self.city_combo.findText(city_with_emoji)
            if city_index >= 0:
                self.city_combo.setCurrentIndex(city_index)
            else:
                self.city_combo.setCurrentText("📍 Custom Location...")
                self.latitude_spin.setEnabled(True)
                self.longitude_spin.setEnabled(True)
            
            timezone = config_data.get('timezone', 'auto')
            if timezone == 'auto':
                self.timezone_combo.setCurrentText("🌍 Auto-detect")
            else:
                timezone_with_emoji = self.add_timezone_emoji(timezone)
                timezone_index = self.timezone_combo.findText(timezone_with_emoji)
                if timezone_index >= 0:
                    self.timezone_combo.setCurrentIndex(timezone_index)
            
            # Update API settings
            api_provider = config_data.get('api_provider', 'open_meteo')
            api_with_emoji = self.add_api_emoji(api_provider)
            api_index = self.api_combo.findText(api_with_emoji)
            if api_index >= 0:
                self.api_combo.setCurrentIndex(api_index)
            
            self.api_key_edit.setText(config_data.get('api_key', ''))
            
            # Update frequency
            freq_minutes = config_data.get('update_frequency', 60)
            if freq_minutes == 0:
                self.frequency_combo.setCurrentText("🔄 Manual update only")
            elif freq_minutes == 15:
                self.frequency_combo.setCurrentText("⏱️ Every 15 minutes")
            elif freq_minutes == 30:
                self.frequency_combo.setCurrentText("⏱️ Every 30 minutes")
            elif freq_minutes == 60:
                self.frequency_combo.setCurrentText("⏱️ Every hour")
            elif freq_minutes == 180:
                self.frequency_combo.setCurrentText("⏱️ Every 3 hours")
            elif freq_minutes == 360:
                self.frequency_combo.setCurrentText("⏱️ Every 6 hours")
            
            # Update cache
            cache_enabled = config_data.get('cache_enabled', True)
            self.cache_check.setChecked(cache_enabled)
            self.cache_days_spin.setValue(config_data.get('cache_days', 7))
            self.cache_days_spin.setEnabled(cache_enabled)
            
            # Update parameters
            params = config_data.get('parameters', {})
            self.temperature_check.setChecked(params.get('temperature', True))
            self.humidity_check.setChecked(params.get('humidity', True))
            self.solar_check.setChecked(params.get('solar_irradiance', True))
            self.cloud_check.setChecked(params.get('cloud_cover', True))
            self.wind_check.setChecked(params.get('wind_speed', True))
            self.precipitation_check.setChecked(params.get('precipitation', False))
            self.wind_direction_check.setChecked(params.get('wind_direction', False))
            self.pressure_check.setChecked(params.get('pressure', False))
            
            # Update forecast/historical days
            self.forecast_spin.setValue(config_data.get('forecast_days', 7))
            self.historical_spin.setValue(config_data.get('historical_days', 30))
            
            # Update internal config
            self.config = config_data
            
        except Exception as e:
            print(f"Error updating from config: {e}")
    
    def save_configuration(self):
        """Save configuration to CSV"""
        try:
            config_data = self.get_config()
            
            if self.weather_manager.save_weather_config(config_data):
                QMessageBox.information(self, "Success", "Weather configuration saved to CSV successfully!")
                self.save_requested.emit()
            else:
                QMessageBox.warning(self, "Error", "Failed to save weather configuration to CSV.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error saving configuration: {str(e)}")
    
    def load_configuration(self):
        """Load configuration from CSV"""
        try:
            config_data = self.weather_manager.load_weather_config()
            self.update_from_config(config_data)
            self.on_config_changed()
            
            QMessageBox.information(self, "Success", "Weather configuration loaded from CSV successfully!")
            self.load_requested.emit()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error loading configuration: {str(e)}")
    
    def export_configuration(self):
        """Export configuration to JSON"""
        try:
            file_path, _ = QFileDialog.getSaveFileName(
                self, "Export Weather Configuration", 
                "weather_config.json", 
                "JSON Files (*.json);;All Files (*)"
            )
            
            if file_path:
                if self.weather_manager.export_config_to_json(file_path):
                    QMessageBox.information(self, "Success", f"Weather configuration exported to:\n{file_path}")
                else:
                    QMessageBox.warning(self, "Error", "Failed to export weather configuration.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error exporting configuration: {str(e)}")
    
    def import_configuration(self):
        """Import configuration from JSON"""
        try:
            file_path, _ = QFileDialog.getOpenFileName(
                self, "Import Weather Configuration", 
                "", 
                "JSON Files (*.json);;All Files (*)"
            )
            
            if file_path:
                if self.weather_manager.import_config_from_json(file_path):
                    # Reload configuration
                    config_data = self.weather_manager.load_weather_config()
                    self.update_from_config(config_data)
                    self.on_config_changed()
                    
                    QMessageBox.information(self, "Success", f"Weather configuration imported from:\n{file_path}")
                else:
                    QMessageBox.warning(self, "Error", "Failed to import weather configuration.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error importing configuration: {str(e)}")
    
    # Helper methods for adding emojis (add_city_emoji, add_timezone_emoji, add_api_emoji)
    # [Include these methods from the original weather_tab.py]
    
    def add_city_emoji(self, city):
        """Add appropriate emoji to city name"""
        emoji_map = {
            "New York, USA": "🗽 ",
            "London, UK": "🏰 ",
            "Tokyo, Japan": "🗼 ",
            "Sydney, Australia": "🎡 ",
            "Berlin, Germany": "🇩🇪 ",
            "Mumbai, India": "🏛️ ",
            "São Paulo, Brazil": "🇧🇷 ",
            "Cairo, Egypt": "🐫 "
        }
        
        for city_name, emoji in emoji_map.items():
            if city_name in city:
                return emoji + city
        
        return "📍 " + city if city else "📍 Custom Location..."
    
    def add_timezone_emoji(self, timezone):
        """Add appropriate emoji to timezone"""
        if timezone == 'auto':
            return "🌍 Auto-detect"
        
        emoji_map = {
            "America/New_York": "🇺🇸 ",
            "Europe/London": "🇬🇧 ",
            "Asia/Tokyo": "🇯🇵 ",
            "Australia/Sydney": "🇦🇺 ",
            "Europe/Berlin": "🇩🇪 ",
            "Asia/Kolkata": "🇮🇳 ",
            "America/Sao_Paulo": "🇧🇷 ",
            "Africa/Cairo": "🇪🇬 "
        }
        
        for tz, emoji in emoji_map.items():
            if tz in timezone:
                return emoji + timezone
        
        return timezone
    
    def add_api_emoji(self, api_provider):
        """Add appropriate emoji to API provider"""
        emoji_map = {
            "open_meteo": "🌤️ ",
            "openweathermap": "☁️ ",
            "weatherapi": "🌦️ ",
            "visualcrossing": "🌍 ",
            "custom": "⚙️ "
        }
        
        name_map = {
            "open_meteo": "Open-Meteo (Free)",
            "openweathermap": "OpenWeatherMap",
            "weatherapi": "WeatherAPI",
            "visualcrossing": "Visual Crossing",
            "custom": "Custom API"
        }
        
        name = name_map.get(api_provider, api_provider)
        emoji = emoji_map.get(api_provider, "")
        
        return emoji + name