import numpy as np
import pandas as pd
from typing import Dict, Optional, List
import pvlib
from pvlib import location, pvsystem, irradiance
from datetime import datetime, timedelta
import logging
import pvlib.temperature
# Import CSV manager and weather simulator
try:
    from src.models.solar_csv_manager import SolarCSVManager
    from src.simulation.weather import get_weather_simulator
    CSV_MANAGER_AVAILABLE = True
    WEATHER_SIMULATOR_AVAILABLE = True
except ImportError as e:
    CSV_MANAGER_AVAILABLE = False
    WEATHER_SIMULATOR_AVAILABLE = False
    print(f"Warning: Required imports not available: {e}")


class SolarPanelSystem:
    def __init__(self, 
                 capacity_kw: float = None,
                 tilt: float = None,
                 azimuth: float = None,
                 location_lat: float = None,
                 location_lon: float = None,
                 system_id: str = "default_system",
                 solar_config: Dict = None):
        
        # Initialize logger
        self.logger = logging.getLogger(__name__)
        
        # Load configurations from CSV manager
        self.csv_manager = None
        self.solar_config = {}
        self._init_from_csv()
        
        # Override with provided config if any
        if solar_config:
            self.solar_config.update(solar_config)
        
        # Set parameters (use CSV values as defaults)
        self.system_id = system_id
        self.capacity_kw = capacity_kw if capacity_kw is not None else self._get_config_value('Total Capacity', 5.0)
        self.tilt = tilt if tilt is not None else self._get_config_value('Tilt Angle', 30.0)
        self.azimuth = azimuth if azimuth is not None else self._get_config_value('Azimuth Angle', 180.0)
        
        # Get location from weather simulator or defaults
        self.location_lat, self.location_lon = self._get_location(location_lat, location_lon)
        
        # Initialize weather simulator
        self.weather_simulator = None
        self._init_weather_simulator()
        
        # Setup PV system
        self._setup_pv_system()
        
        # Cache for performance
        self.cache = {}
        self.cache_duration = timedelta(minutes=5)
        
        self.logger.info(f"SolarPanelSystem initialized: {self.capacity_kw} kW at ({self.location_lat}, {self.location_lon})")
    
    def _init_from_csv(self):
        """Initialize configurations from CSV manager"""
        if CSV_MANAGER_AVAILABLE:
            try:
                self.csv_manager = SolarCSVManager()
                # Load all configurations
                config = self.csv_manager.load_all_configurations()
                
                # Extract relevant parameters
                self.solar_config = {
                    'system': config.get('system', {}),
                    'panel': config.get('panel', {}),
                    'orientation': config.get('orientation', {}),
                    'performance': config.get('performance', {}),
                    'panel_types': config.get('panel_types', [])
                }
                
                # Log successful loading
                panel_count = len(self.solar_config.get('panel_types', []))
                self.logger.info(f"Loaded solar configuration with {panel_count} panel types from CSV")
                
            except Exception as e:
                self.logger.warning(f"Failed to load solar configuration from CSV: {e}")
                self._setup_default_config()
        else:
            self._setup_default_config()
    
    def _setup_default_config(self):
        """Setup default configuration when CSV is not available"""
        self.logger.info("Using default solar configuration")
        self.solar_config = {
            'system': {
                'Total Capacity': {'value': 5.0, 'unit': 'kW'},
                'Number of Systems': {'value': 50, 'unit': 'systems'},
                'Average System Size': {'value': 5.0, 'unit': 'kW'},
                'Size Distribution': {'value': 'Normal Distribution', 'unit': ''},
                'Solar Penetration': {'value': 50.0, 'unit': '%'}
            },
            'panel': {
                'Panel Efficiency': {'value': 18.0, 'unit': '%'},
                'Temperature Coefficient': {'value': -0.004, 'unit': '%/°C'},
                'Panel Technology': {'value': 'Monocrystalline Silicon', 'unit': ''},
                'Annual Degradation': {'value': 0.5, 'unit': '%/year'},
                'Soiling Losses': {'value': 2.0, 'unit': '%'}
            },
            'orientation': {
                'Tilt Angle': {'value': 30.0, 'unit': '°'},
                'Azimuth Angle': {'value': 180.0, 'unit': '°'},
                'Tracking System': {'value': 'Fixed', 'unit': ''},
                'Shading Losses': {'value': 5.0, 'unit': '%'}
            },
            'performance': {
                'Inverter Efficiency': {'value': 96.0, 'unit': '%'},
                'System Losses': {'value': 14.0, 'unit': '%'},
                'Performance Ratio': {'value': 75.0, 'unit': '%'}
            },
            'panel_types': []
        }
    
    def _get_config_value(self, parameter_name: str, default_value: float) -> float:
        """Get configuration value from the loaded config"""
        # Search in all config sections
        for section_name, section in self.solar_config.items():
            if section_name != 'panel_types':  # panel_types is a list
                if parameter_name in section:
                    value = section[parameter_name].get('value', default_value)
                    try:
                        return float(value)
                    except (ValueError, TypeError):
                        return default_value
        return default_value
    
    def _get_location(self, lat: float = None, lon: float = None) -> tuple:
        """Get location coordinates"""
        if lat is not None and lon is not None:
            return lat, lon
        
        # Try to get from weather simulator
        if self.weather_simulator:
            return self.weather_simulator.location_lat, self.weather_simulator.location_lon
        
        # Default to New York
        return 40.7128, -74.0060
    
    def _init_weather_simulator(self):
        """Initialize weather simulator"""
        if WEATHER_SIMULATOR_AVAILABLE:
            try:
                self.weather_simulator = get_weather_simulator(
                    location_lat=self.location_lat,
                    location_lon=self.location_lon
                )
                self.logger.info("Weather simulator initialized successfully")
            except Exception as e:
                self.logger.warning(f"Failed to initialize weather simulator: {e}")
    
    def _setup_pv_system(self):
        """Setup the PV system with parameters from CSV"""
        # Get panel technology and efficiency from config
        panel_tech = self.solar_config['panel'].get('Panel Technology', {}).get('value', 'Monocrystalline Silicon')
        panel_efficiency = self._get_config_value('Panel Efficiency', 18.0) / 100.0  # Convert % to decimal
        
        # Temperature coefficient
        temp_coeff = self._get_config_value('Temperature Coefficient', -0.004)
        
        # Calculate DC power rating based on efficiency and capacity
        # Assuming standard irradiance of 1000 W/m²
        dc_power_rating = self.capacity_kw * 1000  # Convert kW to W
        
        # Setup location
        self.location = location.Location(self.location_lat, self.location_lon)
        
        # Setup PV system with parameters from CSV
        self.system = pvsystem.PVSystem(
            modules_per_string=10,
            strings_per_inverter=1,
            module_parameters={
                'pdc0': dc_power_rating,
                'gamma_pdc': temp_coeff,
                'alpha_sc': 0.001,  # Temperature coefficient of Isc
                'a_ref': 2.3,  # Ideality factor
                'I_L_ref': 8.0,  # Light current
                'I_o_ref': 1e-10,  # Saturation current
                'R_s': 0.5,  # Series resistance
                'R_sh_ref': 500,  # Shunt resistance
                'cells_in_series': 60,
                'EgRef': 1.121,  # Band gap
                'dEgdT': -0.0002677,
                'irrad_ref': 1000,
                'temp_ref': 25
            },
            inverter_parameters={
                'pdc0': dc_power_rating,
                'eta_inv_nom': self._get_config_value('Inverter Efficiency', 96.0) / 100.0,
            },
            surface_tilt=self.tilt,
            surface_azimuth=self.azimuth,
            albedo=0.2,
            racking_model='open_rack' if panel_tech == 'Thin Film' else 'close_mount'
        )
    
    def _get_weather_data(self, timestamp: pd.Timestamp, use_cache: bool = True) -> Dict:
        """Get weather data for timestamp"""
        cache_key = f"weather_{timestamp}"
        
        # Check cache
        if use_cache and cache_key in self.cache:
            cache_time, weather_data = self.cache[cache_key]
            if datetime.now() - cache_time < self.cache_duration:
                return weather_data
        
        # Get from weather simulator
        weather_data = {}
        if self.weather_simulator:
            try:
                # Get current weather data
                current_weather = self.weather_simulator.get_current_weather(use_cache=use_cache)
                if current_weather is not None:
                    # Find data for the specific timestamp
                    mask = current_weather['timestamp'] == timestamp
                    if mask.any():
                        weather_row = current_weather[mask].iloc[0]
                        weather_data = {
                            'temperature': weather_row.get('temperature', 20.0),
                            'humidity': weather_row.get('humidity', 60.0),
                            'wind_speed': weather_row.get('wind_speed', 1.0),
                            'cloud_cover': weather_row.get('cloud_cover', 0.3),
                            'solar_irradiance': weather_row.get('solar_irradiance', 0.0),
                            'is_daytime': weather_row.get('is_daytime', True)
                        }
            except Exception as e:
                self.logger.warning(f"Failed to get weather data from simulator: {e}")
        
        # Fallback to generated weather if simulator fails
        if not weather_data:
            hour = timestamp.hour
            month = timestamp.month
            
            # Simple daytime detection
            is_daytime = 6 <= hour < 20
            
            # Seasonal temperature variation
            if month in [12, 1, 2]:
                base_temp = 2.0
            elif month in [3, 4, 5]:
                base_temp = 15.0
            elif month in [6, 7, 8]:
                base_temp = 25.0
            else:
                base_temp = 12.0
            
            # Daily temperature cycle
            daily_temp_variation = 8 * np.sin(2 * np.pi * (hour - 6) / 24)
            temperature = base_temp + daily_temp_variation
            
            # Solar irradiance based on time and simple cloud model
            if is_daytime:
                solar_angle = 1.0 - abs(hour - 12) / 6
                solar_angle = max(0, solar_angle)
                clear_sky = 1000 * solar_angle
                cloud_cover = 0.3  # Default cloud cover
                solar_irradiance = clear_sky * (1 - cloud_cover * 0.8)
            else:
                solar_irradiance = 0
            
            weather_data = {
                'temperature': temperature,
                'humidity': 60.0,
                'wind_speed': 1.0,
                'cloud_cover': 0.3,
                'solar_irradiance': solar_irradiance,
                'is_daytime': is_daytime
            }
        
        # Cache the result
        self.cache[cache_key] = (datetime.now(), weather_data)
        
        return weather_data
    
    def _apply_losses(self, generation: float, weather_data: Dict) -> float:
        """Apply various losses to generation"""
        # Get loss factors from config
        system_losses = self._get_config_value('System Losses', 14.0) / 100.0
        shading_losses = self._get_config_value('Shading Losses', 5.0) / 100.0
        soiling_losses = self._get_config_value('Soiling Losses', 2.0) / 100.0
        
        # Apply cloud cover reduction
        cloud_cover = weather_data.get('cloud_cover', 0.3)
        cloud_factor = 1.0 - (cloud_cover * 0.8)  # 80% reduction at full clouds
        
        # Apply temperature derating
        temperature = weather_data.get('temperature', 25.0)
        temp_coeff = self._get_config_value('Temperature Coefficient', -0.004)
        temp_derating = max(0, 1 + temp_coeff * (temperature - 25))
        
        # Apply all losses
        total_loss_factor = (1 - system_losses) * (1 - shading_losses) * (1 - soiling_losses) * cloud_factor * temp_derating
        
        # Apply inverter efficiency
        inverter_efficiency = self._get_config_value('Inverter Efficiency', 96.0) / 100.0
        
        return generation * total_loss_factor * inverter_efficiency
    
    def calculate_generation(self, timestamp: pd.Timestamp, 
                        weather_data: Optional[Dict] = None,
                        use_cache: bool = True) -> float:
        """Calculate solar generation for given timestamp"""
    
        # Use provided weather data or fetch it
        if weather_data is None:
            weather_data = self._get_weather_data(timestamp, use_cache)
    
        # Check if it's nighttime
        is_daytime = weather_data.get('is_daytime', 6 <= timestamp.hour < 20)
        if not is_daytime:
            return 0.0
    
        # Extract weather parameters - SAFE EXTRACTION
        temperature = float(weather_data.get('temperature', 20.0))
        wind_speed = float(weather_data.get('wind_speed', 1.0))
        cloud_cover = float(weather_data.get('cloud_cover', 0.3))
    
        # Get solar irradiance components
        solar_irradiance = float(weather_data.get('solar_irradiance', 0.0))
        if solar_irradiance <= 0:
            return 0.0
    
        # Estimate GHI, DNI, DHI from total solar irradiance
        ghi = solar_irradiance
        dni = solar_irradiance * 0.7  # 70% direct irradiance
        dhi = solar_irradiance * 0.3  # 30% diffuse irradiance
    
        # Create timeseries
        times = pd.DatetimeIndex([timestamp])
    
        # Get solar position
        solar_position = self.location.get_solarposition(times)
    
        # FIX 1: Safe extraction of solar position values
        solar_zenith = solar_position['apparent_zenith']
        solar_azimuth = solar_position['azimuth']
    
        # Check if these are Series or single values
        if hasattr(solar_zenith, 'iloc'):
            solar_zenith = solar_zenith.iloc[0]
        if hasattr(solar_azimuth, 'iloc'):
            solar_azimuth = solar_azimuth.iloc[0]
    
        # Calculate irradiance on panel
        try:
            total_irrad = irradiance.get_total_irradiance(
                surface_tilt=self.tilt,
                surface_azimuth=self.azimuth,
                solar_zenith=solar_zenith,
                solar_azimuth=solar_azimuth,
                dni=dni,
                ghi=ghi,
                dhi=dhi,
                albedo=0.2
            )
        
            # FIX 2: Safe extraction of poa_global
            if hasattr(total_irrad, '__getitem__'):
                poa_data = total_irrad['poa_global']
                if hasattr(poa_data, 'iloc'):
                    poa_global = poa_data.iloc[0]
                elif hasattr(poa_data, '__len__') and len(poa_data) > 0:
                    poa_global = poa_data[0]
                else:
                    poa_global = float(poa_data)
            else:
                poa_global = float(total_irrad)
            
            poa_global = float(poa_global)
        
        except Exception as e:
            # Fallback calculation
            self.logger.warning(f"PVLib irradiance calculation failed: {e}")
            solar_elevation = 90 - float(solar_zenith)
            if solar_elevation < 0:
                poa_global = 0
            else:
                # Simple cosine model
                poa_global = ghi * max(0, np.cos(np.radians(solar_elevation)))
    
        # Calculate cell temperature
        try:
            from pvlib.temperature import TEMPERATURE_MODEL_PARAMETERS

