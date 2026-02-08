"""
Battery System with CSV Integration
Loads configuration from CSV and simulates battery behavior with solar charging
"""

import numpy as np
from dataclasses import dataclass
from typing import Dict, Optional, Tuple
from datetime import datetime, timedelta
import logging

# Import CSV manager
try:
    from src.models.battery_csv import get_battery_csv_manager, BatteryCSVManager
    CSV_MANAGER_AVAILABLE = True
except ImportError as e:
    CSV_MANAGER_AVAILABLE = False
    print(f"Warning: Battery CSV manager not available: {e}")


@dataclass
class BatteryState:
    """Battery system state"""
    soc: float  # State of Charge (0-100%)
    capacity_kwh: float
    charge_efficiency: float  # 0-1
    discharge_efficiency: float  # 0-1
    max_charge_rate_kw: float
    max_discharge_rate_kw: float
    depth_of_discharge: float  # 0-1
    temperature: float = 25.0
    cycles: int = 0
    degradation_factor: float = 1.0  # 1.0 = new, 0.8 = 80% capacity remaining
    last_update: datetime = None


class BatterySystem:
    """
    Battery system that loads configuration from CSV and handles
    charging from solar panels with realistic behavior
    """
    
    def __init__(self, 
                 capacity_kwh: float = None,
                 initial_soc: float = None,
                 charge_rate_kw: float = None,
                 discharge_rate_kw: float = None,
                 efficiency: float = None,
                 system_id: str = "default_battery",
                 csv_manager: BatteryCSVManager = None):
        
        # Initialize logger
        self.logger = logging.getLogger(__name__)
        
        # Initialize CSV manager
        self.csv_manager = csv_manager if csv_manager else self._init_csv_manager()
        self.system_id = system_id
        
        # Load configuration from CSV
        self.battery_config = {}
        self._init_from_csv()
        
        # Set parameters (use CSV values as defaults)
        self.capacity_kwh = capacity_kwh if capacity_kwh is not None else self._get_config_value('total_capacity_kwh', 100.0, 'system')
        self.initial_soc = initial_soc if initial_soc is not None else self._get_config_value('initial_soc', 50.0, 'system')
        
        # Get performance parameters
        charge_eff = self._get_config_value('charge_efficiency', 0.95, 'performance') / 100.0
        discharge_eff = self._get_config_value('discharge_efficiency', 0.95, 'performance') / 100.0
        max_charge = charge_rate_kw if charge_rate_kw is not None else self._get_config_value('max_charge_rate_kw', 50.0, 'performance')
        max_discharge = discharge_rate_kw if discharge_rate_kw is not None else self._get_config_value('max_discharge_rate_kw', 50.0, 'performance')
        
        # Get specifications
        dod = self._get_config_value('depth_of_discharge', 90.0, 'specifications') / 100.0
        
        # Initialize state
        self.state = BatteryState(
            soc=self.initial_soc,
            capacity_kwh=self.capacity_kwh,
            charge_efficiency=charge_eff,
            discharge_efficiency=discharge_eff,
            max_charge_rate_kw=max_charge,
            max_discharge_rate_kw=max_discharge,
            depth_of_discharge=dod,
            temperature=25.0,
            cycles=0,
            degradation_factor=1.0,
            last_update=datetime.now()
        )
        
        # Operation flags
        self.is_charging = False
        self.is_discharging = False
        self.charge_power_kw = 0.0
        self.discharge_power_kw = 0.0
        self.temperature = 25.0
        
        # History tracking
        self.history = {
            'timestamps': [],
            'soc': [],
            'charge_power': [],
            'discharge_power': [],
            'net_power': [],
            'temperature': [],
            'available_energy': []
        }
        
        # Charge/discharge schedule
        self.schedule = []
        self.schedule_active = False
        
        self.logger.info(f"BatterySystem initialized: {self.capacity_kwh} kWh, SOC: {self.initial_soc}%")
    
    def _init_csv_manager(self) -> Optional[BatteryCSVManager]:
        """Initialize CSV manager"""
        if CSV_MANAGER_AVAILABLE:
            try:
                return get_battery_csv_manager()
            except Exception as e:
                self.logger.warning(f"Failed to initialize CSV manager: {e}")
        return None
    
    def _init_from_csv(self):
        """Initialize configuration from CSV"""
        if self.csv_manager:
            try:
                config = self.csv_manager.load_all_configuration()
                self.battery_config = {
                    'system': config.get('system', {}),
                    'specifications': config.get('specifications', {}),
                    'performance': config.get('performance', {}),
                    'economics': config.get('economics', {}),
                    'battery_types': config.get('battery_types', [])
                }
                self.logger.info("Loaded battery configuration from CSV")
            except Exception as e:
                self.logger.warning(f"Failed to load configuration from CSV: {e}")
                self._setup_default_config()
        else:
            self._setup_default_config()
    
    def _setup_default_config(self):
        """Setup default configuration when CSV is not available"""
        self.logger.info("Using default battery configuration")
        self.battery_config = {
            'system': {
                'total_capacity_kwh': 100.0,
                'num_batteries': 1,
                'avg_battery_size_kwh': 100.0,
                'size_distribution': 'uniform',
                'battery_penetration': 100.0,
                'initial_soc': 50.0
            },
            'specifications': {
                'battery_chemistry': 'Lithium-ion (NMC)',
                'nominal_voltage': 48.0,
                'depth_of_discharge': 90.0,
                'temp_min': -10.0,
                'temp_max': 45.0,
                'self_discharge_rate': 3.0
            },
            'performance': {
                'charge_efficiency': 95.0,
                'discharge_efficiency': 95.0,
                'max_charge_rate_kw': 50.0,
                'max_discharge_rate_kw': 50.0,
                'c_rate': 0.5
            },
            'economics': {
                'capital_cost': 300.0,
                'om_cost': 15.0,
                'cycle_life': 5000,
                'calendar_life': 10,
                'degradation_rate': 2.5,
                'warranty_period': 10
            },
            'battery_types': []
        }
    
    def _get_config_value(self, parameter_name: str, default_value: float, section: str = 'system') -> float:
        """Get configuration value from loaded config"""
        try:
            if section in self.battery_config:
                if parameter_name in self.battery_config[section]:
                    value = self.battery_config[section][parameter_name]
                    if isinstance(value, (int, float)):
                        return float(value)
                    elif isinstance(value, str):
                        try:
                            return float(value)
                        except ValueError:
                            return default_value
            return default_value
        except (KeyError, TypeError, ValueError):
            return default_value
    
    def get_status(self) -> Dict:
        """Get battery system status"""
        return {
            'status': 'active',
            'soc': self.get_state_of_charge(),
            'capacity_kwh': self.state.capacity_kwh,
            'available_energy_kwh': self.get_available_energy(),
            'max_energy_kwh': self.state.capacity_kwh * self.state.depth_of_discharge,
            'charging': self.is_charging,
            'discharging': self.is_discharging,
            'charge_rate_kw': self.state.max_charge_rate_kw,
            'discharge_rate_kw': self.state.max_discharge_rate_kw,
            'charge_efficiency': self.state.charge_efficiency,
            'discharge_efficiency': self.state.discharge_efficiency,
            'temperature': self.temperature,
            'cycles': self.state.cycles,
            'degradation': (1.0 - self.state.degradation_factor) * 100,
            'last_update': self.state.last_update
        }
    
    def get_state_of_charge(self) -> float:
        """Get current state of charge (0-100%)"""
        return self.state.soc
    
    def get_available_energy(self) -> float:
        """Get available energy in kWh considering depth of discharge"""
        max_usable = self.state.capacity_kwh * self.state.depth_of_discharge
        available = (self.state.soc / 100.0) * max_usable
        return max(0, min(available, max_usable))
    
    def get_max_chargeable_energy(self) -> float:
        """Get maximum energy that can be charged (kWh)"""
        max_usable = self.state.capacity_kwh * self.state.depth_of_discharge
        current_energy = (self.state.soc / 100.0) * max_usable
        return max_usable - current_energy
    
    def _apply_degradation(self, energy_throughput_kwh: float):
        """Apply degradation based on energy throughput"""
        # Simple degradation model
        degradation_rate = self._get_config_value('degradation_rate', 2.5, 'economics') / 100.0
        cycle_life = self._get_config_value('cycle_life', 5000, 'economics')
        
        # Calculate degradation per full cycle equivalent
        full_cycle_equivalent = energy_throughput_kwh / (self.state.capacity_kwh * 2)  # Charge + discharge
        degradation = (degradation_rate / cycle_life) * full_cycle_equivalent
        
        self.state.degradation_factor = max(0.5, self.state.degradation_factor - degradation)
        self.state.capacity_kwh = self.battery_config['system'].get('total_capacity_kwh', 100.0) * self.state.degradation_factor
    
    def _update_temperature(self, power_kw: float, ambient_temp: float = 25.0):
        """Update battery temperature based on power flow"""
        # Simple temperature model
        heat_gain = abs(power_kw) * 0.01  # 1% of power converted to heat
        cooling_rate = 0.1  # Natural cooling rate
        
        temp_change = heat_gain - cooling_rate * (self.temperature - ambient_temp)
        self.temperature += temp_change * 0.1  # Small time step
        
        # Limit temperature
        temp_min = self._get_config_value('temp_min', -10.0, 'specifications')
        temp_max = self._get_config_value('temp_max', 45.0, 'specifications')
        self.temperature = max(temp_min, min(self.temperature, temp_max))
        self.state.temperature = self.temperature
    
    def _apply_self_discharge(self, hours_passed: float = 1.0):
        """Apply self-discharge over time"""
        self_discharge_rate = self._get_config_value('self_discharge_rate', 3.0, 'specifications') / 100.0
        monthly_rate = self_discharge_rate / (30 * 24)  # Convert %/month to %/hour
        
        soc_loss = self.state.soc * monthly_rate * hours_passed
        self.state.soc = max(0, self.state.soc - soc_loss)
    
    def charge_from_solar(self, solar_power_kw: float, duration_hours: float = 1/4, 
                         ambient_temp: float = 25.0) -> Dict:
        """
        Charge battery from solar power
        
        Args:
            solar_power_kw: Available solar power in kW
            duration_hours: Duration of charging in hours
            ambient_temp: Ambient temperature in °C
            
        Returns:
            Dictionary with charging results
        """
        if solar_power_kw <= 0:
            return {
                'success': False,
                'reason': 'No solar power available',
                'actual_power_kw': 0.0,
                'energy_added_kwh': 0.0,
                'new_soc': self.state.soc
            }
        
        # Check if battery can accept charge
        if self.state.soc >= 100:
            return {
                'success': False,
                'reason': 'Battery already fully charged',
                'actual_power_kw': 0.0,
                'energy_added_kwh': 0.0,
                'new_soc': self.state.soc
            }
        
        # Calculate maximum chargeable energy
        max_chargeable = self.get_max_chargeable_energy()
        if max_chargeable <= 0:
            return {
                'success': False,
                'reason': 'Battery cannot accept more charge',
                'actual_power_kw': 0.0,
                'energy_added_kwh': 0.0,
                'new_soc': self.state.soc
            }
        
        # Limit by available solar power and charge rate
        available_power = min(solar_power_kw, self.state.max_charge_rate_kw)
        
        # Calculate energy that can be added in this time period
        energy_possible = available_power * duration_hours
        energy_to_add = min(energy_possible, max_chargeable)
        
        # Apply charging efficiency
        actual_energy_added = energy_to_add * self.state.charge_efficiency
        actual_power = actual_energy_added / duration_hours
        
        # Calculate new SOC
        max_usable = self.state.capacity_kwh * self.state.depth_of_discharge
        soc_increase = (actual_energy_added / max_usable) * 100
        new_soc = min(100.0, self.state.soc + soc_increase)
        
        # Update state
        old_soc = self.state.soc
        self.state.soc = new_soc
        self.is_charging = actual_power > 0
        self.charge_power_kw = actual_power
        self.state.last_update = datetime.now()
        
        # Update temperature
        self._update_temperature(actual_power, ambient_temp)
        
        # Apply degradation
        self._apply_degradation(actual_energy_added)
        
        # Record history
        self._record_history(actual_power, 0.0)
        
        return {
            'success': True,
            'actual_power_kw': actual_power,
            'energy_added_kwh': actual_energy_added,
            'soc_increase': new_soc - old_soc,
            'new_soc': new_soc,
            'solar_utilization': (actual_power / solar_power_kw) * 100 if solar_power_kw > 0 else 0,
            'temperature': self.temperature
        }
    
    def discharge_to_load(self, load_demand_kw: float, duration_hours: float = 1/4,
                         ambient_temp: float = 25.0) -> Dict:
        """
        Discharge battery to meet load demand
        
        Args:
            load_demand_kw: Load demand in kW
            duration_hours: Duration of discharging in hours
            ambient_temp: Ambient temperature in °C
            
        Returns:
            Dictionary with discharging results
        """
        if load_demand_kw <= 0:
            return {
                'success': False,
                'reason': 'No load demand',
                'actual_power_kw': 0.0,
                'energy_supplied_kwh': 0.0,
                'new_soc': self.state.soc
            }
        
        # Check if battery has energy available
        available_energy = self.get_available_energy()
        if available_energy <= 0:
            return {
                'success': False,
                'reason': 'Battery has no available energy',
                'actual_power_kw': 0.0,
                'energy_supplied_kwh': 0.0,
                'new_soc': self.state.soc
            }
        
        # Limit by discharge rate and available energy
        available_power = min(load_demand_kw, self.state.max_discharge_rate_kw)
        max_energy = available_energy / self.state.discharge_efficiency  # Account for efficiency loss
        
        # Calculate energy that can be supplied
        energy_possible = available_power * duration_hours
        energy_to_supply = min(energy_possible, max_energy)
        
        # Apply discharging efficiency
        actual_energy_supplied = energy_to_supply * self.state.discharge_efficiency
        actual_power = actual_energy_supplied / duration_hours
        
        # Calculate new SOC
        max_usable = self.state.capacity_kwh * self.state.depth_of_discharge
        soc_decrease = (energy_to_supply / max_usable) * 100  # Use energy_to_supply (before efficiency)
        new_soc = max(0, self.state.soc - soc_decrease)
        
        # Update state
        old_soc = self.state.soc
        self.state.soc = new_soc
        self.is_discharging = actual_power > 0
        self.discharge_power_kw = actual_power
        self.state.last_update = datetime.now()
        
        # Update temperature
        self._update_temperature(-actual_power, ambient_temp)
        
        # Apply degradation and cycle counting
        self._apply_degradation(actual_energy_supplied)
        if actual_energy_supplied > 0:
            self.state.cycles += (actual_energy_supplied / (self.state.capacity_kwh * 2))  # Partial cycle
        
        # Record history
        self._record_history(0.0, actual_power)
        
        return {
            'success': True,
            'actual_power_kw': actual_power,
            'energy_supplied_kwh': actual_energy_supplied,
            'soc_decrease': old_soc - new_soc,
            'new_soc': new_soc,
            'load_met': (actual_power / load_demand_kw) * 100 if load_demand_kw > 0 else 0,
            'temperature': self.temperature
        }
    
    def auto_manage(self, solar_power_kw: float, load_demand_kw: float,
                   duration_hours: float = 1/4, ambient_temp: float = 25.0) -> Dict:
        """
        Automatically manage battery based on solar and load
        
        Args:
            solar_power_kw: Available solar power in kW
            load_demand_kw: Load demand in kW
            duration_hours: Time duration in hours
            ambient_temp: Ambient temperature in °C
            
        Returns:
            Dictionary with results
        """
        net_power = solar_power_kw - load_demand_kw
        
        if net_power > 0:
            # Excess solar, charge battery
            return self.charge_from_solar(net_power, duration_hours, ambient_temp)
        else:
            # Load exceeds solar, discharge battery
            return self.discharge_to_load(abs(net_power), duration_hours, ambient_temp)
    
    def set_soc(self, soc_percent: float):
        """Set battery SOC manually (for testing/reset)"""
        soc_percent = max(0, min(100, soc_percent))
        self.state.soc = soc_percent
        self.state.last_update = datetime.now()
        self.logger.info(f"Battery SOC set to {soc_percent}%")
    
    def set_schedule(self, schedule: np.ndarray, timestep_hours: float):
        """Set charge/discharge schedule (positive = charge, negative = discharge)"""
        self.schedule = schedule.tolist() if isinstance(schedule, np.ndarray) else schedule
        self.schedule_active = len(schedule) > 0
        self.logger.info(f"Schedule set with {len(schedule)} entries")
    
    def execute_schedule_step(self, step_index: int, ambient_temp: float = 25.0) -> Dict:
        """Execute one step from the schedule"""
        if not self.schedule_active or step_index >= len(self.schedule):
            return {'success': False, 'reason': 'No schedule or invalid step'}
        
        power_kw = self.schedule[step_index]
        
        if power_kw > 0:
            return self.charge_from_solar(power_kw, duration_hours=1/4, ambient_temp=ambient_temp)
        elif power_kw < 0:
            return self.discharge_to_load(abs(power_kw), duration_hours=1/4, ambient_temp=ambient_temp)
        else:
            # Idle
            self.is_charging = False
            self.is_discharging = False
            self.charge_power_kw = 0.0
            self.discharge_power_kw = 0.0
            self._update_temperature(0, ambient_temp)
            self._record_history(0.0, 0.0)
            
            return {
                'success': True,
                'actual_power_kw': 0.0,
                'energy_kwh': 0.0,
                'new_soc': self.state.soc,
                'action': 'idle'
            }
    
    def _record_history(self, charge_power: float, discharge_power: float):
        """Record current state in history"""
        timestamp = datetime.now()
        self.history['timestamps'].append(timestamp)
        self.history['soc'].append(self.state.soc)
        self.history['charge_power'].append(charge_power)
        self.history['discharge_power'].append(discharge_power)
        self.history['net_power'].append(charge_power - discharge_power)
        self.history['temperature'].append(self.temperature)
        self.history['available_energy'].append(self.get_available_energy())
        
        # Keep only last 24 hours of data
        cutoff_time = timestamp - timedelta(hours=24)
        cutoff_idx = 0
        
        for i, ts in enumerate(self.history['timestamps']):
            if ts > cutoff_time:
                cutoff_idx = i
                break
        
        if cutoff_idx > 0:
            for key in self.history:
                self.history[key] = self.history[key][cutoff_idx:]
    
    def get_history_dataframe(self):
        """Convert history to DataFrame"""
        import pandas as pd
        return pd.DataFrame(self.history)
    
    def get_configuration_summary(self) -> Dict:
        """Get summary of current configuration"""
        return {
            'system_id': self.system_id,
            'capacity_kwh': self.state.capacity_kwh,
            'current_soc': self.state.soc,
            'available_energy_kwh': self.get_available_energy(),
            'performance': {
                'charge_efficiency': self.state.charge_efficiency,
                'discharge_efficiency': self.state.discharge_efficiency,
                'max_charge_rate_kw': self.state.max_charge_rate_kw,
                'max_discharge_rate_kw': self.state.max_discharge_rate_kw,
                'c_rate': self._get_config_value('c_rate', 0.5, 'performance')
            },
            'specifications': {
                'chemistry': self.battery_config['specifications'].get('battery_chemistry', 'N/A'),
                'depth_of_discharge': self.state.depth_of_discharge,
                'temperature_range': f"{self._get_config_value('temp_min', -10, 'specifications')} to {self._get_config_value('temp_max', 45, 'specifications')} °C",
                'self_discharge_rate': self._get_config_value('self_discharge_rate', 3.0, 'specifications')
            },
            'economics': {
                'cycles_used': self.state.cycles,
                'degradation': (1.0 - self.state.degradation_factor) * 100,
                'remaining_capacity': self.state.degradation_factor * 100
            }
        }
    
    def update_configuration(self, config_updates: Dict):
        """Update system configuration"""
        # Update local config
        for section, updates in config_updates.items():
            if section in self.battery_config:
                if isinstance(self.battery_config[section], dict):
                    self.battery_config[section].update(updates)
                elif isinstance(self.battery_config[section], list):
                    self.battery_config[section] = updates
        
        # Re-initialize with new config
        self._init_from_csv()
        
        # Update state with new parameters
        self.state.capacity_kwh = self._get_config_value('total_capacity_kwh', 100.0, 'system')
        self.state.charge_efficiency = self._get_config_value('charge_efficiency', 0.95, 'performance') / 100.0
        self.state.discharge_efficiency = self._get_config_value('discharge_efficiency', 0.95, 'performance') / 100.0
        self.state.max_charge_rate_kw = self._get_config_value('max_charge_rate_kw', 50.0, 'performance')
        self.state.max_discharge_rate_kw = self._get_config_value('max_discharge_rate_kw', 50.0, 'performance')
        self.state.depth_of_discharge = self._get_config_value('depth_of_discharge', 90.0, 'specifications') / 100.0
        
        self.logger.info("Battery configuration updated")


