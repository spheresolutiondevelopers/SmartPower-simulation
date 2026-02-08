"""
Weather Simulation System for Smart Grid
Uses CSV configuration for location and settings
Stores weather data in data/weather/ with proper organization
"""

import numpy as np
import pandas as pd
from typing import Dict, Optional, Tuple, List
from dataclasses import dataclass
import random
from datetime import datetime, timedelta
from pathlib import Path
import json
import logging


# Add at the top of weather.py
from src.data.weather_debug import get_weather_debugger

# Import CSV manager
try:
    from src.models.location_csv import get_location_csv_manager
    CSV_MANAGER_AVAILABLE = True
except ImportError:
    CSV_MANAGER_AVAILABLE = False
    print("Warning: Location CSV manager not available, using defaults")

# Try to import real weather fetcher for API integration
try:
    from src.data.weather_fetcher import WeatherDataFetcher
    WEATHER_FETCHER_AVAILABLE = True
except ImportError:
    WEATHER_FETCHER_AVAILABLE = False
    print("Warning: Weather fetcher not available, using simulation only")


@dataclass
class WeatherData:
    """Weather data container for a single timestamp"""
    timestamp: pd.Timestamp
    temperature: float  # Celsius
    humidity: float    # Percentage
    wind_speed: float  # m/s
    cloud_cover: float  # 0-1 scale
    solar_irradiance: float  # W/m²
    is_daytime: bool
    season: str
    data_source: str  # 'simulated', 'api_live', 'api_historical'
    location_id: str


