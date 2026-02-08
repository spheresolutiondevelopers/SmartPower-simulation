# src/models/solar_csv_manager.py
"""
Solar CSV Manager - Business logic for CSV-based solar configuration management
"""

import os
import pandas as pd
from pathlib import Path
from typing import Dict, List, Any, Optional
import csv

class SolarCSVManager:
    """Manager for solar configuration CSV files"""
    
    def __init__(self, base_data_dir: str = None):
        """
        Initialize the CSV manager
        
        Args:
            base_data_dir: Base directory for data storage (default: data/raw/solar)
        """
        if base_data_dir is None:
            # Default path: project_root/data/raw/solar
            current_dir = Path(__file__).parent.parent.parent
            self.base_data_dir = current_dir / "data" / "raw" / "solar"
        else:
            self.base_data_dir = Path(base_data_dir)
        
        # Ensure directory exists
        self.base_data_dir.mkdir(parents=True, exist_ok=True)
        
        # Define CSV file paths
        self.system_csv = self.base_data_dir / "system_configuration.csv"
        self.panel_specs_csv = self.base_data_dir / "panel_specifications.csv"
        self.orientation_csv = self.base_data_dir / "orientation_tracking.csv"
        self.performance_csv = self.base_data_dir / "performance_settings.csv"
        self.panel_types_csv = self.base_data_dir / "panel_types_database.csv"
        
        # Initialize CSV files if they don't exist
        self.initialize_csv_files()
    
    def initialize_csv_files(self):
        """Initialize all CSV files with default values if they don't exist"""
        # System Configuration
        if not self.system_csv.exists():
            system_defaults = [
                {
                    "parameter": "Total Capacity",
                    "value": 250,
                    "unit": "kW",
                    "min": 0,
                    "max": 10000,
                    "step": 10,
                    "decimals": 0,
                    "widget_type": "QDoubleSpinBox"
                },
                {
                    "parameter": "Number of Systems",
                    "value": 50,
                    "unit": "systems",
                    "min": 1,
                    "max": 1000,
                    "step": 1,
                    "decimals": 0,
                    "widget_type": "QSpinBox"
                },
                {
                    "parameter": "Average System Size",
                    "value": 5,
                    "unit": "kW",
                    "min": 1,
                    "max": 100,
                    "step": 0.5,
                    "decimals": 1,
                    "widget_type": "QDoubleSpinBox"
                },
                {
                    "parameter": "Size Distribution",
                    "value": "Normal Distribution",
                    "unit": "",
                    "options": "Uniform,Normal Distribution,Log-normal,Custom Distribution",
                    "widget_type": "QComboBox"
                },
                {
                    "parameter": "Solar Penetration",
                    "value": 50,
                    "unit": "%",
                    "min": 0,
                    "max": 100,
                    "step": 1,
                    "decimals": 0,
                    "widget_type": "QSlider"
                }
            ]
            pd.DataFrame(system_defaults).to_csv(self.system_csv, index=False)
        
        # Panel Specifications
        if not self.panel_specs_csv.exists():
            panel_defaults = [
                {
                    "parameter": "Panel Efficiency",
                    "value": 18.0,
                    "unit": "%",
                    "min": 5,
                    "max": 30,
                    "step": 0.5,
                    "decimals": 1,
                    "widget_type": "QDoubleSpinBox"
                },
                {
                    "parameter": "Temperature Coefficient",
                    "value": -0.004,
                    "unit": "%/°C",
                    "min": -1,
                    "max": 0,
                    "step": 0.001,
                    "decimals": 3,
                    "widget_type": "QDoubleSpinBox"
                },
                {
                    "parameter": "Panel Technology",
                    "value": "Monocrystalline Silicon",
                    "unit": "",
                    "options": "Monocrystalline Silicon,Polycrystalline Silicon,Thin Film (CdTe),Thin Film (CIGS),PERC,HJT,Bifacial",
                    "widget_type": "QComboBox"
                },
                {
                    "parameter": "Annual Degradation",
                    "value": 0.5,
                    "unit": "%/year",
                    "min": 0,
                    "max": 5,
                    "step": 0.1,
                    "decimals": 2,
                    "widget_type": "QDoubleSpinBox"
                },
                {
                    "parameter": "Soiling Losses",
                    "value": 2.0,
                    "unit": "%",
                    "min": 0,
                    "max": 10,
                    "step": 0.5,
                    "decimals": 1,
                    "widget_type": "QDoubleSpinBox"
                }
            ]
            pd.DataFrame(panel_defaults).to_csv(self.panel_specs_csv, index=False)
        
        # Orientation & Tracking
        if not self.orientation_csv.exists():
            orientation_defaults = [
                {
                    "parameter": "Tilt Angle",
                    "value": 30,
                    "unit": "°",
                    "min": 0,
                    "max": 90,
                    "step": 1,
                    "decimals": 0,
                    "widget_type": "QSlider"
                },
                {
                    "parameter": "Azimuth Angle",
                    "value": 180,
                    "unit": "°",
                    "min": 0,
                    "max": 360,
                    "step": 1,
                    "decimals": 0,
                    "widget_type": "QSlider"
                },
                {
                    "parameter": "Tracking System",
                    "value": "Fixed",
                    "unit": "",
                    "options": "Fixed,Single-Axis Tracking,Dual-Axis Tracking,Seasonal Adjustment",
                    "widget_type": "QComboBox"
                },
                {
                    "parameter": "Shading Losses",
                    "value": 5.0,
                    "unit": "%",
                    "min": 0,
                    "max": 100,
                    "step": 0.5,
                    "decimals": 1,
                    "widget_type": "QDoubleSpinBox"
                }
            ]
            pd.DataFrame(orientation_defaults).to_csv(self.orientation_csv, index=False)
        
        # Performance Settings
        if not self.performance_csv.exists():
            performance_defaults = [
                {
                    "parameter": "Inverter Efficiency",
                    "value": 96.0,
                    "unit": "%",
                    "min": 85,
                    "max": 99,
                    "step": 0.5,
                    "decimals": 1,
                    "widget_type": "QDoubleSpinBox"
                },
                {
                    "parameter": "System Losses",
                    "value": 14.0,
                    "unit": "%",
                    "min": 0,
                    "max": 20,
                    "step": 0.5,
                    "decimals": 1,
                    "widget_type": "QDoubleSpinBox"
                },
                {
                    "parameter": "Performance Ratio",
                    "value": 75.0,
                    "unit": "%",
                    "min": 0,
                    "max": 100,
                    "step": 0.1,
                    "decimals": 1,
                    "widget_type": "QProgressBar"
                }
            ]
            pd.DataFrame(performance_defaults).to_csv(self.performance_csv, index=False)
        
        # Panel Types Database
        if not self.panel_types_csv.exists():
            panel_types_defaults = [
                {
                    "model": "SunPower Maxeon 3",
                    "power_w": 400,
                    "efficiency_percent": 22.6,
                    "temp_coeff": -0.29,
                    "technology": "Monocrystalline Silicon",
                    "price_per_w": 0.85
                },
                {
                    "model": "LG Neon R",
                    "power_w": 380,
                    "efficiency_percent": 22.0,
                    "temp_coeff": -0.30,
                    "technology": "Monocrystalline Silicon",
                    "price_per_w": 0.78
                },
                {
                    "model": "Panasonic HIT",
                    "power_w": 370,
                    "efficiency_percent": 21.2,
                    "temp_coeff": -0.26,
                    "technology": "HJT",
                    "price_per_w": 0.82
                },
                {
                    "model": "REC Alpha Pure",
                    "power_w": 410,
                    "efficiency_percent": 22.3,
                    "temp_coeff": -0.24,
                    "technology": "PERC",
                    "price_per_w": 0.72
                },
                {
                    "model": "Jinko Tiger Pro",
                    "power_w": 585,
                    "efficiency_percent": 21.4,
                    "temp_coeff": -0.35,
                    "technology": "Monocrystalline Silicon",
                    "price_per_w": 0.65
                },
                {
                    "model": "Trina Vertex",
                    "power_w": 550,
                    "efficiency_percent": 21.1,
                    "temp_coeff": -0.34,
                    "technology": "Monocrystalline Silicon",
                    "price_per_w": 0.62
                },
                {
                    "model": "Canadian Solar HiDM",
                    "power_w": 445,
                    "efficiency_percent": 21.3,
                    "temp_coeff": -0.34,
                    "technology": "Monocrystalline Silicon",
                    "price_per_w": 0.68
                },
                {
                    "model": "First Solar Series 6",
                    "power_w": 460,
                    "efficiency_percent": 18.6,
                    "temp_coeff": -0.28,
                    "technology": "Thin Film (CdTe)",
                    "price_per_w": 0.58
                },
                {
                    "model": "Q Cells Q.PEAK DUO",
                    "power_w": 400,
                    "efficiency_percent": 20.6,
                    "temp_coeff": -0.34,
                    "technology": "Monocrystalline Silicon",
                    "price_per_w": 0.70
                },
                {
                    "model": "Longi Hi-MO 5",
                    "power_w": 540,
                    "efficiency_percent": 21.3,
                    "temp_coeff": -0.35,
                    "technology": "Monocrystalline Silicon",
                    "price_per_w": 0.60
                }
            ]
            pd.DataFrame(panel_types_defaults).to_csv(self.panel_types_csv, index=False)
    
    def load_system_configuration(self) -> Dict[str, Any]:
        """Load system configuration from CSV"""
        df = pd.read_csv(self.system_csv)
        config = {}
        
        for _, row in df.iterrows():
            param = row['parameter']
            config[param] = {
                'value': row['value'],
                'unit': row['unit'],
                'widget_type': row['widget_type']
            }
            
            # Add numeric properties if they exist
            if 'min' in df.columns:
                config[param]['min'] = row['min']
            if 'max' in df.columns:
                config[param]['max'] = row['max']
            if 'step' in df.columns:
                config[param]['step'] = row['step']
            if 'decimals' in df.columns:
                config[param]['decimals'] = row['decimals']
            if 'options' in df.columns and pd.notna(row['options']):
                config[param]['options'] = row['options'].split(',')
        
        return config
    
    def load_panel_specifications(self) -> Dict[str, Any]:
        """Load panel specifications from CSV"""
        df = pd.read_csv(self.panel_specs_csv)
        config = {}
        
        for _, row in df.iterrows():
            param = row['parameter']
            config[param] = {
                'value': row['value'],
                'unit': row['unit'],
                'widget_type': row['widget_type']
            }
            
            # Add numeric properties
            if 'min' in df.columns:
                config[param]['min'] = row['min']
            if 'max' in df.columns:
                config[param]['max'] = row['max']
            if 'step' in df.columns:
                config[param]['step'] = row['step']
            if 'decimals' in df.columns:
                config[param]['decimals'] = row['decimals']
            if 'options' in df.columns and pd.notna(row['options']):
                config[param]['options'] = row['options'].split(',')
        
        return config
    
    def load_orientation_tracking(self) -> Dict[str, Any]:
        """Load orientation and tracking settings from CSV"""
        df = pd.read_csv(self.orientation_csv)
        config = {}
        
        for _, row in df.iterrows():
            param = row['parameter']
            config[param] = {
                'value': row['value'],
                'unit': row['unit'],
                'widget_type': row['widget_type']
            }
            
            # Add numeric properties
            if 'min' in df.columns:
                config[param]['min'] = row['min']
            if 'max' in df.columns:
                config[param]['max'] = row['max']
            if 'step' in df.columns:
                config[param]['step'] = row['step']
            if 'decimals' in df.columns:
                config[param]['decimals'] = row['decimals']
            if 'options' in df.columns and pd.notna(row['options']):
                config[param]['options'] = row['options'].split(',')
        
        return config
    
    def load_performance_settings(self) -> Dict[str, Any]:
        """Load performance settings from CSV"""
        df = pd.read_csv(self.performance_csv)
        config = {}
        
        for _, row in df.iterrows():
            param = row['parameter']
            config[param] = {
                'value': row['value'],
                'unit': row['unit'],
                'widget_type': row['widget_type']
            }
            
            # Add numeric properties
            if 'min' in df.columns:
                config[param]['min'] = row['min']
            if 'max' in df.columns:
                config[param]['max'] = row['max']
            if 'step' in df.columns:
                config[param]['step'] = row['step']
            if 'decimals' in df.columns:
                config[param]['decimals'] = row['decimals']
        
        return config
    
    def load_panel_types(self) -> List[List[Any]]:
        """Load panel types from CSV"""
        df = pd.read_csv(self.panel_types_csv)
        panel_types = []
        
        for _, row in df.iterrows():
            panel = []
            panel.append(row['model'])  # Model
            panel.append(row['power_w'])  # Power
            panel.append(row['efficiency_percent'])  # Efficiency
            panel.append(row['temp_coeff'])  # Temp coefficient
            panel.append(row['technology'])  # Technology
            panel.append(row['price_per_w'])  # Price
            
            panel_types.append(panel)
        
        return panel_types
    
    def save_system_configuration(self, config: Dict[str, Any]) -> None:
        """Save system configuration to CSV"""
        df = pd.read_csv(self.system_csv)
        
        for _, row in df.iterrows():
            param = row['parameter']
            if param in config:
                df.loc[df['parameter'] == param, 'value'] = config[param]
        
        df.to_csv(self.system_csv, index=False)
    
    def save_panel_specifications(self, config: Dict[str, Any]) -> None:
        """Save panel specifications to CSV"""
        df = pd.read_csv(self.panel_specs_csv)
        
        for _, row in df.iterrows():
            param = row['parameter']
            if param in config:
                df.loc[df['parameter'] == param, 'value'] = config[param]
        
        df.to_csv(self.panel_specs_csv, index=False)
    
    def save_orientation_tracking(self, config: Dict[str, Any]) -> None:
        """Save orientation and tracking settings to CSV"""
        df = pd.read_csv(self.orientation_csv)
        
        for _, row in df.iterrows():
            param = row['parameter']
            if param in config:
                df.loc[df['parameter'] == param, 'value'] = config[param]
        
        df.to_csv(self.orientation_csv, index=False)
    
    def save_performance_settings(self, config: Dict[str, Any]) -> None:
        """Save performance settings to CSV"""
        df = pd.read_csv(self.performance_csv)
        
        for _, row in df.iterrows():
            param = row['parameter']
            if param in config:
                df.loc[df['parameter'] == param, 'value'] = config[param]
        
        df.to_csv(self.performance_csv, index=False)
    
    def save_panel_types(self, panel_types: List[List[Any]]) -> None:
        """Save panel types to CSV"""
        rows = []
        for panel in panel_types:
            rows.append({
                'model': panel[0],
                'power_w': panel[1],
                'efficiency_percent': panel[2],
                'temp_coeff': panel[3],
                'technology': panel[4],
                'price_per_w': panel[5]
            })
        
        pd.DataFrame(rows).to_csv(self.panel_types_csv, index=False)
    
    def load_all_configurations(self) -> Dict[str, Any]:
        """Load all configurations into a single dictionary"""
        config = {
            'system': self.load_system_configuration(),
            'panel': self.load_panel_specifications(),
            'orientation': self.load_orientation_tracking(),
            'performance': self.load_performance_settings(),
            'panel_types': self.load_panel_types()
        }
        return config
    
    def save_all_configurations(self, config: Dict[str, Any]) -> None:
        """Save all configurations from a single dictionary"""
        if 'system' in config:
            self.save_system_configuration(config['system'])
        if 'panel' in config:
            self.save_panel_specifications(config['panel'])
        if 'orientation' in config:
            self.save_orientation_tracking(config['orientation'])
        if 'performance' in config:
            self.save_performance_settings(config['performance'])
        if 'panel_types' in config:
            self.save_panel_types(config['panel_types'])
    
    def get_config_summary(self) -> str:
        """Get a summary of all configurations"""
        summary = "Solar Configuration Summary:\n"
        summary += "=" * 50 + "\n"
        
        try:
            # System configuration
            system = self.load_system_configuration()
            summary += "\nSystem Configuration:\n"
            for param, data in system.items():
                summary += f"  {param}: {data.get('value', 'N/A')} {data.get('unit', '')}\n"
            
            # Panel specifications
            panel = self.load_panel_specifications()
            summary += "\nPanel Specifications:\n"
            for param, data in panel.items():
                summary += f"  {param}: {data.get('value', 'N/A')} {data.get('unit', '')}\n"
            
            # Orientation
            orientation = self.load_orientation_tracking()
            summary += "\nOrientation & Tracking:\n"
            for param, data in orientation.items():
                summary += f"  {param}: {data.get('value', 'N/A')} {data.get('unit', '')}\n"
            
            # Performance
            performance = self.load_performance_settings()
            summary += "\nPerformance Settings:\n"
            for param, data in performance.items():
                summary += f"  {param}: {data.get('value', 'N/A')} {data.get('unit', '')}\n"
            
            # Panel types count
            panel_types = self.load_panel_types()
            summary += f"\nPanel Types Database: {len(panel_types)} panels\n"
            
        except Exception as e:
            summary += f"\nError loading configuration: {str(e)}"
        
        return summary


def initialize_solar_data():
    """Initialize solar data directory and CSV files"""
    manager = SolarCSVManager()
    print("Solar CSV Manager initialized successfully!")
    print(f"Data directory: {manager.base_data_dir}")
    print("\nCreated/Verified CSV files:")
    print(f"  - {manager.system_csv.name}")
    print(f"  - {manager.panel_specs_csv.name}")
    print(f"  - {manager.orientation_csv.name}")
    print(f"  - {manager.performance_csv.name}")
    print(f"  - {manager.panel_types_csv.name}")
    
    # Print summary
    print("\n" + manager.get_config_summary())
    
    return manager


if __name__ == "__main__":
    # Test the CSV manager
    manager = initialize_solar_data()
    
    # Example: Load all configurations
    config = manager.load_all_configurations()
    print(f"\nLoaded {len(config)} configuration sections")
