"""
Generator CSV Model - Complete business logic for CSV-based generator data management
with built-in initialization system
"""

import os
import csv
import pandas as pd
import numpy as np
from pathlib import Path
from typing import List, Dict, Any, Optional, Union
import json
import sys


class GeneratorCSVModel:
    """
    Complete business logic for CSV-based generator data management
    with built-in initialization, validation, and persistence
    """
    
    def __init__(self, data_dir: str = None):
        """
        Initialize generator CSV model with built-in initialization
        
        Args:
            data_dir: Base data directory path (optional)
        """
        self._setup_directories(data_dir)
        self._initialize_all_csv_files()
    
    def _setup_directories(self, data_dir: str = None):
        """Setup directory structure for CSV files"""
        if data_dir is None:
            # Default structure: data/raw/generator/
            project_root = Path(__file__).parents[2]  # src/models/../../ = project root
            self.data_dir = project_root / 'data'
        else:
            self.data_dir = Path(data_dir)
        
        # Define CSV file paths
        self.csv_dir = self.data_dir / 'raw' / 'generator'
        self.config_csv = self.csv_dir / 'generator_configuration.csv'
        self.types_csv = self.csv_dir / 'generator_types.csv'
        self.fuel_csv = self.csv_dir / 'fuel_properties.csv'
        self.operational_csv = self.csv_dir / 'operational_profiles.csv'
        
        # Ensure directories exist
        self.csv_dir.mkdir(parents=True, exist_ok=True)
    
    def _initialize_all_csv_files(self):
        """Initialize all CSV files with default data"""
        self._initialize_config_csv()
        self._initialize_types_csv()
        self._initialize_fuel_properties_csv()
        self._initialize_operational_profiles_csv()
    
    def _initialize_config_csv(self):
        """Initialize generator configuration CSV with comprehensive defaults"""
        if not self.config_csv.exists():
            default_config = {
                'parameter': [
                    'Number of Generators',
                    'Total Capacity (kW)',
                    'Average Generator Size (kW)',
                    'Generator Type',
                    'Operating Mode',
                    'Fuel Type',
                    'Fuel Consumption (L/kWh)',
                    'Fuel Cost ($/L)',
                    'Fuel Storage (L)',
                    'CO2 Emissions (kg CO₂/kWh)',
                    'Minimum Load (%)',
                    'Ramp Rate (%/minute)',
                    'Startup Time (minutes)',
                    'Minimum Runtime (hours)',
                    'Maintenance Interval (hours)',
                    'Capital Cost ($/kW)',
                    'O&M Cost ($/kWh)',
                    'Lifetime (years)',
                    'Efficiency (%)',
                    'Configuration Version',
                    'Last Updated'
                ],
                'value': [
                    '3',
                    '500',
                    '166.7',
                    'Diesel',
                    'Peak Shaving',
                    'Diesel',
                    '0.25',
                    '1.2',
                    '5000',
                    '2.6',
                    '30',
                    '20',
                    '5',
                    '1',
                    '500',
                    '800',
                    '0.05',
                    '15',
                    '35',
                    '1.0.0',
                    pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')
                ],
                'unit': [
                    'units',
                    'kW',
                    'kW',
                    'type',
                    'mode',
                    'type',
                    'L/kWh',
                    '$/L',
                    'L',
                    'kg CO₂/kWh',
                    '%',
                    '%/minute',
                    'minutes',
                    'hours',
                    'hours',
                    '$/kW',
                    '$/kWh',
                    'years',
                    '%',
                    'version',
                    'timestamp'
                ],
                'category': [
                    'Configuration',
                    'Configuration',
                    'Configuration',
                    'Configuration',
                    'Configuration',
                    'Fuel',
                    'Fuel',
                    'Fuel',
                    'Fuel',
                    'Fuel',
                    'Operational',
                    'Operational',
                    'Operational',
                    'Operational',
                    'Operational',
                    'Economic',
                    'Economic',
                    'Economic',
                    'Economic',
                    'System',
                    'System'
                ],
                'description': [
                    'Total number of generator units in the system',
                    'Total installed generator capacity',
                    'Average size of individual generators',
                    'Primary generator technology type',
                    'Main operating strategy for generators',
                    'Primary fuel type for generators',
                    'Fuel consumption rate per kWh generated',
                    'Cost of fuel per liter',
                    'Total on-site fuel storage capacity',
                    'CO2 emissions factor per kWh',
                    'Minimum operating load as percentage of capacity',
                    'Maximum ramp rate for load changes',
                    'Time required to start from cold state',
                    'Minimum continuous runtime once started',
                    'Hours between scheduled maintenance',
                    'Capital cost per kW of installed capacity',
                    'Operation and maintenance cost per kWh',
                    'Expected operational lifetime',
                    'Electrical efficiency at rated load',
                    'Configuration file version',
                    'Timestamp of last configuration update'
                ]
            }
            
            df = pd.DataFrame(default_config)
            df.to_csv(self.config_csv, index=False, encoding='utf-8')
            print(f"✅ Created generator configuration CSV: {self.config_csv}")
    
    def _initialize_types_csv(self):
        """Initialize generator types CSV with comprehensive industry data"""
        if not self.types_csv.exists():
            default_types = [
                {
                    'model': 'Cummins C225D5',
                    'manufacturer': 'Cummins',
                    'capacity_kw': 200,
                    'fuel_type': 'Diesel',
                    'efficiency_percent': 34.5,
                    'voltage_v': 480,
                    'phase': '3',
                    'frequency_hz': 60,
                    'capital_cost_per_kw': 750,
                    'om_cost_per_kwh': 0.045,
                    'lifetime_years': 20,
                    'noise_level_dba': 75,
                    'dimensions_m': '2.5x1.2x1.8',
                    'weight_kg': 2200,
                    'certifications': 'EPA Tier 4, CARB',
                    'warranty_years': 5,
                    'availability_percent': 98.5,
                    'technology': 'Diesel Genset'
                },
                {
                    'model': 'Caterpillar CG170',
                    'manufacturer': 'Caterpillar',
                    'capacity_kw': 170,
                    'fuel_type': 'Natural Gas',
                    'efficiency_percent': 33.2,
                    'voltage_v': 480,
                    'phase': '3',
                    'frequency_hz': 60,
                    'capital_cost_per_kw': 850,
                    'om_cost_per_kwh': 0.038,
                    'lifetime_years': 25,
                    'noise_level_dba': 72,
                    'dimensions_m': '2.3x1.1x1.6',
                    'weight_kg': 1900,
                    'certifications': 'EPA, CE',
                    'warranty_years': 4,
                    'availability_percent': 99.0,
                    'technology': 'Natural Gas Genset'
                },
                {
                    'model': 'Generac QT025',
                    'manufacturer': 'Generac',
                    'capacity_kw': 25,
                    'fuel_type': 'Diesel',
                    'efficiency_percent': 32.0,
                    'voltage_v': 240,
                    'phase': '1',
                    'frequency_hz': 60,
                    'capital_cost_per_kw': 900,
                    'om_cost_per_kwh': 0.055,
                    'lifetime_years': 15,
                    'noise_level_dba': 68,
                    'dimensions_m': '1.2x0.8x1.0',
                    'weight_kg': 450,
                    'certifications': 'UL, CSA',
                    'warranty_years': 3,
                    'availability_percent': 97.0,
                    'technology': 'Portable Genset'
                },
                {
                    'model': 'Kohler 200REOZ',
                    'manufacturer': 'Kohler',
                    'capacity_kw': 200,
                    'fuel_type': 'Diesel',
                    'efficiency_percent': 35.0,
                    'voltage_v': 480,
                    'phase': '3',
                    'frequency_hz': 60,
                    'capital_cost_per_kw': 780,
                    'om_cost_per_kwh': 0.042,
                    'lifetime_years': 18,
                    'noise_level_dba': 74,
                    'dimensions_m': '2.4x1.1x1.7',
                    'weight_kg': 2100,
                    'certifications': 'EPA Tier 4',
                    'warranty_years': 5,
                    'availability_percent': 98.2,
                    'technology': 'Diesel Genset'
                },
                {
                    'model': 'MTU 12V4000',
                    'manufacturer': 'MTU/Rolls-Royce',
                    'capacity_kw': 1160,
                    'fuel_type': 'Diesel',
                    'efficiency_percent': 38.5,
                    'voltage_v': 480,
                    'phase': '3',
                    'frequency_hz': 60,
                    'capital_cost_per_kw': 650,
                    'om_cost_per_kwh': 0.035,
                    'lifetime_years': 30,
                    'noise_level_dba': 85,
                    'dimensions_m': '4.5x1.8x2.2',
                    'weight_kg': 5200,
                    'certifications': 'IMO, EPA Tier 4',
                    'warranty_years': 6,
                    'availability_percent': 99.5,
                    'technology': 'Industrial Diesel'
                },
                {
                    'model': 'GE Jenbacher J420',
                    'manufacturer': 'GE',
                    'capacity_kw': 1420,
                    'fuel_type': 'Natural Gas',
                    'efficiency_percent': 42.3,
                    'voltage_v': 480,
                    'phase': '3',
                    'frequency_hz': 60,
                    'capital_cost_per_kw': 1200,
                    'om_cost_per_kwh': 0.030,
                    'lifetime_years': 25,
                    'noise_level_dba': 80,
                    'dimensions_m': '5.2x2.1x2.5',
                    'weight_kg': 6800,
                    'certifications': 'EPA, CARB',
                    'warranty_years': 5,
                    'availability_percent': 99.2,
                    'technology': 'Gas Engine CHP'
                },
                {
                    'model': 'Capstone C200',
                    'manufacturer': 'Capstone',
                    'capacity_kw': 200,
                    'fuel_type': 'Natural Gas',
                    'efficiency_percent': 33.0,
                    'voltage_v': 480,
                    'phase': '3',
                    'frequency_hz': 60,
                    'capital_cost_per_kw': 1100,
                    'om_cost_per_kwh': 0.025,
                    'lifetime_years': 20,
                    'noise_level_dba': 65,
                    'dimensions_m': '2.0x1.0x1.8',
                    'weight_kg': 1800,
                    'certifications': 'UL, CE',
                    'warranty_years': 5,
                    'availability_percent': 99.1,
                    'technology': 'Microturbine'
                },
                {
                    'model': 'Himoinsa HMW-340',
                    'manufacturer': 'Himoinsa',
                    'capacity_kw': 340,
                    'fuel_type': 'Diesel',
                    'efficiency_percent': 36.0,
                    'voltage_v': 480,
                    'phase': '3',
                    'frequency_hz': 60,
                    'capital_cost_per_kw': 720,
                    'om_cost_per_kwh': 0.048,
                    'lifetime_years': 15,
                    'noise_level_dba': 78,
                    'dimensions_m': '2.8x1.3x1.9',
                    'weight_kg': 2800,
                    'certifications': 'EPA Tier 2',
                    'warranty_years': 3,
                    'availability_percent': 97.5,
                    'technology': 'Diesel Genset'
                },
                {
                    'model': 'FG Wilson P125-4',
                    'manufacturer': 'FG Wilson',
                    'capacity_kw': 125,
                    'fuel_type': 'Diesel',
                    'efficiency_percent': 33.5,
                    'voltage_v': 480,
                    'phase': '3',
                    'frequency_hz': 60,
                    'capital_cost_per_kw': 820,
                    'om_cost_per_kwh': 0.050,
                    'lifetime_years': 15,
                    'noise_level_dba': 72,
                    'dimensions_m': '1.8x0.9x1.4',
                    'weight_kg': 1200,
                    'certifications': 'CE, ISO',
                    'warranty_years': 2,
                    'availability_percent': 96.8,
                    'technology': 'Diesel Genset'
                },
                {
                    'model': 'Perkins 4016-61TRS1',
                    'manufacturer': 'Perkins',
                    'capacity_kw': 1500,
                    'fuel_type': 'Diesel',
                    'efficiency_percent': 39.0,
                    'voltage_v': 480,
                    'phase': '3',
                    'frequency_hz': 60,
                    'capital_cost_per_kw': 680,
                    'om_cost_per_kwh': 0.040,
                    'lifetime_years': 25,
                    'noise_level_dba': 82,
                    'dimensions_m': '4.8x1.9x2.3',
                    'weight_kg': 4800,
                    'certifications': 'EPA Tier 4',
                    'warranty_years': 5,
                    'availability_percent': 98.8,
                    'technology': 'Industrial Diesel'
                }
            ]
            
            df = pd.DataFrame(default_types)
            df.to_csv(self.types_csv, index=False, encoding='utf-8')
            print(f"✅ Created generator types CSV: {self.types_csv}")
    
    def _initialize_fuel_properties_csv(self):
        """Initialize fuel properties CSV with comprehensive fuel data"""
        if not self.fuel_csv.exists():
            fuel_properties = [
                {
                    'fuel_type': 'Diesel',
                    'energy_density_mj_per_l': 38.6,
                    'energy_density_kwh_per_l': 10.7,
                    'co2_emissions_kg_per_kwh': 2.68,
                    'nox_emissions_g_per_kwh': 3.2,
                    'sox_emissions_g_per_kwh': 0.4,
                    'particulate_emissions_g_per_kwh': 0.08,
                    'typical_cost_per_l': 1.20,
                    'cost_range_per_l_min': 0.90,
                    'cost_range_per_l_max': 1.50,
                    'storage_requirement': 'Above ground tanks',
                    'shelf_life_months': 12,
                    'flash_point_c': 55,
                    'autoignition_temp_c': 210,
                    'lhv_mj_per_kg': 42.8,
                    'density_kg_per_l': 0.85,
                    'carbon_content_percent': 86.2,
                    'hydrogen_content_percent': 13.8,
                    'sulfur_content_percent': 0.001,
                    'ash_content_percent': 0.01
                },
                {
                    'fuel_type': 'Natural Gas',
                    'energy_density_mj_per_l': 0.038,
                    'energy_density_kwh_per_l': 0.0106,
                    'co2_emissions_kg_per_kwh': 1.80,
                    'nox_emissions_g_per_kwh': 1.5,
                    'sox_emissions_g_per_kwh': 0.001,
                    'particulate_emissions_g_per_kwh': 0.02,
                    'typical_cost_per_l': 0.40,
                    'cost_range_per_l_min': 0.25,
                    'cost_range_per_l_max': 0.60,
                    'storage_requirement': 'Pipelines or CNG tanks',
                    'shelf_life_months': 'Unlimited',
                    'flash_point_c': -188,
                    'autoignition_temp_c': 580,
                    'lhv_mj_per_kg': 50.0,
                    'density_kg_per_l': 0.0008,
                    'carbon_content_percent': 75.0,
                    'hydrogen_content_percent': 25.0,
                    'sulfur_content_percent': 0.0001,
                    'ash_content_percent': 0.0
                },
                {
                    'fuel_type': 'Propane',
                    'energy_density_mj_per_l': 25.3,
                    'energy_density_kwh_per_l': 7.03,
                    'co2_emissions_kg_per_kwh': 2.30,
                    'nox_emissions_g_per_kwh': 2.8,
                    'sox_emissions_g_per_kwh': 0.01,
                    'particulate_emissions_g_per_kwh': 0.05,
                    'typical_cost_per_l': 0.80,
                    'cost_range_per_l_min': 0.60,
                    'cost_range_per_l_max': 1.00,
                    'storage_requirement': 'Pressurized tanks',
                    'shelf_life_months': 'Unlimited',
                    'flash_point_c': -104,
                    'autoignition_temp_c': 470,
                    'lhv_mj_per_kg': 46.3,
                    'density_kg_per_l': 0.51,
                    'carbon_content_percent': 81.7,
                    'hydrogen_content_percent': 18.3,
                    'sulfur_content_percent': 0.0005,
                    'ash_content_percent': 0.0
                },
                {
                    'fuel_type': 'Biogas',
                    'energy_density_mj_per_l': 0.025,
                    'energy_density_kwh_per_l': 0.0069,
                    'co2_emissions_kg_per_kwh': 0.10,
                    'nox_emissions_g_per_kwh': 1.8,
                    'sox_emissions_g_per_kwh': 0.002,
                    'particulate_emissions_g_per_kwh': 0.03,
                    'typical_cost_per_l': 0.30,
                    'cost_range_per_l_min': 0.15,
                    'cost_range_per_l_max': 0.45,
                    'storage_requirement': 'Gas holders or tanks',
                    'shelf_life_months': 'Limited',
                    'flash_point_c': -188,
                    'autoignition_temp_c': 580,
                    'lhv_mj_per_kg': 25.0,
                    'density_kg_per_l': 0.0012,
                    'carbon_content_percent': 40.0,
                    'hydrogen_content_percent': 8.0,
                    'sulfur_content_percent': 0.001,
                    'ash_content_percent': 0.0
                },
                {
                    'fuel_type': 'Hydrogen',
                    'energy_density_mj_per_l': 0.0108,
                    'energy_density_kwh_per_l': 0.0030,
                    'co2_emissions_kg_per_kwh': 0.00,
                    'nox_emissions_g_per_kwh': 0.1,
                    'sox_emissions_g_per_kwh': 0.0,
                    'particulate_emissions_g_per_kwh': 0.0,
                    'typical_cost_per_l': 8.00,
                    'cost_range_per_l_min': 5.00,
                    'cost_range_per_l_max': 12.00,
                    'storage_requirement': 'High-pressure or cryogenic',
                    'shelf_life_months': 'Unlimited',
                    'flash_point_c': -253,
                    'autoignition_temp_c': 560,
                    'lhv_mj_per_kg': 120.0,
                    'density_kg_per_l': 0.00009,
                    'carbon_content_percent': 0.0,
                    'hydrogen_content_percent': 100.0,
                    'sulfur_content_percent': 0.0,
                    'ash_content_percent': 0.0
                }
            ]
            
            df = pd.DataFrame(fuel_properties)
            df.to_csv(self.fuel_csv, index=False, encoding='utf-8')
            print(f"✅ Created fuel properties CSV: {self.fuel_csv}")
    
    def _initialize_operational_profiles_csv(self):
        """Initialize operational profiles CSV with detailed operational data"""
        if not self.operational_csv.exists():
            operational_profiles = [
                {
                    'operating_mode': 'Peak Shaving',
                    'typical_capacity_factor': 0.15,
                    'annual_operating_hours': 1300,
                    'average_load_factor': 0.85,
                    'typical_daily_starts': 2,
                    'typical_runtime_hours': 4,
                    'maintenance_interval_multiplier': 1.2,
                    'fuel_consumption_multiplier': 1.05,
                    'efficiency_adjustment': -0.02,
                    'description': 'Operates during peak demand periods to reduce grid electricity costs'
                },
                {
                    'operating_mode': 'Base Load',
                    'typical_capacity_factor': 0.85,
                    'annual_operating_hours': 7440,
                    'average_load_factor': 0.90,
                    'typical_daily_starts': 1,
                    'typical_runtime_hours': 24,
                    'maintenance_interval_multiplier': 0.8,
                    'fuel_consumption_multiplier': 0.98,
                    'efficiency_adjustment': 0.03,
                    'description': 'Continuous operation to provide primary power supply'
                },
                {
                    'operating_mode': 'Standby/Backup',
                    'typical_capacity_factor': 0.02,
                    'annual_operating_hours': 100,
                    'average_load_factor': 0.95,
                    'typical_daily_starts': 0.1,
                    'typical_runtime_hours': 2,
                    'maintenance_interval_multiplier': 1.5,
                    'fuel_consumption_multiplier': 1.10,
                    'efficiency_adjustment': -0.05,
                    'description': 'Operates only during grid outages for emergency power'
                },
                {
                    'operating_mode': 'Grid Support',
                    'typical_capacity_factor': 0.40,
                    'annual_operating_hours': 3500,
                    'average_load_factor': 0.75,
                    'typical_daily_starts': 3,
                    'typical_runtime_hours': 8,
                    'maintenance_interval_multiplier': 1.1,
                    'fuel_consumption_multiplier': 1.02,
                    'efficiency_adjustment': 0.0,
                    'description': 'Supports grid stability and provides ancillary services'
                },
                {
                    'operating_mode': 'Island Mode',
                    'typical_capacity_factor': 0.95,
                    'annual_operating_hours': 8320,
                    'average_load_factor': 0.65,
                    'typical_daily_starts': 1,
                    'typical_runtime_hours': 24,
                    'maintenance_interval_multiplier': 0.9,
                    'fuel_consumption_multiplier': 1.0,
                    'efficiency_adjustment': 0.0,
                    'description': 'Operates independently from the main electrical grid'
                },
                {
                    'operating_mode': 'Load Following',
                    'typical_capacity_factor': 0.60,
                    'annual_operating_hours': 5250,
                    'average_load_factor': 0.55,
                    'typical_daily_starts': 4,
                    'typical_runtime_hours': 6,
                    'maintenance_interval_multiplier': 1.3,
                    'fuel_consumption_multiplier': 1.08,
                    'efficiency_adjustment': -0.03,
                    'description': 'Adjusts output to match variable load requirements'
                }
            ]
            
            df = pd.DataFrame(operational_profiles)
            df.to_csv(self.operational_csv, index=False, encoding='utf-8')
            print(f"✅ Created operational profiles CSV: {self.operational_csv}")
    
    def load_configuration(self) -> Dict[str, Any]:
        """Load generator configuration from CSV"""
        try:
            if not self.config_csv.exists():
                self._initialize_config_csv()
            
            df = pd.read_csv(self.config_csv, encoding='utf-8')
            config_dict = {}
            
            # Convert to dictionary format expected by UI
            for _, row in df.iterrows():
                param = row['parameter']
                value = row['value']
                unit = row['unit']
                
                # Parse values based on parameter
                if 'Number' in param:
                    config_dict['num_generators'] = int(float(value))
                elif 'Total Capacity' in param:
                    config_dict['total_capacity_kw'] = float(value)
                elif 'Average Generator Size' in param:
                    config_dict['avg_generator_size_kw'] = float(value)
                elif 'Generator Type' in param:
                    config_dict['generator_type'] = value.lower().replace(' ', '_')
                elif 'Operating Mode' in param:
                    config_dict['operating_mode'] = value.lower().replace(' ', '_').replace('/', '_')
                elif 'Fuel Type' in param:
                    config_dict['fuel_type'] = value.lower().replace(' ', '_')
                elif 'Fuel Consumption' in param:
                    config_dict['fuel_consumption'] = float(value)
                elif 'Fuel Cost' in param:
                    config_dict['fuel_cost_per_liter'] = float(value)
                elif 'Fuel Storage' in param:
                    config_dict['fuel_storage_liters'] = float(value)
                elif 'CO2 Emissions' in param:
                    config_dict['co2_emissions'] = float(value)
                elif 'Minimum Load' in param:
                    config_dict['minimum_load'] = float(value) / 100  # Convert % to decimal
                elif 'Ramp Rate' in param:
                    config_dict['ramp_rate'] = float(value)
                elif 'Startup Time' in param:
                    config_dict['startup_time'] = float(value)
                elif 'Minimum Runtime' in param:
                    config_dict['minimum_runtime'] = float(value)
                elif 'Maintenance Interval' in param:
                    config_dict['maintenance_interval'] = int(float(value))
                elif 'Capital Cost' in param:
                    config_dict['capital_cost'] = float(value)
                elif 'O&M Cost' in param:
                    config_dict['om_cost'] = float(value)
                elif 'Lifetime' in param:
                    config_dict['lifetime'] = int(float(value))
                elif 'Efficiency' in param:
                    config_dict['efficiency'] = float(value) / 100  # Convert % to decimal
            
            return config_dict
        except Exception as e:
            print(f"❌ Error loading generator configuration: {e}")
            return self._get_default_config_dict()
    
    def _get_default_config_dict(self) -> Dict[str, Any]:
        """Get default configuration dictionary"""
        return {
            'num_generators': 3,
            'total_capacity_kw': 500,
            'avg_generator_size_kw': 166.7,
            'generator_type': 'diesel',
            'operating_mode': 'peak_shaving',
            'fuel_type': 'diesel',
            'fuel_consumption': 0.25,
            'fuel_cost_per_liter': 1.2,
            'fuel_storage_liters': 5000,
            'co2_emissions': 2.6,
            'minimum_load': 0.3,
            'ramp_rate': 20,
            'startup_time': 5,
            'minimum_runtime': 1,
            'maintenance_interval': 500,
            'capital_cost': 800,
            'om_cost': 0.05,
            'lifetime': 15,
            'efficiency': 0.35
        }
    
    def save_configuration(self, config: Dict[str, Any]) -> bool:
        """Save generator configuration to CSV"""
        try:
            # Convert UI config to CSV format
            config_data = {
                'parameter': [],
                'value': [],
                'unit': [],
                'category': [],
                'description': []
            }
            
            # Add configuration parameters
            config_data['parameter'].append('Number of Generators')
            config_data['value'].append(str(config.get('num_generators', 3)))
            config_data['unit'].append('units')
            config_data['category'].append('Configuration')
            config_data['description'].append('Total number of generator units in the system')
            
            config_data['parameter'].append('Total Capacity (kW)')
            config_data['value'].append(str(config.get('total_capacity_kw', 500)))
            config_data['unit'].append('kW')
            config_data['category'].append('Configuration')
            config_data['description'].append('Total installed generator capacity')
            
            config_data['parameter'].append('Average Generator Size (kW)')
            config_data['value'].append(str(config.get('avg_generator_size_kw', 166.7)))
            config_data['unit'].append('kW')
            config_data['category'].append('Configuration')
            config_data['description'].append('Average size of individual generators')
            
            # Map generator type
            gen_type_map = {
                'diesel': 'Diesel',
                'natural_gas': 'Natural Gas',
                'biogas': 'Biogas',
                'propane': 'Propane',
                'dual_fuel': 'Dual Fuel',
                'microturbine': 'Microturbine',
                'fuel_cell': 'Fuel Cell'
            }
            gen_type = gen_type_map.get(config.get('generator_type', 'diesel'), 'Diesel')
            config_data['parameter'].append('Generator Type')
            config_data['value'].append(gen_type)
            config_data['unit'].append('type')
            config_data['category'].append('Configuration')
            config_data['description'].append('Primary generator technology type')
            
            # Map operating mode
            mode_map = {
                'peak_shaving': 'Peak Shaving',
                'base_load': 'Base Load',
                'standby': 'Standby/Backup',
                'grid_support': 'Grid Support',
                'island': 'Island Mode',
                'load_following': 'Load Following'
            }
            op_mode = mode_map.get(config.get('operating_mode', 'peak_shaving'), 'Peak Shaving')
            config_data['parameter'].append('Operating Mode')
            config_data['value'].append(op_mode)
            config_data['unit'].append('mode')
            config_data['category'].append('Configuration')
            config_data['description'].append('Main operating strategy for generators')
            
            # Map fuel type
            fuel_map = {
                'diesel': 'Diesel',
                'natural_gas': 'Natural Gas',
                'propane': 'Propane',
                'biogas': 'Biogas',
                'hydrogen': 'Hydrogen',
                'biodiesel': 'Biodiesel',
                'kerosene': 'Kerosene'
            }
            fuel_type = fuel_map.get(config.get('fuel_type', 'diesel'), 'Diesel')
            config_data['parameter'].append('Fuel Type')
            config_data['value'].append(fuel_type)
            config_data['unit'].append('type')
            config_data['category'].append('Fuel')
            config_data['description'].append('Primary fuel type for generators')
            
            # Add other parameters
            config_data['parameter'].append('Fuel Consumption (L/kWh)')
            config_data['value'].append(str(config.get('fuel_consumption', 0.25)))
            config_data['unit'].append('L/kWh')
            config_data['category'].append('Fuel')
            config_data['description'].append('Fuel consumption rate per kWh generated')
            
            config_data['parameter'].append('Fuel Cost ($/L)')
            config_data['value'].append(str(config.get('fuel_cost_per_liter', 1.2)))
            config_data['unit'].append('$/L')
            config_data['category'].append('Fuel')
            config_data['description'].append('Cost of fuel per liter')
            
            config_data['parameter'].append('Fuel Storage (L)')
            config_data['value'].append(str(config.get('fuel_storage_liters', 5000)))
            config_data['unit'].append('L')
            config_data['category'].append('Fuel')
            config_data['description'].append('Total on-site fuel storage capacity')
            
            config_data['parameter'].append('CO2 Emissions (kg CO₂/kWh)')
            config_data['value'].append(str(config.get('co2_emissions', 2.6)))
            config_data['unit'].append('kg CO₂/kWh')
            config_data['category'].append('Fuel')
            config_data['description'].append('CO2 emissions factor per kWh')
            
            config_data['parameter'].append('Minimum Load (%)')
            config_data['value'].append(str(config.get('minimum_load', 0.3) * 100))
            config_data['unit'].append('%')
            config_data['category'].append('Operational')
            config_data['description'].append('Minimum operating load as percentage of capacity')
            
            config_data['parameter'].append('Ramp Rate (%/minute)')
            config_data['value'].append(str(config.get('ramp_rate', 20)))
            config_data['unit'].append('%/minute')
            config_data['category'].append('Operational')
            config_data['description'].append('Maximum ramp rate for load changes')
            
            config_data['parameter'].append('Startup Time (minutes)')
            config_data['value'].append(str(config.get('startup_time', 5)))
            config_data['unit'].append('minutes')
            config_data['category'].append('Operational')
            config_data['description'].append('Time required to start from cold state')
            
            config_data['parameter'].append('Minimum Runtime (hours)')
            config_data['value'].append(str(config.get('minimum_runtime', 1)))
            config_data['unit'].append('hours')
            config_data['category'].append('Operational')
            config_data['description'].append('Minimum continuous runtime once started')
            
            config_data['parameter'].append('Maintenance Interval (hours)')
            config_data['value'].append(str(config.get('maintenance_interval', 500)))
            config_data['unit'].append('hours')
            config_data['category'].append('Operational')
            config_data['description'].append('Hours between scheduled maintenance')
            
            config_data['parameter'].append('Capital Cost ($/kW)')
            config_data['value'].append(str(config.get('capital_cost', 800)))
            config_data['unit'].append('$/kW')
            config_data['category'].append('Economic')
            config_data['description'].append('Capital cost per kW of installed capacity')
            
            config_data['parameter'].append('O&M Cost ($/kWh)')
            config_data['value'].append(str(config.get('om_cost', 0.05)))
            config_data['unit'].append('$/kWh')
            config_data['category'].append('Economic')
            config_data['description'].append('Operation and maintenance cost per kWh')
            
            config_data['parameter'].append('Lifetime (years)')
            config_data['value'].append(str(config.get('lifetime', 15)))
            config_data['unit'].append('years')
            config_data['category'].append('Economic')
            config_data['description'].append('Expected operational lifetime')
            
            config_data['parameter'].append('Efficiency (%)')
            config_data['value'].append(str(config.get('efficiency', 0.35) * 100))
            config_data['unit'].append('%')
            config_data['category'].append('Economic')
            config_data['description'].append('Electrical efficiency at rated load')
            
            # Add system metadata
            config_data['parameter'].append('Configuration Version')
            config_data['value'].append('1.0.0')
            config_data['unit'].append('version')
            config_data['category'].append('System')
            config_data['description'].append('Configuration file version')
            
            config_data['parameter'].append('Last Updated')
            config_data['value'].append(pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S'))
            config_data['unit'].append('timestamp')
            config_data['category'].append('System')
            config_data['description'].append('Timestamp of last configuration update')
            
            # Save to CSV
            df = pd.DataFrame(config_data)
            df.to_csv(self.config_csv, index=False, encoding='utf-8')
            print(f"✅ Saved generator configuration to: {self.config_csv}")
            return True
            
        except Exception as e:
            print(f"❌ Error saving generator configuration: {e}")
            return False
    
    def load_generator_types(self) -> List[List[Any]]:
        """Load generator types from CSV in format expected by UI"""
        try:
            if not self.types_csv.exists():
                self._initialize_types_csv()
            
            df = pd.read_csv(self.types_csv, encoding='utf-8')
            types_list = []
            
            for _, row in df.iterrows():
                # Format expected by UI: [model, capacity, fuel, efficiency, capital, om, lifetime]
                generator = [
                    str(row['model']),
                    float(row['capacity_kw']),
                    str(row['fuel_type']),
                    float(row['efficiency_percent']),
                    float(row['capital_cost_per_kw']),
                    float(row['om_cost_per_kwh']),
                    int(row['lifetime_years'])
                ]
                types_list.append(generator)
            
            return types_list
        except Exception as e:
            print(f"❌ Error loading generator types: {e}")
            return []
    
    def save_generator_types(self, generator_types: List[List[Any]]) -> bool:
        """Save generator types to CSV"""
        try:
            types_data = []
            for gen in generator_types:
                if len(gen) >= 7:
                    types_data.append({
                        'model': str(gen[0]),
                        'capacity_kw': float(gen[1]),
                        'fuel_type': str(gen[2]),
                        'efficiency_percent': float(gen[3]),
                        'capital_cost_per_kw': float(gen[4]),
                        'om_cost_per_kwh': float(gen[5]),
                        'lifetime_years': int(gen[6]),
                        'manufacturer': 'Unknown',
                        'voltage_v': 480,
                        'phase': '3',
                        'frequency_hz': 60,
                        'noise_level_dba': 75,
                        'dimensions_m': 'N/A',
                        'weight_kg': 0,
                        'certifications': 'N/A',
                        'warranty_years': 1,
                        'availability_percent': 95.0,
                        'technology': 'Unknown'
                    })
            
            df = pd.DataFrame(types_data)
            df.to_csv(self.types_csv, index=False, encoding='utf-8')
            print(f"✅ Saved {len(types_data)} generator types to: {self.types_csv}")
            return True
        except Exception as e:
            print(f"❌ Error saving generator types: {e}")
            return False
    
    def load_fuel_properties(self) -> Dict[str, Dict[str, Any]]:
        """Load fuel properties from CSV"""
        try:
            if not self.fuel_csv.exists():
                self._initialize_fuel_properties_csv()
            
            df = pd.read_csv(self.fuel_csv, encoding='utf-8')
            fuel_dict = {}
            
            for _, row in df.iterrows():
                fuel_type = row['fuel_type']
                fuel_dict[fuel_type] = row.to_dict()
            
            return fuel_dict
        except Exception as e:
            print(f"❌ Error loading fuel properties: {e}")
            return {}
    
    def load_operational_profiles(self) -> Dict[str, Dict[str, Any]]:
        """Load operational profiles from CSV"""
        try:
            if not self.operational_csv.exists():
                self._initialize_operational_profiles_csv()
            
            df = pd.read_csv(self.operational_csv, encoding='utf-8')
            profiles_dict = {}
            
            for _, row in df.iterrows():
                mode = row['operating_mode']
                profiles_dict[mode] = row.to_dict()
            
            return profiles_dict
        except Exception as e:
            print(f"❌ Error loading operational profiles: {e}")
            return {}
    
    def add_generator_type(self, generator: List[Any]) -> bool:
        """Add a new generator type to CSV"""
        try:
            types = self.load_generator_types()
            types.append(generator)
            return self.save_generator_types(types)
        except Exception as e:
            print(f"❌ Error adding generator type: {e}")
            return False
    
    def remove_generator_type(self, index: int) -> bool:
        """Remove a generator type by index"""
        try:
            types = self.load_generator_types()
            if 0 <= index < len(types):
                types.pop(index)
                return self.save_generator_types(types)
            return False
        except Exception as e:
            print(f"❌ Error removing generator type: {e}")
            return False
    
    def get_csv_paths(self) -> Dict[str, Path]:
        """Get CSV file paths"""
        return {
            'config': self.config_csv,
            'types': self.types_csv,
            'fuel': self.fuel_csv,
            'operational': self.operational_csv
        }
    
    def validate_configuration(self, config: Dict[str, Any]) -> Dict[str, List[str]]:
        """Validate configuration data"""
        errors = []
        warnings = []
        
        # Check numeric values
        if config.get('num_generators', 0) <= 0:
            errors.append('Number of generators must be greater than 0')
        
        if config.get('total_capacity_kw', 0) <= 0:
            errors.append('Total capacity must be greater than 0')
        
        if config.get('efficiency', 0) <= 0 or config.get('efficiency', 0) > 1:
            errors.append('Efficiency must be between 0 and 1')
        
        if config.get('minimum_load', 0) < 0 or config.get('minimum_load', 0) > 1:
            errors.append('Minimum load must be between 0 and 1')
        
        # Check fuel consumption
        if config.get('fuel_consumption', 0) <= 0:
            warnings.append('Fuel consumption rate seems low')
        
        # Check capital cost
        capital_cost = config.get('capital_cost', 0)
        if capital_cost < 500:
            warnings.append('Capital cost seems low for generator equipment')
        elif capital_cost > 3000:
            warnings.append('Capital cost seems high for generator equipment')
        
        return {'errors': errors, 'warnings': warnings}
    
    def export_to_json(self, export_path: Path = None) -> bool:
        """Export all generator data to JSON"""
        try:
            if export_path is None:
                export_path = self.csv_dir / 'generator_export.json'
            
            export_data = {
                'configuration': self.load_configuration(),
                'generator_types': self.load_generator_types(),
                'fuel_properties': self.load_fuel_properties(),
                'operational_profiles': self.load_operational_profiles(),
                'metadata': {
                    'export_timestamp': pd.Timestamp.now().isoformat(),
                    'version': '1.0.0',
                    'source_csv_files': [str(p) for p in self.get_csv_paths().values()]
                }
            }
            
            with open(export_path, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
            
            print(f"✅ Exported generator data to: {export_path}")
            return True
        except Exception as e:
            print(f"❌ Error exporting generator data: {e}")
            return False
    
    def import_from_json(self, import_path: Path) -> bool:
        """Import generator data from JSON"""
        try:
            with open(import_path, 'r', encoding='utf-8') as f:
                import_data = json.load(f)
            
            # Save configuration
            if 'configuration' in import_data:
                self.save_configuration(import_data['configuration'])
            
            # Save generator types
            if 'generator_types' in import_data:
                self.save_generator_types(import_data['generator_types'])
            
            print(f"✅ Imported generator data from: {import_path}")
            return True
        except Exception as e:
            print(f"❌ Error importing generator data: {e}")
            return False
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics about generator data"""
        try:
            types = self.load_generator_types()
            config = self.load_configuration()
            
            if types:
                capacities = [t[1] for t in types]
                efficiencies = [t[3] for t in types]
                capital_costs = [t[4] for t in types]
                
                return {
                    'total_generator_types': len(types),
                    'avg_capacity_kw': sum(capacities) / len(capacities),
                    'min_capacity_kw': min(capacities),
                    'max_capacity_kw': max(capacities),
                    'avg_efficiency_percent': sum(efficiencies) / len(efficiencies),
                    'avg_capital_cost_per_kw': sum(capital_costs) / len(capital_costs),
                    'config_parameters': len(config),
                    'fuel_types': len(set([t[2] for t in types]))
                }
            else:
                return {
                    'total_generator_types': 0,
                    'avg_capacity_kw': 0,
                    'config_parameters': len(config)
                }
        except Exception as e:
            print(f"❌ Error getting statistics: {e}")
            return {}


# Singleton instance for easy access
_generator_model_instance = None

def get_generator_model(data_dir: str = None) -> GeneratorCSVModel:
    """
    Get singleton instance of GeneratorCSVModel
    
    Args:
        data_dir: Base data directory path (optional)
    
    Returns:
        GeneratorCSVModel instance
    """
    global _generator_model_instance
    if _generator_model_instance is None:
        _generator_model_instance = GeneratorCSVModel(data_dir)
    return _generator_model_instance


def initialize_generator_data(data_dir: str = None) -> bool:
    """
    Initialize generator data files (public function)
    
    Args:
        data_dir: Base data directory path (optional)
    
    Returns:
        True if successful, False otherwise
    """
    try:
        model = get_generator_model(data_dir)
        # Model already initializes files in constructor
        return True
    except Exception as e:
        print(f"❌ Error initializing generator data: {e}")
        return False


def test_generator_model():
    """Test function for generator CSV model"""
    print("🧪 Testing Generator CSV Model...")
    
    # Initialize model
    model = get_generator_model()
    
    # Test loading configuration
    config = model.load_configuration()
    print(f"📋 Loaded configuration with {len(config)} parameters")
    
    # Test loading generator types
    types = model.load_generator_types()
    print(f"🔧 Loaded {len(types)} generator types")
    
    # Test loading fuel properties
    fuels = model.load_fuel_properties()
    print(f"⛽ Loaded {len(fuels)} fuel types")
    
    # Test loading operational profiles
    profiles = model.load_operational_profiles()
    print(f"⚙️ Loaded {len(profiles)} operational profiles")
    
    # Get statistics
    stats = model.get_statistics()
    print(f"📊 Statistics: {stats}")
    
    # Test validation
    validation = model.validate_configuration(config)
    print(f"✅ Validation: {len(validation['errors'])} errors, {len(validation['warnings'])} warnings")
    
    # Test export
    export_success = model.export_to_json()
    print(f"💾 Export {'successful' if export_success else 'failed'}")
    
    print("✅ Generator CSV Model test completed!")


if __name__ == "__main__":
    # Run test if executed directly
    test_generator_model()
