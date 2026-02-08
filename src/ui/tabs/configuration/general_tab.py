"""
General Configuration Tab - Enhanced with Color Scheme
"""

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QSpinBox, QDoubleSpinBox, QCheckBox, QComboBox,
                               QGroupBox, QFormLayout, QScrollArea, QFrame)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont

# Import the CSV model
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.models.general_csv import GeneralCSVModel


class GeneralTab(QWidget):
    """General configuration tab with enhanced color scheme"""
    
    configuration_changed = Signal(str, dict)  # section_name, data
    save_requested = Signal()
    load_requested = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        # Initialize CSV model
        self.csv_model = GeneralCSVModel()
        self.config = {}
        
        self.setup_ui()
        self.load_config_from_csv()
        self.apply_color_scheme()
    
    def setup_ui(self):
        """Setup the general tab UI"""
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
                    stop:0 #f0f9ff, stop:1 #f0fdf4);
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
        
        # Simulation Settings - Blue theme
        sim_group = self.create_colored_simulation_group()
        content_layout.addWidget(sim_group)
        
        # System Settings - Green theme
        sys_group = self.create_colored_system_group()
        content_layout.addWidget(sys_group)
        
        # Advanced Settings - Purple theme
        adv_group = self.create_colored_advanced_group()
        content_layout.addWidget(adv_group)
        
        # Spacer
        content_layout.addStretch()
        
        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll)
    
    def create_colored_simulation_group(self):
        """Create simulation settings group with blue theme"""
        group = QGroupBox("📊 Simulation Settings")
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
                    stop:0 #3b82f6, stop:1 #1d4ed8);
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
        
        # Number of houses - Blue
        self.num_houses_spin = self.create_colored_spinbox(50, " houses", "#3b82f6", 1, 1000)
        layout.addRow("Number of Houses:", self.num_houses_spin)
        
        # Simulation days - Blue
        self.days_spin = self.create_colored_spinbox(30, " days", "#3b82f6", 1, 365)
        layout.addRow("Simulation Duration:", self.days_spin)
        
        # Time step - Blue combo
        self.timestep_combo = self.create_colored_combobox(
            ["5 minutes", "15 minutes", "30 minutes", "1 hour"],
            "15 minutes", "#3b82f6"
        )
        layout.addRow("Time Step:", self.timestep_combo)
        
        # Random seed - Blue
        self.seed_spin = self.create_colored_spinbox(42, "", "#3b82f6", 0, 999999)
        self.seed_spin.setSpecialValueText("Random")
        layout.addRow("Random Seed:", self.seed_spin)
        
        group.setLayout(layout)
        return group
    
    def create_colored_system_group(self):
        """Create system settings group with green theme"""
        group = QGroupBox("⚙️ System Settings")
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
                padding: 4px 12px 4px 12px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #10b981, stop:1 #059669);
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
        
        # Enable real weather - Green
        self.real_weather_check = self.create_colored_checkbox("Use real weather data", True, "#10b981")
        layout.addRow("Weather Data:", self.real_weather_check)
        
        # Enable forecasting - Green
        self.forecasting_check = self.create_colored_checkbox("Enable load forecasting", True, "#10b981")
        layout.addRow("Forecasting:", self.forecasting_check)
        
        # Enable optimization - Green
        self.optimization_check = self.create_colored_checkbox("Enable real-time optimization", True, "#10b981")
        layout.addRow("Optimization:", self.optimization_check)
        
        # Enable visualization - Green
        self.visualization_check = self.create_colored_checkbox("Enable real-time visualization", True, "#10b981")
        layout.addRow("Visualization:", self.visualization_check)
        
        group.setLayout(layout)
        return group
    
    def create_colored_advanced_group(self):
        """Create advanced settings group with purple theme"""
        group = QGroupBox("🔧 Advanced Settings")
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
                padding: 4px 12px 4px 12px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #8b5cf6, stop:1 #6d28d9);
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
        
        # Data logging level - Purple combo
        self.logging_combo = self.create_colored_combobox(
            ["Minimal", "Normal", "Detailed", "Debug"],
            "Normal", "#8b5cf6"
        )
        layout.addRow("Logging Level:", self.logging_combo)
        
        # Cache size - Purple
        self.cache_spin = self.create_colored_spinbox(1000, " MB", "#8b5cf6", 10, 10000)
        layout.addRow("Cache Size:", self.cache_spin)
        
        # Parallel processing - Purple
        self.parallel_check = self.create_colored_checkbox("Enable parallel processing", True, "#8b5cf6")
        layout.addRow("Parallel Processing:", self.parallel_check)
        
        # Auto-save interval - Purple
        self.autosave_spin = self.create_colored_spinbox(10, " minutes", "#8b5cf6", 0, 60)
        self.autosave_spin.setSpecialValueText("Disabled")
        layout.addRow("Auto-save Interval:", self.autosave_spin)
        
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
    
    def load_config_from_csv(self):
        """Load configuration from CSV files"""
        self.config = self.csv_model.load_config()
        self.update_from_config(self.config)
    
    def on_config_changed(self):
        """Handle configuration changes"""
        self.config = self.get_config()
        
        # Save to CSV
        self.csv_model.save_config(self.config)
        
        # Emit signal
        self.configuration_changed.emit('general', self.config)
    
    def get_config(self):
        """Get current configuration"""
        # Parse timestep
        timestep_text = self.timestep_combo.currentText()
        timestep_minutes = 15  # default
        if "5" in timestep_text:
            timestep_minutes = 5
        elif "15" in timestep_text:
            timestep_minutes = 15
        elif "30" in timestep_text:
            timestep_minutes = 30
        elif "1" in timestep_text:
            timestep_minutes = 60
        
        # Parse logging level
        logging_map = {
            "Minimal": "minimal",
            "Normal": "normal",
            "Detailed": "detailed",
            "Debug": "debug"
        }
        
        return {
            'general': {
                'num_houses': self.num_houses_spin.value(),
                'simulation_days': self.days_spin.value(),
                'timestep_minutes': timestep_minutes,
                'random_seed': self.seed_spin.value() if self.seed_spin.value() > 0 else None,
                'enable_real_weather': self.real_weather_check.isChecked(),
                'enable_forecasting': self.forecasting_check.isChecked(),
                'enable_optimization': self.optimization_check.isChecked(),
                'enable_visualization': self.visualization_check.isChecked(),
                'logging_level': logging_map.get(self.logging_combo.currentText(), 'normal'),
                'cache_size_mb': self.cache_spin.value(),
                'parallel_processing': self.parallel_check.isChecked(),
                'autosave_minutes': self.autosave_spin.value()
            }
        }
    
    def update_from_config(self, config_data):
        """Update from configuration data"""
        general_config = config_data.get('general', {})
        
        if general_config:
            # Update simulation settings
            self.num_houses_spin.setValue(general_config.get('num_houses', 50))
            self.days_spin.setValue(general_config.get('simulation_days', 30))
            
            # Update timestep
            timestep = general_config.get('timestep_minutes', 15)
            if timestep == 5:
                self.timestep_combo.setCurrentText("5 minutes")
            elif timestep == 15:
                self.timestep_combo.setCurrentText("15 minutes")
            elif timestep == 30:
                self.timestep_combo.setCurrentText("30 minutes")
            elif timestep == 60:
                self.timestep_combo.setCurrentText("1 hour")
            
            # Update random seed
            seed = general_config.get('random_seed', 42)
            self.seed_spin.setValue(seed if seed else 0)
            
            # Update system settings
            self.real_weather_check.setChecked(general_config.get('enable_real_weather', True))
            self.forecasting_check.setChecked(general_config.get('enable_forecasting', True))
            self.optimization_check.setChecked(general_config.get('enable_optimization', True))
            self.visualization_check.setChecked(general_config.get('enable_visualization', True))
            
            # Update advanced settings
            logging_level = general_config.get('logging_level', 'normal')
            if logging_level == 'minimal':
                self.logging_combo.setCurrentText("Minimal")
            elif logging_level == 'normal':
                self.logging_combo.setCurrentText("Normal")
            elif logging_level == 'detailed':
                self.logging_combo.setCurrentText("Detailed")
            elif logging_level == 'debug':
                self.logging_combo.setCurrentText("Debug")
            
            self.cache_spin.setValue(general_config.get('cache_size_mb', 1000))
            self.parallel_check.setChecked(general_config.get('parallel_processing', True))
            self.autosave_spin.setValue(general_config.get('autosave_minutes', 10))
            
            # Update internal config
            self.config = general_config
    
    def reset_to_defaults(self):
        """Reset to default values"""
        # Reset CSV files to defaults
        self.csv_model.reset_to_defaults()
        
        # Reload configuration
        self.load_config_from_csv()
        
        # Emit signal
        self.configuration_changed.emit('general', self.config)