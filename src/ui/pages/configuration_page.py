
"""
Configuration Page - Main entry point for configuration management
"""

import os
import json
import traceback
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QPushButton, QStackedWidget, QFrame, 
                               QSizePolicy, QMessageBox, QFileDialog)
from PySide6.QtCore import Qt, Signal, QSettings, QTimer
from PySide6.QtGui import QFont

from ..widgets.custom_button import CustomButton
from .base_page import BasePage

class ConfigurationPage(BasePage):
    """Main configuration page with tabbed interface"""
    
    # Signals
    configuration_changed = Signal(dict)
    configuration_saved = Signal(str)
    
    def __init__(self, parent=None):
        # Initialize attributes first
        self.config_data = {}
        self.current_tab_index = 0
        self.unsaved_changes = False
        self.tab_buttons = []
        self.tab_widgets = []
        self._content_layout = None
        
        # Now call parent constructor
        super().__init__(parent)
        
        # Setup our UI
        self.setup_ui()
        
        # Load configurations
        QTimer.singleShot(100, self.initialize_config)  # Delay to avoid thread issues
    
    def initialize_config(self):
        """Initialize configuration after UI is set up"""
        self.load_default_config()
        self.load_saved_config()
    
    def setup_ui(self):
        """Setup the configuration page UI"""
        # Get the content widget from BasePage
        content_widget = self.get_content_widget()
        
        # Create main layout for content widget
        self._content_layout = QVBoxLayout(content_widget)
        self._content_layout.setContentsMargins(20, 20, 20, 20)
        self._content_layout.setSpacing(15)
        
        # Header
        header_widget = self.create_header()
        self._content_layout.addWidget(header_widget)
        
        # Tab navigation
        self.tab_nav = self.create_tab_navigation()
        self._content_layout.addWidget(self.tab_nav)
        
        # Tab content area
        tab_content_frame = QFrame()
        tab_content_frame.setFrameShape(QFrame.StyledPanel)
        tab_content_frame.setStyleSheet("""
            QFrame {
                border: 1px solid #d1d5db;
                border-radius: 8px;
                background-color: white;
            }
        """)
        
        tab_content_layout = QVBoxLayout(tab_content_frame)
        tab_content_layout.setContentsMargins(0, 0, 0, 0)
        
        self.tab_content = QStackedWidget()
        self.tab_content.setMinimumHeight(500)
        tab_content_layout.addWidget(self.tab_content)
        
        self._content_layout.addWidget(tab_content_frame, 1)  # Stretch factor 1
        
        # Set the layout for the content widget
        self.set_content_layout(self._content_layout)
        
        # Create tab widgets
        self.create_tab_widgets()
        
        # Apply theme
        self.apply_theme()
    
    def create_header(self):
        """Create the page header"""
        header_widget = QWidget()
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(0, 0, 0, 0)
    
        # Title
        title_label = QLabel("Configuration Management")
        title_font = QFont()
    
        # FIXED: Ensure font point size is valid
        title_font.setPointSize(16)  # Changed from 20 to 16 to be safer
        title_font.setBold(True)
    
        # Double-check the font is valid before applying
        if title_font.pointSize() > 0:
            title_label.setFont(title_font)
        else:
            # Fallback to system font
            title_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #2c3e50;")
    
        title_label.setStyleSheet("color: #2c3e50;")
    
        # Save button
        self.save_button = CustomButton(
            text="Save Configuration",
            button_style="primary"
        )
        self.save_button.setToolTip("Save current configuration")
        self.save_button.setFixedWidth(150)
        self.save_button.clicked.connect(self.save_configuration)
    
        # Load button
        self.load_button = CustomButton(
            text="Load Configuration",
            button_style="secondary"
        )
        self.load_button.setToolTip("Load configuration from file")
        self.load_button.setFixedWidth(150)
        self.load_button.clicked.connect(self.load_configuration_file)
    
        # Reset button
        self.reset_button = CustomButton(
            text="Reset to Default",
            button_style="warning"
        )
        self.reset_button.setToolTip("Reset to default configuration")
        self.reset_button.setFixedWidth(150)
        self.reset_button.clicked.connect(self.reset_configuration)
    
        # Spacer
        spacer = QWidget()
        spacer.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
    
        header_layout.addWidget(title_label)
        header_layout.addWidget(spacer)
        header_layout.addWidget(self.reset_button)
        header_layout.addWidget(self.load_button)
        header_layout.addWidget(self.save_button)
    
        return header_widget
    
    def create_tab_navigation(self):
        """Create tab navigation bar"""
        nav_widget = QWidget()
        nav_layout = QHBoxLayout(nav_widget)
        nav_layout.setContentsMargins(0, 0, 0, 0)
        nav_layout.setSpacing(2)
    
        # Tab buttons - Updated to include Battery tab
        self.tab_buttons = []
        tabs = [
            ("General", "general"),
            ("House", "house"),
            ("Weather", "weather"),
            ("Location", "location"),
            ("Solar Panel", "solar"),
            ("Battery", "battery"),  # Added Battery tab
            ("Generator", "generator"),
            ("Grid", "grid")
        ]
    
        for i, (tab_name, tab_id) in enumerate(tabs):
            button = CustomButton(
                text=tab_name,
                button_style="tab"
            )
            button.setToolTip(f"Configure {tab_name.lower()} settings")
            button.setCheckable(True)
            button.setFixedHeight(45)
            button.setMinimumWidth(120)

            if i == 0:
                button.setChecked(True)
                button.set_active(True)

            # FIXED: Proper lambda with default argument
            button.clicked.connect(lambda checked=False, idx=i: self.switch_tab(idx))
        
            nav_layout.addWidget(button)
            self.tab_buttons.append(button)
    
        # Spacer
        spacer = QWidget()
        spacer.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        nav_layout.addWidget(spacer)
    
        return nav_widget
    
    def create_tab_widgets(self):
        """Create tab content widgets - load actual tab files"""
        print("\n" + "="*60)
        print("LOADING ACTUAL TAB WIDGETS")
        print("="*60)
    
        # Clear existing widgets
        while self.tab_content.count():
            widget = self.tab_content.widget(0)
            self.tab_content.removeWidget(widget)
            widget.deleteLater()
    
        self.tab_widgets = []
    
        # Check if we're in main thread
        print(f"Creating tabs in thread: {self.thread()}")
    
        # Load tabs with thread safety - Updated to include Battery tab
        tab_definitions = [
            ("General", "general_tab", "GeneralTab"),
            ("House", "house_tab", "HouseTab"),
            ("Weather", "weather_tab", "WeatherTab"),
            ("Location", "location_tab", "LocationTab"),
            ("Solar", "solar_tab", "SolarTab"),
            ("Battery", "battery_tab", "BatteryTab"),  # Added Battery tab
            ("Generator", "generator_tab", "GeneratorTab"),
            ("Grid", "grid_tab", "GridTab")
        ]
    
        for name, module_name, class_name in tab_definitions:
            try:
                print(f"\nCreating {name}Tab...")
            
                # Create tab widget in main thread
                if name == "General":
                    from ..tabs.configuration.general_tab import GeneralTab
                    tab_widget = GeneralTab(self)
                elif name == "House":
                    from ..tabs.configuration.house_tab import HouseTab
                    tab_widget = HouseTab(self)
                elif name == "Weather":
                    from ..tabs.configuration.weather_tab import WeatherTab
                    tab_widget = WeatherTab(self)
                elif name == "Location":
                    from ..tabs.configuration.location_tab import LocationTab
                    tab_widget = LocationTab(self)
                elif name == "Solar":
                    from ..tabs.configuration.solar_tab import SolarTab
                    tab_widget = SolarTab(self)
                elif name == "Battery":  # Added Battery tab
                    from ..tabs.configuration.battery_tab import BatteryTab
                    tab_widget = BatteryTab(self)
                    # Connect the configuration changed signal
                    tab_widget.configuration_changed.connect(self.on_tab_configuration_changed)
                elif name == "Generator":
                    from ..tabs.configuration.generator_tab import GeneratorTab
                    tab_widget = GeneratorTab(self)
                elif name == "Grid":
                    from ..tabs.configuration.grid_tab import GridTab
                    tab_widget = GridTab(self)
            
                # Force widget to show immediately (helps with thread detection)
                tab_widget.show()
                tab_widget.setVisible(True)
            
                self.tab_content.addWidget(tab_widget)
                self.tab_widgets.append(tab_widget)
            
                print(f"✓ Created {name}Tab (thread: {tab_widget.thread()})")
            
            except Exception as e:
                print(f"✗ Error creating {name}Tab: {e}")
                import traceback
                traceback.print_exc()
                self.add_fallback_tab(name, str(e))
    
        print(f"\n✓ Total tabs loaded: {self.tab_content.count()}")
        print("="*60)
    
        # Show first tab
        if self.tab_content.count() > 0:
            self.tab_content.setCurrentIndex(0)
    
    def add_fallback_tab(self, name, error):
        """Add a fallback tab when actual tab fails to load"""
        fallback = QWidget()
        layout = QVBoxLayout(fallback)
        layout.setContentsMargins(20, 20, 20, 20)
        
        label = QLabel(f"{name} Configuration\n\nError loading tab:\n{error}")
        label.setAlignment(Qt.AlignCenter)
        label.setWordWrap(True)
        label.setStyleSheet("color: #e74c3c; font-size: 14px;")
        
        layout.addWidget(label)
        layout.addStretch()
        
        self.tab_content.addWidget(fallback)
        self.tab_widgets.append(fallback)
    
    def switch_tab(self, index):
        """Switch to specified tab"""
        print(f"\n🎯 DEBUG SWITCH_TAB CALLED")
        print(f"   Index: {index}")
        tab_names = ['General', 'House', 'Weather', 'Location', 'Solar', 'Battery', 'Generator', 'Grid']
        print(f"   Tab name: {tab_names[index]}")
        print(f"   Called from thread: {self.thread()}")
        print(f"   Current tab index: {self.current_tab_index}")
        print(f"   Tab content count: {self.tab_content.count()}")
    
        if 0 <= index < self.tab_content.count():
            # Update tab buttons
            for i, button in enumerate(self.tab_buttons):
                is_active = (i == index)
                button.setChecked(is_active)
                button.set_active(is_active)
                print(f"   Button {i}: {'ACTIVE' if is_active else 'inactive'}")
        
            # Switch tab content
            self.tab_content.setCurrentIndex(index)
            self.current_tab_index = index
        
            print(f"   ✓ Successfully switched to tab {index}")
        else:
            print(f"   ✗ Invalid tab index: {index}")
    
    def load_default_config(self):
        """Load default configuration - Updated to include battery settings"""
        print("Loading default configuration...")
        self.config_data = {
            'general': {
                'num_houses': 50,
                'simulation_days': 30,
                'timestep_minutes': 15,
                'enable_real_weather': True,
                'enable_forecasting': True
            },
            'house': {
                'base_load_mean': 0.5,
                'base_load_std': 0.1,
                'ev_penetration': 0.3,
                'solar_penetration': 0.5
            },
            'weather': {
                'use_real_data': True,
                'location_lat': 40.7128,
                'location_lon': -74.0060,
                'api_key': '',
                'cache_enabled': True
            },
            'location': {
                'city': 'New York',
                'country': 'USA',
                'timezone': 'America/New_York',
                'elevation': 10
            },
            'solar': {
                'default_capacity_kw': 5.0,
                'default_tilt': 30,
                'default_azimuth': 180,
                'panel_efficiency': 0.18,
                'inverter_efficiency': 0.96
            },
            'battery': {  # Added battery default configuration
                'total_capacity_kwh': 500,
                'num_batteries': 50,
                'avg_battery_size_kwh': 10,
                'size_distribution': 'normal',
                'battery_penetration': 0.3,
                'initial_soc': 0.5,
                'battery_chemistry': 'lithium_nmc',
                'nominal_voltage': 48,
                'depth_of_discharge': 0.9,
                'temp_min': -10,
                'temp_max': 45,
                'self_discharge_rate': 0.03,
                'charge_efficiency': 0.95,
                'discharge_efficiency': 0.95,
                'max_charge_rate_kw': 5,
                'max_discharge_rate_kw': 5,
                'c_rate': 0.5,
                'capital_cost': 300,
                'om_cost': 15,
                'cycle_life': 5000,
                'calendar_life': 10,
                'degradation_rate': 0.025,
                'warranty_period': 10,
                'battery_types': [
                    ["Tesla Powerwall 2", 13.5, "Lithium-ion (NMC)", 90, 10000, 15, 450, 7],
                    ["LG Chem RESU", 9.8, "Lithium-ion (NMC)", 95, 6000, 10, 650, 5],
                    ["BYD B-Box", 10.2, "Lithium-ion (LFP)", 92, 8000, 15, 350, 5],
                    ["Sonnen Eco", 10, "Lithium-ion (LFP)", 96, 10000, 20, 850, 4.5]
                ]
            },
            'generator': {
                'capacity_kw': 100,
                'fuel_type': 'diesel',
                'fuel_cost_per_kwh': 0.25,
                'minimum_load': 0.3,
                'startup_time': 5
            },
            'grid': {
                'import_price_peak': 0.25,
                'import_price_offpeak': 0.15,
                'export_price': 0.08,
                'grid_capacity_kw': 1000,
                'blackout_probability': 0.01
            }
        }
        
        # Update tabs with default config
        QTimer.singleShot(100, self.update_tabs_from_config)  # Delay to avoid thread issues
    
    def load_saved_config(self):
        """Load saved configuration from QSettings"""
        settings = QSettings("SmartGrid", "Optimization")
        
        if settings.contains("configuration"):
            try:
                config_str = settings.value("configuration")
                saved_config = json.loads(config_str)
                self.config_data.update(saved_config)
                print("✓ Loaded saved configuration")
            except Exception as e:
                print(f"✗ Failed to load saved configuration: {e}")
    
    def update_tabs_from_config(self):
        """Update all tabs with current configuration"""
        print("Updating tabs from configuration...")
        for i, tab in enumerate(self.tab_widgets):
            if hasattr(tab, 'update_from_config'):
                try:
                    tab.update_from_config(self.config_data)
                    print(f"  ✓ Updated tab {i}")
                except Exception as e:
                    print(f"  ✗ Error updating tab {i}: {e}")
    
    def on_tab_configuration_changed(self, section, data):
        """Handle configuration changes from tabs"""
        print(f"Configuration changed in section: {section}")
        self.config_data[section] = data
        self.unsaved_changes = True
        self.configuration_changed.emit(self.config_data)
        
        # Update save button appearance
        self.save_button.set_button_style("primary")
        self.save_button.set_text("Save Configuration*")
    
    def save_configuration(self):
        """Save configuration to file"""
        try:
            # Update config from all tabs
            self.update_config_from_tabs()
            
            # Save to QSettings
            settings = QSettings("SmartGrid", "Optimization")
            settings.setValue("configuration", json.dumps(self.config_data))
            
            # Ask for file location
            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "Save Configuration",
                os.path.expanduser("~/smartgrid_config.json"),
                "JSON Files (*.json);;All Files (*)"
            )
            
            if file_path:
                with open(file_path, 'w') as f:
                    json.dump(self.config_data, f, indent=4)
                
                self.unsaved_changes = False
                self.save_button.set_text("Save Configuration")
                self.save_button.set_button_style("success")
                
                self.configuration_saved.emit(file_path)
                
                QMessageBox.information(
                    self,
                    "Configuration Saved",
                    f"Configuration saved successfully to:\n{file_path}"
                )
            
        except Exception as e:
            QMessageBox.critical(
                self,
                "Save Failed",
                f"Failed to save configuration:\n{str(e)}"
            )
    
    def load_configuration_file(self):
        """Load configuration from file"""
        try:
            file_path, _ = QFileDialog.getOpenFileName(
                self,
                "Load Configuration",
                os.path.expanduser("~"),
                "JSON Files (*.json);;All Files (*)"
            )
            
            if file_path and os.path.exists(file_path):
                with open(file_path, 'r') as f:
                    loaded_config = json.load(f)
                
                # Merge with current config
                self.config_data.update(loaded_config)
                self.update_tabs_from_config()
                
                # Save to QSettings
                settings = QSettings("SmartGrid", "Optimization")
                settings.setValue("configuration", json.dumps(self.config_data))
                
                self.unsaved_changes = False
                
                QMessageBox.information(
                    self,
                    "Configuration Loaded",
                    f"Configuration loaded successfully from:\n{file_path}"
                )
                
                self.configuration_changed.emit(self.config_data)
            
        except Exception as e:
            QMessageBox.critical(
                self,
                "Load Failed",
                f"Failed to load configuration:\n{str(e)}"
            )
    
    def reset_configuration(self):
        """Reset configuration to defaults"""
        reply = QMessageBox.question(
            self,
            "Reset Configuration",
            "Are you sure you want to reset all configuration to default values?\n"
            "Any unsaved changes will be lost.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.load_default_config()
            self.unsaved_changes = False
            self.save_button.set_text("Save Configuration")
            self.save_button.set_button_style("primary")
            
            self.configuration_changed.emit(self.config_data)
    
    def update_config_from_tabs(self):
        """Update configuration from all tabs"""
        print("Updating config from tabs...")
        
        # Updated to include battery section
        sections = ['general', 'house', 'weather', 'location', 'solar', 'battery', 'generator', 'grid']
        
        for i, tab in enumerate(self.tab_widgets):
            if i < len(sections) and hasattr(tab, 'get_config'):
                try:
                    config = tab.get_config()
                    self.config_data[sections[i]] = config
                    print(f"✓ Got config from {sections[i]} tab")
                except Exception as e:
                    print(f"✗ Error getting config from {sections[i]} tab: {e}")
    
    def get_configuration(self):
        """Get current configuration"""
        self.update_config_from_tabs()
        return self.config_data

    def house_tab_debug(self, index):
        """Special debug for House tab"""
        print("\n🔍 HOUSE TAB DEBUG")
        print(f"   Button clicked! Index: {index}")
        print(f"   self.house_tab exists: {hasattr(self, 'house_tab')}")
        if hasattr(self, 'house_tab'):
            print(f"   house_tab type: {type(self.house_tab)}")
            print(f"   house_tab visible: {self.house_tab.isVisible()}")
            print(f"   house_tab size: {self.house_tab.size()}")
    
        # Then call normal switch
        self.switch_tab(index)
    
    def apply_theme(self):
        """Apply theme to the page"""
        pass
