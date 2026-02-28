# file: src/simulation/simulation.py
"""
Complete Smart Grid Simulation - Gets time ONLY from TimeSelectionManager
One Source, One Truth for time management
"""

import numpy as np
import pandas as pd
from typing import Dict, Optional, List, Tuple, Any
from datetime import datetime, timedelta
from dataclasses import dataclass
import threading
import time
import logging
from queue import Queue
import json
from pathlib import Path
import sys
import os
import sys
import io
import os

import math

# FIX FOR WINDOWS EMOJI ENCODING
# FIX FOR WINDOWS EMOJI ENCODING
if sys.platform == "win32":
    # Safe handling for both console and bundled applications
    if sys.stdout is not None and hasattr(sys.stdout, 'buffer'):
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    
    if sys.stderr is not None and hasattr(sys.stderr, 'buffer'):
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')
    
    os.environ["PYTHONIOENCODING"] = "utf-8"

# Add src to path for standalone execution
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# Import time manager - Single Source of Truth for time
from src.models.timeselection import get_time_selection_manager, TimeRange

# Import simulation components
from src.simulation.battery import BatterySystem, create_battery_system_from_csv
from src.simulation.solar import SolarPanelSystem, create_solar_system_from_csv
from src.simulation.weather import WeatherSimulator, get_weather_simulator
from src.simulation.house import House
from src.models.battery_csv import BatteryCSVManager
from src.models.solar_csv_manager import SolarCSVManager
from src.models.location_csv import get_location_csv_manager
from src.models.house_csv import get_house_csv_model
from src.models.grid_csv import get_grid_csv_model

# Import weather debugger
try:
    from src.data.weather_debug import get_weather_debugger
    DEBUGGER_AVAILABLE = True
except ImportError:
    DEBUGGER_AVAILABLE = False
    print("Warning: Weather debugger not available")

COMPONENTS_AVAILABLE = True


@dataclass
class SimulationState:
    """Current state of the simulation - Gets time from TimeSelectionManager"""
    is_running: bool = False
    is_paused: bool = False
    current_time: datetime = None
    simulation_speed: float = 60.0
    time_range: Dict = None  # Will be set from TimeSelectionManager
    last_update: datetime = None
    current_hour: int = 0
    total_hours: int = 0  # Will be calculated from TimeSelectionManager range
    progress_percent: float = 0.0
    
    # Component states
    battery_charging: bool = False
    battery_soc: float = 0.0
    battery_power: float = 0.0
    solar_irradiance: float = 0.0
    solar_generation: float = 0.0
    grid_power: float = 0.0
    load_power: float = 0.0
    house_count: int = 0
    grid_capacity: float = 1000.0
    grid_utilization: float = 0.0
    
    # Energy flow
    solar_to_load: float = 0.0
    solar_to_battery: float = 0.0
    solar_to_grid: float = 0.0
    battery_to_load: float = 0.0
    grid_to_load: float = 0.0
    battery_charging_power: float = 0.0
    net_energy_balance: float = 0.0
    battery_capacity_charged_kwh: float = 0.0
    
    # Weather
    temperature: float = 20.0
    humidity: float = 60.0
    wind_speed: float = 1.0
    is_daytime: bool = False
    cloud_cover: float = 0.3
    
    # House statistics
    active_appliances: int = 0
    total_appliance_power: float = 0.0
    ev_charging_power: float = 0.0
    hvac_power: float = 0.0
    
    # Weather data status
    weather_data_source: str = "unknown"  # 'api', 'cached', 'simulated'
    weather_records_available: int = 0


