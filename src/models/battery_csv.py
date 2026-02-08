
"""
Battery CSV Data Management - Business Logic Layer
Handles all CSV data operations, initialization, and data access
Separated from UI logic for clean architecture
"""

import os
import csv
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional, Union
import pandas as pd


class BatteryCSVManager:
    """Business logic for managing battery configuration CSV data"""
    
    # Default configuration values
    DEFAULT_CONFIG = {
        'system': {
            'total_capacity_kwh': 500,
            'num_batteries': 50,
            'avg_battery_size_kwh': 10,
            'size_distribution': 'normal',
            'battery_penetration': 0.3,
            'initial_soc': 0.5
        },
        'specifications': {
            'battery_chemistry': 'Lithium-ion (NMC)',
            'nominal_voltage': 48,
            'depth_of_discharge': 0.9,
            'temp_min': -10,
            'temp_max': 45,
            'self_discharge_rate': 0.03
        },
        'performance': {
            'charge_efficiency': 0.95,
            'discharge_efficiency': 0.95,
            'max_charge_rate_kw': 5,
            'max_discharge_rate_kw': 5,
            'c_rate': 0.5
        },
        'economics': {
            'capital_cost': 300,
            'om_cost': 15,
            'cycle_life': 5000,
            'calendar_life': 10,
            'degradation_rate': 0.025,
            'warranty_period': 10
        }
    }
    
    # Default battery types with emojis
    DEFAULT_BATTERY_TYPES = [
        ["🔋 Tesla Powerwall 2", 13.5, "Lithium-ion (NMC)", 90, 10000, 15, 450, 7],
        ["⚡ LG Chem RESU", 9.8, "Lithium-ion (NMC)", 95, 6000, 10, 650, 5],
        ["🔋 BYD B-Box", 10.2, "Lithium-ion (LFP)", 92, 8000, 15, 350, 5],
        ["✨ Sonnen Eco", 10, "Lithium-ion (LFP)", 96, 10000, 20, 850, 4.5],
        ["🔋 Pylontech US2000", 2.4, "Lithium-ion (LFP)", 95, 6000, 10, 400, 2.5],
        ["⚡ Enphase IQ Battery", 10, "Lithium-ion (NMC)", 94, 4000, 10, 750, 5.7],
        ["🔋 SimpliPhi PHI 3.8", 3.8, "Lithium-ion (LFP)", 98, 10000, 15, 1200, 3.8],
        ["🧪 Rolls S-550", 2.1, "Lead-acid", 85, 1500, 8, 250, 0.5],
        ["💧 Redox Flow 20", 20, "Flow Battery", 75, 20000, 20, 800, 10],
        ["✨ Aquion AHI 25", 25, "Sodium-ion", 85, 3000, 10, 300, 5]
    ]
    
    def __init__(self, data_path: Optional[Union[str, Path]] = None):
        """
        Initialize Battery CSV Manager
        
        Args:
            data_path: Base path for data storage. If None, uses default location.
        """
        if data_path is None:
            # Default to project data directory
            project_root = Path(__file__).parent.parent.parent.parent
            self.data_path = project_root / 'data'
        else:
            self.data_path = Path(data_path)
        
        # Define folder structure
        self._setup_folder_structure()
        
        # Define CSV file structure
        self._setup_csv_structure()
    
    def _setup_folder_structure(self):
        """Setup the folder structure for battery data"""
        self.folders = {
            'raw': self.data_path / 'raw',
            'battery': self.data_path / 'raw' / 'battery',
            'system_config': self.data_path / 'raw' / 'battery' / 'system_configuration',
            'specifications': self.data_path / 'raw' / 'battery' / 'specifications',
            'performance': self.data_path / 'raw' / 'battery' / 'performance',
            'economics': self.data_path / 'raw' / 'battery' / 'economics',
            'battery_types': self.data_path / 'raw' / 'battery' / 'battery_types',
            'backup': self.data_path / 'backup' / 'battery'
        }
    
    def _setup_csv_structure(self):
        """Setup the CSV file structure and headers"""
        self.csv_files = {
            'system_configuration': {
                'path': self.folders['system_config'] / 'system_configuration.csv',
                'headers': [
                    'parameter', 'value', 'unit', 'description', 
                    'category', 'data_type', 'min_value', 'max_value',
                    'default_value', 'last_modified'
                ],
                'default_data': self._get_default_system_config_data()
            },
            'specifications': {
                'path': self.folders['specifications'] / 'specifications.csv',
                'headers': [
                    'parameter', 'value', 'unit', 'description',
                    'category', 'data_type', 'min_value', 'max_value',
                    'default_value', 'last_modified'
                ],
                'default_data': self._get_default_specifications_data()
            },
            'performance': {
                'path': self.folders['performance'] / 'performance.csv',
                'headers': [
                    'parameter', 'value', 'unit', 'description',
                    'category', 'data_type', 'min_value', 'max_value',
                    'default_value', 'last_modified', 'color_code'
                ],
                'default_data': self._get_default_performance_data()
            },
            'economics': {
                'path': self.folders['economics'] / 'economics.csv',
                'headers': [
                    'parameter', 'value', 'unit', 'description',
                    'category', 'data_type', 'min_value', 'max_value',
                    'default_value', 'last_modified', 'lcos_value', 'lcos_status'
                ],
                'default_data': self._get_default_economics_data()
            },
            'battery_types': {
                'path': self.folders['battery_types'] / 'battery_types.csv',
                'headers': [
                    'model', 'capacity_kwh', 'chemistry', 'efficiency_percent',
                    'cycles', 'lifetime_years', 'cost_per_kwh', 'power_kw',
                    'manufacturer', 'voltage', 'weight_kg', 'dimensions',
                    'warranty_years', 'temperature_range', 'soc_range',
                    'created_date', 'last_updated'
                ],
                'default_data': self._get_default_battery_types_data()
            }
        }
    
    def _get_default_system_config_data(self) -> List[List[str]]:
        """Get default system configuration data"""
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return [
            ['total_capacity_kwh', '500', 'kWh', 'Total battery system capacity', 'capacity', 'float', '0', '10000', '500', current_time],
            ['num_batteries', '50', 'units', 'Number of individual battery units', 'quantity', 'int', '1', '1000', '50', current_time],
            ['avg_battery_size_kwh', '10', 'kWh', 'Average capacity per battery', 'capacity', 'float', '1', '100', '10', current_time],
            ['size_distribution', 'normal', '', 'Distribution of battery sizes', 'distribution', 'string', '', '', 'normal', current_time],
            ['battery_penetration', '30', '%', 'Percentage of houses with batteries', 'penetration', 'float', '0', '100', '30', current_time],
            ['initial_soc', '50', '%', 'Initial state of charge', 'state', 'float', '0', '100', '50', current_time]
        ]
    
    def _get_default_specifications_data(self) -> List[List[str]]:
        """Get default specifications data"""
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return [
            ['battery_chemistry', 'Lithium-ion (NMC)', '', 'Type of battery chemistry', 'chemistry', 'string', '', '', 'Lithium-ion (NMC)', current_time],
            ['nominal_voltage', '48', 'V', 'Nominal operating voltage', 'electrical', 'float', '12', '1000', '48', current_time],
            ['depth_of_discharge', '90', '%', 'Maximum depth of discharge', 'performance', 'float', '50', '100', '90', current_time],
            ['temp_min', '-10', '°C', 'Minimum operating temperature', 'environmental', 'float', '-30', '30', '-10', current_time],
            ['temp_max', '45', '°C', 'Maximum operating temperature', 'environmental', 'float', '0', '60', '45', current_time],
            ['self_discharge_rate', '3', '%/month', 'Monthly self-discharge rate', 'performance', 'float', '0', '20', '3', current_time]
        ]
    
    def _get_default_performance_data(self) -> List[List[str]]:
        """Get default performance data"""
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return [
            ['charge_efficiency', '95', '%', 'Battery charging efficiency', 'efficiency', 'float', '80', '99', '95', current_time, '#22c55e'],
            ['discharge_efficiency', '95', '%', 'Battery discharging efficiency', 'efficiency', 'float', '80', '99', '95', current_time, '#22c55e'],
            ['max_charge_rate_kw', '5', 'kW', 'Maximum charging power', 'power', 'float', '1', '100', '5', current_time, '#22c55e'],
            ['max_discharge_rate_kw', '5', 'kW', 'Maximum discharging power', 'power', 'float', '1', '100', '5', current_time, '#ef4444'],
            ['c_rate', '0.5', 'C', 'Charge/discharge rate', 'rate', 'float', '0.1', '5', '0.5', current_time, '#a855f7']
        ]
    
    def _get_default_economics_data(self) -> List[List[str]]:
        """Get default economics data"""
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return [
            ['capital_cost', '300', '$/kWh', 'Initial capital cost per kWh', 'cost', 'float', '100', '2000', '300', current_time, '0.185', 'Good'],
            ['om_cost', '15', '$/kW-year', 'Annual operation & maintenance cost', 'cost', 'float', '0', '100', '15', current_time, '0.185', 'Good'],
            ['cycle_life', '5000', 'cycles', 'Total charge-discharge cycles', 'lifetime', 'int', '100', '10000', '5000', current_time, '0.185', 'Good'],
            ['calendar_life', '10', 'years', 'Expected calendar life', 'lifetime', 'int', '1', '20', '10', current_time, '0.185', 'Good'],
            ['degradation_rate', '2.5', '%/year', 'Annual capacity degradation', 'degradation', 'float', '0', '10', '2.5', current_time, '0.185', 'Good'],
            ['warranty_period', '10', 'years', 'Manufacturer warranty period', 'warranty', 'int', '1', '20', '10', current_time, '0.185', 'Good']
        ]
    
    def _get_default_battery_types_data(self) -> List[List[str]]:
        """Get default battery types data (without emojis for CSV)"""
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Remove emojis for CSV storage
        default_types = []
        for battery in self.DEFAULT_BATTERY_TYPES:
            model = str(battery[0]).replace("🔋", "").replace("⚡", "").replace("🧪", "").replace("💧", "").replace("✨", "").strip()
            chemistry = str(battery[2]).replace("🔋", "").replace("⚡", "").replace("🧪", "").replace("💧", "").replace("✨", "").strip()
            
            default_types.append([
                model,
                str(battery[1]),
                chemistry,
                str(battery[3]),
                str(battery[4]),
                str(battery[5]),
                str(battery[6]),
                str(battery[7]),
                self._get_manufacturer_from_model(model),
                '48',  # Default voltage
                self._get_weight_from_capacity(battery[1]),
                self._get_dimensions_from_capacity(battery[1]),
                str(battery[5]),  # Use lifetime as warranty
                '-10 to 45',  # Default temperature range
                '0-100',  # Default SOC range
                current_time,
                current_time
            ])
        
        return default_types
    
    def _get_manufacturer_from_model(self, model: str) -> str:
        """Extract manufacturer from model name"""
        model_lower = model.lower()
        if 'tesla' in model_lower:
            return 'Tesla'
        elif 'lg' in model_lower:
            return 'LG'
        elif 'byd' in model_lower:
            return 'BYD'
        elif 'sonnen' in model_lower:
            return 'Sonnen'
        elif 'pylontech' in model_lower:
            return 'Pylontech'
        elif 'enphase' in model_lower:
            return 'Enphase'
        elif 'simpliphi' in model_lower:
            return 'SimpliPhi'
        elif 'rolls' in model_lower:
            return 'Rolls'
        elif 'redox' in model_lower or 'flow' in model_lower:
            return 'Redox'
        elif 'aquion' in model_lower:
            return 'Aquion'
        return 'Unknown'

    def load_battery_configuration(self) -> Dict[str, Any]:
        """
        Get battery configuration in the format expected by simulation.py
        Compatibility method for backward compatibility
        """
        config = self.load_all_configuration()
    
        # Extract values in the expected format
        system_config = config.get('system', {})
        perf_config = config.get('performance', {})
    
        return {
            'capacity': system_config.get('total_capacity_kwh', 100),
            'initial_soc': system_config.get('initial_soc', 50),
            'charge_rate': perf_config.get('max_charge_rate_kw', 50),
            'discharge_rate': perf_config.get('max_discharge_rate_kw', 50),
            'efficiency': perf_config.get('charge_efficiency', 95) / 100.0
        }
    
    def _get_weight_from_capacity(self, capacity: float) -> str:
        """Estimate weight based on capacity (kg per kWh)"""
        # Rough estimate: 10 kg per kWh for lithium-ion
        return str(int(capacity * 10))
    
    def _get_dimensions_from_capacity(self, capacity: float) -> str:
        """Estimate dimensions based on capacity"""
        if capacity < 5:
            return "400x300x150mm"
        elif capacity < 10:
            return "600x400x200mm"
        elif capacity < 20:
            return "800x600x300mm"
        else:
            return "1000x800x400mm"
    
    def initialize_data_structure(self, force: bool = False) -> Dict[str, bool]:
        """
        Initialize the complete data structure including folders and CSV files
        
        Args:
            force: If True, overwrite existing files
            
        Returns:
            Dictionary with initialization results for each file
        """
        results = {}
        
        try:
            print("Initializing battery data structure...")
            
            # Create all folders
            self._create_folders()
            
            # Initialize all CSV files
            for file_name, file_info in self.csv_files.items():
                results[file_name] = self._initialize_csv_file(
                    file_info['path'],
                    file_info['headers'],
                    file_info['default_data'],
                    force
                )
            
            # Create initialization summary
            self._create_initialization_summary(results)
            
            print("Data structure initialization complete")
            
        except Exception as e:
            print(f"Error initializing data structure: {e}")
            import traceback
            traceback.print_exc()
        
        return results
    
    def _create_folders(self):
        """Create all necessary folders"""
        for folder_name, folder_path in self.folders.items():
            try:
                folder_path.mkdir(parents=True, exist_ok=True)
                print(f"Created folder: {folder_path.relative_to(self.data_path)}")
            except Exception as e:
                print(f"Error creating folder {folder_name}: {e}")
    
    def _initialize_csv_file(self, file_path: Path, headers: List[str], 
                            default_data: List[List[str]], force: bool) -> bool:
        """
        Initialize a single CSV file
        
        Args:
            file_path: Path to CSV file
            headers: List of column headers
            default_data: Default data rows
            force: Overwrite existing file
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if file_path.exists() and not force:
                print(f"CSV already exists: {file_path.name}")
                return True
            
            print(f"Creating CSV: {file_path.name}")
            
            with open(file_path, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(headers)
                for row in default_data:
                    writer.writerow(row)
            
            print(f"Successfully created {file_path.name} with {len(default_data)} rows")
            return True
            
        except Exception as e:
            print(f"Error creating {file_path.name}: {e}")
            return False
    
    def _create_initialization_summary(self, results: Dict[str, bool]):
        """Create a summary of initialization results"""
        summary_path = self.folders['battery'] / 'initialization_summary.json'
        
        summary = {
            'initialization_date': datetime.now().isoformat(),
            'data_path': str(self.data_path),
            'results': results,
            'csv_files': {}
        }
        
        # Add file details
        for file_name, file_info in self.csv_files.items():
            file_path = file_info['path']
            if file_path.exists():
                with open(file_path, 'r', encoding='utf-8') as f:
                    reader = csv.reader(f)
                    rows = list(reader)
                    summary['csv_files'][file_name] = {
                        'path': str(file_path.relative_to(self.data_path)),
                        'headers': rows[0] if rows else [],
                        'row_count': len(rows) - 1 if len(rows) > 1 else 0
                    }
        
        # Write summary
        with open(summary_path, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2)
        
        print(f"Initialization summary saved to: {summary_path.relative_to(self.data_path)}")
    
    def load_all_configuration(self) -> Dict[str, Any]:
        """
        Load all battery configuration from CSV files
        
        Returns:
            Dictionary with all configuration data organized by category
        """
        config = {
            'system': {},
            'specifications': {},
            'performance': {},
            'economics': {},
            'battery_types': []
        }
        
        try:
            # Load system configuration
            system_data = self._load_csv_data('system_configuration')
            if system_data:
                config['system'] = self._parse_config_data(system_data)
            
            # Load specifications
            specs_data = self._load_csv_data('specifications')
            if specs_data:
                config['specifications'] = self._parse_config_data(specs_data)
            
            # Load performance
            perf_data = self._load_csv_data('performance')
            if perf_data:
                config['performance'] = self._parse_config_data(perf_data)
            
            # Load economics
            econ_data = self._load_csv_data('economics')
            if econ_data:
                config['economics'] = self._parse_config_data(econ_data)
            
            # Load battery types
            types_data = self._load_csv_data('battery_types')
            if types_data:
                config['battery_types'] = self._parse_battery_types_data(types_data)
            
            print(f"Loaded configuration from CSV files")
            
        except Exception as e:
            print(f"Error loading configuration: {e}")
            # Return empty config on error
        
        return config
    
    def _load_csv_data(self, file_key: str) -> Optional[List[Dict[str, str]]]:
        """Load data from a CSV file"""
        if file_key not in self.csv_files:
            return None
        
        file_path = self.csv_files[file_key]['path']
        
        if not file_path.exists():
            print(f"CSV file not found: {file_path}")
            return None
        
        try:
            data = []
            with open(file_path, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    data.append(row)
            
            return data
            
        except Exception as e:
            print(f"Error loading {file_key} CSV: {e}")
            return None
    
    def _parse_config_data(self, csv_data: List[Dict[str, str]]) -> Dict[str, Any]:
        """Parse CSV configuration data into a dictionary"""
        config = {}
        
        for row in csv_data:
            param = row.get('parameter', '')
            value_str = row.get('value', '')
            
            if param and value_str:
                # Try to convert to appropriate type
                data_type = row.get('data_type', 'string')
                config[param] = self._convert_value(value_str, data_type)
        
        return config
    
    def _parse_battery_types_data(self, csv_data: List[Dict[str, str]]) -> List[List[Any]]:
        """Parse battery types CSV data into UI format (with emojis)"""
        battery_types = []
        
        for row in csv_data:
            try:
                model = row.get('model', '')
                capacity = self._convert_value(row.get('capacity_kwh', '0'), 'float')
                chemistry = row.get('chemistry', '')
                efficiency = self._convert_value(row.get('efficiency_percent', '0'), 'float')
                cycles = self._convert_value(row.get('cycles', '0'), 'int')
                lifetime = self._convert_value(row.get('lifetime_years', '0'), 'int')
                cost = self._convert_value(row.get('cost_per_kwh', '0'), 'float')
                power = self._convert_value(row.get('power_kw', '0'), 'float')
                
                # Add emojis for UI display
                emoji_model = self._add_model_emoji(model)
                emoji_chemistry = self._add_chemistry_emoji(chemistry)
                
                battery_types.append([
                    f"{emoji_model}{model}",
                    capacity,
                    f"{emoji_chemistry}{chemistry}",
                    efficiency,
                    cycles,
                    lifetime,
                    cost,
                    power
                ])
                
            except Exception as e:
                print(f"Error parsing battery type row: {e}")
                continue
        
        return battery_types
    
    def _convert_value(self, value_str: str, data_type: str) -> Any:
        """Convert string value to appropriate data type"""
        try:
            if data_type == 'int':
                return int(float(value_str))
            elif data_type == 'float':
                return float(value_str)
            elif data_type == 'bool':
                return value_str.lower() in ('true', 'yes', '1', 'y')
            else:
                return value_str
        except (ValueError, TypeError):
            # Return default based on type
            if data_type == 'int':
                return 0
            elif data_type == 'float':
                return 0.0
            elif data_type == 'bool':
                return False
            else:
                return ''
    
    def _add_model_emoji(self, model: str) -> str:
        """Add appropriate emoji to battery model name"""
        model_lower = model.lower()
        if any(x in model_lower for x in ['tesla', 'powerwall']):
            return "🔋 "
        elif 'lg' in model_lower:
            return "⚡ "
        elif 'byd' in model_lower:
            return "🔋 "
        elif 'sonnen' in model_lower:
            return "✨ "
        elif 'pylontech' in model_lower:
            return "🔋 "
        elif 'enphase' in model_lower:
            return "⚡ "
        elif 'simpliphi' in model_lower:
            return "🔋 "
        elif 'rolls' in model_lower:
            return "🧪 "
        elif 'redox' in model_lower or 'flow' in model_lower:
            return "💧 "
        elif 'aquion' in model_lower:
            return "✨ "
        return "🔋 "
    
    def _add_chemistry_emoji(self, chemistry: str) -> str:
        """Add appropriate emoji to chemistry name"""
        chem_lower = chemistry.lower()
        if 'lithium' in chem_lower and 'nmc' in chem_lower:
            return "🔋 "
        elif 'lithium' in chem_lower and 'lfp' in chem_lower:
            return "⚡ "
        elif 'lithium' in chem_lower and 'lco' in chem_lower:
            return "🔋 "
        elif 'lead' in chem_lower:
            return "🧪 "
        elif 'flow' in chem_lower:
            return "💧 "
        elif 'sodium' in chem_lower:
            return "✨ "
        elif 'solid' in chem_lower:
            return "⚡ "
        return ""
    
    def save_configuration(self, config: Dict[str, Any]) -> bool:
        """
        Save configuration to CSV files
        
        Args:
            config: Configuration dictionary with all battery settings
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Save system configuration
            if 'system' in config:
                self._save_system_config(config['system'])
            
            # Save specifications
            if 'specifications' in config:
                self._save_specifications(config['specifications'])
            
            # Save performance
            if 'performance' in config:
                self._save_performance(config['performance'])
            
            # Save economics
            if 'economics' in config:
                self._save_economics(config['economics'])
            
            # Save battery types
            if 'battery_types' in config:
                self._save_battery_types(config['battery_types'])
            
            print("Configuration saved to CSV files")
            return True
            
        except Exception as e:
            print(f"Error saving configuration: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def _save_system_config(self, system_config: Dict[str, Any]):
        """Save system configuration to CSV"""
        self._update_csv_file('system_configuration', system_config, {
            'total_capacity_kwh': ('total_capacity_kwh', 'float'),
            'num_batteries': ('num_batteries', 'int'),
            'avg_battery_size_kwh': ('avg_battery_size_kwh', 'float'),
            'size_distribution': ('size_distribution', 'string'),
            'battery_penetration': ('battery_penetration', 'float'),
            'initial_soc': ('initial_soc', 'float')
        })
    
    def _save_specifications(self, specs_config: Dict[str, Any]):
        """Save specifications to CSV"""
        self._update_csv_file('specifications', specs_config, {
            'battery_chemistry': ('battery_chemistry', 'string'),
            'nominal_voltage': ('nominal_voltage', 'float'),
            'depth_of_discharge': ('depth_of_discharge', 'float'),
            'temp_min': ('temp_min', 'float'),
            'temp_max': ('temp_max', 'float'),
            'self_discharge_rate': ('self_discharge_rate', 'float')
        })
    
    def _save_performance(self, perf_config: Dict[str, Any]):
        """Save performance to CSV"""
        self._update_csv_file('performance', perf_config, {
            'charge_efficiency': ('charge_efficiency', 'float'),
            'discharge_efficiency': ('discharge_efficiency', 'float'),
            'max_charge_rate_kw': ('max_charge_rate_kw', 'float'),
            'max_discharge_rate_kw': ('max_discharge_rate_kw', 'float'),
            'c_rate': ('c_rate', 'float')
        })
    
    def _save_economics(self, econ_config: Dict[str, Any]):
        """Save economics to CSV"""
        self._update_csv_file('economics', econ_config, {
            'capital_cost': ('capital_cost', 'float'),
            'om_cost': ('om_cost', 'float'),
            'cycle_life': ('cycle_life', 'int'),
            'calendar_life': ('calendar_life', 'int'),
            'degradation_rate': ('degradation_rate', 'float'),
            'warranty_period': ('warranty_period', 'int')
        })
    
    def _save_battery_types(self, battery_types: List[List[Any]]):
        """Save battery types to CSV"""
        try:
            # Convert UI format to CSV format
            csv_rows = []
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            for battery in battery_types:
                # Remove emojis for CSV storage
                model = str(battery[0]).replace("🔋", "").replace("⚡", "").replace("🧪", "").replace("💧", "").replace("✨", "").strip()
                chemistry = str(battery[2]).replace("🔋", "").replace("⚡", "").replace("🧪", "").replace("💧", "").replace("✨", "").strip()
                
                csv_row = [
                    model,
                    str(battery[1]),
                    chemistry,
                    str(battery[3]),
                    str(battery[4]),
                    str(battery[5]),
                    str(battery[6]),
                    str(battery[7]),
                    self._get_manufacturer_from_model(model),
                    '48',  # Default voltage
                    self._get_weight_from_capacity(battery[1]),
                    self._get_dimensions_from_capacity(battery[1]),
                    str(battery[5]),  # Use lifetime as warranty
                    '-10 to 45',  # Default temperature range
                    '0-100',  # Default SOC range
                    current_time,
                    current_time
                ]
                csv_rows.append(csv_row)
            
            # Save to CSV
            file_info = self.csv_files['battery_types']
            with open(file_info['path'], 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(file_info['headers'])
                for row in csv_rows:
                    writer.writerow(row)
            
            print(f"Saved {len(csv_rows)} battery types to CSV")
            
        except Exception as e:
            print(f"Error saving battery types: {e}")
    
    def _update_csv_file(self, file_key: str, config: Dict[str, Any], 
                        param_mapping: Dict[str, tuple]):
        """
        Update a CSV file with new configuration values
        
        Args:
            file_key: Key of the CSV file in self.csv_files
            config: Configuration dictionary
            param_mapping: Mapping from config keys to CSV parameters and types
        """
        if file_key not in self.csv_files:
            return
        
        # Load existing data
        csv_data = self._load_csv_data(file_key)
        if not csv_data:
            return
        
        # Update values
        current_time = datetime.now().strftime("%Y-%m-d %H:%M:%S")
        
        for config_key, (csv_param, data_type) in param_mapping.items():
            if config_key in config:
                value = config[config_key]
                
                # Convert to string based on data type
                if data_type == 'float':
                    value_str = f"{value:.2f}" if isinstance(value, (int, float)) else str(value)
                else:
                    value_str = str(value)
                
                # Find and update the row
                for row in csv_data:
                    if row.get('parameter') == csv_param:
                        row['value'] = value_str
                        row['last_modified'] = current_time
                        break
        
        # Save updated data
        file_info = self.csv_files[file_key]
        with open(file_info['path'], 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=file_info['headers'])
            writer.writeheader()
            writer.writerows(csv_data)
    
    def get_default_config(self) -> Dict[str, Any]:
        """
        Get default configuration values
        
        Returns:
            Dictionary with default configuration
        """
        return {
            'system': self.DEFAULT_CONFIG['system'].copy(),
            'specifications': self.DEFAULT_CONFIG['specifications'].copy(),
            'performance': self.DEFAULT_CONFIG['performance'].copy(),
            'economics': self.DEFAULT_CONFIG['economics'].copy(),
            'battery_types': self.DEFAULT_BATTERY_TYPES.copy()
        }
    
    def export_to_dataframes(self) -> Dict[str, pd.DataFrame]:
        """
        Export all CSV data to pandas DataFrames
        
        Returns:
            Dictionary of DataFrames for each CSV file
        """
        dfs = {}
        
        for file_key, file_info in self.csv_files.items():
            file_path = file_info['path']
            if file_path.exists():
                try:
                    df = pd.read_csv(file_path)
                    dfs[file_key] = df
                except Exception as e:
                    print(f"Error reading {file_key} as DataFrame: {e}")
        
        return dfs


# Global instance for easy access
_battery_csv_manager = None

def get_battery_csv_manager(data_path: Optional[Union[str, Path]] = None) -> BatteryCSVManager:
    """
    Get or create a global BatteryCSVManager instance
    
    Args:
        data_path: Base path for data storage
        
    Returns:
        BatteryCSVManager instance
    """
    global _battery_csv_manager
    
    if _battery_csv_manager is None:
        _battery_csv_manager = BatteryCSVManager(data_path)
    
    return _battery_csv_manager

def initialize_battery_data(data_path: Optional[Union[str, Path]] = None, 
                          force: bool = False) -> Dict[str, bool]:
    """
    Convenience function to initialize battery data structure
    
    Args:
        data_path: Base path for data storage
        force: Overwrite existing files
        
    Returns:
        Dictionary with initialization results
    """
    manager = get_battery_csv_manager(data_path)
    return manager.initialize_data_structure(force)

