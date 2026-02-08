"""
Smart Grid Dashboard with Real Weather Integration
"""

import dash
from dash import dcc, html, Input, Output, State, callback_context
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path
import json
import sys
import warnings
warnings.filterwarnings('ignore')

# Add src to path
sys.path.append(str(Path(__file__).parent.parent))

# Try to import weather fetcher
try:
    from src.data.weather_fetcher import WeatherDataFetcher
    WEATHER_AVAILABLE = True
except ImportError:
    WEATHER_AVAILABLE = False
    print("Warning: Weather fetcher not available")

# Import simulation
try:
    from src.simulation.grid import MicrogridSimulator
    SIMULATION_AVAILABLE = True
except ImportError:
    SIMULATION_AVAILABLE = False

# Initialize Dash app with Bootstrap
app = dash.Dash(
    __name__, 
    title="Smart Grid Energy Dashboard",
    external_stylesheets=[dbc.themes.BOOTSTRAP],
    suppress_callback_exceptions=True,
    serve_locally=True
)

# App layout
app.layout = dbc.Container([
    # Header
    dbc.Row([
        dbc.Col([
            html.H1("🌤️ Smart Grid Energy Dashboard", className="text-center mt-3 mb-2"),
            html.P("Real-time monitoring, weather integration, and energy optimization", 
                  className="text-center text-muted mb-4"),
        ], width=12)
    ]),
    
    # Control Panel
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("⚙️ Control Panel", className="bg-primary text-white"),
                dbc.CardBody([
                    # Weather Data Section
                    html.H5("🌤️ Weather Data", className="mt-2"),
                    dbc.Row([
                        dbc.Col([
                            html.Label("Data Period:", className="form-label"),
                            dcc.Dropdown(
                                id='weather-period',
                                options=[
                                    {'label': '📡 Live + Forecast', 'value': 'live'},
                                    {'label': '📅 Past Week', 'value': 'past_week'},
                                    {'label': '📆 Past Month', 'value': 'past_month'},
                                    {'label': '📊 This Year', 'value': 'this_year'},
                                    {'label': '🔧 Custom Range', 'value': 'custom'},
                                ],
                                value='past_week',
                                clearable=False
                            ),
                        ], width=6),
                        dbc.Col([
                            html.Label("Location:", className="form-label"),
                            dcc.Dropdown(
                                id='location-select',
                                options=[
                                    {'label': '🌃 New York, USA', 'value': 'ny'},
                                    {'label': '🌉 San Francisco, USA', 'value': 'sf'},
                                    {'label': '🇬🇧 London, UK', 'value': 'london'},
                                    {'label': '🇦🇺 Sydney, AU', 'value': 'sydney'},
                                    {'label': '🎯 Custom', 'value': 'custom'},
                                ],
                                value='ny',
                                clearable=False
                            ),
                        ], width=6)
                    ]),
                    
                    # Custom Date Range (hidden by default)
                    html.Div(id='custom-date-range', style={'display': 'none'}, children=[
                        dbc.Row([
                            dbc.Col([
                                html.Label("Start Date:", className="form-label mt-3"),
                                dcc.DatePickerSingle(
                                    id='start-date',
                                    date=datetime.now().date() - timedelta(days=7),
                                    display_format='YYYY-MM-DD'
                                ),
                            ], width=6),
                            dbc.Col([
                                html.Label("End Date:", className="form-label mt-3"),
                                dcc.DatePickerSingle(
                                    id='end-date',
                                    date=datetime.now().date(),
                                    display_format='YYYY-MM-DD'
                                ),
                            ], width=6)
                        ])
                    ]),
                    
                    # Custom Location (hidden by default)
                    html.Div(id='custom-location', style={'display': 'none'}, children=[
                        dbc.Row([
                            dbc.Col([
                                html.Label("Latitude:", className="form-label mt-3"),
                                dbc.Input(id='latitude', type='number', value=40.7128, step=0.0001),
                            ], width=6),
                            dbc.Col([
                                html.Label("Longitude:", className="form-label mt-3"),
                                dbc.Input(id='longitude', type='number', value=-74.0060, step=0.0001),
                            ], width=6)
                        ])
                    ]),
                    
                    # Simulation Parameters
                    html.H5("🏠 Simulation Parameters", className="mt-4"),
                    dbc.Row([
                        dbc.Col([
                            html.Label("Number of Houses:", className="form-label"),
                            dcc.Slider(
                                id='num-houses',
                                min=10, max=200, step=10, value=50,
                                marks={i: str(i) for i in range(10, 201, 40)},
                                tooltip={"placement": "bottom", "always_visible": True}
                            ),
                        ], width=12)
                    ]),
                    
                    dbc.Row([
                        dbc.Col([
                            html.Label("Solar Penetration:", className="form-label"),
                            dcc.Slider(
                                id='solar-penetration',
                                min=0.1, max=1.0, step=0.1, value=0.5,
                                marks={i/10: f'{int(i*10)}%' for i in range(1, 11)},
                                tooltip={"placement": "bottom", "always_visible": True}
                            ),
                        ], width=6),
                        dbc.Col([
                            html.Label("Battery Capacity:", className="form-label"),
                            dcc.Slider(
                                id='battery-capacity',
                                min=5, max=100, step=5, value=20,
                                marks={i: f'{i}kWh' for i in range(5, 101, 20)},
                                tooltip={"placement": "bottom", "always_visible": True}
                            ),
                        ], width=6)
                    ]),
                    
                    dbc.Row([
                        dbc.Col([
                            html.Label("Simulation Days:", className="form-label"),
                            dcc.Slider(
                                id='simulation-days',
                                min=1, max=30, step=1, value=7,
                                marks={i: str(i) for i in range(1, 31, 5)},
                                tooltip={"placement": "bottom", "always_visible": True}
                            ),
                        ], width=12)
                    ]),
                    
                    # Action Buttons
                    html.Div([
                        dbc.Button("🌤️ Fetch Weather Data", 
                                  id='fetch-weather-btn',
                                  color="info",
                                  className="me-2 mb-2",
                                  disabled=not WEATHER_AVAILABLE),
                        dbc.Button("⚡ Run Simulation", 
                                  id='run-simulation-btn',
                                  color="success",
                                  className="me-2 mb-2",
                                  disabled=not SIMULATION_AVAILABLE),
                        dbc.Button("🔄 Refresh Dashboard", 
                                  id='refresh-btn',
                                  color="secondary",
                                  className="mb-2"),
                    ], className="d-flex flex-wrap mt-4"),
                    
                    # Status indicators
                    html.Div([
                        dbc.Badge("Weather: " + ("✅ Available" if WEATHER_AVAILABLE else "❌ Unavailable"), 
                                 color="success" if WEATHER_AVAILABLE else "danger",
                                 className="me-2"),
                        dbc.Badge("Simulation: " + ("✅ Available" if SIMULATION_AVAILABLE else "❌ Unavailable"), 
                                 color="success" if SIMULATION_AVAILABLE else "danger"),
                    ], className="mt-3")
                ])
            ], className="mb-4"),
            
            # Weather Summary Card
            dbc.Card([
                dbc.CardHeader("📊 Weather Summary", className="bg-info text-white"),
                dbc.CardBody(id='weather-summary')
            ], className="mb-4"),
        ], width=3),
        
        # Main Content Area
        dbc.Col([
            # Alert Messages
            dbc.Row([
                dbc.Col([
                    dbc.Alert(id='alert-message', 
                             is_open=False, 
                             duration=4000,
                             className="mb-3")
                ], width=12)
            ]),
            
            # Key Metrics Cards
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H4("🌡️ Temperature", className="card-title"),
                            html.H2(id='current-temp', children="-- °C", className="card-text"),
                            html.P(id='temp-range', children="--", className="card-text text-muted")
                        ])
                    ], className="text-center")
                ], width=2),
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H4("☀️ Solar", className="card-title"),
                            html.H2(id='current-solar', children="-- W/m²", className="card-text"),
                            html.P(id='solar-total', children="--", className="card-text text-muted")
                        ])
                    ], className="text-center")
                ], width=2),
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H4("💨 Wind", className="card-title"),
                            html.H2(id='current-wind', children="-- m/s", className="card-text"),
                            html.P(id='wind-max', children="--", className="card-text text-muted")
                        ])
                    ], className="text-center")
                ], width=2),
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H4("☁️ Clouds", className="card-title"),
                            html.H2(id='current-clouds', children="-- %", className="card-text"),
                            html.P(id='clouds-avg', children="--", className="card-text text-muted")
                        ])
                    ], className="text-center")
                ], width=2),
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H4("⚡ Load", className="card-title"),
                            html.H2(id='current-load', children="-- kW", className="card-text"),
                            html.P(id='load-peak', children="--", className="card-text text-muted")
                        ])
                    ], className="text-center")
                ], width=2),
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H4("🔋 SOC", className="card-title"),
                            html.H2(id='current-soc', children="-- %", className="card-text"),
                            html.P("Battery Status", className="card-text text-muted")
                        ])
                    ], className="text-center")
                ], width=2),
            ], className="mb-4"),
            
            # Tabs for different views
            dbc.Row([
                dbc.Col([
                    dbc.Tabs([
                        dbc.Tab(label="🌤️ Weather Data", tab_id="tab-weather"),
                        dbc.Tab(label="🏠 Energy Simulation", tab_id="tab-energy"),
                        dbc.Tab(label="📈 Analysis & Reports", tab_id="tab-analysis"),
                        dbc.Tab(label="📊 Real-time Monitor", tab_id="tab-realtime"),
                    ], id="main-tabs", active_tab="tab-weather", className="mb-4")
                ], width=12)
            ]),
            
            # Tab Content
            html.Div(id="tab-content", className="mb-4"),
            
            # Data Store
            dcc.Store(id='weather-data-store'),
            dcc.Store(id='simulation-data-store'),
            dcc.Store(id='analysis-store'),
            dcc.Store(id='current-location', data={'lat': 40.7128, 'lon': -74.0060}),
            
            # Interval for real-time updates
            dcc.Interval(
                id='interval-component',
                interval=60*1000,  # 1 minute
                n_intervals=0
            )
        ], width=9)
    ])
], fluid=True, className="p-3")