# Get default parameters for 'sapm' model
            params = TEMPERATURE_MODEL_PARAMETERS['sapm']['open_rack_glass_polymer']

            temp_cell_result = pvsystem.temperature.sapm_cell(
                poa_global,
                temperature,
                wind_speed,
                params['a'],
                params['b'],
                params['deltaT']
            )
        
            # FIX 3: Safe extraction of temperature cell result
            if hasattr(temp_cell_result, '__len__') and len(temp_cell_result) > 0:
                if hasattr(temp_cell_result, 'iloc'):
                    temp_cell = float(temp_cell_result.iloc[0])
                else:
                    temp_cell = float(temp_cell_result[0])
            else:
                temp_cell = float(temp_cell_result)
            
        except Exception as e:
            # Simple temperature model
            self.logger.warning(f"Cell temperature calculation failed: {e}")
            temp_cell = temperature + (poa_global / 1000) * 30
    
        # Calculate DC power
        try:
            # Use pvwatts model
            effective_irradiance = poa_global / 1000  # Convert to kW/m²
        
            dc_result = pvsystem.pvwatts_dc(
                effective_irradiance=effective_irradiance,
                temp_cell=temp_cell,
                pdc0=self.capacity_kw * 1000,
                gamma_pdc=self._get_config_value('Temperature Coefficient', -0.004)
            )
        
            # FIX 4: Safe extraction of DC power
            if hasattr(dc_result, '__len__') and len(dc_result) > 0:
                if hasattr(dc_result, 'iloc'):
                    dc_power = float(dc_result.iloc[0])
                else:
                    dc_power = float(dc_result[0])
            else:
                dc_power = float(dc_result)
        
            # Convert to AC using pvwatts inverter model
            ac_result = pvsystem.pvwatts_losses(dc_power / 1000, self.capacity_kw)
        
            # FIX 5: Safe extraction of AC power
            if hasattr(ac_result, '__len__') and len(ac_result) > 0:
                if hasattr(ac_result, 'iloc'):
                    generation = float(ac_result.iloc[0])
                else:
                    generation = float(ac_result[0])
            else:
                generation = float(ac_result)
            
        except Exception as e:
            # Fallback to simple model
            self.logger.warning(f"Power calculation failed: {e}")
            panel_efficiency = self._get_config_value('Panel Efficiency', 18.0) / 100.0
            generation = (poa_global / 1000) * self.capacity_kw * panel_efficiency
    
        # Apply losses
        generation = self._apply_losses(generation, weather_data)
    
        # Apply cloud cover reduction (additional to what's in apply_losses)
        cloud_factor = 1.0 - (cloud_cover * 0.8)
        generation *= cloud_factor
    
        # Ensure non-negative and capped at capacity
        generation = max(0, min(generation, self.capacity_kw))
    
        return round(generation, 3)
    
    def generate_daily_profile(self, date: pd.Timestamp, 
                              hours: int = 24,
                              weather_series: pd.DataFrame = None) -> pd.Series:
        """Generate generation profile for entire day"""
        start_time = pd.Timestamp(date).replace(hour=0, minute=0, second=0)
        times = pd.date_range(start=start_time, periods=hours, freq='H')
        generation = []
        
        for timestamp in times:
            if weather_series is not None and timestamp in weather_series.index:
                weather = weather_series.loc[timestamp].to_dict()
            else:
                weather = None
            
            gen = self.calculate_generation(timestamp, weather)
            generation.append(gen)
        
        return pd.Series(generation, index=times, name='solar_generation_kw')
    
    def generate_weekly_profile(self, start_date: pd.Timestamp) -> pd.DataFrame:
        """Generate generation profile for a week"""
        days = 7
        hours = days * 24
        
        # Get weather data for the period
        weather_data = None
        if self.weather_simulator:
            try:
                end_date = (start_date + timedelta(days=days)).strftime('%Y-%m-%d')
                weather_data = self.weather_simulator.fetch_historical_weather(
                    start_date.strftime('%Y-%m-%d'),
                    end_date
                )
            except Exception as e:
                self.logger.warning(f"Failed to fetch weather data: {e}")
        
        times = pd.date_range(start=start_date, periods=hours, freq='H')
        generation_data = []
        
        for timestamp in times:
            weather = None
            if weather_data is not None and timestamp in weather_data.index:
                weather = weather_data.loc[timestamp].to_dict()
            
            gen = self.calculate_generation(timestamp, weather)
            generation_data.append({
                'timestamp': timestamp,
                'generation_kw': gen,
                'capacity_kw': self.capacity_kw,
                'capacity_utilization': gen / self.capacity_kw if self.capacity_kw > 0 else 0
            })
        
        return pd.DataFrame(generation_data)
    
    def estimate_yearly_generation(self, location_lat: float = None, 
                                  location_lon: float = None) -> Dict[str, float]:
        """Estimate yearly generation using location-specific data"""
        # Use provided location or current location
        lat = location_lat if location_lat is not None else self.location_lat
        lon = location_lon if location_lon is not None else self.location_lon
        
        # Estimate peak sun hours based on latitude
        # Simplified model - in reality, use TMY data
        if lat <= 30:  # Tropical/Subtropical
            peak_sun_hours = 5.5
        elif lat <= 40:  # Temperate
            peak_sun_hours = 4.5
        elif lat <= 50:  # Cool temperate
            peak_sun_hours = 3.5
        else:  # Cold
            peak_sun_hours = 2.5
        
        # Adjust for system efficiency
        panel_efficiency = self._get_config_value('Panel Efficiency', 18.0) / 100.0
        system_efficiency = self._get_config_value('Performance Ratio', 75.0) / 100.0
        
        # Calculate daily and yearly generation
        daily_generation_kwh = self.capacity_kw * peak_sun_hours * system_efficiency
        yearly_generation_kwh = daily_generation_kwh * 365
        
        # Calculate capacity factor
        capacity_factor = (yearly_generation_kwh / (self.capacity_kw * 8760)) * 100 if self.capacity_kw > 0 else 0
        
        return {
            'daily_generation_kwh': round(daily_generation_kwh, 1),
            'yearly_generation_kwh': round(yearly_generation_kwh, 0),
            'capacity_factor_percent': round(capacity_factor, 1),
            'peak_sun_hours': round(peak_sun_hours, 1),
            'system_efficiency_percent': round(system_efficiency * 100, 1)
        }
    
    def update_configuration(self, config_updates: Dict):
        """Update system configuration"""
        # Update local config
        for section, updates in config_updates.items():
            if section in self.solar_config:
                if section == 'panel_types':
                    self.solar_config[section] = updates
                else:
                    for param, value in updates.items():
                        if param in self.solar_config[section]:
                            self.solar_config[section][param]['value'] = value
        
        # Save to CSV if manager is available
        if self.csv_manager:
            try:
                self.csv_manager.save_all_configurations(self.solar_config)
                self.logger.info("Configuration saved to CSV")
            except Exception as e:
                self.logger.error(f"Failed to save configuration to CSV: {e}")
        
        # Re-initialize system with new config
        self._setup_pv_system()
    
    def get_configuration_summary(self) -> Dict:
        """Get summary of current configuration"""
        summary = {
            'system_id': self.system_id,
            'capacity_kw': self.capacity_kw,
            'location': {
                'latitude': self.location_lat,
                'longitude': self.location_lon
            },
            'orientation': {
                'tilt_angle': self.tilt,
                'azimuth': self.azimuth
            },
            'performance_parameters': {},
            'estimated_yearly_generation': self.estimate_yearly_generation()
        }
        
        # Add performance parameters
        for section_name, section in self.solar_config.items():
            if section_name != 'panel_types':
                for param_name, param_data in section.items():
                    summary['performance_parameters'][param_name] = {
                        'value': param_data.get('value', 'N/A'),
                        'unit': param_data.get('unit', '')
                    }
        
        return summary


