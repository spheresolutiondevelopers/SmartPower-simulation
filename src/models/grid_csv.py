# file name: src/models/grid_csv.py
"""
Grid CSV Model - Unified model for CSV-based grid configuration management
"""

import csv
import os
from pathlib import Path
import json
from typing import Dict, List, Any, Optional, Union
import pandas as pd
from datetime import datetime


class GridCSVModel:
    """
    Unified model for managing grid configuration data in CSV files.
    Handles initialization, saving, loading, and data transformation.
    """
    
    # Default directory structure
    DEFAULT_DATA_DIR = "data/raw/grid"
    DEFAULT_CONFIG_FILE = "grid_config.csv"
    DEFAULT_TARIFFS_FILE = "tariffs.csv"
    
    # Default configuration values
    DEFAULT_GRID_CONFIG = {
        'grid_capacity_kw': 1000,
        'voltage_level': 'low',
        'connection_type': 'three_phase',
        'grid_impedance': 2.5,
        'power_factor_min': 0.9,
        'power_factor_max': 1.0,
        'tou_pricing': True,
        'peak_price': 0.25,
        'offpeak_price': 0.15,
        'export_price': 0.08,
        'demand_charge': 15.0,
        'peak_hours_start': 17.0,
        'peak_hours_end': 21.0,
        'blackout_probability': 0.01,
        'avg_outage_duration': 2.0,
        'saidi': 120.0,
        'saifi': 1.2,
        'voltage_stability_margin': 10.0,
        'grid_standard': 'ieee_1547',
        'frequency_min': 59.3,
        'frequency_max': 60.5,
        'voltage_min': 88.0,
        'voltage_max': 110.0,
        'anti_islanding': True,
        'fault_ride_through': True
    }
    
    # Default tariffs data
    DEFAULT_TARIFFS = [
        ["Residential TOU", "TOU", "0.25", "0.15", "15", "17-21"],
        ["Commercial TOU", "TOU", "0.30", "0.18", "20", "8-18"],
        ["Industrial", "Flat", "0.12", "0.12", "25", "N/A"],
        ["Net Metering", "Net", "0.25", "0.15", "0", "N/A"],
        ["Critical Peak", "CPP", "1.50", "0.15", "30", "14-20"],
        ["Real-time", "Dynamic", "0.35", "0.10", "15", "Variable"]
    ]
    
    # Tariffs column headers
    TARIFFS_HEADERS = [
        "Tariff Name",
        "Tariff Type", 
        "Peak Price ($/kWh)",
        "Off-Peak Price ($/kWh)",
        "Demand Charge ($/kW-m)",
        "Peak Hours"
    ]
    
    # Grid config column headers (enhanced for UI compatibility)
    GRID_CONFIG_HEADERS = [
        "Parameter",
        "Value",
        "Unit",
        "Description",
        "Category",
        "Min Value",
        "Max Value",
        "Default Value",
        "Widget Type",
        "Options"
    ]
    
    # Category mapping
    CATEGORIES = {
        'grid_connection': 'Grid Connection',
        'pricing': 'Pricing & Tariffs',
        'stability': 'Grid Stability',
        'grid_codes': 'Grid Codes'
    }
    
    def __init__(self, data_dir: Optional[str] = None):
        """
        Initialize the Grid CSV Model
        
        Args:
            data_dir: Optional custom data directory path
        """
        self.data_dir = Path(data_dir) if data_dir else Path(self.DEFAULT_DATA_DIR)
        self.config_file = self.data_dir / self.DEFAULT_CONFIG_FILE
        self.tariffs_file = self.data_dir / self.DEFAULT_TARIFFS_FILE
        
        # Ensure data directory exists
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        # Load or initialize configuration
        self._config = {}
        self._tariffs = []
        self.load_or_initialize()
    
    def initialize_config_file(self) -> None:
        """Initialize the grid configuration CSV file with detailed default values"""
        
        config_data = [
            # Grid Connection Parameters
            ["grid_capacity_kw", 1000, "kW", "Total grid capacity",
             "Grid Connection", 100, 10000, 1000, "SpinBox", ""],
            ["voltage_level", "low", "", "Grid voltage level",
             "Grid Connection", "", "", "low", "ComboBox", "low,medium,high,transmission"],
            ["connection_type", "three_phase", "", "Grid connection type",
             "Grid Connection", "", "", "three_phase", "ComboBox", "single_phase,three_phase,split_phase,dc"],
            ["grid_impedance", 2.5, "%", "Grid impedance percentage",
             "Grid Connection", 0.1, 10.0, 2.5, "DoubleSpinBox", ""],
            ["power_factor_min", 0.9, "", "Minimum power factor",
             "Grid Connection", 0.8, 1.0, 0.9, "DoubleSpinBox", ""],
            ["power_factor_max", 1.0, "", "Maximum power factor",
             "Grid Connection", 0.9, 1.0, 1.0, "DoubleSpinBox", ""],
            
            # Pricing & Tariffs
            ["tou_pricing", "true", "", "Enable time-of-use pricing",
             "Pricing", "", "", "true", "CheckBox", ""],
            ["peak_price", 0.25, "$/kWh", "Peak electricity price",
             "Pricing", 0.01, 2.0, 0.25, "DoubleSpinBox", ""],
            ["offpeak_price", 0.15, "$/kWh", "Off-peak electricity price",
             "Pricing", 0.01, 2.0, 0.15, "DoubleSpinBox", ""],
            ["export_price", 0.08, "$/kWh", "Export to grid price",
             "Pricing", 0.0, 1.0, 0.08, "DoubleSpinBox", ""],
            ["demand_charge", 15.0, "$/kW-m", "Monthly demand charge",
             "Pricing", 0.0, 50.0, 15.0, "DoubleSpinBox", ""],
            ["peak_hours_start", 17.0, "hours", "Peak hours start time",
             "Pricing", 0.0, 24.0, 17.0, "DoubleSpinBox", ""],
            ["peak_hours_end", 21.0, "hours", "Peak hours end time",
             "Pricing", 0.0, 24.0, 21.0, "DoubleSpinBox", ""],
            
            # Grid Stability
            ["blackout_probability", 0.01, "%", "Probability of blackout",
             "Stability", 0.0, 10.0, 0.01, "DoubleSpinBox", ""],
            ["avg_outage_duration", 2.0, "hours", "Average outage duration",
             "Stability", 0.1, 24.0, 2.0, "DoubleSpinBox", ""],
            ["saidi", 120.0, "min/year", "System Average Interruption Duration Index",
             "Stability", 0.0, 1000.0, 120.0, "DoubleSpinBox", ""],
            ["saifi", 1.2, "/year", "System Average Interruption Frequency Index",
             "Stability", 0.0, 100.0, 1.2, "DoubleSpinBox", ""],
            ["voltage_stability_margin", 10.0, "%", "Voltage stability margin",
             "Stability", 1.0, 20.0, 10.0, "DoubleSpinBox", ""],
            
            # Grid Codes
            ["grid_standard", "ieee_1547", "", "Grid interconnection standard",
             "Grid Codes", "", "", "ieee_1547", "ComboBox", "ieee_1547,iec_61727,vde_ar_n_4105,as_nzs_4777,g98_g99,cei_0_21,jis_c_4412,custom"],
            ["frequency_min", 59.3, "Hz", "Minimum frequency",
             "Grid Codes", 47.0, 50.0, 59.3, "DoubleSpinBox", ""],
            ["frequency_max", 60.5, "Hz", "Maximum frequency",
             "Grid Codes", 50.0, 52.0, 60.5, "DoubleSpinBox", ""],
            ["voltage_min", 88.0, "%", "Minimum voltage",
             "Grid Codes", 80.0, 100.0, 88.0, "DoubleSpinBox", ""],
            ["voltage_max", 110.0, "%", "Maximum voltage",
             "Grid Codes", 100.0, 120.0, 110.0, "DoubleSpinBox", ""],
            ["anti_islanding", "true", "", "Anti-islanding protection",
             "Grid Codes", "", "", "true", "CheckBox", ""],
            ["fault_ride_through", "true", "", "Fault ride-through capability",
             "Grid Codes", "", "", "true", "CheckBox", ""]
        ]
        
        with open(self.config_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(self.GRID_CONFIG_HEADERS)
            writer.writerows(config_data)
        
        print(f"✅ Grid configuration initialized: {self.config_file}")
    
    def initialize_tariffs_file(self) -> None:
        """Initialize the tariffs CSV file with default values"""
        
        with open(self.tariffs_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(self.TARIFFS_HEADERS)
            writer.writerows(self.DEFAULT_TARIFFS)
        
        print(f"✅ Tariffs initialized: {self.tariffs_file}")
    
    def load_or_initialize(self) -> None:
        """Load existing configuration or initialize if files don't exist"""
        
        # Check if configuration file exists
        if not self.config_file.exists():
            print(f"📁 Creating grid configuration directory: {self.data_dir}")
            self.initialize_config_file()
        else:
            print(f"📂 Loading existing grid config: {self.config_file}")
        
        # Check if tariffs file exists
        if not self.tariffs_file.exists():
            self.initialize_tariffs_file()
        else:
            print(f"📂 Loading existing tariffs: {self.tariffs_file}")
        
        # Load the data
        self._config = self.load_config()
        self._tariffs = self.load_tariffs()
    
    def load_config(self) -> Dict[str, Any]:
        """Load configuration from CSV file"""
        
        config = {}
        try:
            with open(self.config_file, 'r', newline='', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    param = row["Parameter"]
                    value_str = row["Value"]
                    
                    # Try to convert to appropriate type
                    try:
                        if value_str.lower() in ['true', 'false']:
                            value = value_str.lower() == 'true'
                        elif '.' in value_str:
                            value = float(value_str)
                        elif value_str.isdigit() or (value_str.startswith('-') and value_str[1:].isdigit()):
                            value = int(value_str)
                        else:
                            value = value_str
                    except ValueError:
                        value = value_str
                    
                    config[param] = value
            
            print(f"✅ Loaded {len(config)} grid configuration parameters")
            return config
            
        except Exception as e:
            print(f"❌ Error loading grid config: {e}")
            return self.DEFAULT_GRID_CONFIG.copy()
    
    def load_tariffs(self) -> List[List[Any]]:
        """Load tariffs from CSV file"""
        
        tariffs = []
        try:
            with open(self.tariffs_file, 'r', newline='', encoding='utf-8') as f:
                reader = csv.reader(f)
                headers = next(reader)  # Skip header
                
                for row in reader:
                    if len(row) >= 6:  # Ensure we have all columns
                        tariffs.append(row)
            
            print(f"✅ Loaded {len(tariffs)} tariffs")
            return tariffs
            
        except Exception as e:
            print(f"❌ Error loading tariffs: {e}")
            return self.DEFAULT_TARIFFS.copy()
    
    def save_config(self, config_data: Dict[str, Any]) -> None:
        """Save configuration to CSV file"""
        
        try:
            # Load existing rows to preserve structure
            existing_rows = []
            with open(self.config_file, 'r', newline='', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                fieldnames = reader.fieldnames
                existing_rows = list(reader)
            
            # Update values
            for row in existing_rows:
                param = row["Parameter"]
                if param in config_data:
                    row["Value"] = str(config_data[param])
            
            # Write back
            with open(self.config_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(existing_rows)
            
            self._config = config_data.copy()
            print(f"💾 Grid configuration saved to: {self.config_file}")
            
        except Exception as e:
            print(f"❌ Error saving grid config: {e}")
    
    def save_tariffs(self, tariffs_data: List[List[Any]]) -> None:
        """Save tariffs to CSV file"""
        
        try:
            with open(self.tariffs_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(self.TARIFFS_HEADERS)
                writer.writerows(tariffs_data)
            
            self._tariffs = tariffs_data.copy()
            print(f"💾 Tariffs saved to: {self.tariffs_file}")
            
        except Exception as e:
            print(f"❌ Error saving tariffs: {e}")
    
    def get_config(self) -> Dict[str, Any]:
        """Get current configuration"""
        return self._config.copy()
    
    def get_tariffs(self) -> List[List[Any]]:
        """Get current tariffs"""
        return [tariff.copy() for tariff in self._tariffs]
    
    def update_config(self, updates: Dict[str, Any]) -> None:
        """Update specific configuration parameters"""
        self._config.update(updates)
        self.save_config(self._config)
    
    def add_tariff(self, tariff: List[Any]) -> None:
        """Add a new tariff"""
        self._tariffs.append(tariff)
        self.save_tariffs(self._tariffs)
    
    def remove_tariff(self, index: int) -> None:
        """Remove a tariff by index"""
        if 0 <= index < len(self._tariffs):
            del self._tariffs[index]
            self.save_tariffs(self._tariffs)
    
    def get_grid_connection_config(self) -> Dict[str, Any]:
        """Get grid connection configuration in UI format"""
        return {
            'grid_capacity_kw': self._config.get('grid_capacity_kw', 1000),
            'voltage_level': self._config.get('voltage_level', 'low'),
            'connection_type': self._config.get('connection_type', 'three_phase'),
            'grid_impedance': self._config.get('grid_impedance', 2.5),
            'power_factor_min': self._config.get('power_factor_min', 0.9),
            'power_factor_max': self._config.get('power_factor_max', 1.0)
        }
    
    def get_pricing_config(self) -> Dict[str, Any]:
        """Get pricing configuration in UI format"""
        return {
            'tou_pricing': self._config.get('tou_pricing', True),
            'peak_price': self._config.get('peak_price', 0.25),
            'offpeak_price': self._config.get('offpeak_price', 0.15),
            'export_price': self._config.get('export_price', 0.08),
            'demand_charge': self._config.get('demand_charge', 15.0),
            'peak_hours_start': self._config.get('peak_hours_start', 17.0),
            'peak_hours_end': self._config.get('peak_hours_end', 21.0)
        }
    
    def get_stability_config(self) -> Dict[str, Any]:
        """Get stability configuration in UI format"""
        return {
            'blackout_probability': self._config.get('blackout_probability', 0.01),
            'avg_outage_duration': self._config.get('avg_outage_duration', 2.0),
            'saidi': self._config.get('saidi', 120.0),
            'saifi': self._config.get('saifi', 1.2),
            'voltage_stability_margin': self._config.get('voltage_stability_margin', 10.0)
        }
    
    def get_grid_codes_config(self) -> Dict[str, Any]:
        """Get grid codes configuration in UI format"""
        return {
            'grid_standard': self._config.get('grid_standard', 'ieee_1547'),
            'frequency_min': self._config.get('frequency_min', 59.3),
            'frequency_max': self._config.get('frequency_max', 60.5),
            'voltage_min': self._config.get('voltage_min', 88.0),
            'voltage_max': self._config.get('voltage_max', 110.0),
            'anti_islanding': self._config.get('anti_islanding', True),
            'fault_ride_through': self._config.get('fault_ride_through', True)
        }
    
    def get_full_config_for_ui(self) -> Dict[str, Any]:
        """Get complete configuration in format suitable for UI"""
        return {
            'grid_capacity_kw': self._config.get('grid_capacity_kw', 1000),
            'voltage_level': self._config.get('voltage_level', 'low'),
            'connection_type': self._config.get('connection_type', 'three_phase'),
            'grid_impedance': self._config.get('grid_impedance', 2.5),
            'power_factor_min': self._config.get('power_factor_min', 0.9),
            'power_factor_max': self._config.get('power_factor_max', 1.0),
            'tou_pricing': self._config.get('tou_pricing', True),
            'peak_price': self._config.get('peak_price', 0.25),
            'offpeak_price': self._config.get('offpeak_price', 0.15),
            'export_price': self._config.get('export_price', 0.08),
            'demand_charge': self._config.get('demand_charge', 15.0),
            'peak_hours_start': self._config.get('peak_hours_start', 17.0),
            'peak_hours_end': self._config.get('peak_hours_end', 21.0),
            'blackout_probability': self._config.get('blackout_probability', 0.01),
            'avg_outage_duration': self._config.get('avg_outage_duration', 2.0),
            'saidi': self._config.get('saidi', 120.0),
            'saifi': self._config.get('saifi', 1.2),
            'voltage_stability_margin': self._config.get('voltage_stability_margin', 10.0),
            'grid_standard': self._config.get('grid_standard', 'ieee_1547'),
            'frequency_min': self._config.get('frequency_min', 59.3),
            'frequency_max': self._config.get('frequency_max', 60.5),
            'voltage_min': self._config.get('voltage_min', 88.0),
            'voltage_max': self._config.get('voltage_max', 110.0),
            'anti_islanding': self._config.get('anti_islanding', True),
            'fault_ride_through': self._config.get('fault_ride_through', True),
            'tariffs': self.get_tariffs_for_ui()
        }
    
    def get_tariffs_for_ui(self) -> List[List[Any]]:
        """Get tariffs in format suitable for UI"""
        return self._tariffs.copy()
    
    def update_from_ui_config(self, ui_config: Dict[str, Any]) -> None:
        """Update configuration from UI data"""
        
        # Update basic config
        config_updates = {
            'grid_capacity_kw': ui_config.get('grid_capacity_kw', 1000),
            'voltage_level': ui_config.get('voltage_level', 'low'),
            'connection_type': ui_config.get('connection_type', 'three_phase'),
            'grid_impedance': ui_config.get('grid_impedance', 2.5),
            'power_factor_min': ui_config.get('power_factor_min', 0.9),
            'power_factor_max': ui_config.get('power_factor_max', 1.0),
            'tou_pricing': ui_config.get('tou_pricing', True),
            'peak_price': ui_config.get('peak_price', 0.25),
            'offpeak_price': ui_config.get('offpeak_price', 0.15),
            'export_price': ui_config.get('export_price', 0.08),
            'demand_charge': ui_config.get('demand_charge', 15.0),
            'peak_hours_start': ui_config.get('peak_hours_start', 17.0),
            'peak_hours_end': ui_config.get('peak_hours_end', 21.0),
            'blackout_probability': ui_config.get('blackout_probability', 0.01),
            'avg_outage_duration': ui_config.get('avg_outage_duration', 2.0),
            'saidi': ui_config.get('saidi', 120.0),
            'saifi': ui_config.get('saifi', 1.2),
            'voltage_stability_margin': ui_config.get('voltage_stability_margin', 10.0),
            'grid_standard': ui_config.get('grid_standard', 'ieee_1547'),
            'frequency_min': ui_config.get('frequency_min', 59.3),
            'frequency_max': ui_config.get('frequency_max', 60.5),
            'voltage_min': ui_config.get('voltage_min', 88.0),
            'voltage_max': ui_config.get('voltage_max', 110.0),
            'anti_islanding': ui_config.get('anti_islanding', True),
            'fault_ride_through': ui_config.get('fault_ride_through', True)
        }
        
        self.update_config(config_updates)
        
        # Update tariffs
        tariffs_data = ui_config.get('tariffs', [])
        self.save_tariffs(tariffs_data)
    
    def export_to_json(self, output_path: str = None) -> str:
        """Export configuration to JSON file"""
        
        if output_path is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = self.data_dir / f"grid_config_export_{timestamp}.json"
        else:
            output_path = Path(output_path)
        
        data = {
            'metadata': {
                'export_date': datetime.now().isoformat(),
                'source_files': [str(self.config_file), str(self.tariffs_file)]
            },
            'configuration': self._config,
            'tariffs': self._tariffs
        }
        
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=4)
            
            print(f"📤 Grid configuration exported to: {output_path}")
            return str(output_path)
            
        except Exception as e:
            print(f"❌ Error exporting configuration: {e}")
            return None
    
    def backup_configuration(self) -> str:
        """Create a backup of current configuration"""
        
        backup_dir = self.data_dir / "backups"
        backup_dir.mkdir(exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = backup_dir / f"grid_backup_{timestamp}.csv"
        
        try:
            # Create a combined backup
            backup_data = []
            
            # Add config data
            for param, value in self._config.items():
                backup_data.append({
                    'Type': 'Config',
                    'Parameter': param,
                    'Value': str(value),
                    'Timestamp': timestamp
                })
            
            # Add tariffs data
            for i, tariff in enumerate(self._tariffs):
                backup_data.append({
                    'Type': 'Tariff',
                    'Index': i,
                    'Name': tariff[0] if len(tariff) > 0 else '',
                    'Type': tariff[1] if len(tariff) > 1 else '',
                    'Peak_Price': tariff[2] if len(tariff) > 2 else '',
                    'Offpeak_Price': tariff[3] if len(tariff) > 3 else '',
                    'Demand_Charge': tariff[4] if len(tariff) > 4 else '',
                    'Peak_Hours': tariff[5] if len(tariff) > 5 else '',
                    'Timestamp': timestamp
                })
            
            # Write backup
            fieldnames = ['Type', 'Parameter', 'Value', 'Index', 'Name', 'Type', 
                         'Peak_Price', 'Offpeak_Price', 'Demand_Charge', 'Peak_Hours', 'Timestamp']
            
            with open(backup_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(backup_data)
            
            print(f"💾 Grid backup created: {backup_file}")
            return str(backup_file)
            
        except Exception as e:
            print(f"❌ Error creating grid backup: {e}")
            return None
    
    def get_standard_defaults(self, standard_name: str) -> Dict[str, Any]:
        """Get default values for a specific grid standard"""
        
        standard_defaults = {
            "ieee_1547": {
                "frequency_min": 59.3,
                "frequency_max": 60.5,
                "voltage_min": 88.0,
                "voltage_max": 110.0
            },
            "iec_61727": {
                "frequency_min": 49.0,
                "frequency_max": 51.0,
                "voltage_min": 85.0,
                "voltage_max": 110.0
            },
            "vde_ar_n_4105": {
                "frequency_min": 47.5,
                "frequency_max": 50.2,
                "voltage_min": 85.0,
                "voltage_max": 110.0
            },
            "as_nzs_4777": {
                "frequency_min": 47.0,
                "frequency_max": 52.0,
                "voltage_min": 85.0,
                "voltage_max": 110.0
            },
            "g98_g99": {
                "frequency_min": 47.5,
                "frequency_max": 50.5,
                "voltage_min": 85.0,
                "voltage_max": 110.0
            },
            "cei_0_21": {
                "frequency_min": 49.0,
                "frequency_max": 51.0,
                "voltage_min": 85.0,
                "voltage_max": 110.0
            },
            "jis_c_4412": {
                "frequency_min": 49.0,
                "frequency_max": 51.0,
                "voltage_min": 85.0,
                "voltage_max": 110.0
            }
        }
        
        return standard_defaults.get(standard_name, {
            "frequency_min": 59.3,
            "frequency_max": 60.5,
            "voltage_min": 88.0,
            "voltage_max": 110.0
        })
    
    def apply_standard_defaults(self, standard_name: str) -> None:
        """Apply default values for a specific grid standard"""
        
        defaults = self.get_standard_defaults(standard_name)
        updates = {}
        
        for key, value in defaults.items():
            if key in self._config:
                updates[key] = value
        
        if updates:
            self.update_config(updates)
            print(f"✅ Applied defaults for {standard_name} standard")


# Singleton instance for easy access
_grid_csv_model_instance = None

def get_grid_csv_model(data_dir: str = None) -> GridCSVModel:
    """Get singleton instance of GridCSVModel"""
    global _grid_csv_model_instance
    if _grid_csv_model_instance is None:
        _grid_csv_model_instance = GridCSVModel(data_dir)
    return _grid_csv_model_instance


def initialize_grid_csv_system(data_dir: str = None) -> GridCSVModel:
    """Initialize the grid CSV system and return the model"""
    return get_grid_csv_model(data_dir)