# Callbacks
@app.callback(
    Output('custom-date-range', 'style'),
    Input('weather-period', 'value')
)
def toggle_date_range(period):
    """Show/hide custom date range based on selection"""
    if period == 'custom':
        return {'display': 'block'}
    return {'display': 'none'}

@app.callback(
    Output('custom-location', 'style'),
    Input('location-select', 'value')
)
def toggle_custom_location(location):
    """Show/hide custom location inputs"""
    if location == 'custom':
        return {'display': 'block'}
    return {'display': 'none'}

@app.callback(
    Output('current-location', 'data'),
    Input('location-select', 'value'),
    State('latitude', 'value'),
    State('longitude', 'value')
)
def update_location(location, lat, lon):
    """Update current location coordinates"""
    locations = {
        'ny': {'lat': 40.7128, 'lon': -74.0060},
        'sf': {'lat': 37.7749, 'lon': -122.4194},
        'london': {'lat': 51.5074, 'lon': -0.1278},
        'sydney': {'lat': -33.8688, 'lon': 151.2093},
        'custom': {'lat': lat, 'lon': lon}
    }
    return locations.get(location, locations['ny'])

@app.callback(
    [Output('weather-data-store', 'data'),
     Output('alert-message', 'children'),
     Output('alert-message', 'color'),
     Output('alert-message', 'is_open')],
    [Input('fetch-weather-btn', 'n_clicks'),
     Input('interval-component', 'n_intervals')],
    [State('weather-period', 'value'),
     State('current-location', 'data'),
     State('start-date', 'date'),
     State('end-date', 'date')]
)
def fetch_weather_data(n_clicks, n_intervals, period, location, start_date, end_date):
    """Fetch weather data from API"""
    ctx = callback_context
    if not ctx.triggered:
        return dash.no_update, "", "", False
    
    trigger_id = ctx.triggered[0]['prop_id'].split('.')[0]
    
    if trigger_id != 'fetch-weather-btn' and trigger_id != 'interval-component':
        return dash.no_update, "", "", False
    
    if not WEATHER_AVAILABLE:
        return dash.no_update, "Weather fetcher not available!", "danger", True
    
    try:
        # Initialize fetcher
        fetcher = WeatherDataFetcher(
            latitude=location['lat'],
            longitude=location['lon']
        )
        
        # Fetch data based on period
        if period == 'custom' and start_date and end_date:
            df = fetcher.fetch_weather_data(
                period_type='custom',
                start_date=start_date,
                end_date=end_date,
                use_cache=True
            )
        else:
            df = fetcher.fetch_weather_data(
                period_type=period,
                use_cache=True
            )
        
        if df.empty:
            return dash.no_update, "No weather data retrieved!", "warning", True
        
        # Convert to dict for storage
        df['timestamp'] = df['timestamp'].dt.strftime('%Y-%m-%d %H:%M:%S')
        weather_data = df.to_dict('records')
        
        message = f"✅ Weather data loaded: {len(df)} hours, {df['timestamp'].min()} to {df['timestamp'].max()}"
        
        return weather_data, message, "success", True
        
    except Exception as e:
        return dash.no_update, f"Error fetching weather: {str(e)}", "danger", True