# Factory function for creating solar systems
def create_solar_system_from_csv(system_id: str = "default_system", 
                                 capacity_kw: float = None,
                                 tilt: float = None,
                                 azimuth: float = None,
                                 location_lat: float = None,
                                 location_lon: float = None) -> SolarPanelSystem:
    """Create a solar panel system using CSV configuration"""
    return SolarPanelSystem(
        system_id=system_id,
        capacity_kw=capacity_kw,
        tilt=tilt,
        azimuth=azimuth,
        location_lat=location_lat,
        location_lon=location_lon
    )


# Test function
def test_solar_system():
    """Test the solar system integration"""
    print("Testing Solar Panel System with CSV Integration...")
    
    # Create a solar system
    system = create_solar_system_from_csv(
        system_id="test_system_1",
        capacity_kw=10.0,
        tilt=35.0,
        azimuth=180.0
    )
    
    # Print configuration summary
    summary = system.get_configuration_summary()
    print("\n=== Solar System Configuration Summary ===")
    print(f"System ID: {summary['system_id']}")
    print(f"Capacity: {summary['capacity_kw']} kW")
    print(f"Location: {summary['location']['latitude']}, {summary['location']['longitude']}")
    print(f"Orientation: Tilt={summary['orientation']['tilt_angle']}°, Azimuth={summary['orientation']['azimuth']}°")
    
    print("\n=== Performance Parameters ===")
    for param, data in summary['performance_parameters'].items():
        print(f"  {param}: {data['value']} {data['unit']}")
    
    print("\n=== Estimated Generation ===")
    yearly = summary['estimated_yearly_generation']
    print(f"Daily: {yearly['daily_generation_kwh']} kWh")
    print(f"Yearly: {yearly['yearly_generation_kwh']:,.0f} kWh")
    print(f"Capacity Factor: {yearly['capacity_factor_percent']}%")
    
    # Test generation calculation
    test_time = pd.Timestamp.now().replace(hour=12, minute=0, second=0)
    generation = system.calculate_generation(test_time)
    print(f"\n=== Test Generation at {test_time} ===")
    print(f"Generation: {generation} kW")
    print(f"Capacity Utilization: {(generation / system.capacity_kw * 100):.1f}%")
    
    # Generate daily profile
    daily_profile = system.generate_daily_profile(pd.Timestamp.now())
    print(f"\n=== Daily Profile Summary ===")
    print(f"Total Daily Generation: {daily_profile.sum():.1f} kWh")
    print(f"Peak Generation: {daily_profile.max():.1f} kW")
    print(f"Average Generation: {daily_profile.mean():.1f} kW")


if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(level=logging.INFO)
    
    # Run test
    test_solar_system()