class SmartGridSimulation:
    """Complete simulation orchestrator - Gets time ONLY from TimeSelectionManager"""
    
    def __init__(self):
        self.logger = self._setup_logger()
        
        # Initialize debugger
        if DEBUGGER_AVAILABLE:
            self.debugger = get_weather_debugger()
            self.logger.info("Weather debugger initialized")
        else:
            self.debugger = None
            self.logger.warning("Weather debugger not available")
        
        # Initialize time selection manager - Single Source of Truth for time
        self.time_manager = get_time_selection_manager()
        
        # Get initial time range from manager - NO DEFAULTS HERE
        time_range = self.time_manager.get_current_range()
        
        # Initialize simulation state with time from manager
        self.state = SimulationState(
            current_time=time_range.start,
            time_range={
                "start": time_range.start,
                "end": time_range.end,
                "preset": time_range.preset_name,
                "is_live": time_range.is_live
            },
            current_hour=0,
            total_hours=int(time_range.duration_hours),  # Get from TimeRange
            progress_percent=0.0,
            weather_data_source="unknown",
            weather_records_available=0
        )
        
        # Initialize components
        self.components = {}
        self.houses = []
        self.weather_data = None
        self._init_components()
        
        # Simulation thread
        self.simulation_thread = None
        self.stop_event = threading.Event()
        self.update_queue = Queue()
        
        # Data storage
        self.history = {
            "timestamps": [],
            "battery_soc": [],
            "battery_power": [],
            "battery_capacity_charged_kwh": [],
            "solar_irradiance": [],
            "solar_generation": [],
            "grid_power": [],
            "load_power": [],
            "grid_utilization": [],
            "solar_to_load": [],
            "solar_to_battery": [],
            "solar_to_grid": [],
            "battery_to_load": [],
            "grid_to_load": [],
            "battery_charging_power": [],
            "net_energy_balance": [],
            "temperature": [],
            "humidity": [],
            "wind_speed": [],
            "is_daytime": [],
            "cloud_cover": [],
            "active_appliances": [],
            "total_appliance_power": [],
            "ev_charging_power": [],
            "hvac_power": [],
            "hour_of_day": [],
            "weather_source": []  # Track weather source for each hour
        }
        
        # Simulation results
        self.results = {
            'total_hours_simulated': 0,
            'total_energy_consumed_kwh': 0.0,
            'total_solar_generated_kwh': 0.0,
            'total_grid_import_kwh': 0.0,
            'total_grid_export_kwh': 0.0,
            'total_battery_charged_kwh': 0.0,
            'total_battery_discharged_kwh': 0.0,
            'battery_cycles': 0.0,
            'solar_self_consumption_rate': 0.0,
            'grid_dependency_rate': 0.0,
            'peak_load_kw': 0.0,
            'avg_load_kw': 0.0,
            'total_appliance_energy_kwh': 0.0,
            'total_ev_charging_kwh': 0.0,
            'total_hvac_energy_kwh': 0.0,
            'weather_data_source': 'unknown',
            'weather_records_used': 0
        }
        
        # Subscribers for real-time updates
        self.subscribers = []
        
        self.logger.info("SmartGridSimulation initialized - Time managed by TimeSelectionManager")
    
    def _setup_logger(self):
        """Setup logging configuration"""
        logger = logging.getLogger("SmartGridSimulation")
        logger.setLevel(logging.INFO)
        
        # Console handler
        ch = logging.StreamHandler()
        ch.setLevel(logging.INFO)
        
        # Formatter
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        ch.setFormatter(formatter)
        
        logger.addHandler(ch)
        return logger
    
    def _init_components(self):
        """Initialize all simulation components"""
        if not COMPONENTS_AVAILABLE:
            self.logger.error("Required components not available")
            raise ImportError("Required simulation components not available")
        
        try:
            self.logger.info("=" * 60)
            self.logger.info("INITIALIZING SIMULATION COMPONENTS")
            self.logger.info("=" * 60)
            
            # 1. LOCATION - From CSV
            self.logger.info("1. Loading location data from CSV...")
            location_manager = get_location_csv_manager()
            geographic_settings = location_manager.load_geographic_settings()
            lat = geographic_settings.get('latitude', 40.7128)
            lon = geographic_settings.get('longitude', -74.0060)
            location_name = location_manager.load_current_location().get('location_name', 'Unknown')
            self.logger.info(f"   Location: {location_name} ({lat}, {lon})")
            
            # 2. WEATHER - Initialize simulator (DO NOT DOWNLOAD YET)
            self.logger.info("2. Initializing WeatherSimulator...")
            self.components['weather'] = get_weather_simulator(
                location_lat=lat,
                location_lon=lon,
                location_name=location_name,
                data_dir="data/weather"
            )
            
            # We'll download weather data when simulation starts
            self.weather_data = None
            self.state.weather_data_source = "not_loaded"
            self.state.weather_records_available = 0
            self.logger.info("   Weather simulator initialized (data will be downloaded on start)")
            
            # 3. BATTERY - Initialize with 0% SOC
            self.logger.info("3. Initializing BatterySystem...")
            battery_manager = BatteryCSVManager()
            battery_config = battery_manager.load_battery_configuration()
            battery_capacity = battery_config.get('total_capacity_kwh', 100)
            self.components['battery'] = BatterySystem(
                capacity_kwh=battery_capacity,
                initial_soc=0.0,
                charge_rate_kw=battery_config.get('max_charge_rate_kw', 50),
                discharge_rate_kw=battery_config.get('max_discharge_rate_kw', 50),
                system_id="simulation_battery"
            )
            self.logger.info(f"   ✓ Battery: {battery_capacity} kWh, 0% initial SOC")
            
            # 4. SOLAR - Initialize with real location
            self.logger.info("4. Initializing SolarPanelSystem...")
            solar_capacity = 10.0
            self.components['solar'] = SolarPanelSystem(
                capacity_kw=solar_capacity,
                location_lat=lat,
                location_lon=lon
            )
            self.logger.info(f"   ✓ Solar: {solar_capacity} kW at ({lat}, {lon})")
            
            # 5. HOUSES - Create realistic household mix
            self.logger.info("5. Creating houses...")
            house_model = get_house_csv_model()
            house_config = house_model.get_full_config_for_ui()
            self.houses = []
            
            house_types = ['Standard', 'Retired', 'HomeOffice']
            for i in range(10):
                house_type = house_types[i % len(house_types)]
                config_copy = house_config.copy()
                config_copy['house_type'] = house_type
                config_copy['occupancy_pattern'] = house_type
                
                house = House(house_id=i, config=config_copy)
                self.houses.append(house)
                self.logger.debug(f"   Created House {i}: {house_type}")
            
            self.state.house_count = len(self.houses)
            self.logger.info(f"   ✓ Created {len(self.houses)} houses")
            
            # 6. GRID - Load configuration
            self.logger.info("6. Loading grid configuration...")
            grid_model = get_grid_csv_model()
            grid_config = grid_model.get_full_config_for_ui()
            self.components['grid'] = {
                'capacity_kw': grid_config.get('grid_capacity_kw', 1000),
                'peak_price': grid_config.get('peak_price', 0.25),
                'offpeak_price': grid_config.get('offpeak_price', 0.15),
                'peak_hours_start': grid_config.get('peak_hours_start', 17),
                'peak_hours_end': grid_config.get('peak_hours_end', 21),
                'tou_pricing': grid_config.get('tou_pricing', True),
                'anti_islanding': grid_config.get('anti_islanding', True),
                'grid_standard': grid_config.get('grid_standard', 'IEEE 1547'),
                'voltage_stability_margin': grid_config.get('voltage_stability_margin', 10)
            }
            
            self.state.grid_capacity = self.components['grid']['capacity_kw']
            self.logger.info(f"   ✓ Grid: {self.state.grid_capacity} kW")
            
            self.logger.info("=" * 60)
            self.logger.info("ALL COMPONENTS INITIALIZED SUCCESSFULLY")
            self.logger.info("=" * 60)
            
        except Exception as e:
            self.logger.error(f"Failed to initialize components: {e}", exc_info=True)
            raise
    

    def update_time_range_from_manager(self):
        """Update simulation time range from TimeSelectionManager"""
        try:
            time_range = self.time_manager.get_current_range()
        
            self.state.time_range = {
                "start": time_range.start,
                "end": time_range.end,
                "preset": time_range.preset_name,
                "is_live": time_range.is_live
            }
        
            # Only reset current time if simulation is not running
            if not self.state.is_running:
                self.state.current_time = time_range.start
        
            # Calculate total hours with floor() for truncation
            duration = time_range.end - time_range.start
            total_seconds = duration.total_seconds()
        
            # Truncate to integer hours (floor division)
            total_hours = math.floor(total_seconds / 3600)
        
            # No defaults - if invalid, return False
            if total_hours <= 0:
                self.logger.error(f"Invalid time range duration: {total_hours} hours")
                return False
        
            self.state.total_hours = total_hours
            self.state.current_hour = 0
            self.state.progress_percent = 0.0
        
            # Clear history for new time range
            self._clear_history()
        
            self.logger.info(f"Time range updated: {time_range.start} to {time_range.end}")
            self.logger.info(f"Duration: {self.state.total_hours} hours")
            return True
        
        except Exception as e:
            self.logger.error(f"Failed to update time range from manager: {e}")
            return False
    
    def set_simulation_period(self, start_time: datetime, end_time: datetime):
        """
        Set simulation period - Gets validation from TimeSelectionManager
        """
        try:
            # Use TimeSelectionManager to set custom range (which validates and saves)
            time_range = self.time_manager.set_custom_range(start_time, end_time)
            
            # Update simulation state from manager
            return self.update_time_range_from_manager()
            
        except Exception as e:
            self.logger.error(f"Failed to set simulation period: {e}")
            return False
    
    def set_simulation_preset(self, preset_name: str):
        """
        Set simulation period from preset - Gets from TimeSelectionManager
        """
        try:
            # Use TimeSelectionManager to set preset range
            time_range = self.time_manager.set_preset_range(preset_name)
            
            # Update simulation state from manager
            return self.update_time_range_from_manager()
            
        except Exception as e:
            self.logger.error(f"Failed to set simulation preset '{preset_name}': {e}")
            return False
    
    def _download_weather_for_simulation(self):
        """Download weather data for current simulation period - FORCED DOWNLOAD"""
        try:
            time_range = self.time_manager.get_current_range()
            start_date = time_range.start.strftime("%Y-%m-%d")
            end_date = time_range.end.strftime("%Y-%m-%d")
            
            self.logger.info("=" * 50)
            self.logger.info("🌤️ WEATHER DATA DOWNLOAD")
            self.logger.info("=" * 50)
            self.logger.info(f"📥 Downloading weather data for: {start_date} to {end_date}")
            
            # First check cache (for logging purposes only)
            cached_data = self.components['weather'].get_historical_weather_cached(start_date, end_date)
            
            if cached_data is not None and len(cached_data) > 0:
                cache_records = len(cached_data)
                self.logger.info(f"   Found cached data: {cache_records} records")
                
                # Log cache hit with debugger
                if self.debugger:
                    self.debugger.logger.info(f"Cache HIT for {start_date} to {end_date}: {cache_records} records")
                
                # But we still force fresh download for simulation
                self.logger.info("   Forcing fresh download for accurate simulation...")
            else:
                self.logger.info("   No cached data found")
                if self.debugger:
                    self.debugger.logger.info(f"Cache MISS for {start_date} to {end_date}")
            
            # FORCE API DOWNLOAD - This is the key change
            self.logger.info("   Initiating API download...")
            
            # Download with API forced to True
            self.weather_data = self.components['weather'].fetch_historical_weather(
                start_date=start_date,
                end_date=end_date,
                use_api=True  # FORCE API DOWNLOAD
            )
            
            if self.weather_data is not None and not self.weather_data.empty:
                records = len(self.weather_data)
                self.state.weather_records_available = records
                
                # Check data source
                if 'data_source' in self.weather_data.columns:
                    source_counts = self.weather_data['data_source'].value_counts()
                    if 'api_historical' in source_counts:
                        self.state.weather_data_source = "api_downloaded"
                        self.logger.info(f"   ✅ FRESH API DATA: Downloaded {records} weather records")
                    elif 'simulated' in source_counts:
                        self.state.weather_data_source = "simulated"
                        self.logger.warning(f"   ⚠️ SIMULATED DATA: {records} records (API failed)")
                    else:
                        self.state.weather_data_source = "cached"
                        self.logger.info(f"   📦 CACHED DATA: Using {records} cached records")
                else:
                    self.state.weather_data_source = "api_downloaded"
                    self.logger.info(f"   ✅ Downloaded {records} weather records")
                
                # Log successful download
                if self.debugger:
                    self.debugger.logger.info(f"Weather download COMPLETE: {records} records, source: {self.state.weather_data_source}")
                
                self.logger.info("=" * 50)
                return True
            else:
                self.logger.error("   ❌ Weather download FAILED - No data returned")
                self.state.weather_data_source = "failed"
                self.state.weather_records_available = 0
                
                # Log failed download
                if self.debugger:
                    self.debugger.logger.error(f"Weather download FAILED for {start_date} to {end_date}")
                
                self.logger.info("=" * 50)
                return False
                
        except Exception as e:
            self.logger.error(f"❌ Error downloading weather data: {e}")
            self.state.weather_data_source = "error"
            self.state.weather_records_available = 0
            
            # Log error
            if self.debugger:
                self.debugger.logger.error(f"Weather download ERROR: {str(e)}")
            
            return False
    
    def start_simulation(self, speed: float = 60.0):
        """
        Start fast backtesting simulation - Validates time with TimeSelectionManager
        """
        if self.state.is_running:
            self.logger.warning("Simulation is already running")
            return False
    
        # Validate time range with TimeSelectionManager
        is_valid, error_msg = self.time_manager.validate_for_simulation()
        if not is_valid:
            self.logger.error(f"Cannot start simulation: {error_msg}")
            return False
    
        # Ensure time range is up to date
        if not self.update_time_range_from_manager():
            self.logger.error("Failed to update time range")
            return False
    
        # Validate total hours (no defaults - just check)
        if self.state.total_hours <= 0:
            self.logger.error(f"Invalid total hours: {self.state.total_hours}")
            return False
    
        # FORCE DOWNLOAD WEATHER DATA FOR CURRENT PERIOD