@app.callback(
    [Output('simulation-data-store', 'data'),
     Output('alert-message', 'children', allow_duplicate=True),
     Output('alert-message', 'color', allow_duplicate=True),
     Output('alert-message', 'is_open', allow_duplicate=True)],
    Input('run-simulation-btn', 'n_clicks'),
    [State('weather-data-store', 'data'),
     State('num-houses', 'value'),
     State('solar-penetration', 'value'),
     State('battery-capacity', 'value'),
     State('simulation-days', 'value'),
     State('current-location', 'data')],
    prevent_initial_call=True
)
def run_simulation(n_clicks, weather_data, num_houses, solar_pen, battery_cap, sim_days, location):
    """Run smart grid simulation"""
    if not SIMULATION_AVAILABLE:
        return dash.no_update, "Simulation module not available!", "danger", True
    
    try:
        # Create mock results for demonstration
        # In a real implementation, this would use the MicrogridSimulator
        print(f"Simulation requested: {num_houses} houses, {solar_pen*100}% solar, {battery_cap}kWh battery, {sim_days} days")
        
        # Generate mock simulation data
        if weather_data:
            df_weather = pd.DataFrame(weather_data)
            df_weather['timestamp'] = pd.to_datetime(df_weather['timestamp'])
            start_time = df_weather['timestamp'].min()
        else:
            start_time = datetime.now() - timedelta(days=sim_days)
        
        # Create time series
        timestamps = pd.date_range(start=start_time, periods=sim_days*96, freq='15T')  # 15-minute intervals
        
        # Generate mock simulation data
        sim_results = []
        for i, ts in enumerate(timestamps):
            hour = ts.hour
            minute = ts.minute
            
            # Mock load pattern (higher during day, lower at night)
            base_load = num_houses * np.random.normal(1.5, 0.3)
            
            # Daily pattern
            hour_of_day = hour + minute/60
            daily_factor = 0.5 + 0.5 * np.sin(2 * np.pi * (hour_of_day - 6) / 24)
            
            # Weekend effect
            day_of_week = ts.weekday()
            weekend_factor = 0.8 if day_of_week >= 5 else 1.0
            
            total_load = base_load * daily_factor * weekend_factor * np.random.uniform(0.9, 1.1)
            
            # Solar generation (if weather data available)
            if weather_data and i < len(df_weather):
                solar_irradiance = df_weather.iloc[i % len(df_weather)]['solar_irradiance']
                total_generation = solar_pen * num_houses * (solar_irradiance / 1000) * np.random.uniform(0.8, 1.2)
            else:
                # Mock solar generation
                if 6 <= hour <= 18:
                    solar_factor = np.sin(np.pi * (hour - 6) / 12)
                    total_generation = solar_pen * num_houses * 2.0 * solar_factor * np.random.uniform(0.8, 1.2)
                else:
                    total_generation = 0
            
            # Battery SOC (simple model)
            battery_soc = 0.5 + 0.3 * np.sin(2 * np.pi * i / (96 * 2))  # 2-day cycle
            
            # Grid import/export
            net_load = total_load - total_generation
            if net_load > 0:
                grid_import = net_load
                grid_export = 0
            else:
                grid_import = 0
                grid_export = -net_load
            
            # Battery power
            if hour in [17, 18, 19]:  # Evening peak - discharge
                battery_power = -min(battery_cap * 0.2, total_load * 0.3)
            elif hour in [2, 3, 4]:  # Night - charge
                battery_power = min(battery_cap * 0.1, 5)
            else:
                battery_power = 0
            
            # Electricity price (time-of-use)
            if 7 <= hour < 11 or 17 <= hour < 21:
                price = 0.25  # on-peak
            elif 11 <= hour < 17:
                price = 0.15  # mid-peak
            else:
                price = 0.10  # off-peak
            
            sim_results.append({
                'timestamp': ts.strftime('%Y-%m-%d %H:%M:%S'),
                'total_load': round(total_load, 2),
                'total_generation': round(total_generation, 2),
                'net_load': round(net_load, 2),
                'battery_soc': round(max(0, min(1, battery_soc)), 3),
                'battery_power': round(battery_power, 2),
                'grid_import': round(grid_import, 2),
                'grid_export': round(grid_export, 2),
                'price': price
            })
        
        message = f"✅ Simulation complete! Generated {len(sim_results)} timesteps"
        return sim_results, message, "success", True
        
    except Exception as e:
        import traceback
        print(f"Simulation error: {traceback.format_exc()}")
        return dash.no_update, f"Simulation error: {str(e)}", "danger", True

