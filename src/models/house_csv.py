# file name: src/models/house_csv.py
"""
House CSV Model - Unified model for CSV-based house configuration management
"""

import csv
import os
from pathlib import Path
import json
from typing import Dict, List, Any, Optional, Union
import pandas as pd
from datetime import datetime


class HouseCSVModel:
    """
    Unified model for managing house configuration data in CSV files.
    Handles initialization, saving, loading, and data transformation.
    """
    
    # Default directory structure
    DEFAULT_DATA_DIR = "data/raw/house"
    DEFAULT_CONFIG_FILE = "house_config.csv"
    DEFAULT_APPLIANCES_FILE = "appliances.csv"
    
    # Default configuration values
    DEFAULT_HOUSE_CONFIG = {
        'avg_occupants': 2.5,
        'avg_floor_area': 120,
        'house_types': 'Uniform',
        'occupancy_pattern': 'Standard',
        'base_load_mean': 0.5,
        'base_load_std': 0.1,
        'hvac_penetration': 80,
        'temp_sensitivity': 0.3,
        'ev_penetration': 30,
        'ev_battery_capacity': 40,
        'ev_charging_power': 7.0,
        'ev_charging_hours': '18-24, 0-6'
    }
    
    # Default appliances data
    DEFAULT_APPLIANCES = [
        ["Refrigerator", 0.15, 24, 0, 100],
        ["Lights", 0.4, 5, 18, 80],
        ["TV", 0.1, 4, 19, 70],
        ["Computer", 0.15, 3, 9, 40],
        ["Washer", 1.5, 1.5, 14, 30],
        ["Dryer", 3.0, 1.0, 15, 25],
        ["Dishwasher", 1.2, 1.5, 19, 30],
        ["Oven", 2.0, 0.5, 18, 20],
        ["AC", 3.5, 4, 14, 60],
        ["Heater", 2.0, 3, 7, 70]
    ]
    
    # Appliances column headers
    APPLIANCES_HEADERS = [
        "Appliance Name",
        "Power (kW)", 
        "Duration (hrs)",
        "Start Hour",
        "Probability (%)"
    ]
    
    # House config column headers
    HOUSE_CONFIG_HEADERS = [
        "Parameter",
        "Value",
        "Unit",
        "Description",
        "Category",
        "Min Value",
        "Max Value",
        "Default Value",
        "Widget Type"
    ]
    
    def __init__(self, data_dir: Optional[str] = None):
        """
        Initialize the House CSV Model
        
        Args:
            data_dir: Optional custom data directory path
        """
        self.data_dir = Path(data_dir) if data_dir else Path(self.DEFAULT_DATA_DIR)
        self.config_file = self.data_dir / self.DEFAULT_CONFIG_FILE
        self.appliances_file = self.data_dir / self.DEFAULT_APPLIANCES_FILE
        
        # Ensure data directory exists
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        # Load or initialize configuration
        self._config = {}
        self._appliances = []
        self.load_or_initialize()
    
    def initialize_config_file(self) -> None:
        """Initialize the house configuration CSV file with default values"""
        
        config_data = [
            # Household Characteristics
            ["avg_occupants", 2.5, "persons", "Average number of occupants per house", 
             "Household", 1.0, 10.0, 2.5, "DoubleSpinBox"],
            ["avg_floor_area", 120, "m²", "Average floor area of houses",
             "Household", 50, 500, 120, "SpinBox"],
            ["house_types", "Uniform", "", "Distribution of house types",
             "Household", "", "", "Uniform", "ComboBox"],
            ["occupancy_pattern", "Standard", "", "Typical occupancy pattern",
             "Household", "", "", "Standard", "ComboBox"],
            
            # Load Settings
            ["base_load_mean", 0.5, "kW", "Mean base load per house",
             "Load", 0.1, 2.0, 0.5, "DoubleSpinBox"],
            ["base_load_std", 0.1, "kW", "Standard deviation of base load",
             "Load", 0.01, 0.5, 0.1, "DoubleSpinBox"],
            ["hvac_penetration", 80, "%", "Percentage of houses with HVAC",
             "Load", 0, 100, 80, "DoubleSpinBox"],
            ["temp_sensitivity", 0.3, "", "Temperature sensitivity factor",
             "Load", 0, 1, 0.3, "DoubleSpinBox"],
            
            # Electric Vehicles
            ["ev_penetration", 30, "%", "Percentage of houses with EVs",
             "EV", 0, 100, 30, "DoubleSpinBox"],
            ["ev_battery_capacity", 40, "kWh", "Average EV battery capacity",
             "EV", 20, 100, 40, "SpinBox"],
            ["ev_charging_power", 7.0, "kW", "Average EV charging power",
             "EV", 3.0, 22.0, 7.0, "DoubleSpinBox"],
            ["ev_charging_hours", "18-24, 0-6", "", "Preferred EV charging hours",
             "EV", "", "", "18-24, 0-6", "LineEdit"]
        ]
        
        with open(self.config_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(self.HOUSE_CONFIG_HEADERS)
            writer.writerows(config_data)
        
        print(f"✅ House configuration initialized: {self.config_file}")
    
    def initialize_appliances_file(self) -> None:
        """Initialize the appliances CSV file with default values"""
        
        with open(self.appliances_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(self.APPLIANCES_HEADERS)
            writer.writerows(self.DEFAULT_APPLIANCES)
        
        print(f"✅ Appliances initialized: {self.appliances_file}")
    
    def load_or_initialize(self) -> None:
        """Load existing configuration or initialize if files don't exist"""
        
        # Check if configuration file exists
        if not self.config_file.exists():
            print(f"📁 Creating house configuration directory: {self.data_dir}")
            self.initialize_config_file()
        else:
            print(f"📂 Loading existing house config: {self.config_file}")
        
        # Check if appliances file exists
        if not self.appliances_file.exists():
            self.initialize_appliances_file()
        else:
            print(f"📂 Loading existing appliances: {self.appliances_file}")
        
        # Load the data
        self._config = self.load_config()
        self._appliances = self.load_appliances()
    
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
                        # Check if it's a float
                        if '.' in value_str:
                            value = float(value_str)
                        # Check if it's an integer
                        elif value_str.isdigit() or (value_str.startswith('-') and value_str[1:].isdigit()):
                            value = int(value_str)
                        # Otherwise keep as string
                        else:
                            value = value_str
                    except ValueError:
                        value = value_str
                    
                    config[param] = value
            
            print(f"✅ Loaded {len(config)} house configuration parameters")
            return config
            
        except Exception as e:
            print(f"❌ Error loading house config: {e}")
            return self.DEFAULT_HOUSE_CONFIG.copy()
    
    def load_appliances(self) -> List[List[Any]]:
        """Load appliances from CSV file"""
        
        appliances = []
        try:
            with open(self.appliances_file, 'r', newline='', encoding='utf-8') as f:
                reader = csv.reader(f)
                headers = next(reader)  # Skip header
                
                for row in reader:
                    if len(row) >= 5:  # Ensure we have all columns
                        # Convert numeric values
                        appliance_data = [
                            row[0],  # Name
                            float(row[1]),  # Power
                            float(row[2]),  # Duration
                            int(row[3]),  # Start Hour
                            float(row[4])  # Probability
                        ]
                        appliances.append(appliance_data)
            
            print(f"✅ Loaded {len(appliances)} appliances")
            return appliances
            
        except Exception as e:
            print(f"❌ Error loading appliances: {e}")
            return self.DEFAULT_APPLIANCES.copy()
    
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
            print(f"💾 House configuration saved to: {self.config_file}")
            
        except Exception as e:
            print(f"❌ Error saving house config: {e}")
    
    def save_appliances(self, appliances_data: List[List[Any]]) -> None:
        """Save appliances to CSV file"""
        
        try:
            with open(self.appliances_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(self.APPLIANCES_HEADERS)
                writer.writerows(appliances_data)
            
            self._appliances = appliances_data.copy()
            print(f"💾 Appliances saved to: {self.appliances_file}")
            
        except Exception as e:
            print(f"❌ Error saving appliances: {e}")
    
    def get_config(self) -> Dict[str, Any]:
        """Get current configuration"""
        return self._config.copy()
    
    def get_appliances(self) -> List[List[Any]]:
        """Get current appliances"""
        return [appliance.copy() for appliance in self._appliances]
    
    def update_config(self, updates: Dict[str, Any]) -> None:
        """Update specific configuration parameters"""
        self._config.update(updates)
        self.save_config(self._config)
    
    def add_appliance(self, appliance: List[Any]) -> None:
        """Add a new appliance"""
        self._appliances.append(appliance)
        self.save_appliances(self._appliances)
    
    def remove_appliance(self, index: int) -> None:
        """Remove an appliance by index"""
        if 0 <= index < len(self._appliances):
            del self._appliances[index]
            self.save_appliances(self._appliances)
    
    def get_household_config(self) -> Dict[str, Any]:
        """Get household characteristics configuration in UI format"""
        return {
            'avg_occupants': self._config.get('avg_occupants', 2.5),
            'avg_floor_area': self._config.get('avg_floor_area', 120),
            'house_types': self._config.get('house_types', 'Uniform'),
            'occupancy_pattern': self._config.get('occupancy_pattern', 'Standard')
        }
    
    def get_load_config(self) -> Dict[str, Any]:
        """Get load settings configuration in UI format"""
        return {
            'base_load_mean': self._config.get('base_load_mean', 0.5),
            'base_load_std': self._config.get('base_load_std', 0.1),
            'hvac_penetration': self._config.get('hvac_penetration', 80),
            'temp_sensitivity': self._config.get('temp_sensitivity', 0.3)
        }
    
    def get_ev_config(self) -> Dict[str, Any]:
        """Get EV configuration in UI format"""
        return {
            'ev_penetration': self._config.get('ev_penetration', 30),
            'ev_battery_capacity': self._config.get('ev_battery_capacity', 40),
            'ev_charging_power': self._config.get('ev_charging_power', 7.0),
            'ev_charging_hours': self._config.get('ev_charging_hours', '18-24, 0-6')
        }
    
    def get_full_config_for_ui(self) -> Dict[str, Any]:
        """Get complete configuration in format suitable for UI"""
        return {
            'avg_occupants': self._config.get('avg_occupants', 2.5),
            'avg_floor_area': self._config.get('avg_floor_area', 120),
            'house_types': self._config.get('house_types', 'Uniform'),
            'occupancy_pattern': self._config.get('occupancy_pattern', 'Standard'),
            'base_load_mean': self._config.get('base_load_mean', 0.5),
            'base_load_std': self._config.get('base_load_std', 0.1),
            'hvac_penetration': self._config.get('hvac_penetration', 80),
            'temp_sensitivity': self._config.get('temp_sensitivity', 0.3),
            'ev_penetration': self._config.get('ev_penetration', 30),
            'ev_battery_capacity': self._config.get('ev_battery_capacity', 40),
            'ev_charging_power': self._config.get('ev_charging_power', 7.0),
            'ev_charging_hours': self._config.get('ev_charging_hours', '18-24, 0-6'),
            'appliances': self.get_appliances_for_ui()
        }
    
    def get_appliances_for_ui(self) -> List[Dict[str, Any]]:
        """Get appliances in format suitable for UI"""
        appliances = []
        for appliance in self._appliances:
            if len(appliance) >= 5:
                appliances.append({
                    'name': appliance[0],
                    'power_kw': float(appliance[1]),
                    'duration_hours': float(appliance[2]),
                    'start_hour': int(appliance[3]),
                    'probability': float(appliance[4]) / 100.0  # Convert % to decimal
                })
        return appliances
    
    def update_from_ui_config(self, ui_config: Dict[str, Any]) -> None:
        """Update configuration from UI data"""
        
        # Update basic config
        config_updates = {
            'avg_occupants': ui_config.get('avg_occupants', 2.5),
            'avg_floor_area': ui_config.get('avg_floor_area', 120),
            'house_types': ui_config.get('house_types', 'uniform'),
            'occupancy_pattern': ui_config.get('occupancy_pattern', 'standard'),
            'base_load_mean': ui_config.get('base_load_mean', 0.5),
            'base_load_std': ui_config.get('base_load_std', 0.1),
            'hvac_penetration': ui_config.get('hvac_penetration', 0.8) * 100,  # Convert to %
            'temp_sensitivity': ui_config.get('temp_sensitivity', 0.3),
            'ev_penetration': ui_config.get('ev_penetration', 0.3) * 100,  # Convert to %
            'ev_battery_capacity': ui_config.get('ev_battery_capacity', 40),
            'ev_charging_power': ui_config.get('ev_charging_power', 7.0),
            'ev_charging_hours': ui_config.get('ev_charging_hours', '18-24, 0-6')
        }
        
        self.update_config(config_updates)
        
        # Update appliances
        appliances_data = []
        for appliance in ui_config.get('appliances', []):
            appliances_data.append([
                appliance.get('name', 'Unknown'),
                appliance.get('power_kw', 0.5),
                appliance.get('duration_hours', 1),
                appliance.get('start_hour', 12),
                appliance.get('probability', 0.5) * 100  # Convert to %
            ])
        
        self.save_appliances(appliances_data)
    
    def export_to_json(self, output_path: str = None) -> str:
        """Export configuration to JSON file"""
        
        if output_path is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = self.data_dir / f"house_config_export_{timestamp}.json"
        else:
            output_path = Path(output_path)
        
        data = {
            'metadata': {
                'export_date': datetime.now().isoformat(),
                'source_files': [str(self.config_file), str(self.appliances_file)]
            },
            'configuration': self._config,
            'appliances': self._appliances
        }
        
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=4)
            
            print(f"📤 Configuration exported to: {output_path}")
            return str(output_path)
            
        except Exception as e:
            print(f"❌ Error exporting configuration: {e}")
            return None
    
    def backup_configuration(self) -> str:
        """Create a backup of current configuration"""
        
        backup_dir = self.data_dir / "backups"
        backup_dir.mkdir(exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = backup_dir / f"house_backup_{timestamp}.csv"
        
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
            
            # Add appliances data
            for i, appliance in enumerate(self._appliances):
                backup_data.append({
                    'Type': 'Appliance',
                    'Index': i,
                    'Name': appliance[0] if len(appliance) > 0 else '',
                    'Power_kW': appliance[1] if len(appliance) > 1 else '',
                    'Duration_hrs': appliance[2] if len(appliance) > 2 else '',
                    'Start_hour': appliance[3] if len(appliance) > 3 else '',
                    'Probability_%': appliance[4] if len(appliance) > 4 else '',
                    'Timestamp': timestamp
                })
            
            # Write backup
            fieldnames = ['Type', 'Parameter', 'Value', 'Index', 'Name', 'Power_kW', 
                         'Duration_hrs', 'Start_hour', 'Probability_%', 'Timestamp']
            
            with open(backup_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(backup_data)
            
            print(f"💾 Backup created: {backup_file}")
            return str(backup_file)
            
        except Exception as e:
            print(f"❌ Error creating backup: {e}")
            return None


# Singleton instance for easy access
_house_csv_model_instance = None

def get_house_csv_model(data_dir: str = None) -> HouseCSVModel:
    """Get singleton instance of HouseCSVModel"""
    global _house_csv_model_instance
    if _house_csv_model_instance is None:
        _house_csv_model_instance = HouseCSVModel(data_dir)
    return _house_csv_model_instance


def initialize_house_csv_system(data_dir: str = None) -> HouseCSVModel:
    """Initialize the house CSV system and return the model"""
    return get_house_csv_model(data_dir)