class WeatherSimulator:
    """Weather simulator with CSV integration and file storage"""
    
    def __init__(self, 
                 location_lat: float = None,
                 location_lon: float = None,
                 location_name: str = None,
                 data_dir: str = "data/weather"):
        
        # Initialize data directory structure
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        # Create subdirectories
        self.live_data_dir = self.data_dir / "live"
        self.historical_data_dir = self.data_dir / "historical"
        self.forecast_data_dir = self.data_dir / "forecast"
        self.temp_data_dir = self.data_dir / "temp"
        
        for dir_path in [self.live_data_dir, self.historical_data_dir, 
                        self.forecast_data_dir, self.temp_data_dir]:
            dir_path.mkdir(exist_ok=True)
        
        # Set up logger
        self.logger = logging.getLogger(__name__)
        
        # Initialize location from CSV or defaults
        self._init_location_from_csv(location_lat, location_lon, location_name)
        
        # Initialize season
        self.season = self._calculate_season(datetime.now().month)
        
        # Weather fetcher for API data (if available)
        self.weather_fetcher = None
        if WEATHER_FETCHER_AVAILABLE:
            try:
                self.weather_fetcher = WeatherDataFetcher(
                    latitude=self.location_lat,
                    longitude=self.location_lon,
                    cache_dir=str(self.data_dir / "cache")
                )
                self.logger.info("Weather fetcher initialized successfully")
            except Exception as e:
                self.logger.warning(f"Failed to initialize weather fetcher: {e}")
    
    def _init_location_from_csv(self, lat: float = None, lon: float = None, 
                               name: str = None):
        """Initialize location from CSV data or use provided/default values"""
        if CSV_MANAGER_AVAILABLE:
            try:
                location_manager = get_location_csv_manager()
                current_location = location_manager.load_current_location()
                geographic_settings = location_manager.load_geographic_settings()
                
                self.location_lat = geographic_settings.get('latitude', 40.7128)
                self.location_lon = geographic_settings.get('longitude', -74.0060)
                self.location_name = current_location.get('location_name', 'Unknown Location')
                self.location_id = current_location.get('location_id', 'default')
                self.timezone = geographic_settings.get('timezone', 'auto')
                
                self.logger.info(f"Location initialized from CSV: {self.location_name} "
                               f"({self.location_lat}, {self.location_lon})")
                return
            except Exception as e:
                self.logger.warning(f"Failed to load location from CSV: {e}")
        
        # Fallback to provided values or defaults
        self.location_lat = lat if lat is not None else 40.7128
        self.location_lon = lon if lon is not None else -74.0060
        self.location_name = name if name is not None else "🗽 New York, USA"
        self.location_id = "default"
        self.timezone = "auto"
        
        self.logger.info(f"Using default location: {self.location_name} "
                       f"({self.location_lat}, {self.location_lon})")
    
    def _calculate_season(self, month: int) -> str:
        """Determine season based on month"""
        if month in [12, 1, 2]:
            return "winter"
        elif month in [3, 4, 5]:
            return "spring"
        elif month in [6, 7, 8]:
            return "summer"
        else:
            return "fall"
    
    def _get_seasonal_params(self, season: str) -> Dict:
        """Get seasonal weather parameters"""
        params = {
            "winter": {
                "temp_mean": 2.0,
                "temp_std": 5.0,
                "humidity_mean": 70,
                "humidity_std": 15,
                "cloud_mean": 0.6,
                "cloud_std": 0.3,
                "wind_mean": 4.0,
                "wind_std": 2.0
            },
            "spring": {
                "temp_mean": 15.0,
                "temp_std": 6.0,
                "humidity_mean": 65,
                "humidity_std": 20,
                "cloud_mean": 0.5,
                "cloud_std": 0.3,
                "wind_mean": 3.5,
                "wind_std": 1.5
            },
            "summer": {
                "temp_mean": 25.0,
                "temp_std": 5.0,
                "humidity_mean": 60,
                "humidity_std": 20,
                "cloud_mean": 0.4,
                "cloud_std": 0.3,
                "wind_mean": 2.5,
                "wind_std": 1.5
            },
            "fall": {
                "temp_mean": 12.0,
                "temp_std": 6.0,
                "humidity_mean": 68,
                "humidity_std": 18,
                "cloud_mean": 0.5,
                "cloud_std": 0.3,
                "wind_mean": 3.5,
                "wind_std": 1.8
            }
        }
        return params.get(season, params["winter"])
    
    def generate_simulated_weather(self, timestamp: pd.Timestamp) -> Dict[str, float]:
        """Generate simulated weather data for a given timestamp"""
        month = timestamp.month
        hour = timestamp.hour
        
        # Determine season
        season = self._calculate_season(month)
        params = self._get_seasonal_params(season)
        
        # Determine if daytime (simplified)
        is_daytime = 6 <= hour < 20
        
        # Generate temperature with daily cycle
        daily_temp_variation = 8 * np.sin(2 * np.pi * (hour - 6) / 24)  # Peak at 2 PM
        base_temp = np.random.normal(params["temp_mean"], params["temp_std"] / 3)
        temperature = base_temp + daily_temp_variation
        
        # Add random weather events
        if random.random() < 0.1:  # 10% chance of unusual weather
            if random.random() < 0.5:
                temperature += np.random.uniform(-10, 10)  # Cold snap or heat wave
            else:
                temperature *= np.random.uniform(0.8, 1.2)
        
        # Generate other parameters
        humidity = np.random.normal(params["humidity_mean"], params["humidity_std"])
        humidity = max(20, min(100, humidity))
        
        cloud_cover = np.random.normal(params["cloud_mean"], params["cloud_std"])
        cloud_cover = max(0.0, min(1.0, cloud_cover))
        
        wind_speed = np.random.exponential(params["wind_mean"])
        wind_speed = min(wind_speed, 25.0)  # Cap at 25 m/s
        
        # Calculate solar irradiance based on time and clouds
        if is_daytime:
            # Solar noon at 12:00, peak irradiance
            solar_angle = 1.0 - abs(hour - 12) / 6  # 0 to 1 scale
            solar_angle = max(0, solar_angle)
            
            # Clear sky irradiance
            clear_sky = 1000 * solar_angle
            
            # Reduce based on cloud cover
            solar_irradiance = clear_sky * (1 - cloud_cover * 0.8)
            
            # Add some randomness
            solar_irradiance *= np.random.uniform(0.9, 1.1)
        else:
            solar_irradiance = 0
        
        return {
            "timestamp": timestamp,
            "temperature": round(temperature, 1),
            "humidity": round(humidity, 1),
            "wind_speed": round(wind_speed, 1),
            "cloud_cover": round(cloud_cover, 2),
            "solar_irradiance": round(solar_irradiance, 0),
            "is_daytime": is_daytime,
            "season": season,
            "data_source": "simulated",
            "location_id": self.location_id
        }
    
    def _generate_filename(self, data_type: str, start_date: str = None, 
                          end_date: str = None, prefix: str = "weather") -> str:
        """Generate filename for weather data"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        location_str = f"{self.location_lat:.4f}_{self.location_lon:.4f}".replace('.', 'p').replace('-', 'n')
        
        if data_type == "live":
            return f"{prefix}_{location_str}_live_{timestamp}.parquet"
        elif data_type == "historical" and start_date and end_date:
            start_str = start_date.replace('-', '')
            end_str = end_date.replace('-', '')
            return f"{prefix}_{location_str}_{start_str}_{end_str}.parquet"
        elif data_type == "forecast":
            return f"{prefix}_{location_str}_forecast_{timestamp}.parquet"
        else:
            return f"{prefix}_{location_str}_{data_type}_{timestamp}.parquet"
    
    def fetch_live_weather(self, use_api: bool = True) -> pd.DataFrame:
        """
        Fetch live weather data (current + forecast)
        
        Args:
            use_api: Whether to try API first (falls back to simulation if failed)
            
        Returns:
            DataFrame with live weather data
        """
        try:
            # Try to get from API first
            if use_api and self.weather_fetcher:
                self.logger.info("Fetching live weather data from API...")
                df = self.weather_fetcher._fetch_live_data()
                
                # Add location info
                df['location_id'] = self.location_id
                df['location_name'] = self.location_name
                df['latitude'] = self.location_lat
                df['longitude'] = self.location_lon
                df['data_source'] = 'api_live'
                
                # Save to live data directory
                filename = self._generate_filename("live")
                filepath = self.live_data_dir / filename
                df.to_parquet(filepath)
                
                # Also save to temp directory for immediate access
                temp_filepath = self.temp_data_dir / "current_weather.parquet"
                df.to_parquet(temp_filepath)
                
                self.logger.info(f"Live weather data saved to {filepath}")
                return df
        except Exception as e:
            self.logger.warning(f"Failed to fetch live weather from API: {e}. Using simulation.")
        
        # Fall back to simulation
        self.logger.info("Generating simulated live weather data...")
        
        # Generate 7 days of data (current + 6 days forecast)
        start_time = datetime.now().replace(minute=0, second=0, microsecond=0)
        hours = 24 * 7
        
        times = pd.date_range(start=start_time, periods=hours, freq='H')
        weather_data = []
        
        for time in times:
            data = self.generate_simulated_weather(time)
            weather_data.append(data)
        
        df = pd.DataFrame(weather_data)
        
        # Mark forecast vs actual
        current_time = datetime.now()
        df['is_forecast'] = df['timestamp'] > current_time
        
        # Save to live data directory
        filename = self._generate_filename("live")
        filepath = self.live_data_dir / filename
        df.to_parquet(filepath)
        
        # Also save to temp directory
        temp_filepath = self.temp_data_dir / "current_weather.parquet"
        df.to_parquet(temp_filepath)
        
        self.logger.info(f"Simulated live weather data saved to {filepath}")
        return df
    
    def fetch_historical_weather(self, start_date: str, end_date: str, 
                                use_api: bool = True) -> pd.DataFrame:
        """
        Fetch historical weather data for custom date range
        
        Args:
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            use_api: Whether to try API first
            
        Returns:
            DataFrame with historical weather data
        """
        try:
            # Try to get from API first
            if use_api and self.weather_fetcher:
                self.logger.info(f"Fetching historical weather data from {start_date} to {end_date}...")
                df = self.weather_fetcher._fetch_historical_data(start_date, end_date)
                
                # Add location info
                df['location_id'] = self.location_id
                df['location_name'] = self.location_name
                df['latitude'] = self.location_lat
                df['longitude'] = self.location_lon
                df['data_source'] = 'api_historical'
                
                # Save to historical data directory
                filename = self._generate_filename("historical", start_date, end_date)
                filepath = self.historical_data_dir / filename
                df.to_parquet(filepath)
                
                # Also save to temp directory
                temp_filepath = self.temp_data_dir / "historical_weather.parquet"
                df.to_parquet(temp_filepath)
                
                self.logger.info(f"Historical weather data saved to {filepath}")
                return df
        except Exception as e:
            self.logger.warning(f"Failed to fetch historical weather from API: {e}. Using simulation.")
        
        # Fall back to simulation
        self.logger.info(f"Generating simulated historical weather from {start_date} to {end_date}...")
        
        # Generate data for the date range
        dates = pd.date_range(start=start_date, end=end_date, freq='H')
        weather_data = []
        
        for timestamp in dates:
            data = self.generate_simulated_weather(timestamp)
            weather_data.append(data)
        
        df = pd.DataFrame(weather_data)
        
        # Save to historical data directory
        filename = self._generate_filename("historical", start_date, end_date)
        filepath = self.historical_data_dir / filename
        df.to_parquet(filepath)
        
        # Also save to temp directory
        temp_filepath = self.temp_data_dir / "historical_weather.parquet"
        df.to_parquet(temp_filepath)
        
        self.logger.info(f"Simulated historical weather data saved to {filepath}")
        return df
    
    def generate_forecast(self, start_time: pd.Timestamp = None, 
                         hours: int = 24) -> pd.DataFrame:
        """Generate weather forecast for specified hours"""
        if start_time is None:
            start_time = datetime.now().replace(minute=0, second=0, microsecond=0)
        
        times = pd.date_range(start=start_time, periods=hours, freq='H')
        forecast_data = []
        
        for time in times:
            weather = self.generate_simulated_weather(time)
            forecast_data.append(weather)
        
        df = pd.DataFrame(forecast_data)
        
        # Save to forecast directory
        filename = self._generate_filename("forecast")
        filepath = self.forecast_data_dir / filename
        df.to_parquet(filepath)
        
        self.logger.info(f"Forecast data saved to {filepath}")
        return df
    
    def get_current_weather(self, use_cache: bool = True) -> Optional[pd.DataFrame]:
        """
        Get current weather data from temp directory or generate new
        
        Args:
            use_cache: Whether to use cached data if available
            
        Returns:
            DataFrame with current weather or None if not available
        """
        temp_filepath = self.temp_data_dir / "current_weather.parquet"
        
        if use_cache and temp_filepath.exists():
            try:
                df = pd.read_parquet(temp_filepath)
                
                # Check if data is recent (within last hour)
                if not df.empty:
                    latest_time = df['timestamp'].max()
                    if (datetime.now() - latest_time.to_pydatetime()) < timedelta(hours=1):
                        self.logger.info("Loaded current weather from cache")
                        return df
            except Exception as e:
                self.logger.warning(f"Failed to load cached weather: {e}")
        
        # Generate new live data
        return self.fetch_live_weather()
    
    def get_historical_weather_cached(self, start_date: str, end_date: str) -> Optional[pd.DataFrame]:
        """
        Get historical weather data from cache if available
        
        Args:
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            
        Returns:
            DataFrame with historical weather or None if not in cache
        """
        # Look for matching historical file
        filename = self._generate_filename("historical", start_date, end_date)
        filepath = self.historical_data_dir / filename
        
        if filepath.exists():
            try:
                df = pd.read_parquet(filepath)
                self.logger.info(f"Loaded historical weather from cache: {filepath}")
                return df
            except Exception as e:
                self.logger.warning(f"Failed to load cached historical weather: {e}")
        
        # Also check temp directory
        temp_filepath = self.temp_data_dir / "historical_weather.parquet"
        if temp_filepath.exists():
            try:
                df = pd.read_parquet(temp_filepath)
                # Check if temp file matches the requested date range
                if not df.empty:
                    df_start = df['timestamp'].min().strftime("%Y-%m-%d")
                    df_end = df['timestamp'].max().strftime("%Y-%m-%d")
                    if df_start == start_date and df_end == end_date:
                        self.logger.info("Loaded historical weather from temp cache")
                        return df
            except Exception as e:
                self.logger.warning(f"Failed to load temp historical weather: {e}")
        
        return None
    
    def list_available_weather_data(self) -> Dict[str, List[str]]:
        """List all available weather data files"""
        data_files = {
            "live": [],
            "historical": [],
            "forecast": [],
            "temp": []
        }
        
        for data_type in data_files.keys():
            dir_path = getattr(self, f"{data_type}_data_dir")
            if dir_path.exists():
                data_files[data_type] = sorted([f.name for f in dir_path.glob("*.parquet")])
        
        return data_files
    
    def cleanup_temp_files(self, max_age_hours: int = 24):
        """Clean up old temporary files"""
        for file_path in self.temp_data_dir.glob("*"):
            if file_path.is_file():
                file_age = datetime.now() - datetime.fromtimestamp(file_path.stat().st_mtime)
                if file_age.total_seconds() > max_age_hours * 3600:
                    try:
                        file_path.unlink()
                        self.logger.info(f"Cleaned up old temp file: {file_path.name}")
                    except Exception as e:
                        self.logger.warning(f"Failed to clean up temp file {file_path.name}: {e}")
    
    def get_weather_summary(self) -> Dict:
        """Get summary of weather system status"""
        data_files = self.list_available_weather_data()
        
        return {
            "location": {
                "name": self.location_name,
                "latitude": self.location_lat,
                "longitude": self.location_lon,
                "id": self.location_id,
                "timezone": self.timezone
            },
            "data_available": {
                "live_files": len(data_files["live"]),
                "historical_files": len(data_files["historical"]),
                "forecast_files": len(data_files["forecast"]),
                "temp_files": len(data_files["temp"])
            },
            "system": {
                "csv_manager_available": CSV_MANAGER_AVAILABLE,
                "weather_fetcher_available": WEATHER_FETCHER_AVAILABLE and self.weather_fetcher is not None,
                "data_directory": str(self.data_dir)
            }
        }


# Singleton instance for easy access
_weather_simulator = None

def get_weather_simulator(location_lat: float = None, location_lon: float = None,
                         location_name: str = None, data_dir: str = "data/weather") -> WeatherSimulator:
    """Get singleton instance of WeatherSimulator"""
    global _weather_simulator
    if _weather_simulator is None:
        _weather_simulator = WeatherSimulator(
            location_lat=location_lat,
            location_lon=location_lon,
            location_name=location_name,
            data_dir=data_dir
        )
    return _weather_simulator





# Then update the fetch_historical_weather method:
def fetch_historical_weather(self, start_date: str, end_date: str, 
                            use_api: bool = True) -> pd.DataFrame:
    """
    Fetch historical weather data for custom date range
    
    Args:
        start_date: Start date in YYYY-MM-DD format
        end_date: End date in YYYY-MM-DD format
        use_api: Whether to try API first
        
    Returns:
        DataFrame with historical weather data
    """
    # Initialize debugger
    debugger = get_weather_debugger()
    
    # Log location info
    location_info = {
        'name': self.location_name,
        'latitude': self.location_lat,
        'longitude': self.location_lon,
        'id': self.location_id
    }
    
    debugger.log_download_start(location_info, start_date, end_date, 
                               "api" if use_api else "simulated", False)
    
    try:
        # Try to get from API first
        if use_api and self.weather_fetcher:
            self.logger.info(f"Fetching historical weather data from {start_date} to {end_date}...")
            df = self.weather_fetcher._fetch_historical_data(start_date, end_date)
            
            # Add location info
            df['location_id'] = self.location_id
            df['location_name'] = self.location_name
            df['latitude'] = self.location_lat
            df['longitude'] = self.location_lon
            df['data_source'] = 'api_historical'
            
            # Save to historical data directory
            filename = self._generate_filename("historical", start_date, end_date)
            filepath = self.historical_data_dir / filename
            df.to_parquet(filepath)
            
            # Also save to temp directory for immediate access
            temp_filepath = self.temp_data_dir / "historical_weather.parquet"
            df.to_parquet(temp_filepath)
            
            self.logger.info(f"Historical weather data saved to {filepath}")
            
            # Log successful download
            debugger.log_download_complete(start_date, end_date, len(df), True)
            
            return df
    except Exception as e:
        error_msg = str(e)
        self.logger.warning(f"Failed to fetch historical weather from API: {error_msg}. Using simulation.")
        
        # Log failed download
        debugger.log_download_complete(start_date, end_date, 0, False, error_msg)
    
    # Fall back to simulation
    return self._generate_simulated_historical_weather(start_date, end_date, debugger)

# Add new method for simulated data with debug
def _generate_simulated_historical_weather(self, start_date: str, end_date: str, 
                                          debugger=None) -> pd.DataFrame:
    """Generate simulated historical weather data"""
    self.logger.info(f"Generating simulated historical weather from {start_date} to {end_date}...")
    
    # Generate data for the date range
    dates = pd.date_range(start=start_date, end=end_date, freq='H')
    weather_data = []
    
    for timestamp in dates:
        data = self.generate_simulated_weather(timestamp)
        weather_data.append(data)
    
    df = pd.DataFrame(weather_data)
    
    # Save to historical data directory
    filename = self._generate_filename("historical", start_date, end_date)
    filepath = self.historical_data_dir / filename
    df.to_parquet(filepath)
    
    # Also save to temp directory
    temp_filepath = self.temp_data_dir / "historical_weather.parquet"
    df.to_parquet(temp_filepath)
    
    self.logger.info(f"Simulated historical weather data saved to {filepath}")
    
    # Log simulated data generation
    if debugger:
        debugger.log_download_complete(start_date, end_date, len(df), True, "Simulated data")
    
    return df

# Update get_historical_weather_cached method:
def get_historical_weather_cached(self, start_date: str, end_date: str) -> Optional[pd.DataFrame]:
    """
    Get historical weather data from cache if available
    
    Args:
        start_date: Start date in YYYY-MM-DD format
        end_date: End date in YYYY-MM-DD format
        
    Returns:
        DataFrame with historical weather or None if not in cache
    """
    # Initialize debugger
    debugger = get_weather_debugger()
    
    # Look for matching historical file
    filename = self._generate_filename("historical", start_date, end_date)
    filepath = self.historical_data_dir / filename
    
    if filepath.exists():
        try:
            df = pd.read_parquet(filepath)
            self.logger.info(f"Loaded historical weather from cache: {filepath}")
            
            # Log cache hit
            debugger.log_cache_check(start_date, end_date, True, "historical_dir", len(df))
            
            return df
        except Exception as e:
            self.logger.warning(f"Failed to load cached historical weather: {e}")
    
    # Also check temp directory
    temp_filepath = self.temp_data_dir / "historical_weather.parquet"
    if temp_filepath.exists():
        try:
            df = pd.read_parquet(temp_filepath)
            # Check if temp file matches the requested date range
            if not df.empty:
                df_start = df['timestamp'].min().strftime("%Y-%m-%d")
                df_end = df['timestamp'].max().strftime("%Y-%m-%d")
                if df_start == start_date and df_end == end_date:
                    self.logger.info("Loaded historical weather from temp cache")
                    
                    # Log cache hit
                    debugger.log_cache_check(start_date, end_date, True, "temp_dir", len(df))
                    
                    return df
        except Exception as e:
            self.logger.warning(f"Failed to load temp historical weather: {e}")
    
    # Log cache miss
    debugger.log_cache_check(start_date, end_date, False, None, 0)
    
    return None


def initialize_weather_data(data_dir: str = "data/weather") -> bool:
    """Convenience function to initialize weather data directory"""
    try:
        data_path = Path(data_dir)
        data_path.mkdir(parents=True, exist_ok=True)
        
        # Create subdirectories
        for subdir in ["live", "historical", "forecast", "temp", "cache"]:
            (data_path / subdir).mkdir(exist_ok=True)
        
        # Create README file
        readme_content = """# Weather Data Directory