# The method returns True/False, store it properly
        weather_download_ok = self._download_weather_for_simulation()

        # Even if download fails, we can continue with simulated weather
        if not weather_download_ok:
            self.logger.warning("Weather download failed, simulation will use simulated weather data")
            self.weather_data = None
            self.state.weather_data_source = "simulated_fallback"
        # Set simulation state
        self.state.is_running = True
        self.state.is_paused = False
        self.state.simulation_speed = speed
        self.state.current_time = self.state.time_range["start"]
        
        self._clear_history()
        self.stop_event.clear()
        
        # Log simulation start with weather status
        self.logger.info("=" * 60)
        self.logger.info("🚀 STARTING SIMULATION")
        self.logger.info("=" * 60)
        self.logger.info(f"Period: {self.state.time_range['start']} to {self.state.time_range['end']}")
        self.logger.info(f"Duration: {self.state.total_hours} hours")
        self.logger.info(f"Speed: {speed}x real-time")
        
        # Weather data status
        if self.weather_data is not None and not self.weather_data.empty:
            weather_source = self.state.weather_data_source.upper()
            records = len(self.weather_data)
            self.logger.info(f"Weather data: {records} records ({weather_source})")
            
            # Log first few records for debugging
            if records > 0:
                first_record = self.weather_data.iloc[0]
                last_record = self.weather_data.iloc[-1]
                self.logger.info(f"   First: {first_record['timestamp']} - Temp: {first_record.get('temperature', 'N/A')}°C")
                self.logger.info(f"   Last:  {last_record['timestamp']} - Temp: {last_record.get('temperature', 'N/A')}°C")
        else:
            self.logger.info("Weather data: Using simulated weather (no downloaded data)")
        
        self.logger.info("=" * 60)
        
        # Log simulation start with debugger
        if self.debugger:
            self.debugger.logger.info(f"SIMULATION START: {self.state.total_hours} hours")
            self.debugger.logger.info(f"Weather source: {self.state.weather_data_source}")
            if self.weather_data is not None:
                self.debugger.logger.info(f"Weather records: {len(self.weather_data)}")
        
        # Start simulation thread
        self.simulation_thread = threading.Thread(
            target=self._fast_simulation_loop,
            daemon=True,
            name="SimulationThread"
        )
        self.simulation_thread.start()
        
        return True
    
    def pause_simulation(self):
        """Pause the simulation"""
        if self.state.is_running and not self.state.is_paused:
            self.state.is_paused = True
            self.logger.info("Simulation paused")
            if self.debugger:
                self.debugger.logger.info("Simulation PAUSED")
    
    def resume_simulation(self):
        """Resume the simulation"""
        if self.state.is_running and self.state.is_paused:
            self.state.is_paused = False
            self.logger.info("Simulation resumed")
            if self.debugger:
                self.debugger.logger.info("Simulation RESUMED")
    
    def stop_simulation(self):
        """Stop the simulation"""
        self.state.is_running = False
        self.state.is_paused = False
        self.stop_event.set()
        
        if (self.simulation_thread and 
            self.simulation_thread != threading.current_thread() and
            self.simulation_thread.is_alive()):
            
            self.simulation_thread.join(timeout=2.0)
            self.simulation_thread = None
        
        self.logger.info("Simulation stopped")
        self._calculate_final_statistics()
        
        # Generate debug report
        if self.debugger:
            report = self.debugger.generate_debug_report()
            self.logger.info(f"Debug report: {report.get('successful_downloads', 0)} successful downloads")
    
    def _fast_simulation_loop(self):
        """Fast simulation loop - processes hours quickly"""
        hour_count = 0
        start_time = time.time()
    
        self.logger.info(f"Simulation loop started. Processing {self.state.total_hours} hours...")
    
        while (self.state.is_running and not self.stop_event.is_set() and 
               hour_count < self.state.total_hours):
            try:
                # Check if paused
                while self.state.is_paused and self.state.is_running:
                    time.sleep(0.1)
                    if self.stop_event.is_set():
                        break
            
                # Calculate progress
                self.state.progress_percent = (hour_count / self.state.total_hours) * 100
            
                # Log progress every 24 hours with debugger
                if hour_count % 24 == 0 and self.debugger:
                    weather_source = self.state.weather_data_source
                    self.debugger.log_simulation_progress(hour_count, self.state.total_hours, weather_source)
            
                # Run simulation for current hour
                self._run_hourly_simulation_step()
            
                # Store results
                self._update_history()
            
                # Log progress every hour
                if hour_count % 1 == 0:
                    hour_time = self.state.current_time.strftime("%Y-%m-%d %H:00")
                    weather_source_abbr = self._get_weather_source_abbr()
                
                    self.logger.info(
                        f"Hour {hour_count + 1}/{self.state.total_hours} ({hour_time}) [{weather_source_abbr}]: "
                        f"Load={self.state.load_power:.1f}kW, "
                        f"Solar={self.state.solar_generation:.1f}kW, "
                        f"Battery={self.state.battery_power:+.1f}kW ({self.state.battery_soc:.1f}%), "
                        f"Grid={self.state.grid_power:+.1f}kW"
                    )
            
                # Notify subscribers (UI updates)
                self._notify_subscribers()
            
                # Move to next hour
                self.state.current_time += timedelta(hours=1)
                self.state.current_hour = self.state.current_time.hour
                hour_count += 1
            
                # FIX: Add realistic timing based on simulation speed
                if self.state.simulation_speed > 0:
                    # Calculate delay based on simulation speed
                    # At 1.0x speed: 1 real second = 1 simulation hour
                    # At 60x speed: 1 real second = 60 simulation hours
                    delay_seconds = 1.0 / self.state.simulation_speed
                    time.sleep(delay_seconds)
                else:
                    # If speed is 0 or negative, use minimal delay
                    time.sleep(0.05)
            
            except Exception as e:
                self.logger.error(f"Error in simulation loop at hour {hour_count}: {e}", exc_info=True)
                time.sleep(1.0)
    
        # Simulation complete
        elapsed_time = time.time() - start_time
        if hour_count >= self.state.total_hours:
            self.logger.info(f"✅ Simulation COMPLETED: {hour_count} hours in {elapsed_time:.1f} seconds")
        else:
            self.logger.info(f"⏹️ Simulation INTERRUPTED: {hour_count} hours completed")
    
        self.stop_simulation()
    
    def _get_weather_source_abbr(self):
        """Get abbreviated weather source for logging"""
        source = self.state.weather_data_source
        if "api" in source:
            return "API"
        elif "cache" in source:
            return "CACHE"
        elif "simulated" in source:
            return "SIM"
        else:
            return "???"
    
    def _run_hourly_simulation_step(self):
        """Run simulation for one hour"""
        timestamp = pd.Timestamp(self.state.current_time)
        hour = timestamp.hour
        
        try:
            # 1. GET WEATHER DATA
            weather = self._get_weather_for_hour(timestamp)
            self.state.temperature = weather['temperature']
            self.state.humidity = weather['humidity']
            self.state.wind_speed = weather['wind_speed']
            self.state.solar_irradiance = weather['solar_irradiance']
            self.state.is_daytime = weather['is_daytime']
            self.state.cloud_cover = weather['cloud_cover']
            
            # Track weather source for this hour
            weather_source = weather.get('source', 'unknown')
            
            # 2. CALCULATE SOLAR GENERATION
            solar_gen = self.components['solar'].calculate_generation(timestamp, weather)
            self.state.solar_generation = solar_gen
            
            # 3. CALCULATE HOUSE LOADS
            total_load = 0.0
            active_appliances = 0
            total_appliance_power = 0.0
            ev_charging_power = 0.0
            hvac_power = 0.0
            
            for house in self.houses:
                grid_config = self.components['grid']
                load = house.calculate_load(
                    timestamp, 
                    weather['temperature'],
                    grid_config=grid_config
                )
                total_load += load
                
                house_summary = house.get_house_summary()
                active_appliances += len([a for a in house.appliances if a.probability > 0.5])
                total_appliance_power += house_summary.get('current_load', 0) * 0.6
                if house_summary.get('has_ev', False):
                    ev_charging_power += house_summary.get('ev_charging_power', 0) * 0.7
                if house_summary.get('has_hvac', False):
                    hvac_power += abs(weather['temperature'] - 22) * 0.5
            
            self.state.load_power = total_load
            self.state.active_appliances = active_appliances
            self.state.total_appliance_power = total_appliance_power
            self.state.ev_charging_power = ev_charging_power
            self.state.hvac_power = hvac_power
            
            # 4. APPLY ENERGY FLOW LOGIC
            energy_results = self._apply_energy_flow_logic(
                solar_generation=self.state.solar_generation,
                load_demand=total_load,
                weather_temp=weather['temperature']
            )
            
            # 5. UPDATE STATE WITH CALCULATED RESULTS
            self.state.battery_power = energy_results['battery_power']
            self.state.battery_charging = energy_results['battery_charging']
            self.state.grid_power = energy_results['grid_power']
            self.state.solar_to_load = energy_results['solar_to_load']
            self.state.solar_to_battery = energy_results['solar_to_battery']
            self.state.solar_to_grid = energy_results['solar_to_grid']
            self.state.battery_to_load = energy_results['battery_to_load']
            self.state.grid_to_load = energy_results['grid_to_load']
            self.state.battery_charging_power = energy_results['battery_charging_power']
            self.state.battery_capacity_charged_kwh = energy_results['battery_capacity_charged_kwh']
            self.state.net_energy_balance = energy_results['net_energy_balance']
            
            # 6. GET BATTERY STATE
            self.state.battery_soc = self.components['battery'].get_state_of_charge()
            
            # 7. CALCULATE GRID UTILIZATION
            if self.state.grid_capacity > 0:
                grid_import = max(0, self.state.grid_power)
                self.state.grid_utilization = min(1.0, grid_import / self.state.grid_capacity)
            
            self.state.last_update = datetime.now()
            
            # Log weather usage with debugger
            if self.debugger:
                weather_data_for_log = {
                    'temperature': self.state.temperature,
                    'humidity': self.state.humidity,
                    'wind_speed': self.state.wind_speed,
                    'solar_irradiance': self.state.solar_irradiance,
                    'cloud_cover': self.state.cloud_cover
                }
                self.debugger.log_weather_usage(
                    timestamp, 
                    weather_data_for_log, 
                    self.state.current_hour, 
                    weather_source
                )
            
        except Exception as e:
            self.logger.error(f"Error in hourly simulation step at {timestamp}: {e}", exc_info=True)
            raise
    
    def _get_weather_for_hour(self, timestamp: pd.Timestamp) -> Dict:
        """Get weather data for specific hour with source tracking"""
        hour_str = timestamp.strftime("%Y-%m-%d %H:00:00")
        simulation_hour = self.state.current_hour
        
        # Try to get from downloaded weather data first
        if self.weather_data is not None and not self.weather_data.empty:
            try:
                if isinstance(self.weather_data, pd.DataFrame):
                    # Try exact match
                    exact_match = self.weather_data[self.weather_data['timestamp'] == timestamp]
                    if not exact_match.empty:
                        row = exact_match.iloc[0]
                        source = "api_downloaded"
                    else:
                        # Find nearest within 1 hour
                        time_diff = abs(self.weather_data['timestamp'] - timestamp)
                        if time_diff.min() < pd.Timedelta('1 hour'):
                            idx = time_diff.idxmin()
                            row = self.weather_data.iloc[idx]
                            source = "api_nearest"
                        else:
                            raise ValueError(f"No weather data within 1 hour of {hour_str}")
                else:
                    raise ValueError("Weather data is not in DataFrame format")
                
                weather_dict = {
                    'temperature': float(row.get('temperature', 20.0)),
                    'humidity': float(row.get('humidity', 60.0)),
                    'wind_speed': float(row.get('wind_speed', 1.0)),
                    'cloud_cover': float(row.get('cloud_cover', 0.3)),
                    'solar_irradiance': float(row.get('solar_irradiance', 0.0)),
                    'is_daytime': bool(row.get('is_daytime', 6 <= timestamp.hour < 20)),
                    'source': source
                }
                
                # Debug log for API data
                if self.debugger and simulation_hour % 12 == 0:
                    self.debugger.logger.debug(
                        f"Weather API data used at hour {simulation_hour}: "
                        f"Temp={weather_dict['temperature']}°C, "
                        f"Source={source}"
                    )
                
                return weather_dict
                
            except Exception as e:
                self.logger.debug(f"Could not find API weather data for {hour_str}: {e}. Using simulated.")
                # Fall through to simulated weather
        
        # Fallback: Generate simulated weather
        weather_dict = self._generate_simulated_weather_for_hour(timestamp)
        weather_dict['source'] = 'simulated'
        
        # Debug log for simulated data
        if self.debugger and simulation_hour % 12 == 0:
            self.debugger.logger.debug(
                f"Weather SIMULATED data used at hour {simulation_hour}: "
                f"Temp={weather_dict['temperature']}°C"
            )
        
        return weather_dict
    
    def _generate_simulated_weather_for_hour(self, timestamp: pd.Timestamp) -> Dict:
        """Generate simulated weather for a specific hour"""
        hour = timestamp.hour
        month = timestamp.month
        is_daytime = 6 <= hour < 20
        
        # Seasonal base temperature
        if month in [12, 1, 2]:
            base_temp = 2.0
        elif month in [3, 4, 5]:
            base_temp = 15.0
        elif month in [6, 7, 8]:
            base_temp = 25.0
        else:
            base_temp = 12.0
        
        daily_temp_variation = 8 * np.sin(2 * np.pi * (hour - 6) / 24)
        temperature = base_temp + daily_temp_variation
        
        humidity = 70 - (temperature - 20) * 2
        humidity = max(30, min(90, humidity))
        
        wind_speed = 2.0 + (1.0 if is_daytime else 0.5) * np.sin(2 * np.pi * hour / 24)
        
        cloud_cover = 0.3 + 0.2 * np.sin(2 * np.pi * hour / 12)
        cloud_cover = max(0.1, min(0.8, cloud_cover))
        
        if is_daytime:
            solar_angle = 1.0 - abs(hour - 12) / 6
            solar_angle = max(0, solar_angle)
            solar_irradiance = 1000 * solar_angle * (1 - cloud_cover * 0.7)
        else:
            solar_irradiance = 0.0
        
        return {
            'temperature': temperature,
            'humidity': humidity,
            'wind_speed': wind_speed,
            'cloud_cover': cloud_cover,
            'solar_irradiance': solar_irradiance,
            'is_daytime': is_daytime
        }
    
    def _apply_energy_flow_logic(self, solar_generation: float, load_demand: float, 
                                weather_temp: float = 20.0) -> Dict:
        """Apply energy flow logic: Solar > Battery > Grid"""
        battery = self.components['battery']
        
        energy_flow = {
            'solar_to_load': 0.0,
            'solar_to_battery': 0.0,
            'solar_to_grid': 0.0,
            'battery_to_load': 0.0,
            'grid_to_load': 0.0,
            'battery_power': 0.0,
            'battery_charging': False,
            'grid_power': 0.0,
            'battery_charging_power': 0.0,
            'battery_capacity_charged_kwh': 0.0,
            'net_energy_balance': solar_generation - load_demand
        }
        
        # CASE 1: Solar generation available
        if solar_generation > 0:
            solar_for_load = min(solar_generation, load_demand)
            energy_flow['solar_to_load'] = solar_for_load
            
            remaining_solar = solar_generation - solar_for_load
            remaining_load = load_demand - solar_for_load
            
            # Charge battery with remaining solar
            if remaining_solar > 0:
                max_chargeable = battery.get_max_chargeable_energy()
                if max_chargeable > 0:
                    max_charge_power = min(
                        battery.state.max_charge_rate_kw,
                        remaining_solar,
                        max_chargeable
                    )
                    
                    if max_charge_power > 0:
                        charge_result = battery.charge_from_solar(
                            solar_power_kw=max_charge_power,
                            duration_hours=1.0,
                            ambient_temp=weather_temp
                        )
                        
                        if charge_result['success']:
                            energy_flow['solar_to_battery'] = charge_result['actual_power_kw']
                            energy_flow['battery_charging_power'] = charge_result['actual_power_kw']
                            energy_flow['battery_power'] = charge_result['actual_power_kw']
                            energy_flow['battery_capacity_charged_kwh'] = charge_result['energy_added_kwh']
                            energy_flow['battery_charging'] = True
                            remaining_solar -= energy_flow['solar_to_battery']
            
            # Export excess solar to grid
            if remaining_solar > 0:
                energy_flow['solar_to_grid'] = remaining_solar
                energy_flow['grid_power'] = -remaining_solar
            
            # If load still not met, use battery
            if remaining_load > 0:
                available_energy = battery.get_available_energy()
                if available_energy > 0:
                    max_discharge_power = min(
                        battery.state.max_discharge_rate_kw,
                        remaining_load,
                        available_energy
                    )
                    
                    if max_discharge_power > 0:
                        discharge_result = battery.discharge_to_load(
                            load_demand_kw=max_discharge_power,
                            duration_hours=1.0,
                            ambient_temp=weather_temp
                        )
                        
                        if discharge_result['success']:
                            energy_flow['battery_to_load'] = discharge_result['actual_power_kw']
                            energy_flow['battery_power'] = -discharge_result['actual_power_kw']
                            energy_flow['battery_charging'] = False
                            remaining_load -= energy_flow['battery_to_load']
                
                # Finally, use grid for remaining load
                if remaining_load > 0:
                    energy_flow['grid_to_load'] = remaining_load
                    energy_flow['grid_power'] = energy_flow['grid_power'] + remaining_load
        
        # CASE 2: No solar (nighttime or cloudy)
        else:
            remaining_load = load_demand
            
            # Try battery first
            available_energy = battery.get_available_energy()
            if available_energy > 0:
                max_discharge_power = min(
                    battery.state.max_discharge_rate_kw,
                    remaining_load,
                    available_energy
                )
                
                if max_discharge_power > 0:
                    discharge_result = battery.discharge_to_load(
                        load_demand_kw=max_discharge_power,
                        duration_hours=1.0,
                        ambient_temp=weather_temp
                    )
                    
                    if discharge_result['success']:
                        energy_flow['battery_to_load'] = discharge_result['actual_power_kw']
                        energy_flow['battery_power'] = -discharge_result['actual_power_kw']
                        energy_flow['battery_charging'] = False
                        remaining_load -= energy_flow['battery_to_load']
            
            # Remaining load goes to grid
            if remaining_load > 0:
                energy_flow['grid_to_load'] = remaining_load
                energy_flow['grid_power'] = remaining_load
        
        return energy_flow
    
    def _update_history(self):
        """Store current state in history"""
        self.history["timestamps"].append(self.state.current_time)
        self.history["battery_soc"].append(self.state.battery_soc)
        self.history["battery_power"].append(self.state.battery_power)
        self.history["battery_capacity_charged_kwh"].append(self.state.battery_capacity_charged_kwh)
        self.history["solar_irradiance"].append(self.state.solar_irradiance)
        self.history["solar_generation"].append(self.state.solar_generation)
        self.history["grid_power"].append(self.state.grid_power)
        self.history["load_power"].append(self.state.load_power)
        self.history["grid_utilization"].append(self.state.grid_utilization)
        self.history["solar_to_load"].append(self.state.solar_to_load)
        self.history["solar_to_battery"].append(self.state.solar_to_battery)
        self.history["solar_to_grid"].append(self.state.solar_to_grid)
        self.history["battery_to_load"].append(self.state.battery_to_load)
        self.history["grid_to_load"].append(self.state.grid_to_load)
        self.history["battery_charging_power"].append(self.state.battery_charging_power)
        self.history["net_energy_balance"].append(self.state.net_energy_balance)
        self.history["temperature"].append(self.state.temperature)
        self.history["humidity"].append(self.state.humidity)
        self.history["wind_speed"].append(self.state.wind_speed)
        self.history["is_daytime"].append(self.state.is_daytime)
        self.history["cloud_cover"].append(self.state.cloud_cover)
        self.history["active_appliances"].append(self.state.active_appliances)
        self.history["total_appliance_power"].append(self.state.total_appliance_power)
        self.history["ev_charging_power"].append(self.state.ev_charging_power)
        self.history["hvac_power"].append(self.state.hvac_power)
        self.history["hour_of_day"].append(self.state.current_hour)
        self.history["weather_source"].append(self.state.weather_data_source)
    
    def _clear_history(self):
        """Clear simulation history"""
        for key in self.history:
            self.history[key] = []
        
        self.results = {
            'total_hours_simulated': 0,
            'total_energy_consumed_kwh': 0.0,
            'total_solar_generated_kwh': 0.0,
            'total_grid_import_kwh': 0.0,
            'total_grid_export_kwh': 0.0,
            'total_battery_charged_kwh': 0.0,
            'total_battery_discharged_kwh': 0.0,
            'battery_cycles': 0.0,
            'solar_self_consumption_rate': 0.0,
            'grid_dependency_rate': 0.0,
            'peak_load_kw': 0.0,
            'avg_load_kw': 0.0,
            'total_appliance_energy_kwh': 0.0,
            'total_ev_charging_kwh': 0.0,
            'total_hvac_energy_kwh': 0.0,
            'weather_data_source': 'unknown',
            'weather_records_used': 0
        }
    
    def _calculate_final_statistics(self):
        """Calculate final statistics from simulation results"""
        if len(self.history["timestamps"]) == 0:
            return
        
        total_hours = len(self.history["timestamps"])
        self.results['total_hours_simulated'] = total_hours
        
        # Energy calculations
        self.results['total_energy_consumed_kwh'] = sum(self.history["load_power"])
        self.results['total_solar_generated_kwh'] = sum(self.history["solar_generation"])
        
        # Grid import/export
        grid_import = sum([max(0, p) for p in self.history["grid_power"]])
        grid_export = sum([max(0, -p) for p in self.history["grid_power"]])
        self.results['total_grid_import_kwh'] = grid_import
        self.results['total_grid_export_kwh'] = grid_export
        
        # Battery statistics
        self.results['total_battery_charged_kwh'] = sum([max(0, p) for p in self.history["battery_power"]])
        self.results['total_battery_discharged_kwh'] = sum([max(0, -p) for p in self.history["battery_power"]])
        
        if self.components['battery']:
            self.results['battery_cycles'] = self.components['battery'].state.cycles
        
        # Solar self-consumption
        solar_self_consumed = sum(self.history["solar_to_load"]) + sum(self.history["solar_to_battery"])
        if self.results['total_solar_generated_kwh'] > 0:
            self.results['solar_self_consumption_rate'] = (
                solar_self_consumed / self.results['total_solar_generated_kwh'] * 100
            )
        
        # Grid dependency
        if self.results['total_energy_consumed_kwh'] > 0:
            self.results['grid_dependency_rate'] = (
                grid_import / self.results['total_energy_consumed_kwh'] * 100
            )
        
        # Load statistics
        if self.history["load_power"]:
            self.results['peak_load_kw'] = max(self.history["load_power"])
            self.results['avg_load_kw'] = np.mean(self.history["load_power"])
        
        # Appliance statistics
        self.results['total_appliance_energy_kwh'] = sum(self.history["total_appliance_power"])
        self.results['total_ev_charging_kwh'] = sum(self.history["ev_charging_power"])
        self.results['total_hvac_energy_kwh'] = sum(self.history["hvac_power"])
        
        # Weather statistics
        self.results['weather_data_source'] = self.state.weather_data_source
        if self.weather_data is not None:
            self.results['weather_records_used'] = len(self.weather_data)
        else:
            self.results['weather_records_used'] = 0
        
        # Log results
        self.logger.info("=" * 60)
        self.logger.info("📊 SIMULATION RESULTS")
        self.logger.info("=" * 60)
        self.logger.info(f"Total hours simulated: {self.results['total_hours_simulated']}")
        self.logger.info(f"Total energy consumed: {self.results['total_energy_consumed_kwh']:.1f} kWh")
        self.logger.info(f"Total solar generated: {self.results['total_solar_generated_kwh']:.1f} kWh")
        self.logger.info(f"Grid import: {self.results['total_grid_import_kwh']:.1f} kWh")
        self.logger.info(f"Grid export: {self.results['total_grid_export_kwh']:.1f} kWh")
        self.logger.info(f"Grid dependency: {self.results['grid_dependency_rate']:.1f}%")
        self.logger.info(f"Solar self-consumption: {self.results['solar_self_consumption_rate']:.1f}%")
        self.logger.info(f"Battery charged: {self.results['total_battery_charged_kwh']:.1f} kWh")
        self.logger.info(f"Battery discharged: {self.results['total_battery_discharged_kwh']:.1f} kWh")
        self.logger.info(f"Peak load: {self.results['peak_load_kw']:.1f} kW")
        self.logger.info(f"Average load: {self.results['avg_load_kw']:.1f} kW")
        self.logger.info(f"Weather data source: {self.results['weather_data_source']}")
        self.logger.info(f"Weather records used: {self.results['weather_records_used']}")
        self.logger.info("=" * 60)
    
    def subscribe(self, callback):
        """Subscribe to simulation updates"""
        if callback not in self.subscribers:
            self.subscribers.append(callback)
    
    def unsubscribe(self, callback):
        """Unsubscribe from simulation updates"""
        if callback in self.subscribers:
            self.subscribers.remove(callback)
    
    def _notify_subscribers(self):
        """Notify all subscribers of state update"""
        state_copy = self.get_current_state()
        
        for callback in self.subscribers:
            try:
                callback(state_copy)
            except Exception as e:
                self.logger.error(f"Error notifying subscriber: {e}")
    
    def get_current_state(self) -> Dict:
        """Get current simulation state"""
        return {
            'timestamp': self.state.current_time,
            'is_running': self.state.is_running,
            'is_paused': self.state.is_paused,
            'simulation_speed': self.state.simulation_speed,
            'time_range': self.state.time_range,
            'current_hour': self.state.current_hour,
            'total_hours': self.state.total_hours,
            'progress_percent': self.state.progress_percent,
            
            # Battery
            'battery_charging': self.state.battery_charging,
            'battery_soc': self.state.battery_soc,
            'battery_power': self.state.battery_power,
            'battery_capacity_charged_kwh': self.state.battery_capacity_charged_kwh,
            'battery_charging_power': self.state.battery_charging_power,
            
            # Solar
            'solar_irradiance': self.state.solar_irradiance,
            'solar_generation': self.state.solar_generation,
            
            # Grid
            'grid_power': self.state.grid_power,
            'load_power': self.state.load_power,
            'grid_utilization': self.state.grid_utilization,
            
            # Energy flow
            'solar_to_load': self.state.solar_to_load,
            'solar_to_battery': self.state.solar_to_battery,
            'solar_to_grid': self.state.solar_to_grid,
            'battery_to_load': self.state.battery_to_load,
            'grid_to_load': self.state.grid_to_load,
            'net_energy_balance': self.state.net_energy_balance,
            
            # Weather
            'temperature': self.state.temperature,
            'humidity': self.state.humidity,
            'wind_speed': self.state.wind_speed,
            'is_daytime': self.state.is_daytime,
            'cloud_cover': self.state.cloud_cover,
            
            # House statistics
            'active_appliances': self.state.active_appliances,
            'total_appliance_power': self.state.total_appliance_power,
            'ev_charging_power': self.state.ev_charging_power,
            'hvac_power': self.state.hvac_power,
            
            # System
            'house_count': self.state.house_count,
            'grid_capacity': self.state.grid_capacity,
            
            # Weather data status
            'weather_data_source': self.state.weather_data_source,
            'weather_records_available': self.state.weather_records_available
        }
    
    def get_history_dataframe(self) -> pd.DataFrame:
        """Get simulation history as DataFrame"""
        return pd.DataFrame({
            'timestamp': self.history["timestamps"],
            'battery_soc': self.history["battery_soc"],
            'battery_power': self.history["battery_power"],
            'battery_capacity_charged_kwh': self.history["battery_capacity_charged_kwh"],
            'solar_irradiance': self.history["solar_irradiance"],
            'solar_generation': self.history["solar_generation"],
            'grid_power': self.history["grid_power"],
            'load_power': self.history["load_power"],
            'grid_utilization': self.history["grid_utilization"],
            'solar_to_load': self.history["solar_to_load"],
            'solar_to_battery': self.history["solar_to_battery"],
            'solar_to_grid': self.history["solar_to_grid"],
            'battery_to_load': self.history["battery_to_load"],
            'grid_to_load': self.history["grid_to_load"],
            'battery_charging_power': self.history["battery_charging_power"],
            'net_energy_balance': self.history["net_energy_balance"],
            'temperature': self.history["temperature"],
            'humidity': self.history["humidity"],
            'wind_speed': self.history["wind_speed"],
            'is_daytime': self.history["is_daytime"],
            'cloud_cover': self.history["cloud_cover"],
            'active_appliances': self.history["active_appliances"],
            'total_appliance_power': self.history["total_appliance_power"],
            'ev_charging_power': self.history["ev_charging_power"],
            'hvac_power': self.history["hvac_power"],
            'hour_of_day': self.history["hour_of_day"],
            'weather_source': self.history["weather_source"]
        })
    
    def get_component_status(self) -> Dict:
        """Get status of all components"""
        status = {}
        
        for name, component in self.components.items():
            try:
                if hasattr(component, 'get_status'):
                    status[name] = component.get_status()
                elif name == 'grid':
                    status[name] = self.components['grid']
                else:
                    status[name] = {'status': 'active', 'type': type(component).__name__}
            except Exception as e:
                status[name] = {'status': 'error', 'error': str(e)}
        
        # Battery detailed status
        if 'battery' in self.components:
            battery = self.components['battery']
            status['battery_details'] = {
                'capacity_kwh': battery.state.capacity_kwh,
                'current_soc': battery.state.soc,
                'charge_efficiency': battery.state.charge_efficiency,
                'discharge_efficiency': battery.state.discharge_efficiency,
                'max_charge_rate_kw': battery.state.max_charge_rate_kw,
                'max_discharge_rate_kw': battery.state.max_discharge_rate_kw,
                'cycles': battery.state.cycles,
                'degradation_factor': battery.state.degradation_factor,
                'temperature': battery.state.temperature
            }
        
        status['houses'] = {
            'count': len(self.houses),
            'status': 'active',
            'total_load': self.state.load_power if self.state.load_power else 0.0,
            'active_appliances': self.state.active_appliances
        }
        
        # Weather status
        status['weather'] = {
            'data_source': self.state.weather_data_source,
            'records_available': self.state.weather_records_available,
            'has_data': self.weather_data is not None and not self.weather_data.empty,
            'current_temperature': self.state.temperature,
            'current_solar_irradiance': self.state.solar_irradiance
        }
        
        return status
    
    def get_simulation_summary(self) -> Dict:
        """Get comprehensive simulation summary"""
        return {
            'state': self.get_current_state(),
            'results': self.results,
            'components': self.get_component_status(),
            'history_summary': {
                'total_records': len(self.history["timestamps"]),
                'start_time': self.history["timestamps"][0] if self.history["timestamps"] else None,
                'end_time': self.history["timestamps"][-1] if self.history["timestamps"] else None,
                'duration_hours': self.results['total_hours_simulated']
            }
        }
    
    def save_simulation_results(self, filepath: str = "data/simulation/results.json"):
        """Save simulation results to JSON file"""
        try:
            Path(filepath).parent.mkdir(parents=True, exist_ok=True)
            
            results = {
                'summary': self.get_simulation_summary(),
                'history': self.get_history_dataframe().to_dict('records'),
                'timestamp': datetime.now().isoformat(),
                'simulation_version': '1.0.0'
            }
            
            with open(filepath, 'w') as f:
                json.dump(results, f, indent=2, default=str)
            
            self.logger.info(f"Simulation results saved to {filepath}")
            
            # Also save CSV version
            csv_file = filepath.replace('.json', '.csv')
            df = self.get_history_dataframe()
            df.to_csv(csv_file, index=False)
            self.logger.info(f"CSV results saved to {csv_file}")
            
            return True
        except Exception as e:
            self.logger.error(f"Failed to save simulation results: {e}")
            return False
    
    def get_progress(self) -> Dict:
        """Get simulation progress information"""
        return {
            'current_hour': self.state.current_hour,
            'total_hours': self.state.total_hours,
            'progress_percent': self.state.progress_percent,
            'current_time': self.state.current_time,
            'estimated_time_remaining': self._estimate_time_remaining(),
            'is_running': self.state.is_running,
            'is_paused': self.state.is_paused,
            'weather_data_source': self.state.weather_data_source,
            'weather_records_available': self.state.weather_records_available
        }
    
    def _estimate_time_remaining(self) -> float:
        """Estimate time remaining in seconds"""
        if not self.state.is_running or self.state.total_hours == 0:
            return 0
        
        hours_remaining = self.state.total_hours - self.state.current_hour
        return hours_remaining * 0.05
    
    def get_time_manager(self):
        """Get the time selection manager instance"""
        return self.time_manager


