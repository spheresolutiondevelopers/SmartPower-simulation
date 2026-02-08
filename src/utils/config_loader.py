import yaml
import os
from dataclasses import dataclass
from typing import Dict, Any

@dataclass
class SimulationConfig:
    num_houses: int
    simulation_days: int
    timestep_minutes: int
    random_seed: int

@dataclass
class ForecastConfig:
    model_type: str
    forecast_horizon_hours: int
    sequence_length_hours: int
    train_test_split: float

class ConfigLoader:
    def __init__(self, config_path: str = "config/config.yaml"):
        self.config_path = config_path
        self.config = self._load_config()
        
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        with open(self.config_path, 'r') as f:
            config = yaml.safe_load(f)
        return config
    
    def get_simulation_config(self) -> SimulationConfig:
        sim_config = self.config['simulation']
        return SimulationConfig(
            num_houses=sim_config['num_houses'],
            simulation_days=sim_config['simulation_days'],
            timestep_minutes=sim_config['timestep_minutes'],
            random_seed=sim_config['random_seed']
        )
    
    def get_forecast_config(self) -> ForecastConfig:
        fc_config = self.config['forecasting']
        return ForecastConfig(
            model_type=fc_config['model_type'],
            forecast_horizon_hours=fc_config['forecast_horizon_hours'],
            sequence_length_hours=fc_config['sequence_length_hours'],
            train_test_split=fc_config['train_test_split']
        )
    
    def get(self, key: str, default=None):
        """Get any configuration value by dot notation"""
        keys = key.split('.')
        value = self.config
        for k in keys:
            value = value.get(k, default)
            if value is default:
                break
        return value