@app.callback(
    Output('tab-content', 'children'),
    Input('main-tabs', 'active_tab'),
    [State('weather-data-store', 'data'),
     State('simulation-data-store', 'data'),
     State('current-location', 'data')]
)
def render_tab_content(active_tab, weather_data, sim_data, location):
    """Render content based on active tab"""
    
    if active_tab == "tab-weather":
        return render_weather_tab(weather_data, location)
    
    elif active_tab == "tab-energy":
        return render_energy_tab(sim_data, weather_data)
    
    elif active_tab == "tab-analysis":
        return render_analysis_tab(sim_data, weather_data)
    
    elif active_tab == "tab-realtime":
        return render_realtime_tab()
    
    return html.Div("Select a tab")

def render_weather_tab(weather_data, location):
    """Render weather data visualization"""
    if not weather_data:
        return dbc.Alert("No weather data available. Fetch weather data first.", color="warning")
    
    try:
        df = pd.DataFrame(weather_data)
        df['timestamp'] = pd.to_datetime(df['timestamp'])  # Convert back to datetime
        
        # Create weather charts
        fig1 = go.Figure()
        
        # Temperature chart
        fig1.add_trace(go.Scatter(
            x=df['timestamp'],
            y=df['temperature'],
            mode='lines',
            name='Temperature',
            line=dict(color='red', width=2),
            yaxis='y'
        ))
        
        # Solar irradiance chart (secondary axis)
        fig1.add_trace(go.Scatter(
            x=df['timestamp'],
            y=df['solar_irradiance'],
            mode='lines',
            name='Solar Irradiance',
            line=dict(color='orange', width=2),
            yaxis='y2'
        ))
        
        fig1.update_layout(
            title=f'Weather Data - {location["lat"]:.4f}, {location["lon"]:.4f}',
            xaxis_title='Time',
            yaxis=dict(title='Temperature (°C)', side='left', color='red'),
            yaxis2=dict(title='Solar Irradiance (W/m²)', side='right', overlaying='y', color='orange'),
            hovermode='x unified',
            template='plotly_white',
            height=400
        )
        
        # Cloud and humidity chart
        fig2 = go.Figure()
        fig2.add_trace(go.Scatter(
            x=df['timestamp'],
            y=df['cloud_cover'] * 100,
            mode='lines',
            name='Cloud Cover',
            line=dict(color='gray', width=2),
            fill='tozeroy',
            fillcolor='rgba(128, 128, 128, 0.3)'
        ))
        fig2.add_trace(go.Scatter(
            x=df['timestamp'],
            y=df['humidity'],
            mode='lines',
            name='Humidity',
            line=dict(color='blue', width=2)
        ))
        
        fig2.update_layout(
            title='Cloud Cover and Humidity',
            xaxis_title='Time',
            yaxis_title='Percentage (%)',
            hovermode='x unified',
            template='plotly_white',
            height=300
        )
        
        # Wind chart
        fig3 = go.Figure()
        fig3.add_trace(go.Bar(
            x=df['timestamp'],
            y=df['wind_speed'],
            name='Wind Speed',
            marker_color='green'
        ))
        
        fig3.update_layout(
            title='Wind Speed',
            xaxis_title='Time',
            yaxis_title='Wind Speed (m/s)',
            hovermode='x unified',
            template='plotly_white',
            height=300
        )
        
        # Summary statistics
        stats = {
            'avg_temp': df['temperature'].mean(),
            'max_temp': df['temperature'].max(),
            'min_temp': df['temperature'].min(),
            'total_solar': df['solar_irradiance'].sum() / 1000,
            'avg_wind': df['wind_speed'].mean(),
            'cloudy_hours': (df['cloud_cover'] > 0.7).sum(),
            'clear_hours': (df['cloud_cover'] < 0.3).sum()
        }
        
        return dbc.Row([
            dbc.Col([
                dcc.Graph(figure=fig1, className='mb-4'),
                dbc.Row([
                    dbc.Col(dcc.Graph(figure=fig2), width=6),
                    dbc.Col(dcc.Graph(figure=fig3), width=6)
                ])
            ], width=12),
            
            # Statistics card
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("📈 Weather Statistics", className="bg-info text-white"),
                    dbc.CardBody([
                        html.Table([
                            html.Tr([html.Td("🌡️ Average Temperature:"), html.Td(f"{stats['avg_temp']:.1f} °C")]),
                            html.Tr([html.Td("🔥 Maximum Temperature:"), html.Td(f"{stats['max_temp']:.1f} °C")]),
                            html.Tr([html.Td("❄️ Minimum Temperature:"), html.Td(f"{stats['min_temp']:.1f} °C")]),
                            html.Tr([html.Td("☀️ Total Solar Irradiance:"), html.Td(f"{stats['total_solar']:.1f} kWh/m²")]),
                            html.Tr([html.Td("💨 Average Wind Speed:"), html.Td(f"{stats['avg_wind']:.1f} m/s")]),
                            html.Tr([html.Td("☁️ Cloudy Hours:"), html.Td(f"{stats['cloudy_hours']}")]),
                            html.Tr([html.Td("☀️ Clear Hours:"), html.Td(f"{stats['clear_hours']}")]),
                        ], className="table table-sm")
                    ])
                ], className="mt-4")
            ], width=12)
        ])
        
    except Exception as e:
        return dbc.Alert(f"Error rendering weather tab: {str(e)}", color="danger")

