"""
Weather CSV Manager - Handles weather data initialization and CSV operations
Separates business logic from UI components
"""

import pandas as pd
import numpy as np
from pathlib import Path
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Union, Tuple
import logging
import requests
from dataclasses import dataclass, asdict
from enum import Enum


class WeatherDataSource(Enum):
    """Weather data source types"""
    REAL_API = "real_api"
    SIMULATED = "simulated"
    HISTORICAL = "historical"


class WeatherParameter(Enum):
    """Weather parameters"""
    TEMPERATURE = "temperature"
    HUMIDITY = "humidity"
    SOLAR = "solar_irradiance"
    CLOUDS = "cloud_cover"
    WIND = "wind_speed"
    PRECIPITATION = "precipitation"
    WIND_DIRECTION = "wind_direction"
    PRESSURE = "pressure"


@dataclass
class WeatherConfig:
    """Weather configuration data class"""
    data_source: str = WeatherDataSource.REAL_API.value
    use_real_data: bool = True
    location_lat: float = 40.7128
    location_lon: float = -74.0060
    city: str = "🗽 New York, USA"
    timezone: str = "auto"
    api_provider: str = "open_meteo"
    api_key: str = ""
    update_frequency: int = 60  # minutes
    cache_enabled: bool = True
    cache_days: int = 7
    forecast_days: int = 7
    historical_days: int = 30
    parameters: Dict = None
    
    def __post_init__(self):
        if self.parameters is None:
            self.parameters = {
                WeatherParameter.TEMPERATURE.value: True,
                WeatherParameter.HUMIDITY.value: True,
                WeatherParameter.SOLAR.value: True,
                WeatherParameter.CLOUDS.value: True,
                WeatherParameter.WIND.value: True,
                WeatherParameter.PRECIPITATION.value: False,
                WeatherParameter.WIND_DIRECTION.value: False,
                WeatherParameter.PRESSURE.value: False
            }


