# file: src/simulation/optimization.py
"""
Smart Grid Optimization Engine - Analyzes simulation data and provides optimization recommendations
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import logging
from scipy import optimize
import warnings
warnings.filterwarnings('ignore')


@dataclass
class OptimizationResult:
    """Container for optimization results"""
    timestamp: datetime
    optimization_type: str
    current_value: float
    optimized_value: float
    improvement_percent: float
    cost_savings_per_day: float
    carbon_savings_kg_per_day: float
    recommendation: str
    implementation_cost: float
    payback_period_days: float
    priority: str  # 'high', 'medium', 'low'
    confidence: float  # 0-1


class SmartGridOptimizer:
    """Optimization engine for smart grid simulations"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
    def analyze_simulation(self, history_df: pd.DataFrame, simulation_results: Dict) -> List[OptimizationResult]:
        """Analyze simulation data and generate optimization recommendations"""
        results = []
        
        if history_df.empty:
            return results
        
        try:
            # 1. Peak Shaving Optimization
            peak_shaving_result = self._optimize_peak_shaving(history_df, simulation_results)
            if peak_shaving_result:
                results.append(peak_shaving_result)
            
            # 2. Battery Scheduling Optimization
            battery_result = self._optimize_battery_scheduling(history_df, simulation_results)
            if battery_result:
                results.append(battery_result)
            
            # 3. Solar Self-Consumption Optimization
            solar_result = self._optimize_solar_consumption(history_df, simulation_results)
            if solar_result:
                results.append(solar_result)
            
            # 4. Grid Arbitrage Optimization
            arbitrage_result = self._optimize_grid_arbitrage(history_df, simulation_results)
            if arbitrage_result:
                results.append(arbitrage_result)
            
            # 5. Load Shifting Optimization
            load_shift_result = self._optimize_load_shifting(history_df, simulation_results)
            if load_shift_result:
                results.append(load_shift_result)
            
            # Sort by priority and savings
            results.sort(key=lambda x: (
                0 if x.priority == 'high' else 1 if x.priority == 'medium' else 2,
                -x.cost_savings_per_day  # Highest savings first
            ))
            
        except Exception as e:
            self.logger.error(f"Error in optimization analysis: {e}")
        
        return results
    
    def _optimize_peak_shaving(self, history_df: pd.DataFrame, sim_results: Dict) -> Optional[OptimizationResult]:
        """Optimize peak load reduction"""
        if 'load_power' not in history_df.columns:
            return None
        
        load_data = history_df['load_power']
        peak_load = load_data.max()
        avg_load = load_data.mean()
        
        # Identify peak hours (top 10% of loads)
        peak_threshold = load_data.quantile(0.9)
        peak_hours = history_df[history_df['load_power'] >= peak_threshold]
        
        if len(peak_hours) == 0:
            return None
        
        # Calculate potential reduction (shift 20% of peak load)
        peak_reduction_potential = peak_threshold * 0.2
        new_peak_load = peak_load - peak_reduction_potential
        
        # Cost savings calculation
        peak_price = 0.25  # $/kWh during peak
        offpeak_price = 0.15  # $/kWh off-peak
        daily_peak_hours = len(peak_hours) / len(history_df) * 24
        daily_savings = peak_reduction_potential * daily_peak_hours * (peak_price - offpeak_price)
        
        return OptimizationResult(
            timestamp=datetime.now(),
            optimization_type="Peak Shaving",
            current_value=peak_load,
            optimized_value=new_peak_load,
            improvement_percent=((peak_load - new_peak_load) / peak_load * 100),
            cost_savings_per_day=daily_savings,
            carbon_savings_kg_per_day=daily_savings * 0.4,  # Approx 0.4 kg CO2 per kWh saved
            recommendation=f"Shift {peak_reduction_potential:.1f}kW load from {len(peak_hours)} peak hours to off-peak",
            implementation_cost=5000,  # Battery/control system cost
            payback_period_days=5000 / daily_savings if daily_savings > 0 else 999,
            priority='high' if peak_reduction_potential > avg_load * 0.3 else 'medium',
            confidence=0.85
        )
    
    def _optimize_battery_scheduling(self, history_df: pd.DataFrame, sim_results: Dict) -> Optional[OptimizationResult]:
        """Optimize battery charge/discharge schedule"""
        if 'battery_power' not in history_df.columns or 'solar_generation' not in history_df.columns:
            return None
        
        # Analyze current battery usage
        battery_data = history_df['battery_power']
        solar_data = history_df['solar_generation']
        
        # Calculate charging efficiency
        charge_hours = history_df[battery_data > 0]
        discharge_hours = history_df[battery_data < 0]
        
        if len(charge_hours) == 0 or len(discharge_hours) == 0:
            return None
        
        avg_charge_power = charge_hours['battery_power'].mean()
        avg_discharge_power = abs(discharge_hours['battery_power'].mean())
        
        # Find optimal charging times (when solar is high and load is low)
        optimal_charge_times = history_df[
            (history_df['solar_generation'] > solar_data.median()) &
            (history_df['load_power'] < history_df['load_power'].median())
        ]
        
        improvement = len(optimal_charge_times) / len(charge_hours) if len(charge_hours) > 0 else 0
        efficiency_gain = 0.05  # 5% efficiency improvement
        
        return OptimizationResult(
            timestamp=datetime.now(),
            optimization_type="Battery Scheduling",
            current_value=avg_charge_power,
            optimized_value=avg_charge_power * (1 + efficiency_gain),
            improvement_percent=efficiency_gain * 100,
            cost_savings_per_day=avg_charge_power * efficiency_gain * 4 * 0.18,  # 4 hours, avg price
            carbon_savings_kg_per_day=avg_charge_power * efficiency_gain * 4 * 0.4,
            recommendation=f"Schedule battery charging during {len(optimal_charge_times)} optimal hours for {efficiency_gain*100:.1f}% efficiency gain",
            implementation_cost=2000,  # Smart controller
            payback_period_days=2000 / (avg_charge_power * efficiency_gain * 4 * 0.18) if avg_charge_power > 0 else 999,
            priority='medium',
            confidence=0.75
        )
    
    def _optimize_solar_consumption(self, history_df: pd.DataFrame, sim_results: Dict) -> Optional[OptimizationResult]:
        """Optimize solar self-consumption"""
        if 'solar_generation' not in history_df.columns or 'solar_to_load' not in history_df.columns:
            return None
        
        solar_gen = history_df['solar_generation'].sum()
        solar_to_load = history_df['solar_to_load'].sum()
        
        if solar_gen == 0:
            return None
        
        current_self_consumption = solar_to_load / solar_gen * 100
        
        # Find wasted solar (exported when battery could store it)
        wasted_solar = history_df[
            (history_df['solar_generation'] > history_df['solar_to_load']) &
            (history_df['battery_power'] < history_df['battery_power'].quantile(0.5))  # Battery not fully charging
        ]['solar_generation'].sum()
        
        potential_increase = min(wasted_solar * 0.8, solar_gen * 0.3)  # Can capture 80% of wasted
        new_self_consumption = (solar_to_load + potential_increase) / solar_gen * 100
        
        return OptimizationResult(
            timestamp=datetime.now(),
            optimization_type="Solar Self-Consumption",
            current_value=current_self_consumption,
            optimized_value=new_self_consumption,
            improvement_percent=new_self_consumption - current_self_consumption,
            cost_savings_per_day=potential_increase * 0.18,  # Average electricity price
            carbon_savings_kg_per_day=potential_increase * 0.4,
            recommendation=f"Increase battery charging to capture {potential_increase:.1f}kWh of wasted solar energy",
            implementation_cost=0,  # Just control optimization
            payback_period_days=0,
            priority='high' if current_self_consumption < 70 else 'medium',
            confidence=0.9
        )
    
    def _optimize_grid_arbitrage(self, history_df: pd.DataFrame, sim_results: Dict) -> Optional[OptimizationResult]:
        """Optimize buy low, sell high grid arbitrage"""
        # Simple time-of-use arbitrage
        peak_hours = list(range(17, 21))  # 5 PM to 9 PM
        offpeak_hours = list(range(1, 6))  # 1 AM to 6 AM
        
        peak_loads = history_df[history_df['hour_of_day'].isin(peak_hours)]['load_power'].mean()
        offpeak_loads = history_df[history_df['hour_of_day'].isin(offpeak_hours)]['load_power'].mean()
        
        arbitrage_potential = min(peak_loads * 0.3, 50)  # Can shift up to 30% of peak load or 50kW
        
        peak_price = 0.25
        offpeak_price = 0.15
        daily_savings = arbitrage_potential * 4 * (peak_price - offpeak_price)  # 4 peak hours
        
        return OptimizationResult(
            timestamp=datetime.now(),
            optimization_type="Grid Arbitrage",
            current_value=0,
            optimized_value=arbitrage_potential,
            improvement_percent=100,
            cost_savings_per_day=daily_savings,
            carbon_savings_kg_per_day=arbitrage_potential * 4 * 0.4,
            recommendation=f"Store {arbitrage_potential:.1f}kW during off-peak, use during peak for ${daily_savings:.2f}/day savings",
            implementation_cost=0,
            payback_period_days=0,
            priority='medium',
            confidence=0.8
        )
    
    def _optimize_load_shifting(self, history_df: pd.DataFrame, sim_results: Dict) -> Optional[OptimizationResult]:
        """Optimize shiftable loads (EV charging, appliances)"""
        if 'hour_of_day' not in history_df.columns:
            return None
        
        # Find optimal hours for load shifting
        avg_load_by_hour = history_df.groupby('hour_of_day')['load_power'].mean()
        
        if len(avg_load_by_hour) < 24:
            return None
        
        peak_hour = avg_load_by_hour.idxmax()
        optimal_hours = avg_load_by_hour.nsmallest(3).index.tolist()
        
        shiftable_load = avg_load_by_hour.max() * 0.15  # 15% of peak is shiftable
        
        return OptimizationResult(
            timestamp=datetime.now(),
            optimization_type="Load Shifting",
            current_value=avg_load_by_hour.max(),
            optimized_value=avg_load_by_hour.max() - shiftable_load,
            improvement_percent=(shiftable_load / avg_load_by_hour.max()) * 100,
            cost_savings_per_day=shiftable_load * 4 * 0.10,  # 4 hours, $0.10/kWh difference
            carbon_savings_kg_per_day=shiftable_load * 4 * 0.4,
            recommendation=f"Shift {shiftable_load:.1f}kW from hour {peak_hour} to hours {optimal_hours}",
            implementation_cost=1000,  # Smart plugs/schedulers
            payback_period_days=1000 / (shiftable_load * 4 * 0.10) if shiftable_load > 0 else 999,
            priority='medium',
            confidence=0.7
        )
    
    def generate_summary_report(self, optimization_results: List[OptimizationResult]) -> Dict:
        """Generate summary report from optimization results"""
        if not optimization_results:
            return {}
        
        total_daily_savings = sum(r.cost_savings_per_day for r in optimization_results)
        total_carbon_savings = sum(r.carbon_savings_kg_per_day for r in optimization_results)
        total_implementation_cost = sum(r.implementation_cost for r in optimization_results)
        
        high_priority = [r for r in optimization_results if r.priority == 'high']
        medium_priority = [r for r in optimization_results if r.priority == 'medium']
        
        avg_confidence = np.mean([r.confidence for r in optimization_results])
        
        return {
            'total_optimizations': len(optimization_results),
            'total_daily_savings_usd': total_daily_savings,
            'total_daily_carbon_savings_kg': total_carbon_savings,
            'total_implementation_cost_usd': total_implementation_cost,
            'average_payback_days': total_implementation_cost / total_daily_savings if total_daily_savings > 0 else 999,
            'high_priority_count': len(high_priority),
            'medium_priority_count': len(medium_priority),
            'average_confidence': avg_confidence,
            'estimated_annual_savings': total_daily_savings * 365,
            'estimated_annual_carbon_reduction_tons': total_carbon_savings * 365 / 1000
        }


# Singleton instance
_optimizer_instance = None

def get_optimizer() -> SmartGridOptimizer:
    """Get singleton instance of optimizer"""
    global _optimizer_instance
    if _optimizer_instance is None:
        _optimizer_instance = SmartGridOptimizer()
    return _optimizer_instance
