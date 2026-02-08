#!/usr/bin/env python3
"""
Complete simulation runner with visualization
"""

import sys
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Add src to path
sys.path.append(str(Path(__file__).parent / 'src'))

def run_complete_simulation():
    """Run and visualize complete simulation"""
    print("🚀 Starting Complete Smart Grid Simulation")
    print("=" * 50)
    
    # Import simulation modules
    from src.simulation.grid import MicrogridSimulator
    from src.simulation.house import House
    from src.simulation.solar import SolarPanelSystem
    from src.simulation.battery import Battery
    from src.simulation.weather import WeatherSimulator
    
    print("1. Testing individual components...")
    
    # Test House
    print("   Testing House model...")
    house_config = {
        'base_load_mean': 1.5,
        'base_load_std': 0.5,
        'ev_penetration': 0.3
    }
    house = House(house_id=1, config=house_config)
    
    test_time = pd.Timestamp('2024-01-15 19:00:00')
    load = house.calculate_load(test_time, temperature=20)
    print(f"   House load at 7PM: {load:.2f} kW")
    
    # Test Solar
    print("   Testing Solar model...")
    solar = SolarPanelSystem(capacity_kw=5.0)
    solar_gen = solar.calculate_generation(pd.Timestamp('2024-06-15 12:00:00'))
    print(f"   Solar generation at noon: {solar_gen:.2f} kW")
    
    # Test Battery
    print("   Testing Battery model...")
    battery = Battery(capacity_kwh=10)
    print(f"   Battery initial SOC: {battery.state.soc:.1%}")
    
    # Test Weather
    print("   Testing Weather model...")
    weather_sim = WeatherSimulator()
    weather = weather_sim.get_weather(pd.Timestamp('2024-01-15 12:00:00'))
    print(f"   Weather at noon: {weather['temperature']}°C, {weather['cloud_cover']*100:.0f}% clouds")
    
    print("\n2. Running full microgrid simulation...")
    
    # Initialize and run simulator
    simulator = MicrogridSimulator()
    simulator.initialize()
    
    # Run for 3 days (for quick testing)
    results = simulator.run_simulation(days=3)
    
    # Convert to DataFrame
    df = pd.DataFrame(results)
    
    print("\n3. Simulation Results Summary:")
    print("-" * 40)
    
    # Calculate key metrics
    total_energy_kwh = df['total_load'].sum() * (15/60)  # 15-min intervals
    total_solar_kwh = df['total_generation'].sum() * (15/60)
    peak_load = df['total_load'].max()
    avg_load = df['total_load'].mean()
    
    print(f"Total Energy Consumed: {total_energy_kwh:.1f} kWh")
    print(f"Total Solar Generated: {total_solar_kwh:.1f} kWh")
    print(f"Peak Load: {peak_load:.1f} kW")
    print(f"Average Load: {avg_load:.1f} kW")
    
    if total_solar_kwh > 0:
        self_consumption = min(total_solar_kwh, total_energy_kwh) / total_solar_kwh
        print(f"Self-consumption Rate: {self_consumption*100:.1f}%")
    
    # Calculate costs
    df['cost'] = df['grid_import'] * df['price'] * (15/60)
    total_cost = df['cost'].sum()
    print(f"Total Electricity Cost: ${total_cost:.2f}")
    
    # Save results
    output_file = "data/simulation/first_run.csv"
    Path(output_file).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_file, index=False)
    print(f"\nResults saved to: {output_file}")
    
    print("\n4. Generating detailed visualizations...")
    
    # Create comprehensive visualization
    fig, axes = plt.subplots(3, 2, figsize=(15, 12))
    
    # Plot 1: Energy Balance
    ax = axes[0, 0]
    ax.plot(df['timestamp'], df['total_load'], label='Total Load', linewidth=2)
    ax.plot(df['timestamp'], df['total_generation'], label='Solar Generation', linewidth=2)
    ax.fill_between(df['timestamp'], 0, df['total_load'], alpha=0.3, label='Load Area')
    ax.fill_between(df['timestamp'], 0, df['total_generation'], alpha=0.3, label='Solar Area')
    ax.set_title('Energy Balance: Load vs Generation', fontsize=12, fontweight='bold')
    ax.set_ylabel('Power (kW)')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # Plot 2: Net Load with Battery
    ax = axes[0, 1]
    ax.plot(df['timestamp'], df['net_load'], label='Net Load', color='orange', linewidth=2)
    ax.plot(df['timestamp'], df['battery_power'], label='Battery Power', color='purple', linewidth=2)
    ax.axhline(y=0, color='black', linestyle='-', alpha=0.3)
    ax.fill_between(df['timestamp'], 0, df['net_load'], 
                    where=df['net_load'] > 0, 
                    color='red', alpha=0.3, label='Import')
    ax.fill_between(df['timestamp'], 0, df['net_load'],
                    where=df['net_load'] < 0,
                    color='green', alpha=0.3, label='Export')
    ax.set_title('Net Load and Battery Operation', fontsize=12, fontweight='bold')
    ax.set_ylabel('Power (kW)')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # Plot 3: Battery State of Charge
    ax = axes[1, 0]
    ax.plot(df['timestamp'], df['battery_soc'], color='purple', linewidth=2)
    ax.fill_between(df['timestamp'], 0, df['battery_soc'], alpha=0.3, color='purple')
    ax.set_title('Battery State of Charge', fontsize=12, fontweight='bold')
    ax.set_ylabel('SOC (%)')
    ax.set_ylim(0, 1)
    ax.grid(True, alpha=0.3)
    
    # Plot 4: Electricity Price
    ax = axes[1, 1]
    colors = ['green' if p == 0.10 else 'orange' if p == 0.15 else 'red' for p in df['price']]
    for i in range(len(df)-1):
        ax.plot(df['timestamp'].iloc[i:i+2], df['price'].iloc[i:i+2], 
                color=colors[i], linewidth=2)
    ax.set_title('Time-of-Use Electricity Price', fontsize=12, fontweight='bold')
    ax.set_ylabel('Price ($/kWh)')
    ax.grid(True, alpha=0.3)
    
    # Plot 5: Grid Import/Export
    ax = axes[2, 0]
    width = 0.02  # Width in days for bars
    ax.bar(df['timestamp'], df['grid_import'], width, 
           label='Grid Import', alpha=0.7, color='red')
    ax.bar(df['timestamp'], -df['grid_export'], width, 
           label='Grid Export', alpha=0.7, color='green')
    ax.axhline(y=0, color='black', linestyle='-', alpha=0.3)
    ax.set_title('Grid Import/Export', fontsize=12, fontweight='bold')
    ax.set_ylabel('Power (kW)')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # Plot 6: Daily Pattern Analysis
    ax = axes[2, 1]
    df['hour'] = df['timestamp'].dt.hour + df['timestamp'].dt.minute / 60
    hourly_avg = df.groupby('hour').agg({
        'total_load': 'mean',
        'total_generation': 'mean'
    }).reset_index()
    
    ax.plot(hourly_avg['hour'], hourly_avg['total_load'], 
            label='Average Load', linewidth=2)
    ax.plot(hourly_avg['hour'], hourly_avg['total_generation'], 
            label='Average Generation', linewidth=2)
    ax.fill_between(hourly_avg['hour'], hourly_avg['total_load'], 
                    hourly_avg['total_generation'],
                    where=hourly_avg['total_load'] > hourly_avg['total_generation'],
                    alpha=0.3, color='red', label='Import Needed')
    ax.set_title('Average Daily Pattern', fontsize=12, fontweight='bold')
    ax.set_xlabel('Hour of Day')
    ax.set_ylabel('Power (kW)')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('data/simulation/simulation_results.png', dpi=150, bbox_inches='tight')
    plt.show()
    
    print("\n✅ Simulation complete! Check 'data/simulation/' for results.")
    
    return df

if __name__ == "__main__":
    run_complete_simulation()