class WeatherCSVManager:
    """Manages weather data through CSV files"""
    
    def __init__(self, data_dir: str = "data/raw/weather"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        # CSV file paths
        self.weather_config_file = self.data_dir / "weather_config.csv"
        self.api_providers_file = self.data_dir / "api_providers.csv"
        self.cached_weather_data_dir = self.data_dir / "cache"
        self.cached_weather_data_dir.mkdir(exist_ok=True)
        
        # Location CSV manager (for location data)
        try:
            from src.models.location_csv import get_location_csv_manager
            self.location_manager = get_location_csv_manager()
        except ImportError:
            self.location_manager = None
        
        # Initialize logger
        self.logger = logging.getLogger(__name__)
        
    def initialize_all_csvs(self) -> bool:
        """Initialize all weather CSV files with default data if they don't exist"""
        try:
            self.logger.info("Initializing weather CSV files...")
            
            # Initialize each CSV file
            results = [
                self.initialize_weather_config(),
                self.initialize_api_providers(),
                self.initialize_cache_structure()
            ]
            
            success = all(results)
            
            if success:
                self.logger.info("All weather CSV files initialized successfully")
                self.create_initialization_summary()
            else:
                self.logger.warning("Some weather CSV files failed to initialize")
                
            return success
            
        except Exception as e:
            self.logger.error(f"Error initializing weather CSV files: {str(e)}")
            return False
    
    def initialize_weather_config(self) -> bool:
        """Initialize weather configuration CSV"""
        try:
            if not self.weather_config_file.exists():
                # Create default weather configuration
                default_config = WeatherConfig()
                
                # Convert to DataFrame
                config_dict = asdict(default_config)
                
                # Flatten parameters dict
                for param, value in config_dict['parameters'].items():
                    config_dict[f'param_{param}'] = value
                del config_dict['parameters']
                
                df = pd.DataFrame([config_dict])
                df['created_at'] = datetime.now().isoformat()
                df['updated_at'] = datetime.now().isoformat()
                df['is_active'] = True
                
                df.to_csv(self.weather_config_file, index=False)
                self.logger.info(f"Created {self.weather_config_file}")
                return True
            return True
        except Exception as e:
            self.logger.error(f"Error initializing weather config: {str(e)}")
            return False
    
    def initialize_api_providers(self) -> bool:
        """Initialize API providers CSV"""
        try:
            if not self.api_providers_file.exists():
                # Default API providers
                data = {
                    'provider_id': [
                        'open_meteo',
                        'openweathermap',
                        'weatherapi',
                        'visualcrossing',
                        'custom'
                    ],
                    'display_name': [
                        '🌤️ Open-Meteo (Free)',
                        '☁️ OpenWeatherMap',
                        '🌦️ WeatherAPI',
                        '🌍 Visual Crossing',
                        '⚙️ Custom API'
                    ],
                    'base_url': [
                        'https://api.open-meteo.com/v1/',
                        'https://api.openweathermap.org/data/2.5/',
                        'http://api.weatherapi.com/v1/',
                        'https://weather.visualcrossing.com/VisualCrossingWebServices/rest/services/timeline/',
                        ''
                    ],
                    'requires_key': [False, True, True, True, True],
                    'rate_limit_per_day': [10000, 1000, 1000000, 1000, 0],
                    'free_tier': [True, True, False, False, False],
                    'historical_data': [True, True, True, True, False],
                    'forecast_data': [True, True, True, True, False],
                    'hourly_data': [True, True, True, True, False],
                    'documentation_url': [
                        'https://open-meteo.com/',
                        'https://openweathermap.org/api',
                        'https://www.weatherapi.com/docs/',
                        'https://www.visualcrossing.com/weather-api',
                        ''
                    ],
                    'last_updated': [datetime.now().isoformat()] * 5
                }
                
                df = pd.DataFrame(data)
                df.to_csv(self.api_providers_file, index=False)
                self.logger.info(f"Created {self.api_providers_file}")
                return True
            return True
        except Exception as e:
            self.logger.error(f"Error initializing API providers: {str(e)}")
            return False
    
    def initialize_cache_structure(self) -> bool:
        """Initialize cache directory structure"""
        try:
            # Create cache metadata file
            cache_meta_file = self.cached_weather_data_dir / "cache_metadata.csv"
            if not cache_meta_file.exists():
                data = {
                    'cache_key': [],
                    'latitude': [],
                    'longitude': [],
                    'start_date': [],
                    'end_date': [],
                    'data_source': [],
                    'created_at': [],
                    'last_accessed': [],
                    'size_bytes': [],
                    'is_valid': []
                }
                
                df = pd.DataFrame(data)
                df.to_csv(cache_meta_file, index=False)
                self.logger.info(f"Created {cache_meta_file}")
            
            return True
        except Exception as e:
            self.logger.error(f"Error initializing cache structure: {str(e)}")
            return False
    
    def create_initialization_summary(self):
        """Create a summary JSON file of initialization"""
        summary = {
            'initialization_date': datetime.now().isoformat(),
            'files_created': [
                str(self.weather_config_file),
                str(self.api_providers_file),
                str(self.cached_weather_data_dir / "cache_metadata.csv")
            ],
            'default_config': self.get_default_config(),
            'cache_location': str(self.cached_weather_data_dir)
        }
        
        # Save summary
        summary_file = self.data_dir / "initialization_summary.json"
        with open(summary_file, 'w') as f:
            json.dump(summary, f, indent=2)
        
        self.logger.info(f"Created initialization summary: {summary_file}")
    
    def get_default_config(self) -> Dict:
        """Get default weather configuration"""
        default_config = WeatherConfig()
        return asdict(default_config)
    
    def load_weather_config(self) -> Dict:
        """Load weather configuration from CSV"""
        try:
            if not self.weather_config_file.exists():
                self.initialize_weather_config()
            
            df = pd.read_csv(self.weather_config_file)
            if len(df) > 0:
                # Get active configuration (latest)
                config_row = df[df['is_active']].iloc[-1] if df['is_active'].any() else df.iloc[-1]
                config_dict = config_row.to_dict()
                
                # Reconstruct parameters dict
                parameters = {}
                for col in config_dict.keys():
                    if col.startswith('param_'):
                        param_name = col.replace('param_', '')
                        parameters[param_name] = config_dict[col]
                
                config_dict['parameters'] = parameters
                
                # Remove param_ columns
                config_dict = {k: v for k, v in config_dict.items() if not k.startswith('param_')}
                
                return config_dict
            return self.get_default_config()
        except Exception as e:
            self.logger.error(f"Error loading weather config: {str(e)}")
            return self.get_default_config()
    
    def save_weather_config(self, config_data: Dict) -> bool:
        """Save weather configuration to CSV"""
        try:
            # Load existing config
            if self.weather_config_file.exists():
                df_existing = pd.read_csv(self.weather_config_file)
                
                # Deactivate all previous configs
                df_existing['is_active'] = False
            else:
                df_existing = pd.DataFrame()
            
            # Prepare new config row
            config_dict = config_data.copy()
            
            # Extract parameters
            parameters = config_dict.get('parameters', {})
            for param, value in parameters.items():
                config_dict[f'param_{param}'] = value
            del config_dict['parameters']
            
            # Add metadata
            config_dict['created_at'] = datetime.now().isoformat()
            config_dict['updated_at'] = datetime.now().isoformat()
            config_dict['is_active'] = True
            
            # Create DataFrame for new config
            df_new = pd.DataFrame([config_dict])
            
            # Combine and save
            df_combined = pd.concat([df_existing, df_new], ignore_index=True)
            df_combined.to_csv(self.weather_config_file, index=False)
            
            self.logger.info(f"Saved weather configuration to {self.weather_config_file}")
            return True
        except Exception as e:
            self.logger.error(f"Error saving weather config: {str(e)}")
            return False
    
    def load_api_providers(self) -> List[Dict]:
        """Load API providers from CSV"""
        try:
            if not self.api_providers_file.exists():
                self.initialize_api_providers()
            
            df = pd.read_csv(self.api_providers_file)
            return df.to_dict('records')
        except Exception as e:
            self.logger.error(f"Error loading API providers: {str(e)}")
            return []
    
    def get_api_provider(self, provider_id: str) -> Optional[Dict]:
        """Get specific API provider by ID"""
        try:
            providers = self.load_api_providers()
            for provider in providers:
                if provider['provider_id'] == provider_id:
                    return provider
            return None
        except Exception as e:
            self.logger.error(f"Error getting API provider: {str(e)}")
            return None
    
    def load_location_data(self) -> Dict:
        """Load location data from location CSV manager"""
        try:
            if self.location_manager:
                current_location = self.location_manager.load_current_location()
                geographic_settings = self.location_manager.load_geographic_settings()
                
                return {
                    'current_location': current_location,
                    'geographic_settings': geographic_settings
                }
            else:
                # Fallback defaults
                return {
                    'current_location': {
                        'location_name': '🗽 New York Microgrid',
                        'city': 'New York',
                        'country': '🇺🇸 USA',
                        'region': '🌎 North America'
                    },
                    'geographic_settings': {
                        'latitude': 40.7128,
                        'longitude': -74.0060,
                        'elevation_m': 10,
                        'timezone': 'America/New_York'
                    }
                }
        except Exception as e:
            self.logger.error(f"Error loading location data: {str(e)}")
            # Return fallback defaults
            return {
                'current_location': {
                    'location_name': '🗽 New York Microgrid',
                    'city': 'New York',
                    'country': '🇺🇸 USA',
                    'region': '🌎 North America'
                },
                'geographic_settings': {
                    'latitude': 40.7128,
                    'longitude': -74.0060,
                    'elevation_m': 10,
                    'timezone': 'auto'
                }
            }
    
    def get_weather_parameters_list(self) -> List[Dict]:
        """Get list of all available weather parameters"""
        return [
            {
                'id': 'temperature',
                'display_name': '🌡️ Temperature',
                'unit': '°C',
                'description': 'Air temperature at 2m height',
                'default_enabled': True,
                'min_value': -50,
                'max_value': 50
            },
            {
                'id': 'humidity',
                'display_name': '💧 Humidity',
                'unit': '%',
                'description': 'Relative humidity at 2m height',
                'default_enabled': True,
                'min_value': 0,
                'max_value': 100
            },
            {
                'id': 'solar_irradiance',
                'display_name': '☀️ Solar Irradiance',
                'unit': 'W/m²',
                'description': 'Shortwave solar radiation',
                'default_enabled': True,
                'min_value': 0,
                'max_value': 1500
            },
            {
                'id': 'cloud_cover',
                'display_name': '☁️ Cloud Cover',
                'unit': '%',
                'description': 'Total cloud cover percentage',
                'default_enabled': True,
                'min_value': 0,
                'max_value': 100
            },
            {
                'id': 'wind_speed',
                'display_name': '💨 Wind Speed',
                'unit': 'm/s',
                'description': 'Wind speed at 10m height',
                'default_enabled': True,
                'min_value': 0,
                'max_value': 50
            },
            {
                'id': 'precipitation',
                'display_name': '🌧️ Precipitation',
                'unit': 'mm',
                'description': 'Total precipitation (rain + snow)',
                'default_enabled': False,
                'min_value': 0,
                'max_value': 100
            },
            {
                'id': 'wind_direction',
                'display_name': '🧭 Wind Direction',
                'unit': '°',
                'description': 'Wind direction in degrees (0-360)',
                'default_enabled': False,
                'min_value': 0,
                'max_value': 360
            },
            {
                'id': 'pressure',
                'display_name': '📊 Atmospheric Pressure',
                'unit': 'hPa',
                'description': 'Sea level pressure',
                'default_enabled': False,
                'min_value': 870,
                'max_value': 1085
            }
        ]
    
    def generate_cache_key(self, latitude: float, longitude: float, 
                          start_date: str, end_date: str, 
                          data_source: str) -> str:
        """Generate cache key for weather data"""
        lat_str = f"{latitude:.4f}".replace('.', 'p').replace('-', 'n')
        lon_str = f"{longitude:.4f}".replace('.', 'p').replace('-', 'n')
        start_str = start_date.replace('-', '')
        end_str = end_date.replace('-', '')
        
        return f"{data_source}_{lat_str}_{lon_str}_{start_str}_{end_str}.parquet"
    
    def save_to_cache(self, df: pd.DataFrame, latitude: float, longitude: float,
                     start_date: str, end_date: str, data_source: str) -> bool:
        """Save weather data to cache"""
        try:
            cache_key = self.generate_cache_key(latitude, longitude, start_date, end_date, data_source)
            cache_file = self.cached_weather_data_dir / cache_key
            
            # Save DataFrame
            df.to_parquet(cache_file)
            
            # Update cache metadata
            cache_meta_file = self.cached_weather_data_dir / "cache_metadata.csv"
            
            if cache_meta_file.exists():
                df_meta = pd.read_csv(cache_meta_file)
            else:
                df_meta = pd.DataFrame()
            
            # Check if entry exists
            mask = df_meta['cache_key'] == cache_key
            if mask.any():
                # Update existing entry
                df_meta.loc[mask, 'last_accessed'] = datetime.now().isoformat()
                df_meta.loc[mask, 'is_valid'] = True
            else:
                # Add new entry
                new_entry = {
                    'cache_key': cache_key,
                    'latitude': latitude,
                    'longitude': longitude,
                    'start_date': start_date,
                    'end_date': end_date,
                    'data_source': data_source,
                    'created_at': datetime.now().isoformat(),
                    'last_accessed': datetime.now().isoformat(),
                    'size_bytes': cache_file.stat().st_size,
                    'is_valid': True
                }
                df_meta = pd.concat([df_meta, pd.DataFrame([new_entry])], ignore_index=True)
            
            df_meta.to_csv(cache_meta_file, index=False)
            self.logger.info(f"Cached weather data: {cache_key}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error saving to cache: {str(e)}")
            return False
    
    def load_from_cache(self, latitude: float, longitude: float,
                       start_date: str, end_date: str, data_source: str,
                       max_age_days: int = 7) -> Optional[pd.DataFrame]:
        """Load weather data from cache"""
        try:
            cache_key = self.generate_cache_key(latitude, longitude, start_date, end_date, data_source)
            cache_file = self.cached_weather_data_dir / cache_key
            
            if not cache_file.exists():
                return None
            
            # Check cache metadata
            cache_meta_file = self.cached_weather_data_dir / "cache_metadata.csv"
            if cache_meta_file.exists():
                df_meta = pd.read_csv(cache_meta_file)
                entry = df_meta[df_meta['cache_key'] == cache_key]
                
                if not entry.empty:
                    created_at = pd.to_datetime(entry.iloc[0]['created_at'])
                    age_days = (datetime.now() - created_at).days
                    
                    if age_days > max_age_days:
                        self.logger.info(f"Cache entry too old: {age_days} days")
                        return None
                    
                    # Update last accessed
                    df_meta.loc[df_meta['cache_key'] == cache_key, 'last_accessed'] = datetime.now().isoformat()
                    df_meta.to_csv(cache_meta_file, index=False)
            
            # Load cached data
            df = pd.read_parquet(cache_file)
            self.logger.info(f"Loaded from cache: {cache_key}")
            return df
            
        except Exception as e:
            self.logger.error(f"Error loading from cache: {str(e)}")
            return None
    
    def clear_cache(self, older_than_days: int = 30) -> Tuple[int, int]:
        """Clear old cache entries"""
        try:
            cache_meta_file = self.cached_weather_data_dir / "cache_metadata.csv"
            if not cache_meta_file.exists():
                return 0, 0
            
            df_meta = pd.read_csv(cache_meta_file)
            if df_meta.empty:
                return 0, 0
            
            # Identify old entries
            now = datetime.now()
            old_entries = []
            
            for idx, row in df_meta.iterrows():
                created_at = pd.to_datetime(row['created_at'])
                age_days = (now - created_at).days
                
                if age_days > older_than_days:
                    old_entries.append(row['cache_key'])
            
            # Delete old cache files
            deleted_files = 0
            deleted_size = 0
            
            for cache_key in old_entries:
                cache_file = self.cached_weather_data_dir / cache_key
                if cache_file.exists():
                    deleted_size += cache_file.stat().st_size
                    cache_file.unlink()
                    deleted_files += 1
            
            # Update metadata
            df_meta = df_meta[~df_meta['cache_key'].isin(old_entries)]
            df_meta.to_csv(cache_meta_file, index=False)
            
            self.logger.info(f"Cleared cache: {deleted_files} files, {deleted_size} bytes")
            return deleted_files, deleted_size
            
        except Exception as e:
            self.logger.error(f"Error clearing cache: {str(e)}")
            return 0, 0
    
    def get_cache_stats(self) -> Dict:
        """Get cache statistics"""
        try:
            cache_meta_file = self.cached_weather_data_dir / "cache_metadata.csv"
            if not cache_meta_file.exists():
                return {
                    'total_entries': 0,
                    'total_size_bytes': 0,
                    'oldest_entry': None,
                    'newest_entry': None,
                    'average_age_days': 0
                }
            
            df_meta = pd.read_csv(cache_meta_file)
            if df_meta.empty:
                return {
                    'total_entries': 0,
                    'total_size_bytes': 0,
                    'oldest_entry': None,
                    'newest_entry': None,
                    'average_age_days': 0
                }
            
            # Calculate stats
            now = datetime.now()
            ages = []
            
            for _, row in df_meta.iterrows():
                created_at = pd.to_datetime(row['created_at'])
                age_days = (now - created_at).days
                ages.append(age_days)
            
            return {
                'total_entries': len(df_meta),
                'total_size_bytes': df_meta['size_bytes'].sum(),
                'oldest_entry': df_meta['created_at'].min(),
                'newest_entry': df_meta['created_at'].max(),
                'average_age_days': sum(ages) / len(ages) if ages else 0
            }
            
        except Exception as e:
            self.logger.error(f"Error getting cache stats: {str(e)}")
            return {
                'total_entries': 0,
                'total_size_bytes': 0,
                'oldest_entry': None,
                'newest_entry': None,
                'average_age_days': 0
            }
    
    def export_config_to_json(self, output_path: str) -> bool:
        """Export weather configuration to JSON file"""
        try:
            config = self.load_weather_config()
            api_providers = self.load_api_providers()
            cache_stats = self.get_cache_stats()
            location_data = self.load_location_data()
            
            export_data = {
                'export_date': datetime.now().isoformat(),
                'weather_config': config,
                'api_providers': api_providers,
                'cache_stats': cache_stats,
                'location_data': location_data
            }
            
            output_path = Path(output_path)
            with open(output_path, 'w') as f:
                json.dump(export_data, f, indent=2)
            
            self.logger.info(f"Exported weather configuration to {output_path}")
            return True
        except Exception as e:
            self.logger.error(f"Error exporting configuration: {str(e)}")
            return False
    
    def import_config_from_json(self, import_path: str) -> bool:
        """Import weather configuration from JSON file"""
        try:
            import_path = Path(import_path)
            if not import_path.exists():
                self.logger.error(f"Import file not found: {import_path}")
                return False
            
            with open(import_path, 'r') as f:
                import_data = json.load(f)
            
            # Import weather config
            if 'weather_config' in import_data:
                # Convert old format if needed
                config_data = import_data['weather_config']
                
                # Ensure parameters dict exists
                if 'parameters' not in config_data:
                    # Try to extract parameters from param_ columns
                    parameters = {}
                    for key in list(config_data.keys()):
                        if key.startswith('param_'):
                            param_name = key.replace('param_', '')
                            parameters[param_name] = config_data[key]
                            del config_data[key]
                    config_data['parameters'] = parameters
                
                self.save_weather_config(config_data)
            
            # Note: API providers are not imported as they are reference data
            
            self.logger.info("Imported weather configuration from JSON")
            return True
        except Exception as e:
            self.logger.error(f"Error importing configuration: {str(e)}")
            return False


# Singleton instance for easy access
_weather_csv_manager = None

def get_weather_csv_manager(data_dir: str = "data/raw/weather") -> WeatherCSVManager:
    """Get singleton instance of WeatherCSVManager"""
    global _weather_csv_manager
    if _weather_csv_manager is None:
        _weather_csv_manager = WeatherCSVManager(data_dir)
    return _weather_csv_manager


def initialize_weather_data(data_dir: str = "data/raw/weather") -> bool:
    """Convenience function to initialize all weather data"""
    manager = get_weather_csv_manager(data_dir)
    return manager.initialize_all_csvs()