# Singleton instance
_simulation_instance = None

def get_simulation() -> SmartGridSimulation:
    """Get singleton instance of SmartGridSimulation"""
    global _simulation_instance
    if _simulation_instance is None:
        _simulation_instance = SmartGridSimulation()
    return _simulation_instance


# Standalone execution
if __name__ == "__main__":
    print("=" * 60)
    print("SMART GRID SIMULATION - STANDALONE EXECUTION")
    print("=" * 60)
    
    # Create simulation instance
    sim = SmartGridSimulation()
    
    # Start simulation with time from TimeSelectionManager
    print("\nStarting simulation...")
    sim.start_simulation(speed=100.0)
    
    # Monitor progress
    try:
        while sim.state.is_running:
            progress = sim.get_progress()
            print(f"\rProgress: {progress['progress_percent']:.1f}% "
                  f"({progress['current_hour']}/{progress['total_hours']} hours) "
                  f"Time: {progress['current_time'].strftime('%Y-%m-%d %H:%M')} "
                  f"Weather: {progress['weather_data_source']}", end="")
            time.sleep(0.1)
    except KeyboardInterrupt:
        print("\n\nSimulation interrupted by user")
        sim.stop_simulation()
    
    # Wait for completion
    if sim.simulation_thread:
        sim.simulation_thread.join()
    
    # Save results
    print("\n\nSaving results...")
    sim.save_simulation_results()
    
    # Display final statistics
    print("\n" + "=" * 60)
    print("FINAL STATISTICS")
    print("=" * 60)
    for key, value in sim.results.items():
        if isinstance(value, float):
            print(f"{key}: {value:.2f}")
        else:
            print(f"{key}: {value}")
    
    print("\nSimulation complete!")