def render_energy_tab(sim_data, weather_data):
    """Render energy simulation visualization"""
    if not sim_data:
        return dbc.Alert("No simulation data available. Run simulation first.", color="warning")
    
    try:
        df = pd.DataFrame(sim_data)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Energy balance chart
        fig1 = go.Figure()
        fig1.add_trace(go.Scatter(
            x=df['timestamp'],
            y=df['total_load'],
            mode='lines',
            name='Total Load',
            line=dict(color='red', width=2)
        ))
        fig1.add_trace(go.Scatter(
            x=df['timestamp'],
            y=df['total_generation'],
            mode='lines',
            name='Solar Generation',
            line=dict(color='orange', width=2)
        ))
        fig1.add_trace(go.Scatter(
            x=df['timestamp'],
            y=df['battery_power'],
            mode='lines',
            name='Battery Power',
            line=dict(color='purple', width=2)
        ))
        
        fig1.update_layout(
            title='Energy Balance',
            xaxis_title='Time',
            yaxis_title='Power (kW)',
            hovermode='x unified',
            template='plotly_white',
            height=400
        )
        
        # Grid import/export chart
        fig2 = go.Figure()
        fig2.add_trace(go.Bar(
            x=df['timestamp'],
            y=df['grid_import'],
            name='Grid Import',
            marker_color='red'
        ))
        fig2.add_trace(go.Bar(
            x=df['timestamp'],
            y=df['grid_export'],
            name='Grid Export',
            marker_color='green'
        ))
        
        fig2.update_layout(
            title='Grid Import/Export',
            xaxis_title='Time',
            yaxis_title='Power (kW)',
            barmode='stack',
            hovermode='x unified',
            template='plotly_white',
            height=300
        )
        
        # Battery SOC chart
        fig3 = go.Figure()
        fig3.add_trace(go.Scatter(
            x=df['timestamp'],
            y=df['battery_soc'] * 100,
            mode='lines',
            name='Battery SOC',
            line=dict(color='purple', width=2),
            fill='tozeroy',
            fillcolor='rgba(128, 0, 128, 0.3)'
        ))
        
        fig3.update_layout(
            title='Battery State of Charge',
            xaxis_title='Time',
            yaxis_title='SOC (%)',
            yaxis_range=[0, 100],
            hovermode='x unified',
            template='plotly_white',
            height=300
        )
        
        # Calculate statistics
        timestep_hours = 15/60  # 15-minute timestep
        total_energy_kwh = df['total_load'].sum() * timestep_hours
        total_solar_kwh = df['total_generation'].sum() * timestep_hours
        peak_load = df['total_load'].max()
        avg_load = df['total_load'].mean()
        
        if total_solar_kwh > 0:
            self_consumption = min(total_solar_kwh, total_energy_kwh) / total_solar_kwh * 100
        else:
            self_consumption = 0
        
        # Electricity cost and revenue
        total_cost = (df['grid_import'] * df['price'] * timestep_hours).sum()
        total_revenue = (df['grid_export'] * 0.08 * timestep_hours).sum()  # 8 cent feed-in tariff
        
        return dbc.Row([
            dbc.Col([
                dcc.Graph(figure=fig1, className='mb-4'),
                dbc.Row([
                    dbc.Col(dcc.Graph(figure=fig2), width=6),
                    dbc.Col(dcc.Graph(figure=fig3), width=6)
                ])
            ], width=12),
            
            # Statistics card
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("📊 Simulation Statistics", className="bg-success text-white"),
                    dbc.CardBody([
                        html.Table([
                            html.Tr([html.Td("⚡ Total Energy Consumption:"), html.Td(f"{total_energy_kwh:.1f} kWh")]),
                            html.Tr([html.Td("☀️ Total Solar Generation:"), html.Td(f"{total_solar_kwh:.1f} kWh")]),
                            html.Tr([html.Td("🎯 Self-consumption Rate:"), html.Td(f"{self_consumption:.1f} %")]),
                            html.Tr([html.Td("📈 Peak Load:"), html.Td(f"{peak_load:.1f} kW")]),
                            html.Tr([html.Td("📊 Average Load:"), html.Td(f"{avg_load:.1f} kW")]),
                            html.Tr([html.Td("💵 Total Grid Cost:"), html.Td(f"${total_cost:.2f}")]),
                            html.Tr([html.Td("💰 Export Revenue:"), html.Td(f"${total_revenue:.2f}")]),
                            html.Tr([html.Td("🏦 Net Cost:"), html.Td(f"${total_cost - total_revenue:.2f}")]),
                        ], className="table table-sm")
                    ])
                ], className="mt-4")
            ], width=12)
        ])
        
    except Exception as e:
        return dbc.Alert(f"Error rendering energy tab: {str(e)}", color="danger")

