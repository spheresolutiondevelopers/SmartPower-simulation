# src/ui/tabs/configuration/solar_tab.py
"""
Solar Panel Configuration Tab - Enhanced with Color Scheme
All data loaded from CSV via business logic model
"""

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QSpinBox, QDoubleSpinBox, QCheckBox, QComboBox,
                               QGroupBox, QFormLayout, QScrollArea, QFrame,
                               QPushButton, QLineEdit, QTableWidget, QTableWidgetItem,
                               QHeaderView, QSlider, QProgressBar)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QDoubleValidator, QColor
import sys
import os
import pandas as pd

# Add models directory to path for CSV manager
current_dir = os.path.dirname(os.path.abspath(__file__))
models_dir = os.path.join(current_dir, "..", "..", "..", "models")
if models_dir not in sys.path:
    sys.path.append(models_dir)

class SolarTab(QWidget):
    """Solar panel configuration tab with CSV-based data management"""
    
    configuration_changed = Signal(str, dict)
    save_requested = Signal()
    load_requested = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.config = {}
        self.panel_types = []
        self.csv_manager = None
        
        self.setup_ui()
        self.initialize_csv_manager()
        self.load_all_data_from_csv()
        self.apply_color_scheme()
    
    def initialize_csv_manager(self):
        """Initialize the CSV manager"""
        try:
            from src.models.solar_csv_manager import SolarCSVManager
            # Initialize CSV manager with proper data path
            current_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.join(current_dir, "..", "..", "..")
            data_dir = os.path.join(project_root, "data", "raw", "solar")
            self.csv_manager = SolarCSVManager(data_dir)
            print(f"✓ CSV Manager initialized: {data_dir}")
        except ImportError as e:
            print(f"✗ Error importing CSV manager: {e}")
            # Create fallback manager
            self.csv_manager = self.create_fallback_manager()
        except Exception as e:
            print(f"✗ Error initializing CSV manager: {e}")
            self.csv_manager = self.create_fallback_manager()
    
    def create_fallback_manager(self):
        """Create a fallback manager when CSV manager fails to load"""
        class FallbackCSVManager:
            def __init__(self):
                self.initialized = False
                self.base_data_dir = os.path.join("data", "raw", "solar")
                print("⚠ Using fallback CSV manager")
            
            def load_all_configurations(self):
                # Return empty config to trigger UI defaults
                return {}
            
            def save_all_configurations(self, config):
                print("⚠ Fallback: Cannot save to CSV")
            
            def load_panel_types(self):
                # Return empty list
                return []
        
        return FallbackCSVManager()
    
    def load_all_data_from_csv(self):
        """Load all data from CSV files"""
        try:
            if not self.csv_manager:
                raise Exception("CSV manager not initialized")
            
            # Load all configurations from CSV
            csv_config = self.csv_manager.load_all_configurations()
            
            if csv_config:
                # Update UI with loaded data
                self.update_ui_from_csv_config(csv_config)
                
                # Load panel types
                self.panel_types = csv_config.get('panel_types', [])
                self.update_types_table()
                
                print("✓ Data loaded from CSV successfully")
            else:
                print("⚠ No data loaded from CSV, using UI defaults")
                self.set_ui_defaults()
                
        except Exception as e:
            print(f"✗ Error loading from CSV: {e}")
            # Set UI defaults if CSV loading fails
            self.set_ui_defaults()
    
    def update_ui_from_csv_config(self, csv_config):
        """Update UI widgets from CSV configuration"""
        # System Configuration
        system_config = csv_config.get('system', {})
        if system_config:
            self.update_system_widgets(system_config)
        
        # Panel Specifications
        panel_config = csv_config.get('panel', {})
        if panel_config:
            self.update_panel_widgets(panel_config)
        
        # Orientation & Tracking
        orientation_config = csv_config.get('orientation', {})
        if orientation_config:
            self.update_orientation_widgets(orientation_config)
        
        # Performance Settings
        performance_config = csv_config.get('performance', {})
        if performance_config:
            self.update_performance_widgets(performance_config)
        
        # Update performance estimate after loading all data
        self.update_performance_estimate()
    
    def update_system_widgets(self, system_config):
        """Update system configuration widgets"""
        # Total Capacity
        if 'Total Capacity' in system_config:
            value = float(system_config['Total Capacity'].get('value', 250))
            self.capacity_spin.setValue(value)
        
        # Number of Systems
        if 'Number of Systems' in system_config:
            value = int(system_config['Number of Systems'].get('value', 50))
            self.systems_spin.setValue(value)
        
        # Average System Size
        if 'Average System Size' in system_config:
            value = float(system_config['Average System Size'].get('value', 5))
            self.avg_size_spin.setValue(value)
        
        # Size Distribution
        if 'Size Distribution' in system_config:
            value = system_config['Size Distribution'].get('value', 'Normal Distribution')
            self.distribution_combo.setCurrentText(self.add_distribution_emoji(value))
        
        # Solar Penetration
        if 'Solar Penetration' in system_config:
            value = float(system_config['Solar Penetration'].get('value', 50))
            self.penetration_spin.setValue(value)
            self.penetration_slider.setValue(value)
    
    def update_panel_widgets(self, panel_config):
        """Update panel specification widgets"""
        # Panel Efficiency
        if 'Panel Efficiency' in panel_config:
            value = float(panel_config['Panel Efficiency'].get('value', 18))
            self.efficiency_spin.setValue(value)
        
        # Temperature Coefficient
        if 'Temperature Coefficient' in panel_config:
            value = float(panel_config['Temperature Coefficient'].get('value', -0.004))
            self.temp_coeff_spin.setValue(value)
        
        # Panel Technology
        if 'Panel Technology' in panel_config:
            value = panel_config['Panel Technology'].get('value', 'Monocrystalline Silicon')
            self.technology_combo.setCurrentText(self.add_technology_emoji(value))
        
        # Annual Degradation
        if 'Annual Degradation' in panel_config:
            value = float(panel_config['Annual Degradation'].get('value', 0.5))
            self.degradation_spin.setValue(value)
        
        # Soiling Losses
        if 'Soiling Losses' in panel_config:
            value = float(panel_config['Soiling Losses'].get('value', 2))
            self.soiling_spin.setValue(value)
    
    def update_orientation_widgets(self, orientation_config):
        """Update orientation and tracking widgets"""
        # Tilt Angle
        if 'Tilt Angle' in orientation_config:
            value = float(orientation_config['Tilt Angle'].get('value', 30))
            self.tilt_spin.setValue(value)
            self.tilt_slider.setValue(value)
        
        # Azimuth Angle
        if 'Azimuth Angle' in orientation_config:
            value = float(orientation_config['Azimuth Angle'].get('value', 180))
            self.azimuth_spin.setValue(value)
            self.azimuth_slider.setValue(value)
        
        # Tracking System
        if 'Tracking System' in orientation_config:
            value = orientation_config['Tracking System'].get('value', 'Fixed')
            self.tracking_combo.setCurrentText(self.add_tracking_emoji(value))
        
        # Shading Losses
        if 'Shading Losses' in orientation_config:
            value = float(orientation_config['Shading Losses'].get('value', 5))
            self.shading_spin.setValue(value)
    
    def update_performance_widgets(self, performance_config):
        """Update performance settings widgets"""
        # Inverter Efficiency
        if 'Inverter Efficiency' in performance_config:
            value = float(performance_config['Inverter Efficiency'].get('value', 96))
            self.inverter_spin.setValue(value)
        
        # System Losses
        if 'System Losses' in performance_config:
            value = float(performance_config['System Losses'].get('value', 14))
            self.system_losses_spin.setValue(value)
    
    def set_ui_defaults(self):
        """Set default values in UI widgets"""
        # System Configuration
        self.capacity_spin.setValue(250)
        self.systems_spin.setValue(50)
        self.avg_size_spin.setValue(5)
        self.distribution_combo.setCurrentText("📈 Normal Distribution")
        self.penetration_spin.setValue(50)
        self.penetration_slider.setValue(50)
        
        # Panel Specifications
        self.efficiency_spin.setValue(18.0)
        self.temp_coeff_spin.setValue(-0.004)
        self.technology_combo.setCurrentText("🔷 Monocrystalline Silicon")
        self.degradation_spin.setValue(0.5)
        self.soiling_spin.setValue(2.0)
        
        # Orientation & Tracking
        self.tilt_spin.setValue(30)
        self.tilt_slider.setValue(30)
        self.azimuth_spin.setValue(180)
        self.azimuth_slider.setValue(180)
        self.tracking_combo.setCurrentText("⏹️ Fixed")
        self.shading_spin.setValue(5.0)
        
        # Performance Settings
        self.inverter_spin.setValue(96.0)
        self.system_losses_spin.setValue(14.0)
        
        # Load default panel types
        self.load_default_panel_types()
        self.update_performance_estimate()
    
    def load_default_panel_types(self):
        """Load default panel types when CSV fails"""
        default_panels = [
            ["SunPower Maxeon 3", 400, 22.6, -0.29, "Monocrystalline Silicon", 0.85],
            ["LG Neon R", 380, 22.0, -0.30, "Monocrystalline Silicon", 0.78],
            ["Panasonic HIT", 370, 21.2, -0.26, "HJT", 0.82],
            ["REC Alpha Pure", 410, 22.3, -0.24, "PERC", 0.72],
            ["Jinko Tiger Pro", 585, 21.4, -0.35, "Monocrystalline Silicon", 0.65],
            ["Trina Vertex", 550, 21.1, -0.34, "Monocrystalline Silicon", 0.62],
            ["Canadian Solar HiDM", 445, 21.3, -0.34, "Monocrystalline Silicon", 0.68],
            ["First Solar Series 6", 460, 18.6, -0.28, "Thin Film (CdTe)", 0.58],
            ["Q Cells Q.PEAK DUO", 400, 20.6, -0.34, "Monocrystalline Silicon", 0.70],
            ["Longi Hi-MO 5", 540, 21.3, -0.35, "Monocrystalline Silicon", 0.60]
        ]
        
        # Add emojis to panel types
        emoji_panels = []
        for panel in default_panels:
            emoji_model = self.add_model_emoji(panel[0])
            emoji_panels.append([emoji_model] + panel[1:])
        
        self.panel_types = emoji_panels
        self.update_types_table()
    
    def save_data_to_csv(self):
        """Save current data to CSV files"""
        try:
            if not self.csv_manager:
                print("✗ CSV manager not initialized")
                return
            
            # Get current configuration in CSV format
            csv_config = self.get_csv_format_config()
            
            # Save to CSV
            self.csv_manager.save_all_configurations(csv_config)
            
            print("✓ Data saved to CSV successfully!")
            
            # Update panel types in CSV
            self.csv_manager.save_panel_types(self.get_clean_panel_types())
            
        except Exception as e:
            print(f"✗ Error saving to CSV: {e}")
    
    def get_csv_format_config(self):
        """Get current configuration in CSV format"""
        config = {
            'system': {},
            'panel': {},
            'orientation': {},
            'performance': {}
        }
        
        # System Configuration
        config['system']['Total Capacity'] = self.capacity_spin.value()
        config['system']['Number of Systems'] = self.systems_spin.value()
        config['system']['Average System Size'] = self.avg_size_spin.value()
        
        # Remove emoji from distribution
        dist_text = self.distribution_combo.currentText()
        clean_dist = dist_text.replace("📊 ", "").replace("📈 ", "").replace("📉 ", "").replace("⚙️ ", "")
        config['system']['Size Distribution'] = clean_dist
        
        config['system']['Solar Penetration'] = self.penetration_spin.value()
        
        # Panel Specifications
        config['panel']['Panel Efficiency'] = self.efficiency_spin.value()
        config['panel']['Temperature Coefficient'] = self.temp_coeff_spin.value()
        
        # Remove emoji from technology
        tech_text = self.technology_combo.currentText()
        clean_tech = tech_text.replace("🔷 ", "").replace("🔶 ", "").replace("💠 ", "")
        clean_tech = clean_tech.replace("🔸 ", "").replace("✨ ", "").replace("💎 ", "").replace("🔄 ", "")
        config['panel']['Panel Technology'] = clean_tech
        
        config['panel']['Annual Degradation'] = self.degradation_spin.value()
        config['panel']['Soiling Losses'] = self.soiling_spin.value()
        
        # Orientation & Tracking
        config['orientation']['Tilt Angle'] = self.tilt_spin.value()
        config['orientation']['Azimuth Angle'] = self.azimuth_spin.value()
        
        # Remove emoji from tracking
        track_text = self.tracking_combo.currentText()
        clean_track = track_text.replace("⏹️ ", "").replace("↔️ ", "").replace("↕️ ", "").replace("🔄 ", "")
        config['orientation']['Tracking System'] = clean_track
        
        config['orientation']['Shading Losses'] = self.shading_spin.value()
        
        # Performance Settings
        config['performance']['Inverter Efficiency'] = self.inverter_spin.value()
        config['performance']['System Losses'] = self.system_losses_spin.value()
        
        return config
    
    def get_clean_panel_types(self):
        """Get panel types without emojis for CSV storage"""
        clean_panels = []
        for panel in self.panel_types:
            clean_panel = []
            for i, item in enumerate(panel):
                if i == 0:  # Model name
                    clean_item = str(item).replace("🔷", "").replace("🔶", "").replace("💎", "").replace("✨", "").replace("💠", "").strip()
                else:
                    clean_item = item
                clean_panel.append(clean_item)
            clean_panels.append(clean_panel)
        return clean_panels
    
    def setup_ui(self):
        """Setup the solar tab UI"""
        # Main layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(15)
        
        # Add CSV management buttons at the top
        csv_management_group = self.create_csv_management_group()
        main_layout.addWidget(csv_management_group)
        
        # Scroll area with sun gradient background
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("""
            QScrollArea {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #fffbeb, stop:0.5 #fef3c7, stop:1 #fefce8);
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
        
        # System Configuration - Orange/Yellow theme
        system_group = self.create_colored_system_group()
        content_layout.addWidget(system_group)
        
        # Panel Specifications - Blue theme
        panel_group = self.create_colored_panel_group()
        content_layout.addWidget(panel_group)
        
        # Orientation & Tracking - Green theme
        orientation_group = self.create_colored_orientation_group()
        content_layout.addWidget(orientation_group)
        
        # Performance Settings - Purple theme
        performance_group = self.create_colored_performance_group()
        content_layout.addWidget(performance_group)
        
        # Panel Types Database - Tech Blue theme
        types_group = self.create_colored_types_group()
        content_layout.addWidget(types_group)
        
        # Spacer
        content_layout.addStretch()
        
        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll)
    
    def create_csv_management_group(self):
        """Create CSV management button group"""
        group = QGroupBox("💾 CSV Data Management")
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
        
        layout = QHBoxLayout()
        layout.setContentsMargins(12, 15, 12, 12)
        layout.setSpacing(10)
        
        # Save to CSV button - Green
        save_button = QPushButton("💾 Save to CSV")
        save_button.clicked.connect(self.save_data_to_csv)
        save_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #10b981, stop:1 #059669);
                color: white;
                font-weight: 600;
                font-size: 12px;
                border-radius: 6px;
                border: none;
                padding: 10px 20px;
                min-height: 36px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #34d399, stop:1 #10b981);
            }
            QPushButton:pressed {
                background: #059669;
            }
        """)
        
        # Load from CSV button - Blue
        load_button = QPushButton("🔄 Load from CSV")
        load_button.clicked.connect(self.load_all_data_from_csv)
        load_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #3b82f6, stop:1 #2563eb);
                color: white;
                font-weight: 600;
                font-size: 12px;
                border-radius: 6px;
                border: none;
                padding: 10px 20px;
                min-height: 36px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #60a5fa, stop:1 #3b82f6);
            }
            QPushButton:pressed {
                background: #2563eb;
            }
        """)
        
        # Export CSV button - Purple
        export_button = QPushButton("📤 Export All Data")
        export_button.clicked.connect(self.export_all_data)
        export_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #8b5cf6, stop:1 #7c3aed);
                color: white;
                font-weight: 600;
                font-size: 12px;
                border-radius: 6px;
                border: none;
                padding: 10px 20px;
                min-height: 36px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #a78bfa, stop:1 #8b5cf6);
            }
            QPushButton:pressed {
                background: #7c3aed;
            }
        """)
        
        layout.addWidget(save_button)
        layout.addWidget(load_button)
        layout.addWidget(export_button)
        layout.addStretch()
        
        group.setLayout(layout)
        return group
    
    def create_colored_system_group(self):
        """Create system configuration group with orange/yellow theme"""
        group = QGroupBox("☀️ System Configuration")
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
        
        # Total capacity - Orange/Yellow
        self.capacity_spin = self.create_colored_double_spinbox(0, " kW", "#f59e0b", 0, 10000)
        self.capacity_spin.setDecimals(0)
        self.capacity_spin.setSingleStep(10)
        layout.addRow("Total Capacity:", self.capacity_spin)
        
        # Number of systems - Orange/Yellow
        self.systems_spin = self.create_colored_spinbox(0, " systems", "#f59e0b", 1, 1000)
        layout.addRow("Number of Systems:", self.systems_spin)
        
        # Average system size - Orange/Yellow
        self.avg_size_spin = self.create_colored_double_spinbox(0, " kW", "#f59e0b", 1, 100)
        self.avg_size_spin.setDecimals(1)
        self.avg_size_spin.setSingleStep(0.5)
        layout.addRow("Average System Size:", self.avg_size_spin)
        
        # Distribution type - Orange/Yellow combo
        self.distribution_combo = self.create_colored_combobox([
            "📊 Uniform",
            "📈 Normal Distribution", 
            "📉 Log-normal",
            "⚙️ Custom Distribution"
        ], "", "#f59e0b")
        layout.addRow("Size Distribution:", self.distribution_combo)
        
        # Penetration rate with slider - Orange/Yellow
        penetration_layout = QHBoxLayout()
        penetration_layout.setSpacing(10)
        
        self.penetration_spin = self.create_colored_double_spinbox(0, " %", "#f59e0b", 0, 100)
        self.penetration_spin.setDecimals(0)
        
        self.penetration_slider = QSlider(Qt.Horizontal)
        self.penetration_slider.setRange(0, 100)
        self.penetration_slider.setValue(0)
        self.penetration_slider.valueChanged.connect(self.on_penetration_slider_changed)
        self.penetration_slider.setStyleSheet("""
            QSlider::groove:horizontal {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #fef3c7, stop:0.5 #fbbf24, stop:1 #f59e0b);
                height: 6px;
                border-radius: 3px;
            }
            QSlider::handle:horizontal {
                background: white;
                border: 2px solid #d97706;
                width: 18px;
                height: 18px;
                border-radius: 9px;
                margin: -6px 0;
            }
            QSlider::handle:horizontal:hover {
                background: #fef3c7;
                border: 2px solid #b45309;
            }
        """)
        
        penetration_layout.addWidget(self.penetration_spin)
        penetration_layout.addWidget(self.penetration_slider)
        layout.addRow("Solar Penetration:", penetration_layout)
        
        group.setLayout(layout)
        return group
    
    def create_colored_panel_group(self):
        """Create panel specifications group with blue theme"""
        group = QGroupBox("🔬 Panel Specifications")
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
        
        layout = QFormLayout()
        layout.setVerticalSpacing(10)
        layout.setHorizontalSpacing(20)
        layout.setContentsMargins(12, 15, 12, 12)
        
        # Panel efficiency - Blue
        self.efficiency_spin = self.create_colored_double_spinbox(0, " %", "#0ea5e9", 5, 30)
        self.efficiency_spin.setDecimals(1)
        self.efficiency_spin.setSingleStep(0.5)
        layout.addRow("Panel Efficiency:", self.efficiency_spin)
        
        # Temperature coefficient - Blue
        self.temp_coeff_spin = self.create_colored_double_spinbox(0, " %/°C", "#0ea5e9", -1, 0)
        self.temp_coeff_spin.setDecimals(3)
        self.temp_coeff_spin.setSingleStep(0.001)
        layout.addRow("Temperature Coefficient:", self.temp_coeff_spin)
        
        # Panel technology - Blue combo
        self.technology_combo = self.create_colored_combobox([
            "🔷 Monocrystalline Silicon",
            "🔶 Polycrystalline Silicon", 
            "💠 Thin Film (CdTe)",
            "🔸 Thin Film (CIGS)",
            "✨ PERC",
            "💎 HJT",
            "🔄 Bifacial"
        ], "", "#0ea5e9")
        self.technology_combo.currentTextChanged.connect(self.on_technology_changed)
        layout.addRow("Panel Technology:", self.technology_combo)
        
        # Degradation rate - Blue
        self.degradation_spin = self.create_colored_double_spinbox(0, " %/year", "#0ea5e9", 0, 5)
        self.degradation_spin.setDecimals(2)
        self.degradation_spin.setSingleStep(0.1)
        layout.addRow("Annual Degradation:", self.degradation_spin)
        
        # Soiling loss - Blue
        self.soiling_spin = self.create_colored_double_spinbox(0, " %", "#0ea5e9", 0, 10)
        self.soiling_spin.setDecimals(1)
        self.soiling_spin.setSingleStep(0.5)
        layout.addRow("Soiling Losses:", self.soiling_spin)
        
        group.setLayout(layout)
        return group
    
    def create_colored_orientation_group(self):
        """Create orientation & tracking group with green theme"""
        group = QGroupBox("🧭 Orientation & Tracking")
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
        
        # Tilt angle with slider - Green
        tilt_layout = QHBoxLayout()
        tilt_layout.setSpacing(10)
        
        self.tilt_spin = self.create_colored_double_spinbox(0, " °", "#22c55e", 0, 90)
        self.tilt_spin.setDecimals(0)
        
        self.tilt_slider = QSlider(Qt.Horizontal)
        self.tilt_slider.setRange(0, 90)
        self.tilt_slider.setValue(0)
        self.tilt_slider.valueChanged.connect(self.on_tilt_slider_changed)
        self.tilt_slider.setStyleSheet("""
            QSlider::groove:horizontal {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #bbf7d0, stop:0.5 #4ade80, stop:1 #22c55e);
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
        
        tilt_layout.addWidget(self.tilt_spin)
        tilt_layout.addWidget(self.tilt_slider)
        layout.addRow("Tilt Angle:", tilt_layout)
        
        # Azimuth angle with slider - Green
        azimuth_layout = QHBoxLayout()
        azimuth_layout.setSpacing(10)
        
        self.azimuth_spin = self.create_colored_double_spinbox(0, " °", "#22c55e", 0, 360)
        self.azimuth_spin.setDecimals(0)
        
        self.azimuth_slider = QSlider(Qt.Horizontal)
        self.azimuth_slider.setRange(0, 360)
        self.azimuth_slider.setValue(0)
        self.azimuth_slider.valueChanged.connect(self.on_azimuth_slider_changed)
        self.azimuth_slider.setStyleSheet("""
            QSlider::groove:horizontal {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #bbf7d0, stop:0.3 #4ade80, stop:0.7 #22c55e, stop:1 #16a34a);
                height: 6px;
                border-radius: 3px;
            }
            QSlider::handle:horizontal {
                background: white;
                border: 2px solid #15803d;
                width: 18px;
                height: 18px;
                border-radius: 9px;
                margin: -6px 0;
            }
            QSlider::handle:horizontal:hover {
                background: #dcfce7;
                border: 2px solid #166534;
            }
        """)
        
        azimuth_layout.addWidget(self.azimuth_spin)
        azimuth_layout.addWidget(self.azimuth_slider)
        layout.addRow("Azimuth Angle:", azimuth_layout)
        
        # Tracking system - Green combo
        self.tracking_combo = self.create_colored_combobox([
            "⏹️ Fixed",
            "↔️ Single-Axis Tracking",
            "↕️ Dual-Axis Tracking",
            "🔄 Seasonal Adjustment"
        ], "", "#22c55e")
        layout.addRow("Tracking System:", self.tracking_combo)
        
        # Shading factor - Green
        self.shading_spin = self.create_colored_double_spinbox(0, " %", "#22c55e", 0, 100)
        self.shading_spin.setDecimals(1)
        self.shading_spin.setSingleStep(0.5)
        layout.addRow("Shading Losses:", self.shading_spin)
        
        group.setLayout(layout)
        return group
    
    def create_colored_performance_group(self):
        """Create performance settings group with purple theme"""
        group = QGroupBox("📊 Performance Settings")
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
        
        # Inverter efficiency - Purple
        self.inverter_spin = self.create_colored_double_spinbox(0, " %", "#a855f7", 85, 99)
        self.inverter_spin.setDecimals(1)
        self.inverter_spin.setSingleStep(0.5)
        layout.addRow("Inverter Efficiency:", self.inverter_spin)
        
        # System losses - Purple
        self.system_losses_spin = self.create_colored_double_spinbox(0, " %", "#a855f7", 0, 20)
        self.system_losses_spin.setDecimals(1)
        self.system_losses_spin.setSingleStep(0.5)
        layout.addRow("System Losses:", self.system_losses_spin)
        
        # Performance ratio with colored bar
        performance_layout = QHBoxLayout()
        performance_layout.setSpacing(10)
        
        self.performance_ratio_label = QLabel("0.0 %")
        self.performance_ratio_label.setStyleSheet("""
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
        
        self.performance_bar = QProgressBar()
        self.performance_bar.setRange(0, 100)
        self.performance_bar.setValue(0)
        self.performance_bar.setTextVisible(False)
        self.performance_bar.setStyleSheet("""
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
        
        performance_layout.addWidget(self.performance_ratio_label)
        performance_layout.addWidget(self.performance_bar)
        layout.addRow("Performance Ratio:", performance_layout)
        
        # Estimated annual yield with styled label
        self.yield_label = QLabel("Calculating...")
        self.yield_label.setStyleSheet("""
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
        layout.addRow("Estimated Annual Yield:", self.yield_label)
        
        # Update performance button - Orange/Yellow
        self.update_button = QPushButton("🔄 Update Performance Estimate")
        self.update_button.clicked.connect(self.update_performance_estimate)
        self.update_button.setFixedHeight(34)
        self.update_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #f59e0b, stop:1 #d97706);
                color: white;
                font-weight: 600;
                font-size: 12px;
                border-radius: 4px;
                border: none;
                padding: 0px 16px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #fbbf24, stop:1 #f59e0b);
            }
            QPushButton:pressed {
                background: #d97706;
            }
        """)
        layout.addRow("", self.update_button)
        
        group.setLayout(layout)
        return group
    
    def create_colored_types_group(self):
        """Create panel types database group with tech blue theme"""
        group = QGroupBox("📋 Panel Types Database")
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
        
        layout = QVBoxLayout()
        layout.setContentsMargins(12, 15, 12, 12)
        layout.setSpacing(10)
        
        # Panel types table with enhanced styling
        self.types_table = QTableWidget()
        self.types_table.setColumnCount(6)
        self.types_table.setHorizontalHeaderLabels([
            "📝 Model", "⚡ Power (W)", "📈 Efficiency (%)", 
            "🌡️ Temp Coeff (%/°C)", "🔧 Technology", "💰 Price ($/W)"
        ])
        self.types_table.horizontalHeader().setStretchLastSection(True)
        self.types_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.types_table.setMinimumHeight(180)
        self.types_table.itemSelectionChanged.connect(self.on_panel_selected)
        
        # Style the table
        self.types_table.setStyleSheet("""
            QTableWidget {
                background: white;
                border: 1px solid #c7d2fe;
                border-radius: 6px;
                gridline-color: #e0e7ff;
                alternate-background-color: #eef2ff;
                selection-background-color: #e0e7ff;
                selection-color: #3730a3;
                font-size: 11px;
            }
            QTableWidget::item {
                padding: 6px 8px;
                border-bottom: 1px solid #e0e7ff;
            }
            QTableWidget::item:selected {
                background-color: #e0e7ff;
                color: #3730a3;
                font-weight: 600;
            }
            QHeaderView::section {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #6366f1, stop:1 #4f46e5);
                color: white;
                padding: 8px 8px;
                border: none;
                font-weight: 600;
                font-size: 11px;
            }
            QTableWidget QScrollBar:vertical {
                background-color: #eef2ff;
                width: 8px;
                border-radius: 4px;
            }
            QTableWidget QScrollBar::handle:vertical {
                background-color: #a5b4fc;
                border-radius: 4px;
                min-height: 20px;
            }
        """)
        
        layout.addWidget(self.types_table)
        
        # Colorful buttons for panel management
        button_layout = QHBoxLayout()
        button_layout.setSpacing(8)
        
        # Add Panel Type button - Green
        add_button = QPushButton("➕ Add Panel Type")
        add_button.clicked.connect(self.add_panel_type)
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
                min-height: 30px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #34d399, stop:1 #10b981);
            }
            QPushButton:pressed {
                background: #059669;
            }
        """)
        
        # Remove Selected button - Red
        remove_button = QPushButton("🗑️ Remove Selected")
        remove_button.clicked.connect(self.remove_panel_type)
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
        
        # Apply Selected button - Blue
        apply_button = QPushButton("📋 Apply Selected")
        apply_button.clicked.connect(self.apply_selected_panel)
        apply_button.setStyleSheet("""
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
        
        # Load Defaults button - Purple
        load_default_button = QPushButton("🔄 Load Defaults")
        load_default_button.clicked.connect(self.load_default_panel_types)
        load_default_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #8b5cf6, stop:1 #7c3aed);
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
                    stop:0 #a78bfa, stop:1 #8b5cf6);
            }
            QPushButton:pressed {
                background: #7c3aed;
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
        if default:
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
    
    def update_types_table(self):
        """Update panel types table with current data"""
        self.types_table.blockSignals(True)
        self.types_table.setRowCount(len(self.panel_types))
        
        for row, panel in enumerate(self.panel_types):
            for col, value in enumerate(panel):
                item = QTableWidgetItem(str(value))
                
                # Color code the cells based on column
                if col == 1:  # Power column
                    power = float(value)
                    if power >= 500:
                        item.setForeground(QColor("#dc2626"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                    elif power >= 400:
                        item.setForeground(QColor("#ea580c"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                    elif power >= 300:
                        item.setForeground(QColor("#f59e0b"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                    else:
                        item.setForeground(QColor("#22c55e"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                elif col == 2:  # Efficiency column
                    efficiency = float(value)
                    if efficiency >= 22:
                        item.setForeground(QColor("#16a34a"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                    elif efficiency >= 20:
                        item.setForeground(QColor("#22c55e"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                    elif efficiency >= 18:
                        item.setForeground(QColor("#f59e0b"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                    else:
                        item.setForeground(QColor("#dc2626"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                elif col == 5:  # Price column
                    price = float(value)
                    if price >= 0.8:
                        item.setForeground(QColor("#dc2626"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                    elif price >= 0.6:
                        item.setForeground(QColor("#f59e0b"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                    else:
                        item.setForeground(QColor("#22c55e"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                elif col == 3:  # Temperature coefficient column
                    coeff = float(value)
                    if coeff <= -0.3:
                        item.setForeground(QColor("#0ea5e9"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                    elif coeff <= -0.25:
                        item.setForeground(QColor("#22c55e"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                    else:
                        item.setForeground(QColor("#f59e0b"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                
                self.types_table.setItem(row, col, item)
        
        self.types_table.blockSignals(False)
    
    def add_panel_type(self):
        """Add new panel type"""
        self.panel_types.append(["🔷 New Panel", 300, 18.0, -0.30, "Monocrystalline Silicon", 0.50])
        self.update_types_table()
        self.on_config_changed()
    
    def remove_panel_type(self):
        """Remove selected panel type"""
        selected = self.types_table.currentRow()
        if selected >= 0:
            self.panel_types.pop(selected)
            self.update_types_table()
            self.on_config_changed()
    
    def on_panel_selected(self):
        """Handle panel selection from table"""
        selected = self.types_table.currentRow()
        if selected >= 0 and selected < len(self.panel_types):
            panel = self.panel_types[selected]
            
            # Update efficiency (remove emoji from value)
            efficiency = float(str(panel[2]).replace("🔷", "").replace("🔶", "").replace("💎", "").replace("✨", "").replace("💠", "").strip())
            self.efficiency_spin.setValue(efficiency)
            
            # Update temperature coefficient
            temp_coeff = float(str(panel[3]))
            self.temp_coeff_spin.setValue(temp_coeff)
            
            # Update technology (clean emoji)
            technology = str(panel[4])
            tech_emoji = self.add_technology_emoji(technology)
            if tech_emoji in [self.technology_combo.itemText(i) for i in range(self.technology_combo.count())]:
                self.technology_combo.setCurrentText(tech_emoji)
    
    def apply_selected_panel(self):
        """Apply selected panel specifications"""
        self.on_panel_selected()
        self.update_performance_estimate()
        self.on_config_changed()
    
    def on_penetration_slider_changed(self, value):
        """Handle penetration slider change"""
        self.penetration_spin.setValue(value)
        self.on_config_changed()
    
    def on_tilt_slider_changed(self, value):
        """Handle tilt slider change"""
        self.tilt_spin.setValue(value)
        self.on_config_changed()
    
    def on_azimuth_slider_changed(self, value):
        """Handle azimuth slider change"""
        self.azimuth_spin.setValue(value)
        self.on_config_changed()
    
    def on_technology_changed(self, technology):
        """Handle technology change"""
        # Clean emoji from technology name
        clean_tech = technology.replace("🔷 ", "").replace("🔶 ", "").replace("💠 ", "")
        clean_tech = clean_tech.replace("🔸 ", "").replace("✨ ", "").replace("💎 ", "").replace("🔄 ", "")
        
        # Update default values based on technology
        tech_defaults = {
            "Monocrystalline Silicon": {"efficiency": 20.0, "temp_coeff": -0.004},
            "Polycrystalline Silicon": {"efficiency": 18.0, "temp_coeff": -0.004},
            "Thin Film (CdTe)": {"efficiency": 18.5, "temp_coeff": -0.0025},
            "Thin Film (CIGS)": {"efficiency": 19.0, "temp_coeff": -0.003},
            "PERC": {"efficiency": 21.5, "temp_coeff": -0.0035},
            "HJT": {"efficiency": 22.0, "temp_coeff": -0.0026},
            "Bifacial": {"efficiency": 20.5, "temp_coeff": -0.0035}
        }
        
        if clean_tech in tech_defaults:
            defaults = tech_defaults[clean_tech]
            self.efficiency_spin.setValue(defaults["efficiency"])
            self.temp_coeff_spin.setValue(defaults["temp_coeff"])
        
        self.on_config_changed()
    
    def update_performance_estimate(self):
        """Update performance estimate"""
        try:
            # Simplified performance calculation
            efficiency = self.efficiency_spin.value() / 100
            inverter = self.inverter_spin.value() / 100
            system_losses = self.system_losses_spin.value() / 100
            soiling = self.soiling_spin.value() / 100
            shading = self.shading_spin.value() / 100
            
            # Calculate performance ratio
            pr = efficiency * inverter * (1 - system_losses) * (1 - soiling) * (1 - shading)
            pr_percent = pr * 100
            
            # Update performance ratio label and bar
            self.performance_ratio_label.setText(f"{pr_percent:.1f} %")
            self.performance_bar.setValue(int(pr_percent))
            
            # Color code performance ratio
            if pr_percent >= 80:
                color = "#16a34a"
                bg_color = "#f0fdf4"
                border_color = "#bbf7d0"
            elif pr_percent >= 70:
                color = "#f59e0b"
                bg_color = "#fffbeb"
                border_color = "#fde68a"
            else:
                color = "#dc2626"
                bg_color = "#fef2f2"
                border_color = "#fecaca"
            
            self.performance_ratio_label.setStyleSheet(f"""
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
            
            # Calculate annual yield (simplified)
            # Assuming 4.5 peak sun hours per day
            peak_sun_hours = 4.5
            capacity = self.capacity_spin.value()
            annual_yield = capacity * peak_sun_hours * 365 * pr
            
            # Format with thousand separators
            formatted_yield = f"{annual_yield:,.0f}"
            self.yield_label.setText(f"{formatted_yield} kWh/year")
            
            # Color code yield based on value
            if annual_yield >= 300000:
                color = "#16a34a"
                bg_color = "#f0fdf4"
                border_color = "#bbf7d0"
            elif annual_yield >= 200000:
                color = "#f59e0b"
                bg_color = "#fffbeb"
                border_color = "#fde68a"
            else:
                color = "#dc2626"
                bg_color = "#fef2f2"
                border_color = "#fecaca"
            
            self.yield_label.setStyleSheet(f"""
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
            self.performance_ratio_label.setText("Error")
            self.yield_label.setText("Calculation error")
            self.performance_ratio_label.setStyleSheet("""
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
            self.yield_label.setStyleSheet("""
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
        """Handle configuration changes"""
        self.config = self.get_config()
        self.update_performance_estimate()
        self.configuration_changed.emit('solar', self.config)
    
    def get_config(self):
        """Get current configuration"""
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
        
        # Clean emojis from tracking system
        track_text = self.tracking_combo.currentText()
        clean_track = track_text.replace("⏹️ ", "").replace("↔️ ", "").replace("↕️ ", "").replace("🔄 ", "")
        
        # Map tracking system
        track_map = {
            "Fixed": "fixed",
            "Single-Axis Tracking": "single_axis",
            "Dual-Axis Tracking": "dual_axis",
            "Seasonal Adjustment": "seasonal"
        }
        
        # Clean emojis from technology
        tech_text = self.technology_combo.currentText()
        clean_tech = tech_text.replace("🔷 ", "").replace("🔶 ", "").replace("💠 ", "")
        clean_tech = clean_tech.replace("🔸 ", "").replace("✨ ", "").replace("💎 ", "").replace("🔄 ", "")
        
        # Map technology
        tech_map = {
            "Monocrystalline Silicon": "monocrystalline",
            "Polycrystalline Silicon": "polycrystalline",
            "Thin Film (CdTe)": "cdte",
            "Thin Film (CIGS)": "cigs",
            "PERC": "perc",
            "HJT": "hjt",
            "Bifacial": "bifacial"
        }
        
        # Clean emojis from panel types
        clean_panels = []
        for panel in self.panel_types:
            clean_panel = []
            for i, item in enumerate(panel):
                if i == 0:  # Model name
                    clean_item = str(item).replace("🔷", "").replace("🔶", "").replace("💎", "").replace("✨", "").replace("💠", "").strip()
                else:
                    clean_item = item
                clean_panel.append(clean_item)
            clean_panels.append(clean_panel)
        
        return {
            'total_capacity_kw': self.capacity_spin.value(),
            'num_systems': self.systems_spin.value(),
            'avg_system_size_kw': self.avg_size_spin.value(),
            'size_distribution': dist_map.get(clean_dist, 'normal'),
            'solar_penetration': self.penetration_spin.value() / 100,
            'panel_efficiency': self.efficiency_spin.value() / 100,
            'temp_coefficient': self.temp_coeff_spin.value() / 100,
            'panel_technology': tech_map.get(clean_tech, 'monocrystalline'),
            'degradation_rate': self.degradation_spin.value() / 100,
            'soiling_losses': self.soiling_spin.value() / 100,
            'tilt_angle': self.tilt_spin.value(),
            'azimuth_angle': self.azimuth_spin.value(),
            'tracking_system': track_map.get(clean_track, 'fixed'),
            'shading_losses': self.shading_spin.value() / 100,
            'inverter_efficiency': self.inverter_spin.value() / 100,
            'system_losses': self.system_losses_spin.value() / 100,
            'panel_types': clean_panels
        }
    
    def export_all_data(self):
        """Export all data to a single CSV file"""
        try:
            from datetime import datetime
            import pandas as pd
            
            # Get current timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            # Create export directory
            export_dir = os.path.join(self.csv_manager.base_data_dir, "exports")
            os.makedirs(export_dir, exist_ok=True)
            
            # Export file path
            export_file = os.path.join(export_dir, f"solar_config_export_{timestamp}.csv")
            
            # Prepare data for export
            export_data = []
            
            # System configuration
            for param, widget_info in self.get_csv_format_config()['system'].items():
                export_data.append({
                    'Category': 'System Configuration',
                    'Parameter': param,
                    'Value': widget_info
                })
            
            # Panel specifications
            for param, widget_info in self.get_csv_format_config()['panel'].items():
                export_data.append({
                    'Category': 'Panel Specifications',
                    'Parameter': param,
                    'Value': widget_info
                })
            
            # Orientation & Tracking
            for param, widget_info in self.get_csv_format_config()['orientation'].items():
                export_data.append({
                    'Category': 'Orientation & Tracking',
                    'Parameter': param,
                    'Value': widget_info
                })
            
            # Performance Settings
            for param, widget_info in self.get_csv_format_config()['performance'].items():
                export_data.append({
                    'Category': 'Performance Settings',
                    'Parameter': param,
                    'Value': widget_info
                })
            
            # Create DataFrame and export
            df = pd.DataFrame(export_data)
            df.to_csv(export_file, index=False)
            
            print(f"✓ Data exported to: {export_file}")
            
            # Show success message
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.information(self, "Export Successful", 
                                  f"All data has been exported to:\n{export_file}")
            
        except Exception as e:
            print(f"✗ Error exporting data: {e}")
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.critical(self, "Export Failed", 
                               f"Error exporting data: {str(e)}")
    
    def add_distribution_emoji(self, distribution):
        """Add appropriate emoji to distribution type"""
        emoji_map = {
            "Uniform": "📊 ",
            "Normal Distribution": "📈 ",
            "Log-normal": "📉 ",
            "Custom Distribution": "⚙️ "
        }
        return emoji_map.get(distribution, "") + distribution
    
    def add_technology_emoji(self, technology):
        """Add appropriate emoji to technology"""
        emoji_map = {
            "Monocrystalline Silicon": "🔷 ",
            "Polycrystalline Silicon": "🔶 ",
            "Thin Film (CdTe)": "💠 ",
            "Thin Film (CIGS)": "🔸 ",
            "PERC": "✨ ",
            "HJT": "💎 ",
            "Bifacial": "🔄 "
        }
        return emoji_map.get(technology, "") + technology
    
    def add_tracking_emoji(self, tracking):
        """Add appropriate emoji to tracking system"""
        emoji_map = {
            "Fixed": "⏹️ ",
            "Single-Axis Tracking": "↔️ ",
            "Dual-Axis Tracking": "↕️ ",
            "Seasonal Adjustment": "🔄 "
        }
        return emoji_map.get(tracking, "") + tracking
    
    def add_model_emoji(self, model):
        """Add appropriate emoji to panel model"""
        model_lower = model.lower()
        if any(x in model_lower for x in ['sunpower', 'maxeon']):
            return "🔷 " + model
        elif 'lg' in model_lower:
            return "🔶 " + model
        elif 'panasonic' in model_lower:
            return "💎 " + model
        elif 'rec' in model_lower:
            return "✨ " + model
        elif 'jinko' in model_lower:
            return "🔷 " + model
        elif 'trina' in model_lower:
            return "🔶 " + model
        elif 'canadian' in model_lower:
            return "🔷 " + model
        elif 'first solar' in model_lower:
            return "💠 " + model
        elif 'q cells' in model_lower or 'q.cells' in model_lower:
            return "🔶 " + model
        elif 'longi' in model_lower:
            return "🔷 " + model
        return "🔷 " + model