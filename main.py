#!/usr/bin/env python3
"""
Run simulation with real weather data
"""

import sys
from pathlib import Path
import pandas as pd
from datetime import datetime, timedelta

sys.path.append(str(Path(__file__).parent))

def run_with_real_weather():
    print("=" * 60)
    print("Smart Grid Simulation with REAL WEATHER DATA")
    print("=" * 60)
    
    # Import the integrated weather system
    from src.simulation.weather_integrated import IntegratedWeatherSystem
    from src.simulation.grid import MicrogridSimulator
    
    # Configuration
    use_real_weather = True
    simulation_days = 7
    location_lat = 40.7128  # NYC
    location_lon = -74.0060
    
    # Initialize weather system
    print(f"\n🌤️  Weather System Initialization")
    print(f"   Using real data: {use_real_weather}")
    print(f"   Location: {location_lat}, {location_lon}")
    
    weather_system = IntegratedWeatherSystem(
        use_real_data=use_real_weather,
        latitude=location_lat,
        longitude=location_lon
    )
    
    # Set simulation period (past week)
    end_date = datetime.now()
    start_date = end_date - timedelta(days=simulation_days)
    
    # Initialize weather data for period
    weather_system.initialize_period(
        start_date=start_date,
        end_date=end_date,
        period_type="historical"
    )
    
    # Initialize simulator with custom weather
    print(f"\n🏠 Microgrid Simulation Initialization")
    print(f"   Period: {start_date.date()} to {end_date.date()}")
    print(f"   Duration: {simulation_days} days")
    
    # We need to modify MicrogridSimulator to use our weather system
    # For now, create a modified version
    simulator = MicrogridSimulator()
    
    # Replace weather simulator with our integrated system
    simulator.weather_sim = weather_system
    
    # Initialize and run
    simulator.initialize()
    results = simulator.run_simulation(days=simulation_days)
    
    # Save results
    df = pd.DataFrame(results)
    output_file = f"data/simulation/real_weather_simulation_{datetime.now().strftime('%Y%m%d')}.csv"
    Path(output_file).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_file, index=False)
    
    print(f"\n✅ Simulation complete!")
    print(f"   Results saved to: {output_file}")
    print(f"   Total records: {len(df)}")
    
    # Generate weather report
    weather_system.save_weather_report(df)
    
    # Show summary
    print("\n📊 Simulation Summary:")
    print("-" * 40)
    
    total_load_kwh = df['total_load'].sum() * (15/60)
    total_gen_kwh = df['total_generation'].sum() * (15/60)
    
    print(f"Total Energy Consumption: {total_load_kwh:.1f} kWh")
    print(f"Total Solar Generation: {total_gen_kwh:.1f} kWh")
    
    if total_gen_kwh > 0:
        self_consumption = min(total_gen_kwh, total_load_kwh) / total_gen_kwh
        print(f"Self-consumption Rate: {self_consumption*100:.1f}%")
    
    # Plot results
    simulator.plot_results()
    
    return df

if __name__ == "__main__":
    run_with_real_weather()