def render_analysis_tab(sim_data, weather_data):
    """Render analysis and correlation visualizations"""
    if not sim_data or not weather_data:
        return dbc.Alert("Need both weather and simulation data for analysis.", color="warning")
    
    try:
        sim_df = pd.DataFrame(sim_data)
        weather_df = pd.DataFrame(weather_data)
        
        sim_df['timestamp'] = pd.to_datetime(sim_df['timestamp'])
        weather_df['timestamp'] = pd.to_datetime(weather_df['timestamp'])
        
        # Merge data
        merged = pd.merge_asof(sim_df.sort_values('timestamp'), 
                              weather_df.sort_values('timestamp'), 
                              on='timestamp')
        
        # Correlation heatmap
        corr_cols = ['total_load', 'total_generation', 'temperature', 
                    'solar_irradiance', 'cloud_cover', 'wind_speed', 'humidity']
        corr_data = merged[corr_cols].corr()
        
        fig1 = px.imshow(corr_data, 
                        text_auto='.2f',
                        color_continuous_scale='RdBu_r',
                        title='Feature Correlation Matrix')
        fig1.update_layout(height=500)
        
        # Load vs Temperature scatter
        fig2 = px.scatter(merged, 
                         x='temperature', 
                         y='total_load',
                         trendline='ols',
                         title='Load vs Temperature',
                         labels={'temperature': 'Temperature (°C)', 
                                'total_load': 'Load (kW)'})
        
        # Solar generation vs irradiance
        fig3 = px.scatter(merged, 
                         x='solar_irradiance', 
                         y='total_generation',
                         trendline='ols',
                         title='Solar Generation vs Irradiance',
                         labels={'solar_irradiance': 'Solar Irradiance (W/m²)', 
                                'total_generation': 'Generation (kW)'})
        
        return dbc.Row([
            dbc.Col([
                dcc.Graph(figure=fig1, className='mb-4'),
                dbc.Row([
                    dbc.Col(dcc.Graph(figure=fig2), width=6),
                    dbc.Col(dcc.Graph(figure=fig3), width=6)
                ])
            ], width=12)
        ])
        
    except Exception as e:
        return dbc.Alert(f"Error rendering analysis tab: {str(e)}", color="danger")

