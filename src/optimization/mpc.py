"""
Model Predictive Control for battery optimization
"""

import numpy as np
import pandas as pd
from typing import Dict, Tuple, Optional
from dataclasses import dataclass
from scipy.optimize import linprog
import pulp

@dataclass
class MPCOptimizer:
    """Model Predictive Control optimizer for battery scheduling"""
    
    def optimize_single_step(self, 
                           forecast_load: np.ndarray,
                           forecast_generation: np.ndarray,
                           forecast_price: np.ndarray,
                           battery_soc: float,
                           battery_capacity: float,
                           max_charge_rate: float,
                           max_discharge_rate: float,
                           charge_efficiency: float = 0.95,
                           discharge_efficiency: float = 0.95,
                           horizon: int = 24) -> Tuple[np.ndarray, float]:
        """
        Optimize battery schedule for given forecast horizon
        
        Returns:
            battery_schedule: Optimal charge/discharge schedule (positive = charge)
            optimal_cost: Estimated optimal cost
        """
        
        n = horizon  # Optimization horizon
        
        # Decision variables: battery power for each timestep
        # Positive = charging, Negative = discharging
        
        # Create optimization problem
        prob = pulp.LpProblem("Battery_Optimization", pulp.LpMinimize)
        
        # Decision variables
        battery_vars = pulp.LpVariable.dicts("battery", range(n), 
                                           lowBound=-max_discharge_rate,
                                           upBound=max_charge_rate)
        
        grid_vars = pulp.LpVariable.dicts("grid", range(n), lowBound=0)
        
        # SOC variables (for tracking state)
        soc_vars = pulp.LpVariable.dicts("soc", range(n+1), lowBound=0, upBound=1)
        
        # Set initial SOC
        prob += soc_vars[0] == battery_soc
        
        # Objective: Minimize total cost
        prob += pulp.lpSum([grid_vars[i] * forecast_price[i] for i in range(n)])
        
        # Constraints
        for i in range(n):
            # Power balance constraint
            # Net load = load - generation
            net_load = forecast_load[i] - forecast_generation[i]
            
            # Grid power must satisfy: grid = net_load + battery (positive battery = charging)
            prob += grid_vars[i] == net_load + battery_vars[i]
            
            # SOC update constraint
            if battery_vars[i] >= 0:  # Charging
                energy_added = battery_vars[i] * charge_efficiency
            else:  # Discharging
                energy_added = battery_vars[i] / discharge_efficiency
            
            prob += soc_vars[i+1] == soc_vars[i] + energy_added / battery_capacity
            
            # Battery power limits (handled by variable bounds)
            
            # Grid limits (optional)
            # prob += grid_vars[i] <= max_grid_import
            # prob += grid_vars[i] >= -max_grid_export
        
        # Optional: Final SOC constraint (e.g., return to 50%)
        # prob += soc_vars[n] == 0.5
        
        # Solve
        prob.solve(pulp.PULP_CBC_CMD(msg=False))
        
        # Extract solution
        battery_schedule = np.array([pulp.value(battery_vars[i]) for i in range(n)])
        optimal_cost = pulp.value(prob.objective)
        
        return battery_schedule, optimal_cost
    
    def optimize_with_simple_rules(self,
                                  forecast_load: np.ndarray,
                                  forecast_generation: np.ndarray,
                                  forecast_price: np.ndarray,
                                  battery_soc: float,
                                  battery_capacity: float,
                                  max_charge_rate: float,
                                  max_discharge_rate: float) -> np.ndarray:
        """
        Simple rule-based optimization for comparison
        
        Rules:
        1. Charge when solar generation exceeds load (excess solar)
        2. Discharge when price is high and battery has energy
        3. Avoid charging during peak price periods
        """
        
        n = len(forecast_load)
        battery_schedule = np.zeros(n)
        
        # Calculate net load forecast
        net_load_forecast = forecast_load - forecast_generation
        
        # Identify peak price periods
        peak_threshold = np.percentile(forecast_price, 75)
        peak_periods = forecast_price > peak_threshold
        
        # Identify low price periods
        low_threshold = np.percentile(forecast_price, 25)
        low_periods = forecast_price < low_threshold
        
        current_soc = battery_soc
        
        for i in range(n):
            available_capacity = (1 - current_soc) * battery_capacity
            available_energy = current_soc * battery_capacity
            
            # Rule 1: Charge with excess solar
            if net_load_forecast[i] < -1:  # Excess generation (> 1 kW)
                charge_power = min(-net_load_forecast[i], max_charge_rate)
                # Convert to energy considering 1-hour timestep
                charge_energy = charge_power * 1  # kW * hours
                
                if charge_energy <= available_capacity:
                    battery_schedule[i] = charge_power
                    current_soc += charge_energy / battery_capacity
            
            # Rule 2: Discharge during peak price if we have energy
            elif peak_periods[i] and available_energy > 0.1 * battery_capacity:
                # Discharge to cover some of the load
                discharge_needed = min(forecast_load[i] * 0.5, max_discharge_rate)
                discharge_energy = discharge_needed * 1
                
                if discharge_energy <= available_energy:
                    battery_schedule[i] = -discharge_needed
                    current_soc -= discharge_energy / battery_capacity
            
            # Rule 3: Strategic charging during low price if SOC is low
            elif low_periods[i] and current_soc < 0.3:
                charge_power = min(max_charge_rate, battery_capacity * 0.2)  # Charge at 20% capacity
                charge_energy = charge_power * 1
                
                if charge_energy <= available_capacity:
                    battery_schedule[i] = charge_power
                    current_soc += charge_energy / battery_capacity
        
        return battery_schedule
