import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Any
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

from .house import House
from .solar import SolarPanelSystem
from .battery import BatterySystem as Battery
from .weather import WeatherSimulator
from ..utils.config_loader import ConfigLoader
from ..models.grid_csv import get_grid_csv_model


class MicrogridSimulator:
    def __init__(self, config_path: str = "config/config.yaml"):
        self.config_loader = ConfigLoader(config_path)
        self.config = self.config_loader.config
        
        # Load grid configuration from CSV model
        self.grid_model = get_grid_csv_model()
        self.grid_config = self.grid_model.get_full_config_for_ui()
        
        # Initialize components
        self.houses: List[House] = []
        self.solar_systems: List[SolarPanelSystem] = []
        self.batteries: List[Battery] = []
        self.community_battery: Optional[Battery] = None
        
        # Time tracking
        self.current_time = None
        self.time_index = None
        
        # Results storage
        self.results = {
            'timestamp': [],
            'total_load': [],
            'total_generation': [],
            'net_load': [],
            'grid_import': [],
            'grid_export': [],
            'battery_soc': [],
            'battery_power': [],
            'electricity_price': [],
            'grid_capacity_utilization': [],
            'grid_stability_margin': []
        }
        
    def initialize(self):
        """Initialize the microgrid with houses and components using CSV model data"""
        config = self.config
        
        # Create houses
        for i in range(config['simulation']['num_houses']):
            # Pass grid config to house for pricing awareness
            house_config = config['houses'].copy()
            house_config.update({
                'grid_config': self.grid_config
            })
            house = House(house_id=i, config=house_config)
            self.houses.append(house)
            
            # Add solar to some houses (based on penetration rate)
            solar_penetration = config['renewables']['solar'].get('penetration_rate', 0.5)
            if np.random.random() < solar_penetration:
                solar_cap = np.random.uniform(*config['renewables']['solar']['capacity_per_house_kw'])
                solar = SolarPanelSystem(
                    capacity_kw=solar_cap,
                    tilt=config['renewables']['solar']['tilt_angle'],
                    azimuth=config['renewables']['solar']['azimuth']
                )
                self.solar_systems.append(solar)
        
        # Add community battery
        battery_config = config['storage']
        self.community_battery = Battery(
            capacity_kwh=np.random.uniform(*battery_config['battery_capacity_kwh']),
            charge_efficiency=battery_config['charge_efficiency'],
            discharge_efficiency=battery_config['discharge_efficiency'],
            max_charge_rate_kw=battery_config['max_charge_rate_kw'],
            max_discharge_rate_kw=battery_config['max_discharge_rate_kw']
        )
        
        # Initialize weather simulator
        self.weather_sim = WeatherSimulator()
        
        print(f"Microgrid initialized with {len(self.houses)} houses")
        print(f"Solar systems: {len(self.solar_systems)}")
        print(f"Community battery: {self.community_battery.state.capacity_kwh} kWh")
        print(f"Grid capacity: {self.grid_config['grid_capacity_kw']} kW")
        print(f"Grid standard: {self.grid_config['grid_standard']}")
    
    def run_timestep(self, timestamp: pd.Timestamp):
        """Run simulation for one timestep"""
        self.current_time = timestamp
        
        # Get weather for this timestep
        weather = self.weather_sim.get_weather(timestamp)
        
        # Calculate house loads
        house_loads = []
        solar_generation = 0
        
        for i, house in enumerate(self.houses):
            # Calculate house load with grid-aware pricing
            load = house.calculate_load(
                timestamp, 
                weather['temperature'],
                grid_config=self.grid_config
            )
            house_loads.append(load)
            
            # Add solar generation if house has solar
            if i < len(self.solar_systems):
                solar_gen = self.solar_systems[i].calculate_generation(timestamp, weather)
                house.set_generation(solar_gen)
                solar_generation += solar_gen
        
        total_load = sum(house_loads)
        total_generation = solar_generation
        net_load = total_load - total_generation
        
        # Battery operation with grid-aware logic
        battery_power = 0
        grid_capacity = self.grid_config['grid_capacity_kw']
        
        if self.community_battery:
            # Grid-aware battery operation
            hour = timestamp.hour
            weekday = timestamp.weekday()
            
            # Get current electricity price
            current_price = self._calculate_electricity_price(timestamp)
            
            # Smart battery logic based on pricing and grid conditions
            if net_load < 0:  # Excess generation
                # Charge battery with excess if price is favorable
                if current_price < self.grid_config['peak_price'] * 0.7:  # 70% of peak price
                    battery_power = min(-net_load, 
                                      self.community_battery.state.max_charge_rate_kw)
                    battery_power = self.community_battery.charge(battery_power, 1/4)
                else:
                    # Export to grid if price is high
                    battery_power = 0
            else:  # Load exceeds generation
                # Check if it's peak time or grid is stressed
                is_peak_hours = (self.grid_config['peak_hours_start'] <= hour <= 
                               self.grid_config['peak_hours_end'])
                
                # Calculate grid stress level
                grid_stress = total_load / grid_capacity if grid_capacity > 0 else 0
                
                if (is_peak_hours or grid_stress > 0.8 or 
                    current_price > self.grid_config['peak_price'] * 0.9):
                    # Discharge to reduce grid import during stress
                    battery_power = -min(net_load, 
                                       self.community_battery.state.max_discharge_rate_kw)
                    battery_power = -self.community_battery.discharge(-battery_power, 1/4)
        
        # Grid interaction with capacity constraints
        grid_interaction = net_load + battery_power
        
        # Apply grid capacity limits
        if grid_interaction > 0:  # Import from grid
            grid_interaction = min(grid_interaction, grid_capacity)
        else:  # Export to grid
            # Check anti-islanding if enabled
            if self.grid_config.get('anti_islanding', True):
                # Limit export based on grid codes
                grid_interaction = max(grid_interaction, -grid_capacity * 0.5)  # Max 50% export
        
        # Calculate grid metrics
        grid_utilization = abs(grid_interaction) / grid_capacity if grid_capacity > 0 else 0
        grid_stability_margin = max(0, 1 - grid_utilization - 
                                  self.grid_config.get('voltage_stability_margin', 10) / 100)
        
        # Time-of-use pricing
        price = self._calculate_electricity_price(timestamp)
        
        # Store results
        self.results['timestamp'].append(timestamp)
        self.results['total_load'].append(total_load)
        self.results['total_generation'].append(total_generation)
        self.results['net_load'].append(net_load)
        self.results['grid_import'].append(max(0, grid_interaction))
        self.results['grid_export'].append(max(0, -grid_interaction))
        self.results['battery_soc'].append(self.community_battery.state.soc 
                                          if self.community_battery else 0)
        self.results['battery_power'].append(battery_power)
        self.results['electricity_price'].append(price)
        self.results['grid_capacity_utilization'].append(grid_utilization)
        self.results['grid_stability_margin'].append(grid_stability_margin)
        
        return {
            'timestamp': timestamp,
            'total_load': total_load,
            'total_generation': total_generation,
            'net_load': net_load,
            'battery_power': battery_power,
            'grid_import': max(0, grid_interaction),
            'grid_export': max(0, -grid_interaction),
            'grid_utilization': grid_utilization,
            'grid_stability': grid_stability_margin,
            'price': price
        }
    
    def run_simulation(self, days: int = 30):
        """Run simulation for specified number of days"""
        # Create time index (15-minute intervals)
        start_date = pd.Timestamp('2024-01-01 00:00:00')
        freq = f"{self.config['simulation']['timestep_minutes']}T"
        self.time_index = pd.date_range(
            start=start_date, 
            periods=days*24*60//self.config['simulation']['timestep_minutes'],
            freq=freq
        )
        
        print(f"Running simulation for {days} days...")
        print(f"Grid Configuration:")
        print(f"  Capacity: {self.grid_config['grid_capacity_kw']} kW")
        print(f"  Peak Price: ${self.grid_config['peak_price']}/kWh")
        print(f"  Off-Peak Price: ${self.grid_config['offpeak_price']}/kWh")
        print(f"  Peak Hours: {self.grid_config['peak_hours_start']}-{self.grid_config['peak_hours_end']}")
        
        results = []
        for i, timestamp in enumerate(self.time_index):
            if i % 96 == 0:  # Print progress every day
                print(f"Day {i//96 + 1}/{days}")
            
            result = self.run_timestep(timestamp)
            results.append(result)
        
        print("Simulation complete!")
        return results
    
    def _calculate_electricity_price(self, timestamp: pd.Timestamp) -> float:
        """Calculate time-of-use electricity price from grid config"""
        hour = timestamp.hour
        weekday = timestamp.weekday()
        
        # Check if TOU pricing is enabled
        if not self.grid_config.get('tou_pricing', True):
            return self.grid_config.get('offpeak_price', 0.15)
        
        # Weekend pricing
        if weekday >= 5:  # Saturday or Sunday
            return self.grid_config.get('offpeak_price', 0.15)
        
        # Weekday time-of-use
        peak_start = self.grid_config.get('peak_hours_start', 17)
        peak_end = self.grid_config.get('peak_hours_end', 21)
        
        if peak_start <= hour < peak_end:
            return self.grid_config.get('peak_price', 0.25)
        else:
            return self.grid_config.get('offpeak_price', 0.15)
    
    def get_results_df(self) -> pd.DataFrame:
        """Convert results to DataFrame"""
        return pd.DataFrame(self.results)
    
    def save_results(self, filepath: str = "data/simulation/results.csv"):
        """Save simulation results to CSV"""
        df = self.get_results_df()
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(filepath, index=False)
        print(f"Results saved to {filepath}")
    
    def plot_results(self):
        """Create summary plots of simulation results"""
        df = self.get_results_df()
        df.set_index('timestamp', inplace=True)
        
        fig, axes = plt.subplots(4, 2, figsize=(18, 16))
        
        # Plot 1: Load vs Generation
        ax = axes[0, 0]
        ax.plot(df.index, df['total_load'], label='Total Load', alpha=0.7, linewidth=1)
        ax.plot(df.index, df['total_generation'], label='Generation', alpha=0.7, linewidth=1)
        ax.fill_between(df.index, df['total_load'], df['total_generation'], 
                        where=df['total_load'] > df['total_generation'],
                        alpha=0.3, label='Grid Import', color='orange')
        ax.fill_between(df.index, df['total_load'], df['total_generation'],
                        where=df['total_load'] <= df['total_generation'],
                        alpha=0.3, label='Grid Export', color='green')
        ax.axhline(y=self.grid_config['grid_capacity_kw'], color='red', 
                  linestyle='--', alpha=0.5, label='Grid Capacity')
        ax.set_title('Load vs Generation')
        ax.set_ylabel('Power (kW)')
        ax.legend(loc='upper right')
        ax.grid(True, alpha=0.3)
        
        # Plot 2: Net Load with Battery
        ax = axes[0, 1]
        ax.plot(df.index, df['net_load'], label='Net Load', alpha=0.7, linewidth=1)
        ax.plot(df.index, df['battery_power'], label='Battery Power', alpha=0.7, linewidth=1)
        ax.axhline(y=0, color='black', linestyle='-', alpha=0.3)
        ax.set_title('Net Load and Battery Operation')
        ax.set_ylabel('Power (kW)')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        # Plot 3: Battery SOC
        ax = axes[1, 0]
        ax.plot(df.index, df['battery_soc'] * 100, color='purple', linewidth=1)
        ax.set_title('Battery State of Charge')
        ax.set_ylabel('SOC (%)')
        ax.set_ylim(0, 100)
        ax.grid(True, alpha=0.3)
        
        # Plot 4: Electricity Price
        ax = axes[1, 1]
        ax.plot(df.index, df['electricity_price'], color='red', linewidth=1)
        ax.set_title('Electricity Price')
        ax.set_ylabel('Price ($/kWh)')
        ax.grid(True, alpha=0.3)
        
        # Plot 5: Grid Import/Export
        ax = axes[2, 0]
        width = 0.8
        ax.bar(df.index, df['grid_import'], width, label='Import', alpha=0.7, color='orange')
        ax.bar(df.index, -df['grid_export'], width, label='Export', alpha=0.7, color='green')
        ax.axhline(y=0, color='black', linestyle='-', alpha=0.3)
        ax.axhline(y=self.grid_config['grid_capacity_kw'], color='red', 
                  linestyle='--', alpha=0.5, label='Grid Capacity')
        ax.set_title('Grid Import/Export')
        ax.set_ylabel('Power (kW)')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        # Plot 6: Grid Capacity Utilization
        ax = axes[2, 1]
        ax.plot(df.index, df['grid_capacity_utilization'] * 100, color='blue', linewidth=1)
        ax.axhline(y=80, color='orange', linestyle='--', alpha=0.5, label='Warning (80%)')
        ax.axhline(y=90, color='red', linestyle='--', alpha=0.5, label='Critical (90%)')
        ax.set_title('Grid Capacity Utilization')
        ax.set_ylabel('Utilization (%)')
        ax.set_ylim(0, 100)
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        # Plot 7: Grid Stability Margin
        ax = axes[3, 0]
        ax.plot(df.index, df['grid_stability_margin'] * 100, color='green', linewidth=1)
        ax.axhline(y=self.grid_config.get('voltage_stability_margin', 10), 
                  color='red', linestyle='--', alpha=0.5, 
                  label='Stability Threshold')
        ax.set_title('Grid Stability Margin')
        ax.set_ylabel('Margin (%)')
        ax.set_ylim(0, 50)
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        # Plot 8: Daily Patterns
        ax = axes[3, 1]
        df['hour'] = df.index.hour
        daily_load = df.groupby('hour')['total_load'].mean()
        daily_gen = df.groupby('hour')['total_generation'].mean()
        ax.plot(daily_load.index, daily_load.values, label='Average Load', linewidth=2)
        ax.plot(daily_gen.index, daily_gen.values, label='Average Generation', linewidth=2)
        
        # Shade peak hours
        peak_start = int(self.grid_config.get('peak_hours_start', 17))
        peak_end = int(self.grid_config.get('peak_hours_end', 21))
        ax.axvspan(peak_start, peak_end, alpha=0.2, color='red', label='Peak Hours')
        
        ax.set_title('Average Daily Patterns')
        ax.set_xlabel('Hour of Day')
        ax.set_ylabel('Average Power (kW)')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.show()
        
        return fig

    def _initialize_weather(self):
        """Initialize weather simulator with seasonal variations"""
        from .weather import WeatherSimulator
        self.weather_sim = WeatherSimulator()
        
        # Pre-generate weather for entire simulation period for consistency
        if self.time_index is not None:
            weather_data = []
            for timestamp in self.time_index:
                weather = self.weather_sim.get_weather(timestamp)
                weather['timestamp'] = timestamp
                weather_data.append(weather)
            
            self.weather_series = pd.DataFrame(weather_data).set_index('timestamp')
        else:
            self.weather_series = None
    
    def get_grid_statistics(self) -> Dict[str, Any]:
        """Get comprehensive grid statistics from simulation"""
        df = self.get_results_df()
        
        stats = {
            'grid_config': {
                'capacity_kw': self.grid_config['grid_capacity_kw'],
                'standard': self.grid_config['grid_standard'],
                'peak_price': self.grid_config['peak_price'],
                'offpeak_price': self.grid_config['offpeak_price']
            },
            'simulation_summary': {
                'total_houses': len(self.houses),
                'total_solar_systems': len(self.solar_systems),
                'battery_capacity_kwh': (self.community_battery.state.capacity_kwh 
                                        if self.community_battery else 0),
                'simulation_days': len(self.time_index) / 96 if self.time_index is not None else 0
            },
            'performance_metrics': {
                'total_energy_imported_kwh': df['grid_import'].sum() * (15/60),  # 15-min intervals
                'total_energy_exported_kwh': df['grid_export'].sum() * (15/60),
                'peak_grid_import_kw': df['grid_import'].max(),
                'peak_grid_export_kw': df['grid_export'].max(),
                'avg_grid_utilization_percent': df['grid_capacity_utilization'].mean() * 100,
                'peak_grid_utilization_percent': df['grid_capacity_utilization'].max() * 100,
                'avg_grid_stability_margin_percent': df['grid_stability_margin'].mean() * 100,
                'min_grid_stability_margin_percent': df['grid_stability_margin'].min() * 100,
                'total_renewable_energy_kwh': df['total_generation'].sum() * (15/60),
                'renewable_penetration_percent': (df['total_generation'].sum() / 
                                                 df['total_load'].sum() * 100) 
                                                 if df['total_load'].sum() > 0 else 0
            },
            'financial_metrics': {
                'total_import_cost': (df['grid_import'] * df['electricity_price']).sum() * (15/60),
                'total_export_revenue': (df['grid_export'] * 
                                        self.grid_config.get('export_price', 0.08)).sum() * (15/60),
                'net_energy_cost': (df['grid_import'] * df['electricity_price']).sum() * (15/60) - 
                                  (df['grid_export'] * 
                                   self.grid_config.get('export_price', 0.08)).sum() * (15/60),
                'avg_electricity_price': df['electricity_price'].mean()
            }
        }
        
        return stats