def render_realtime_tab():
    """Render real-time monitoring tab"""
    return dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("⏱️ Real-time Monitoring", className="bg-warning text-white"),
                dbc.CardBody([
                    html.Div([
                        html.H4("Coming Soon...", className="text-center"),
                        html.P("Real-time data streaming and monitoring will be available in the next update.", 
                              className="text-center text-muted"),
                        html.Div([
                            html.Img(src="https://via.placeholder.com/600x300?text=Real-time+Dashboard+Preview",
                                    className="img-fluid rounded")
                        ], className="text-center mt-3")
                    ])
                ])
            ])
        ], width=12)
    ])

@app.callback(
    [Output('weather-summary', 'children'),
     Output('current-temp', 'children'),
     Output('temp-range', 'children'),
     Output('current-solar', 'children'),
     Output('solar-total', 'children'),
     Output('current-wind', 'children'),
     Output('wind-max', 'children'),
     Output('current-clouds', 'children'),
     Output('clouds-avg', 'children'),
     Output('current-load', 'children'),
     Output('load-peak', 'children'),
     Output('current-soc', 'children')],
    [Input('weather-data-store', 'data'),
     Input('simulation-data-store', 'data')]
)
def update_summary_cards(weather_data, sim_data):
    """Update summary cards with current data"""
    
    # Default values
    default_values = {
        'temp': '-- °C', 'temp_range': '--',
        'solar': '-- W/m²', 'solar_total': '--',
        'wind': '-- m/s', 'wind_max': '--',
        'clouds': '-- %', 'clouds_avg': '--',
        'load': '-- kW', 'load_peak': '--',
        'soc': '-- %'
    }
    
    # Weather summary
    if weather_data:
        df = pd.DataFrame(weather_data)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Latest values
        latest = df.iloc[-1] if len(df) > 0 else None
        
        if latest is not None:
            default_values['temp'] = f"{latest['temperature']:.1f} °C"
            default_values['temp_range'] = f"{df['temperature'].min():.1f}°C - {df['temperature'].max():.1f}°C"
            default_values['solar'] = f"{latest['solar_irradiance']:.0f} W/m²"
            default_values['solar_total'] = f"Total: {df['solar_irradiance'].sum()/1000:.1f} kWh/m²"
            default_values['wind'] = f"{latest['wind_speed']:.1f} m/s"
            default_values['wind_max'] = f"Max: {df['wind_speed'].max():.1f} m/s"
            default_values['clouds'] = f"{latest['cloud_cover']*100:.0f} %"
            default_values['clouds_avg'] = f"Avg: {df['cloud_cover'].mean()*100:.0f} %"
    
    # Simulation summary
    if sim_data:
        df_sim = pd.DataFrame(sim_data)
        df_sim['timestamp'] = pd.to_datetime(df_sim['timestamp'])
        
        if len(df_sim) > 0:
            latest_sim = df_sim.iloc[-1]
            default_values['load'] = f"{latest_sim['total_load']:.1f} kW"
            default_values['load_peak'] = f"Peak: {df_sim['total_load'].max():.1f} kW"
            default_values['soc'] = f"{latest_sim['battery_soc']*100:.1f} %"
    
    # Create weather summary card content
    if weather_data:
        df = pd.DataFrame(weather_data)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        summary_content = [
            html.P(f"📅 Period: {df['timestamp'].min().strftime('%Y-%m-%d %H:%M')} to {df['timestamp'].max().strftime('%Y-%m-%d %H:%M')}"),
            html.P(f"⏱️ Data Points: {len(df)} hours"),
            html.P(f"🌡️ Temperature: {df['temperature'].mean():.1f}°C average"),
            html.P(f"☀️ Solar: {df['solar_irradiance'].max():.0f} W/m² peak"),
            html.P(f"☁️ Cloudiness: {(df['cloud_cover'].mean()*100):.0f}% average"),
        ]
    else:
        summary_content = [html.P("No weather data loaded. Click 'Fetch Weather Data' to begin.")]
    
    return (summary_content,
            default_values['temp'], default_values['temp_range'],
            default_values['solar'], default_values['solar_total'],
            default_values['wind'], default_values['wind_max'],
            default_values['clouds'], default_values['clouds_avg'],
            default_values['load'], default_values['load_peak'],
            default_values['soc'])

# Run the app
if __name__ == '__main__':
    app.run(debug=True, port=8050)