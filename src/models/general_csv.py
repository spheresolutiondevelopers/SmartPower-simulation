"""
General Configuration CSV Model
Handles all CSV operations for general configuration data
"""

import os
import csv
from pathlib import Path
from typing import Dict, Any, Optional


class GeneralCSVModel:
    """Model for managing general configuration data in CSV files"""
    
    def __init__(self, data_dir: str = "data/general"):
        """
        Initialize the CSV model
        
        Args:
            data_dir: Directory where CSV files will be stored
        """
        self.data_dir = Path(data_dir)
        self.csv_files = {
            'simulation': 'simulation_settings.csv',
            'system': 'system_settings.csv',
            'advanced': 'advanced_settings.csv'
        }
        
        # Ensure data directory exists
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize default data structure
        self.default_data = {
            'simulation': {
                'num_houses': 50,
                'simulation_days': 30,
                'timestep_minutes': 15,
                'random_seed': 42
            },
            'system': {
                'enable_real_weather': True,
                'enable_forecasting': True,
                'enable_optimization': True,
                'enable_visualization': True
            },
            'advanced': {
                'logging_level': 'normal',
                'cache_size_mb': 1000,
                'parallel_processing': True,
                'autosave_minutes': 10
            }
        }
        
        # Create CSV files with default data if they don't exist
        self.initialize_csv_files()
    
    def initialize_csv_files(self):
        """Create CSV files with default data if they don't exist"""
        for category, filename in self.csv_files.items():
            csv_path = self.data_dir / filename
            
            if not csv_path.exists():
                self._create_csv_with_defaults(csv_path, category)
    
    def _create_csv_with_defaults(self, csv_path: Path, category: str):
        """
        Create a CSV file with default data
        
        Args:
            csv_path: Path to the CSV file
            category: Configuration category (simulation, system, advanced)
        """
        defaults = self.default_data[category]
        
        with open(csv_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # Write header
            writer.writerow(['key', 'value', 'description'])
            
            # Write default data
            if category == 'simulation':
                writer.writerow(['num_houses', defaults['num_houses'], 'Number of houses to simulate'])
                writer.writerow(['simulation_days', defaults['simulation_days'], 'Simulation duration in days'])
                writer.writerow(['timestep_minutes', defaults['timestep_minutes'], 'Time step in minutes'])
                writer.writerow(['random_seed', defaults['random_seed'], 'Random seed (0 for random)'])
            
            elif category == 'system':
                writer.writerow(['enable_real_weather', defaults['enable_real_weather'], 'Use real weather data'])
                writer.writerow(['enable_forecasting', defaults['enable_forecasting'], 'Enable load forecasting'])
                writer.writerow(['enable_optimization', defaults['enable_optimization'], 'Enable real-time optimization'])
                writer.writerow(['enable_visualization', defaults['enable_visualization'], 'Enable real-time visualization'])
            
            elif category == 'advanced':
                writer.writerow(['logging_level', defaults['logging_level'], 'Logging level'])
                writer.writerow(['cache_size_mb', defaults['cache_size_mb'], 'Cache size in MB'])
                writer.writerow(['parallel_processing', defaults['parallel_processing'], 'Enable parallel processing'])
                writer.writerow(['autosave_minutes', defaults['autosave_minutes'], 'Auto-save interval in minutes'])
    
    def load_config(self) -> Dict[str, Any]:
        """
        Load all configuration from CSV files
        
        Returns:
            Dictionary containing all configuration data
        """
        config = {'general': {}}
        
        # Load data from each CSV file
        for category, filename in self.csv_files.items():
            csv_path = self.data_dir / filename
            
            if csv_path.exists():
                category_data = self._load_csv(csv_path)
                config['general'].update(category_data)
            else:
                # Fallback to defaults if file doesn't exist
                config['general'].update(self.default_data[category])
                # Recreate the file
                self._create_csv_with_defaults(csv_path, category)
        
        return config
    
    def _load_csv(self, csv_path: Path) -> Dict[str, Any]:
        """
        Load data from a CSV file
        
        Args:
            csv_path: Path to the CSV file
            
        Returns:
            Dictionary of configuration values
        """
        data = {}
        
        with open(csv_path, 'r', newline='', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            
            for row in reader:
                key = row['key']
                value_str = row['value']
                
                # Convert value to appropriate type
                if value_str.lower() in ('true', 'false'):
                    value = value_str.lower() == 'true'
                elif value_str.isdigit():
                    value = int(value_str)
                elif self._is_float(value_str):
                    value = float(value_str)
                else:
                    value = value_str
                
                data[key] = value
        
        return data
    
    def _is_float(self, value: str) -> bool:
        """Check if a string can be converted to float"""
        try:
            float(value)
            return True
        except ValueError:
            return False
    
    def save_config(self, config_data: Dict[str, Any]):
        """
        Save configuration to CSV files
        
        Args:
            config_data: Dictionary containing configuration data
        """
        general_config = config_data.get('general', {})
        
        if not general_config:
            return
        
        # Organize data by category
        category_data = {
            'simulation': {},
            'system': {},
            'advanced': {}
        }
        
        # Map configuration keys to categories
        simulation_keys = ['num_houses', 'simulation_days', 'timestep_minutes', 'random_seed']
        system_keys = ['enable_real_weather', 'enable_forecasting', 'enable_optimization', 'enable_visualization']
        advanced_keys = ['logging_level', 'cache_size_mb', 'parallel_processing', 'autosave_minutes']
        
        for key, value in general_config.items():
            if key in simulation_keys:
                category_data['simulation'][key] = value
            elif key in system_keys:
                category_data['system'][key] = value
            elif key in advanced_keys:
                category_data['advanced'][key] = value
        
        # Save each category to its CSV file
        for category, data in category_data.items():
            if data:  # Only save if there's data
                self._save_category_to_csv(category, data)
    
    def _save_category_to_csv(self, category: str, data: Dict[str, Any]):
        """
        Save category data to CSV file
        
        Args:
            category: Configuration category
            data: Dictionary of configuration values
        """
        csv_path = self.data_dir / self.csv_files[category]
        
        # Read existing data to preserve descriptions
        existing_data = {}
        descriptions = {}
        
        if csv_path.exists():
            with open(csv_path, 'r', newline='', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    existing_data[row['key']] = row['value']
                    descriptions[row['key']] = row.get('description', '')
        
        # Update with new data
        for key, value in data.items():
            existing_data[key] = str(value)
        
        # Write back to CSV
        with open(csv_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(['key', 'value', 'description'])
            
            # Get the default order of keys for this category
            default_keys = list(self.default_data[category].keys())
            
            for key in default_keys:
                if key in existing_data:
                    description = descriptions.get(key, '')
                    writer.writerow([key, existing_data[key], description])
    
    def get_default_config(self) -> Dict[str, Any]:
        """
        Get default configuration
        
        Returns:
            Dictionary containing default configuration
        """
        config = {'general': {}}
        
        # Flatten all default data into a single dictionary
        for category_data in self.default_data.values():
            config['general'].update(category_data)
        
        return config
    
    def reset_to_defaults(self):
        """Reset all CSV files to default values"""
        for category, filename in self.csv_files.items():
            csv_path = self.data_dir / filename
            self._create_csv_with_defaults(csv_path, category)
