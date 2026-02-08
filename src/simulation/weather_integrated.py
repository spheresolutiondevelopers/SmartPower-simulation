"""
Integrated weather system for smart grid simulation
Uses real weather data when available, falls back to simulation
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, Optional, Union
from pathlib import Path

# Try to import real weather fetcher, fall back to simulation
try:
    from src.data.weather_fetcher import WeatherDataFetcher
    REAL_WEATHER_AVAILABLE = True
except ImportError:
    REAL_WEATHER_AVAILABLE = False
    print("Warning: Real weather fetcher not available, using simulation only")

from .weather import WeatherSimulator

class IntegratedWeatherSystem:
    def __init__(self, 
                 use_real_data: bool = True,
                 latitude: float = 40.7128,
                 longitude: float = -74.0060,
                 cache_dir: str = "data/weather_cache"):
        
        self.use_real_data = use_real_data and REAL_WEATHER_AVAILABLE
        self.latitude = latitude
        self.longitude = longitude
        
        # Initialize both systems
        self.simulator = WeatherSimulator(latitude, longitude)
        
        if self.use_real_data:
            self.fetcher = WeatherDataFetcher(latitude, longitude, cache_dir)
            self.weather_cache = {}  # Cache for current simulation period
            self.current_period = None
        else:
            print("⚠ Using simulated weather data only")
            self.fetcher = None
    
    def initialize_period(self, 
                         start_date: Union[str, datetime],
                         end_date: Union[str, datetime],
                         period_type: str = "historical"):
        """
        Initialize weather data for simulation period
        
        Args:
            start_date: Start of simulation period
            end_date: End of simulation period
            period_type: "historical", "forecast", or "live"
        """
        if not self.use_real_data or not self.fetcher:
            return
        
        # Convert to strings if datetime
        if isinstance(start_date, datetime):
            start_str = start_date.strftime("%Y-%m-%d")
        else:
            start_str = start_date
            
        if isinstance(end_date, datetime):
            end_str = end_date.strftime("%Y-%m-%d")
        else:
            end_str = end_date
        
        # Determine period type for API
        if period_type == "historical":
            api_period = "custom"
        elif period_type == "forecast":
            api_period = "live"  # Contains forecast
        else:
            api_period = "custom"
        
        print(f"🌤️  Fetching weather data for {start_str} to {end_str}...")
        
        try:
            # Fetch weather data
            weather_df = self.fetcher.fetch_weather_data(
                period_type=api_period,
                start_date=start_str,
                end_date=end_str,
                use_cache=True
            )
            
            # Filter to our exact period
            mask = (weather_df['timestamp'] >= pd.Timestamp(start_date)) & \
                   (weather_df['timestamp'] <= pd.Timestamp(end_date))
            self.weather_cache = weather_df[mask].set_index('timestamp').to_dict('index')
            
            self.current_period = (start_date, end_date)
            
            print(f"✅ Loaded {len(self.weather_cache)} hours of real weather data")
            
            # Analyze the data
            analysis = self.fetcher.analyze_weather_data(weather_df[mask])
            
            # Print summary
            if 'temperature_stats' in analysis:
                temp = analysis['temperature_stats']
                print(f"   Temperature: {temp['mean']:.1f}°C avg, "
                      f"{temp['min']:.1f}°C min, {temp['max']:.1f}°C max")
            
            if 'solar_stats' in analysis:
                solar = analysis['solar_stats']
                print(f"   Solar: {solar['peak_irradiance']:.0f} W/m² peak, "
                      f"{solar['total_irradiance_kwh_m2']:.1f} kWh/m² total")
            
        except Exception as e:
            print(f"❌ Failed to fetch real weather data: {e}")
            print("   Falling back to simulated weather")
            self.use_real_data = False
            self.weather_cache = {}
    
    def get_weather(self, timestamp: pd.Timestamp) -> Dict[str, float]:
        """
        Get weather data for specific timestamp
        Uses real data if available, otherwise simulation
        """
        if self.use_real_data and timestamp in self.weather_cache:
            # Use cached real weather data
            weather = self.weather_cache[timestamp].copy()
            
            # Convert to expected format
            return {
                "temperature": weather.get('temperature', 20),
                "humidity": weather.get('humidity', 50),
                "wind_speed": weather.get('wind_speed', 3),
                "cloud_cover": weather.get('cloud_cover', 0.3),
                "solar_irradiance": weather.get('solar_irradiance', 500),
                "is_daytime": weather.get('solar_irradiance', 0) > 10
            }
        else:
            # Fall back to simulation
            return self.simulator.get_weather(timestamp)
    
    def get_weather_forecast(self, 
                           start_time: pd.Timestamp, 
                           hours: int = 24) -> pd.DataFrame:
        """Get weather forecast for specified hours"""
        if self.use_real_data and self.fetcher:
            try:
                # Try to get forecast from real data
                forecast = self.fetcher.fetch_weather_data(
                    period_type="live",
                    use_cache=True
                )
                
                # Filter to requested period
                end_time = start_time + timedelta(hours=hours)
                mask = (forecast['timestamp'] >= start_time) & \
                       (forecast['timestamp'] < end_time)
                
                if mask.any():
                    return forecast[mask]
                
            except Exception as e:
                print(f"Forecast fetch failed: {e}")
        
        # Fall back to simulation
        return self.simulator.generate_forecast(start_time, hours)
    
    def save_weather_report(self, simulation_df: pd.DataFrame, output_dir: str = "reports"):
        """Save weather report for the simulation period"""
        if not self.use_real_data or not self.weather_cache:
            print("No real weather data to report")
            return
        
        # Create combined dataframe
        timestamps = list(self.weather_cache.keys())
        weather_data = list(self.weather_cache.values())
        weather_df = pd.DataFrame(weather_data, index=timestamps)
        
        # Merge with simulation results if available
        if not simulation_df.empty and 'timestamp' in simulation_df.columns:
            sim_df = simulation_df.set_index('timestamp')
            
            # Find common metrics to compare
            common_columns = []
            for col in ['temperature', 'solar_irradiance', 'cloud_cover']:
                if col in weather_df.columns and col in sim_df.columns:
                    common_columns.append(col)
            
            if common_columns:
                # Create comparison
                comparison = pd.DataFrame()
                for col in common_columns:
                    comparison[f'{col}_real'] = weather_df[col]
                    comparison[f'{col}_sim'] = sim_df[col]
                    comparison[f'{col}_diff'] = weather_df[col] - sim_df[col]
                    comparison[f'{col}_diff_pct'] = \
                        (weather_df[col] - sim_df[col]) / weather_df[col] * 100
                
                # Save comparison
                output_dir = Path(output_dir) / "weather_analysis"
                output_dir.mkdir(parents=True, exist_ok=True)
                
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                comparison_file = output_dir / f"weather_simulation_comparison_{timestamp}.csv"
                comparison.to_csv(comparison_file)
                
                print(f"Weather-simulation comparison saved to: {comparison_file}")
                
                # Print comparison summary
                print("\n📊 Weather vs Simulation Comparison:")
                print("-" * 50)
                for col in common_columns:
                    diff_mean = comparison[f'{col}_diff'].mean()
                    diff_std = comparison[f'{col}_diff'].std()
                    print(f"{col}: Mean diff = {diff_mean:.2f}, Std dev = {diff_std:.2f}")