This directory contains weather data for the smart grid simulation system.

## Directory Structure:
- live/: Live weather data (current + forecast)
- historical/: Historical weather data for specific date ranges
- forecast/: Weather forecast data
- temp/: Temporary weather data for immediate access
- cache/: Cached API responses

## File Naming Convention:
- live: weather_{lat}_{lon}_live_{timestamp}.parquet
- historical: weather_{lat}_{lon}_{startdate}_{enddate}.parquet
- forecast: weather_{lat}_{lon}_forecast_{timestamp}.parquet

## Data Format:
All files are stored in Parquet format and contain the following columns:
- timestamp: DateTime index
- temperature: Air temperature in °C
- humidity: Relative humidity in %
- wind_speed: Wind speed in m/s
- cloud_cover: Cloud cover fraction (0-1)
- solar_irradiance: Solar irradiance in W/m²
- is_daytime: Boolean indicating if it's daytime
- season: Current season
- data_source: Source of data ('simulated', 'api_live', 'api_historical')
- location_id: Unique identifier for location
- location_name: Human-readable location name
- latitude: Latitude coordinate
- longitude: Longitude coordinate
"""
        
        readme_file = data_path / "README.md"
        readme_file.write_text(readme_content)
        
        print(f"Weather data directory initialized at: {data_path}")
        return True
    except Exception as e:
        print(f"Failed to initialize weather data directory: {e}")
        return False


