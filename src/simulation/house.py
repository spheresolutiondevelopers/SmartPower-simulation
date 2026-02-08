import numpy as np
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import pandas as pd

from ..models.house_csv import get_house_csv_model


@dataclass
class Appliance:
    name: str
    power_kw: float
    duration_hours: float
    start_hour: int
    probability: float

class House:
    def __init__(self, house_id: int, config: Dict):
        self.house_id = house_id
        self.config = config
        
        # Load house configuration from CSV model
        self.house_model = get_house_csv_model()
        self.house_config = self.house_model.get_full_config_for_ui()
        
        # Base characteristics from CSV model
        self.occupants = np.random.poisson(self.house_config['avg_occupants'])
        self.occupants = max(1, min(self.occupants, 6))  # Limit to reasonable range
        
        # Floor area with normal distribution
        self.floor_area = np.random.normal(
            self.house_config['avg_floor_area'],
            self.house_config['avg_floor_area'] * 0.2  # 20% std dev
        )
        self.floor_area = max(50, min(self.floor_area, 300))  # Limit range
        
        # Appliances from CSV model
        self.appliances = self._initialize_appliances()
        
        # EV configuration from CSV model
        self.has_ev = np.random.random() < (self.house_config['ev_penetration'] / 100)
        self.ev_battery_capacity = self.house_config['ev_battery_capacity'] if self.has_ev else 0
        self.ev_soc = np.random.uniform(0.2, 0.8) if self.has_ev else 0
        self.ev_charging_power = self.house_config['ev_charging_power'] if self.has_ev else 0
        
        # Parse EV charging hours
        self.ev_charging_windows = self._parse_charging_hours(
            self.house_config['ev_charging_hours']
        )
        
        # HVAC configuration
        self.has_hvac = np.random.random() < (self.house_config['hvac_penetration'] / 100)
        self.temp_sensitivity = self.house_config['temp_sensitivity']
        
        # House type and occupancy pattern
        self.house_type = self.house_config['house_types']
        self.occupancy_pattern = self.house_config['occupancy_pattern']
        
        # Current state
        self.current_load = 0.0
        self.generation = 0.0  # From rooftop solar
        self.net_load = 0.0
        
        # Price response sensitivity
        self.price_sensitivity = np.random.uniform(0.1, 0.5)  # 10-50% load shifting capability
        
    def _initialize_appliances(self) -> List[Appliance]:
        """Initialize household appliances from CSV model"""
        appliances = []
        
        for appliance_data in self.house_config['appliances']:
            appliance = Appliance(
                name=appliance_data['name'],
                power_kw=appliance_data['power_kw'],
                duration_hours=appliance_data['duration_hours'],
                start_hour=appliance_data['start_hour'],
                probability=appliance_data['probability']
            )
            appliances.append(appliance)
        
        return appliances
    
    def _parse_charging_hours(self, charging_hours_str: str) -> List[tuple]:
        """Parse EV charging hours string into time windows"""
        windows = []
        parts = charging_hours_str.split(',')
        
        for part in parts:
            part = part.strip()
            if '-' in part:
                try:
                    start_str, end_str = part.split('-')
                    start = int(start_str.strip())
                    end = int(end_str.strip())
                    windows.append((start, end))
                except ValueError:
                    continue
        
        return windows if windows else [(18, 24), (0, 6)]  # Default windows
    
    def is_charging_window(self, hour: float) -> bool:
        """Check if current hour is within EV charging window"""
        for start, end in self.ev_charging_windows:
            if start <= hour < end or (start > end and (hour >= start or hour < end)):
                return True
        return False
    
    def calculate_load(self, timestamp: pd.Timestamp, 
                       temperature: float,
                       grid_config: Optional[Dict] = None,
                       is_holiday: bool = False) -> float:
        """Calculate total load for given timestamp with grid awareness"""
        
        hour = timestamp.hour
        minute = timestamp.minute / 60
        current_time = hour + minute
        
        # Base load from CSV model
        base_load = np.random.normal(
            self.house_config['base_load_mean'], 
            self.house_config['base_load_std']
        )
        base_load = max(0.1, base_load)  # Minimum base load
        
        # Appliance loads with probability
        appliance_load = 0.0
        for appliance in self.appliances:
            if np.random.random() < appliance.probability:
                # Check if appliance would be running at this time
                if (hour == appliance.start_hour and 
                    minute < appliance.duration_hours):
                    appliance_load += appliance.power_kw
        
        # HVAC load based on temperature and sensitivity
        hvac_load = 0.0
        if self.has_hvac:
            # Calculate temperature deviation from comfort zone
            temp_deviation = 0
            if temperature > 25:  # Hot - AC needed
                temp_deviation = (temperature - 25) * self.temp_sensitivity
                hvac_load = min(3.5, temp_deviation * 0.5)  # Max 3.5 kW
            elif temperature < 18:  # Cold - heating needed
                temp_deviation = (18 - temperature) * self.temp_sensitivity
                hvac_load = min(3.0, temp_deviation * 0.4)  # Max 3.0 kW
        
        # EV charging with smart charging logic
        ev_load = 0.0
        if self.has_ev and self.ev_soc < 0.9:
            # Check if in charging window
            if self.is_charging_window(current_time):
                # Smart charging based on grid conditions and price
                if grid_config:
                    current_price = self._get_current_price(hour, grid_config)
                    price_factor = 1.0
                    
                    # Reduce charging during high prices
                    if current_price > grid_config.get('peak_price', 0.25) * 0.8:
                        price_factor = 0.5  # Reduce charging by 50% during high prices
                    
                    # Check if grid is stressed
                    grid_capacity = grid_config.get('grid_capacity_kw', 1000)
                    # Simulate grid stress (in real simulation, this would come from grid)
                    hour_factor = 1.0
                    if 17 <= hour <= 21:  # Evening peak
                        hour_factor = 0.7  # Reduce charging during grid peak
                    
                    ev_load = self.ev_charging_power * price_factor * hour_factor
                else:
                    ev_load = self.ev_charging_power
                
                # Update EV SOC
                if ev_load > 0:
                    self.ev_soc = min(1.0, self.ev_soc + 
                                     (ev_load * (1/60)) / self.ev_battery_capacity)
        
        # Occupancy factor based on pattern
        occupancy_factor = self._calculate_occupancy_factor(hour, is_holiday)
        
        # Load aggregation with occupancy factor
        total_load = (base_load + appliance_load + hvac_load + ev_load) * occupancy_factor
        
        # Add random variation (5-15%)
        random_variation = np.random.uniform(0.95, 1.05)
        total_load *= random_variation
        
        # Price-responsive load shifting
        if grid_config:
            total_load = self._apply_price_response(total_load, hour, grid_config)
        
        self.current_load = max(0, total_load)
        self.net_load = self.current_load - self.generation
        
        return self.current_load
    
    def _get_current_price(self, hour: int, grid_config: Dict) -> float:
        """Get current electricity price"""
        if not grid_config.get('tou_pricing', True):
            return grid_config.get('offpeak_price', 0.15)
        
        peak_start = grid_config.get('peak_hours_start', 17)
        peak_end = grid_config.get('peak_hours_end', 21)
        
        if peak_start <= hour < peak_end:
            return grid_config.get('peak_price', 0.25)
        else:
            return grid_config.get('offpeak_price', 0.15)
    
    def _calculate_occupancy_factor(self, hour: int, is_holiday: bool) -> float:
        """Calculate occupancy factor based on pattern and time"""
        if self.occupancy_pattern == "Standard":
            if is_holiday:
                # Higher daytime occupancy on holidays
                if 9 <= hour < 18:
                    return 0.8 + (self.occupants / 10) * 0.4
                else:
                    return 0.6 + (self.occupants / 10) * 0.4
            else:
                # Weekday pattern
                if 7 <= hour < 9:  # Morning
                    return 0.7 + (self.occupants / 10) * 0.3
                elif 17 <= hour < 22:  # Evening
                    return 0.9 + (self.occupants / 10) * 0.4
                elif hour < 7 or hour >= 23:  # Night
                    return 0.3 + (self.occupants / 10) * 0.2
                else:  # Daytime (people at work/school)
                    return 0.4 + (self.occupants / 10) * 0.2
        elif self.occupancy_pattern == "Retired":
            # Higher daytime occupancy
            if 9 <= hour < 20:
                return 0.8 + (self.occupants / 10) * 0.4
            else:
                return 0.5 + (self.occupants / 10) * 0.3
        elif self.occupancy_pattern == "HomeOffice":
            # High occupancy all day
            return 0.7 + (self.occupants / 10) * 0.5
        else:  # Default
            return 0.6 + (self.occupants / 10) * 0.4
    
    def _apply_price_response(self, load: float, hour: int, grid_config: Dict) -> float:
        """Apply price-responsive load shifting"""
        current_price = self._get_current_price(hour, grid_config)
        avg_price = (grid_config.get('peak_price', 0.25) + 
                    grid_config.get('offpeak_price', 0.15)) / 2
        
        # Calculate price ratio
        price_ratio = current_price / avg_price if avg_price > 0 else 1
        
        # Apply load shifting based on price and sensitivity
        if price_ratio > 1.2:  # High price
            # Shift flexible loads (assume 20-40% of load is shiftable)
            shiftable_fraction = np.random.uniform(0.2, 0.4) * self.price_sensitivity
            load_reduction = load * shiftable_fraction * min(1, (price_ratio - 1.2) / 0.8)
            load -= load_reduction
        elif price_ratio < 0.8:  # Low price
            # Shift loads to this time period
            load_addition = load * 0.1 * self.price_sensitivity  # Add 10% of base load
            load += load_addition
        
        return max(0, load)
    
    def set_generation(self, solar_generation_kw: float):
        """Set rooftop solar generation"""
        self.generation = solar_generation_kw
        self.net_load = self.current_load - self.generation
    
    def get_net_load(self) -> float:
        """Get net load (positive = consuming, negative = producing)"""
        return self.net_load
    
    def get_house_summary(self) -> Dict[str, Any]:
        """Get house configuration summary"""
        return {
            'house_id': self.house_id,
            'occupants': self.occupants,
            'floor_area': self.floor_area,
            'has_ev': self.has_ev,
            'ev_battery_capacity': self.ev_battery_capacity,
            'ev_soc': self.ev_soc,
            'has_hvac': self.has_hvac,
            'house_type': self.house_type,
            'occupancy_pattern': self.occupancy_pattern,
            'price_sensitivity': self.price_sensitivity,
            'current_load': self.current_load,
            'generation': self.generation,
            'net_load': self.net_load,
            'appliance_count': len(self.appliances),
            'ev_charging_windows': self.ev_charging_windows
        }