# Factory function for creating battery systems
def create_battery_system_from_csv(system_id: str = "default_battery",
                                  capacity_kwh: float = None,
                                  initial_soc: float = None,
                                  csv_manager: BatteryCSVManager = None) -> BatterySystem:
    """Create a battery system using CSV configuration"""
    return BatterySystem(
        system_id=system_id,
        capacity_kwh=capacity_kwh,
        initial_soc=initial_soc,
        csv_manager=csv_manager
    )


# Test function
def test_battery_system():
    """Test the battery system with CSV integration"""
    print("Testing Battery System with CSV Integration...")
    
    # Create a battery system
    battery = create_battery_system_from_csv(
        system_id="test_battery_1",
        capacity_kwh=50.0,
        initial_soc=30.0
    )
    
    # Print configuration summary
    summary = battery.get_configuration_summary()
    print("\n=== Battery System Configuration Summary ===")
    print(f"System ID: {summary['system_id']}")
    print(f"Capacity: {summary['capacity_kwh']} kWh")
    print(f"Current SOC: {summary['current_soc']}%")
    print(f"Available Energy: {summary['available_energy_kwh']:.1f} kWh")
    
    print("\n=== Performance ===")
    for param, value in summary['performance'].items():
        print(f"  {param}: {value}")
    
    print("\n=== Specifications ===")
    for param, value in summary['specifications'].items():
        print(f"  {param}: {value}")
    
    print("\n=== Test Scenarios ===")
    
    # Test 1: Charge from solar
    print("\n1. Charging from Solar (20 kW available):")
    result = battery.charge_from_solar(20.0, duration_hours=0.5)
    if result['success']:
        print(f"   Charged at {result['actual_power_kw']:.1f} kW")
        print(f"   Added {result['energy_added_kwh']:.2f} kWh")
        print(f"   SOC increased from {result['new_soc'] - result['soc_increase']:.1f}% to {result['new_soc']:.1f}%")
    else:
        print(f"   Failed: {result['reason']}")
    
    # Test 2: Discharge to load
    print("\n2. Discharging to Load (15 kW demand):")
    result = battery.discharge_to_load(15.0, duration_hours=0.5)
    if result['success']:
        print(f"   Discharged at {result['actual_power_kw']:.1f} kW")
        print(f"   Supplied {result['energy_supplied_kwh']:.2f} kWh")
        print(f"   SOC decreased from {result['new_soc'] + result['soc_decrease']:.1f}% to {result['new_soc']:.1f}%")
    else:
        print(f"   Failed: {result['reason']}")
    
    # Test 3: Auto management
    print("\n3. Auto Management (Solar: 10 kW, Load: 5 kW):")
    result = battery.auto_manage(10.0, 5.0, duration_hours=0.5)
    if result['success']:
        action = "Charged" if result.get('soc_increase', 0) > 0 else "Discharged"
        print(f"   {action} at {result['actual_power_kw']:.1f} kW")
        print(f"   New SOC: {result['new_soc']:.1f}%")
    
    # Get final status
    status = battery.get_status()
    print("\n=== Final Status ===")
    print(f"SOC: {status['soc']:.1f}%")
    print(f"Available Energy: {status['available_energy_kwh']:.1f} kWh")
    print(f"Cycles: {status['cycles']:.2f}")
    print(f"Degradation: {status['degradation']:.2f}%")
    print(f"Temperature: {status['temperature']:.1f}°C")


if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(level=logging.INFO)
    
    # Run test
    test_battery_system()