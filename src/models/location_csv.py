"""
Location CSV Manager - Handles location data initialization and CSV operations
Separates business logic from UI components
"""

import pandas as pd
import numpy as np
from pathlib import Path
import json
from datetime import datetime
from typing import Dict, List, Optional, Union
import logging

class LocationCSVManager:
    """Manages location data through CSV files"""
    
    def __init__(self, data_dir: str = "data/raw/location"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        # CSV file paths
        self.current_location_file = self.data_dir / "current_location.csv"
        self.geographic_settings_file = self.data_dir / "geographic_settings.csv"
        self.locations_database_file = self.data_dir / "locations_database.csv"
        self.climate_zones_file = self.data_dir / "climate_zones.csv"
        self.koppen_classifications_file = self.data_dir / "koppen_classifications.csv"
        self.regions_file = self.data_dir / "regions.csv"
        self.timezones_file = self.data_dir / "timezones.csv"
        
        # Initialize logger
        self.logger = logging.getLogger(__name__)
        
    def initialize_all_csvs(self) -> bool:
        """Initialize all CSV files with default data if they don't exist"""
        try:
            self.logger.info("Initializing location CSV files...")
            
            # Initialize each CSV file
            results = [
                self.initialize_current_location(),
                self.initialize_geographic_settings(),
                self.initialize_locations_database(),
                self.initialize_climate_zones(),
                self.initialize_koppen_classifications(),
                self.initialize_regions(),
                self.initialize_timezones()
            ]
            
            success = all(results)
            
            if success:
                self.logger.info("All location CSV files initialized successfully")
                self.create_initialization_summary()
            else:
                self.logger.warning("Some location CSV files failed to initialize")
                
            return success
            
        except Exception as e:
            self.logger.error(f"Error initializing location CSV files: {str(e)}")
            return False
    
    def initialize_current_location(self) -> bool:
        """Initialize current location CSV"""
        try:
            if not self.current_location_file.exists():
                # Default current location data (New York)
                data = {
                    'location_name': ['🗽 New York Microgrid'],
                    'city': ['New York'],
                    'country': ['🇺🇸 USA'],
                    'region': ['🌎 North America'],
                    'description': ['Smart grid simulation for urban microgrid'],
                    'created_at': [datetime.now().isoformat()],
                    'updated_at': [datetime.now().isoformat()],
                    'is_active': [True]
                }
                
                df = pd.DataFrame(data)
                df.to_csv(self.current_location_file, index=False)
                self.logger.info(f"Created {self.current_location_file}")
                return True
            return True  # File already exists
        except Exception as e:
            self.logger.error(f"Error initializing current location: {str(e)}")
            return False
    
    def initialize_geographic_settings(self) -> bool:
        """Initialize geographic settings CSV"""
        try:
            if not self.geographic_settings_file.exists():
                # Default geographic settings
                data = {
                    'latitude': [40.7128],
                    'longitude': [-74.0060],
                    'elevation_m': [10],
                    'timezone': ['🇺🇸 America/New_York'],
                    'utc_offset_hours': [-5],
                    'timezone_mode': ['preset'],  # 'preset' or 'auto'
                    'last_coordinates_update': [datetime.now().isoformat()],
                    'coordinates_source': ['manual']  # 'manual', 'map', 'gps'
                }
                
                df = pd.DataFrame(data)
                df.to_csv(self.geographic_settings_file, index=False)
                self.logger.info(f"Created {self.geographic_settings_file}")
                return True
            return True
        except Exception as e:
            self.logger.error(f"Error initializing geographic settings: {str(e)}")
            return False
    
    def initialize_locations_database(self) -> bool:
        """Initialize locations database CSV"""
        try:
            if not self.locations_database_file.exists():
                # Default locations database
                data = {
                    'location_name': [
                        '🗽 New York Microgrid',
                        '🏰 London Test Grid',
                        '🗼 Tokyo Smart Grid',
                        '🎡 Sydney Renewable',
                        '🇩🇪 Berlin Microgrid',
                        '🌞 California Solar Farm',
                        '💨 Texas Wind Grid',
                        '☀️ Dubai Solar Project'
                    ],
                    'city': [
                        'New York',
                        'London',
                        'Tokyo',
                        'Sydney',
                        'Berlin',
                        'Los Angeles',
                        'Austin',
                        'Dubai'
                    ],
                    'country': [
                        '🇺🇸 USA',
                        '🇬🇧 UK',
                        '🇯🇵 Japan',
                        '🇦🇺 Australia',
                        '🇩🇪 Germany',
                        '🇺🇸 USA',
                        '🇺🇸 USA',
                        '🇦🇪 UAE'
                    ],
                    'latitude': [
                        40.7128,
                        51.5074,
                        35.6762,
                        -33.8688,
                        52.5200,
                        34.0522,
                        30.2672,
                        25.2048
                    ],
                    'longitude': [
                        -74.0060,
                        -0.1278,
                        139.6503,
                        151.2093,
                        13.4050,
                        -118.2437,
                        -97.7431,
                        55.2708
                    ],
                    'description': [
                        'Smart grid simulation for urban microgrid',
                        'UK test grid for renewable integration',
                        'Advanced smart grid in metropolitan Tokyo',
                        'Renewable energy project in Sydney',
                        'German microgrid with battery storage',
                        'Large-scale solar farm in California',
                        'Wind-powered grid in Texas',
                        'Solar project in desert environment'
                    ],
                    'is_preset': [True] * 8,
                    'created_at': [datetime.now().isoformat()] * 8,
                    'last_used': [datetime.now().isoformat()] * 8
                }
                
                df = pd.DataFrame(data)
                df.to_csv(self.locations_database_file, index=False)
                self.logger.info(f"Created {self.locations_database_file}")
                return True
            return True
        except Exception as e:
            self.logger.error(f"Error initializing locations database: {str(e)}")
            return False
    
    def initialize_climate_zones(self) -> bool:
        """Initialize climate zones CSV"""
        try:
            if not self.climate_zones_file.exists():
                # Climate zones data
                data = {
                    'climate_zone': [
                        '🌴 Tropical',
                        '🏜️ Arid/Desert',
                        '🌤️ Temperate',
                        '❄️ Continental',
                        '🧊 Polar',
                        '🍋 Mediterranean',
                        '🌴 Subtropical',
                        '⛰️ Highland'
                    ],
                    'description': [
                        'Hot and humid year-round, near equator',
                        'Dry with little precipitation, extreme temperatures',
                        'Moderate temperatures with distinct seasons',
                        'Large temperature differences between seasons',
                        'Cold year-round, near poles or high altitudes',
                        'Hot, dry summers and mild, wet winters',
                        'Similar to tropical but with cooler winters',
                        'Climate varies with elevation, mountainous regions'
                    ],
                    'avg_temp_min_c': [20, -5, -10, -20, -30, 5, 10, -5],
                    'avg_temp_max_c': [35, 50, 30, 35, 10, 40, 35, 25],
                    'avg_precipitation_mm': [2000, 250, 1000, 750, 250, 500, 1500, 1000],
                    'typical_latitudes': [
                        '0°-23.5°',
                        '15°-35°',
                        '30°-60°',
                        '40°-70°',
                        '60°-90°',
                        '30°-45°',
                        '23.5°-40°',
                        'Varies with elevation'
                    ]
                }
                
                df = pd.DataFrame(data)
                df.to_csv(self.climate_zones_file, index=False)
                self.logger.info(f"Created {self.climate_zones_file}")
                return True
            return True
        except Exception as e:
            self.logger.error(f"Error initializing climate zones: {str(e)}")
            return False
    
    def initialize_koppen_classifications(self) -> bool:
        """Initialize Köppen classifications CSV"""
        try:
            if not self.koppen_classifications_file.exists():
                # Köppen-Geiger climate classification system
                data = {
                    'koppen_code': [
                        'Af', 'Am', 'Aw', 'BWh', 'BWk', 'BSh', 'BSk',
                        'Cfa', 'Cfb', 'Cfc', 'Csa', 'Csb', 'Cwa', 'Cwb',
                        'Dfa', 'Dfb', 'Dfc', 'Dfd', 'ET', 'EF'
                    ],
                    'display_name': [
                        '🌴 Af - Tropical rainforest',
                        '🌧️ Am - Tropical monsoon',
                        '🌿 Aw - Tropical savanna',
                        '🔥 BWh - Hot desert',
                        '❄️ BWk - Cold desert',
                        '🏜️ BSh - Hot semi-arid',
                        '🌵 BSk - Cold semi-arid',
                        '🌳 Cfa - Humid subtropical',
                        '🌊 Cfb - Temperate oceanic',
                        '🌫️ Cfc - Subpolar oceanic',
                        '☀️ Csa - Hot-summer Mediterranean',
                        '🌤️ Csb - Warm-summer Mediterranean',
                        '🌦️ Cwa - Monsoon-influenced humid subtropical',
                        '⛰️ Cwb - Subtropical highland',
                        '🔥 Dfa - Hot-summer humid continental',
                        '🌡️ Dfb - Warm-summer humid continental',
                        '❄️ Dfc - Subarctic',
                        '🥶 Dfd - Extremely cold subarctic',
                        '🏔️ ET - Tundra',
                        '🧊 EF - Ice cap'
                    ],
                    'description': [
                        'Tropical rainforest climate',
                        'Tropical monsoon climate',
                        'Tropical savanna climate',
                        'Hot desert climate',
                        'Cold desert climate',
                        'Hot semi-arid climate',
                        'Cold semi-arid climate',
                        'Humid subtropical climate',
                        'Temperate oceanic climate',
                        'Subpolar oceanic climate',
                        'Hot-summer Mediterranean climate',
                        'Warm-summer Mediterranean climate',
                        'Monsoon-influenced humid subtropical',
                        'Subtropical highland climate',
                        'Hot-summer humid continental',
                        'Warm-summer humid continental',
                        'Subarctic climate',
                        'Extremely cold subarctic',
                        'Tundra climate',
                        'Ice cap climate'
                    ],
                    'temperature_criteria_c': [
                        'All months > 18°C',
                        'All months > 18°C, short dry season',
                        'All months > 18°C, winter dry season',
                        'Arid, hot',
                        'Arid, cold',
                        'Semi-arid, hot',
                        'Semi-arid, cold',
                        'Coldest month > 0°C, warmest > 22°C',
                        'Coldest month > 0°C, warmest < 22°C',
                        'Coldest month > 0°C, warmest < 10°C',
                        'Coldest month > 0°C, dry summer',
                        'Coldest month > 0°C, dry summer, warmest < 22°C',
                        'Coldest month > 0°C, dry winter',
                        'Coldest month > 0°C, dry winter, warmest < 22°C',
                        'Coldest month < 0°C, warmest > 22°C',
                        'Coldest month < 0°C, warmest < 22°C',
                        'Coldest month < 0°C, warmest > 10°C',
                        'Coldest month < -38°C, warmest > 10°C',
                        'Warmest month < 10°C',
                        'All months < 0°C'
                    ],
                    'precipitation_criteria_mm': [
                        '> 60 monthly',
                        '> 1000 annual',
                        '< 60 in driest month',
                        '< 250 annual',
                        '< 250 annual',
                        '250-500 annual',
                        '250-500 annual',
                        'No dry season',
                        'No dry season',
                        'No dry season',
                        'Dry summer',
                        'Dry summer',
                        'Dry winter',
                        'Dry winter',
                        'No dry season',
                        'No dry season',
                        'No dry season',
                        'No dry season',
                        '< 250 annual',
                        '< 250 annual'
                    ]
                }
                
                df = pd.DataFrame(data)
                df.to_csv(self.koppen_classifications_file, index=False)
                self.logger.info(f"Created {self.koppen_classifications_file}")
                return True
            return True
        except Exception as e:
            self.logger.error(f"Error initializing Köppen classifications: {str(e)}")
            return False
    
    def initialize_regions(self) -> bool:
        """Initialize regions CSV"""
        try:
            if not self.regions_file.exists():
                # World regions data
                data = {
                    'region_name': [
                        '🌎 North America',
                        '🇪🇺 Europe',
                        '🌏 Asia',
                        '🇧🇷 South America',
                        '🌍 Africa',
                        '🇦🇺 Australia/Oceania',
                        '🇸🇦 Middle East'
                    ],
                    'description': [
                        'United States, Canada, Mexico',
                        'European Union and surrounding countries',
                        'East Asia, Southeast Asia, South Asia',
                        'Latin American countries',
                        'African continent',
                        'Australia, New Zealand, Pacific Islands',
                        'Middle Eastern and Gulf countries'
                    ],
                    'country_count': [23, 44, 48, 12, 54, 14, 17],
                    'area_sq_km_million': [24.71, 10.18, 44.58, 17.84, 30.37, 8.56, 6.96],
                    'population_million': [592, 747, 4695, 434, 1417, 45, 471],
                    'timezone_range': [
                        'UTC-10 to UTC+0',
                        'UTC-1 to UTC+5',
                        'UTC+2 to UTC+12',
                        'UTC-5 to UTC-2',
                        'UTC-1 to UTC+4',
                        'UTC+8 to UTC+14',
                        'UTC+2 to UTC+4'
                    ]
                }
                
                df = pd.DataFrame(data)
                df.to_csv(self.regions_file, index=False)
                self.logger.info(f"Created {self.regions_file}")
                return True
            return True
        except Exception as e:
            self.logger.error(f"Error initializing regions: {str(e)}")
            return False
    
    def initialize_timezones(self) -> bool:
        """Initialize timezones CSV"""
        try:
            if not self.timezones_file.exists():
                # Common timezones data
                data = {
                    'timezone_display': [
                        '🇺🇸 America/New_York',
                        '🇺🇸 America/Chicago',
                        '🇺🇸 America/Denver',
                        '🇺🇸 America/Los_Angeles',
                        '🇬🇧 Europe/London',
                        '🇫🇷 Europe/Paris',
                        '🇩🇪 Europe/Berlin',
                        '🇯🇵 Asia/Tokyo',
                        '🇨🇳 Asia/Shanghai',
                        '🇦🇺 Australia/Sydney'
                    ],
                    'timezone_id': [
                        'America/New_York',
                        'America/Chicago',
                        'America/Denver',
                        'America/Los_Angeles',
                        'Europe/London',
                        'Europe/Paris',
                        'Europe/Berlin',
                        'Asia/Tokyo',
                        'Asia/Shanghai',
                        'Australia/Sydney'
                    ],
                    'utc_offset': ['-05:00', '-06:00', '-07:00', '-08:00', '+00:00', '+01:00', 
                                  '+01:00', '+09:00', '+08:00', '+10:00'],
                    'utc_offset_hours': [-5, -6, -7, -8, 0, 1, 1, 9, 8, 10],
                    'dst_observed': [True, True, True, True, True, True, True, False, False, True],
                    'dst_name': [
                        'EDT',
                        'CDT',
                        'MDT',
                        'PDT',
                        'BST',
                        'CEST',
                        'CEST',
                        'No DST',
                        'No DST',
                        'AEDT'
                    ],
                    'countries': [
                        'USA (Eastern), Canada, Caribbean',
                        'USA (Central), Canada, Mexico',
                        'USA (Mountain), Canada, Mexico',
                        'USA (Pacific), Canada',
                        'UK, Ireland, Portugal',
                        'France, Germany, Spain, Italy',
                        'Germany, Austria, Switzerland',
                        'Japan',
                        'China',
                        'Australia (Eastern)'
                    ]
                }
                
                df = pd.DataFrame(data)
                df.to_csv(self.timezones_file, index=False)
                self.logger.info(f"Created {self.timezones_file}")
                return True
            return True
        except Exception as e:
            self.logger.error(f"Error initializing timezones: {str(e)}")
            return False
    
    def create_initialization_summary(self):
        """Create a summary JSON file of initialization"""
        summary = {
            'initialization_date': datetime.now().isoformat(),
            'files_created': [
                str(self.current_location_file),
                str(self.geographic_settings_file),
                str(self.locations_database_file),
                str(self.climate_zones_file),
                str(self.koppen_classifications_file),
                str(self.regions_file),
                str(self.timezones_file)
            ],
            'file_sizes': {},
            'record_counts': {}
        }
        
        # Collect file sizes and record counts
        for file_path in summary['files_created']:
            path = Path(file_path)
            if path.exists():
                summary['file_sizes'][path.name] = path.stat().st_size
                try:
                    df = pd.read_csv(path)
                    summary['record_counts'][path.name] = len(df)
                except:
                    summary['record_counts'][path.name] = 0
        
        # Save summary
        summary_file = self.data_dir / "initialization_summary.json"
        with open(summary_file, 'w') as f:
            json.dump(summary, f, indent=2)
        
        self.logger.info(f"Created initialization summary: {summary_file}")
    
    def load_current_location(self) -> Dict:
        """Load current location data"""
        try:
            if not self.current_location_file.exists():
                self.initialize_current_location()
            
            df = pd.read_csv(self.current_location_file)
            if len(df) > 0:
                return df.iloc[0].to_dict()
            return {}
        except Exception as e:
            self.logger.error(f"Error loading current location: {str(e)}")
            return {}
    
    def save_current_location(self, location_data: Dict) -> bool:
        """Save current location data"""
        try:
            # Update timestamps
            location_data['updated_at'] = datetime.now().isoformat()
            if 'created_at' not in location_data:
                location_data['created_at'] = datetime.now().isoformat()
            
            df = pd.DataFrame([location_data])
            df.to_csv(self.current_location_file, index=False)
            self.logger.info(f"Saved current location to {self.current_location_file}")
            return True
        except Exception as e:
            self.logger.error(f"Error saving current location: {str(e)}")
            return False
    
    def load_geographic_settings(self) -> Dict:
        """Load geographic settings"""
        try:
            if not self.geographic_settings_file.exists():
                self.initialize_geographic_settings()
            
            df = pd.read_csv(self.geographic_settings_file)
            if len(df) > 0:
                return df.iloc[0].to_dict()
            return {}
        except Exception as e:
            self.logger.error(f"Error loading geographic settings: {str(e)}")
            return {}
    
    def save_geographic_settings(self, settings_data: Dict) -> bool:
        """Save geographic settings"""
        try:
            settings_data['last_coordinates_update'] = datetime.now().isoformat()
            
            df = pd.DataFrame([settings_data])
            df.to_csv(self.geographic_settings_file, index=False)
            self.logger.info(f"Saved geographic settings to {self.geographic_settings_file}")
            return True
        except Exception as e:
            self.logger.error(f"Error saving geographic settings: {str(e)}")
            return False
    
    def load_locations_database(self) -> List[Dict]:
        """Load locations database"""
        try:
            if not self.locations_database_file.exists():
                self.initialize_locations_database()
            
            df = pd.read_csv(self.locations_database_file)
            return df.to_dict('records')
        except Exception as e:
            self.logger.error(f"Error loading locations database: {str(e)}")
            return []
    
    def save_locations_database(self, locations: List[Dict]) -> bool:
        """Save locations database"""
        try:
            # Update timestamps for existing locations
            current_locations = self.load_locations_database()
            current_names = {loc.get('location_name') for loc in current_locations if 'location_name' in loc}
            
            for location in locations:
                if location.get('location_name') in current_names:
                    location['last_used'] = datetime.now().isoformat()
                else:
                    location['created_at'] = datetime.now().isoformat()
                    location['last_used'] = datetime.now().isoformat()
            
            df = pd.DataFrame(locations)
            df.to_csv(self.locations_database_file, index=False)
            self.logger.info(f"Saved {len(locations)} locations to database")
            return True
        except Exception as e:
            self.logger.error(f"Error saving locations database: {str(e)}")
            return False
    
    def add_location_to_database(self, location_data: Dict) -> bool:
        """Add a single location to database"""
        try:
            locations = self.load_locations_database()
            
            # Add new location
            location_data['created_at'] = datetime.now().isoformat()
            location_data['last_used'] = datetime.now().isoformat()
            location_data['is_preset'] = location_data.get('is_preset', False)
            
            locations.append(location_data)
            return self.save_locations_database(locations)
        except Exception as e:
            self.logger.error(f"Error adding location to database: {str(e)}")
            return False
    
    def remove_location_from_database(self, location_name: str) -> bool:
        """Remove a location from database"""
        try:
            locations = self.load_locations_database()
            
            # Filter out the location to remove
            filtered_locations = [
                loc for loc in locations 
                if loc.get('location_name') != location_name
            ]
            
            if len(filtered_locations) < len(locations):
                return self.save_locations_database(filtered_locations)
            return False  # Location not found
        except Exception as e:
            self.logger.error(f"Error removing location from database: {str(e)}")
            return False
    
    def load_climate_zones(self) -> List[Dict]:
        """Load climate zones"""
        try:
            if not self.climate_zones_file.exists():
                self.initialize_climate_zones()
            
            df = pd.read_csv(self.climate_zones_file)
            return df.to_dict('records')
        except Exception as e:
            self.logger.error(f"Error loading climate zones: {str(e)}")
            return []
    
    def load_koppen_classifications(self) -> List[Dict]:
        """Load Köppen classifications"""
        try:
            if not self.koppen_classifications_file.exists():
                self.initialize_koppen_classifications()
            
            df = pd.read_csv(self.koppen_classifications_file)
            return df.to_dict('records')
        except Exception as e:
            self.logger.error(f"Error loading Köppen classifications: {str(e)}")
            return []
    
    def load_regions(self) -> List[Dict]:
        """Load regions"""
        try:
            if not self.regions_file.exists():
                self.initialize_regions()
            
            df = pd.read_csv(self.regions_file)
            return df.to_dict('records')
        except Exception as e:
            self.logger.error(f"Error loading regions: {str(e)}")
            return []
    
    def load_timezones(self) -> List[Dict]:
        """Load timezones"""
        try:
            if not self.timezones_file.exists():
                self.initialize_timezones()
            
            df = pd.read_csv(self.timezones_file)
            return df.to_dict('records')
        except Exception as e:
            self.logger.error(f"Error loading timezones: {str(e)}")
            return []
    
    def get_all_configuration(self) -> Dict:
        """Get all location configuration data"""
        try:
            return {
                'current_location': self.load_current_location(),
                'geographic_settings': self.load_geographic_settings(),
                'locations_database': self.load_locations_database(),
                'climate_zones': self.load_climate_zones(),
                'koppen_classifications': self.load_koppen_classifications(),
                'regions': self.load_regions(),
                'timezones': self.load_timezones()
            }
        except Exception as e:
            self.logger.error(f"Error getting all configuration: {str(e)}")
            return {}
    
    def save_all_configuration(self, config_data: Dict) -> bool:
        """Save all location configuration data"""
        try:
            results = []
            
            if 'current_location' in config_data:
                results.append(self.save_current_location(config_data['current_location']))
            
            if 'geographic_settings' in config_data:
                results.append(self.save_geographic_settings(config_data['geographic_settings']))
            
            if 'locations_database' in config_data:
                results.append(self.save_locations_database(config_data['locations_database']))
            
            # Climate zones, Köppen, regions, and timezones are read-only reference data
            # They're not saved from UI changes
            
            return all(results)
        except Exception as e:
            self.logger.error(f"Error saving all configuration: {str(e)}")
            return False
    
    def get_location_by_coordinates(self, latitude: float, longitude: float, tolerance: float = 0.1) -> Optional[Dict]:
        """Find location by coordinates within tolerance"""
        try:
            locations = self.load_locations_database()
            
            for location in locations:
                lat = float(location.get('latitude', 0))
                lon = float(location.get('longitude', 0))
                
                if (abs(lat - latitude) <= tolerance and 
                    abs(lon - longitude) <= tolerance):
                    return location
            
            return None
        except Exception as e:
            self.logger.error(f"Error finding location by coordinates: {str(e)}")
            return None
    
    def export_locations_to_json(self, output_path: str) -> bool:
        """Export locations database to JSON file"""
        try:
            locations = self.load_locations_database()
            current_location = self.load_current_location()
            geographic_settings = self.load_geographic_settings()
            
            export_data = {
                'export_date': datetime.now().isoformat(),
                'current_location': current_location,
                'geographic_settings': geographic_settings,
                'locations': locations,
                'total_locations': len(locations)
            }
            
            output_path = Path(output_path)
            with open(output_path, 'w') as f:
                json.dump(export_data, f, indent=2)
            
            self.logger.info(f"Exported {len(locations)} locations to {output_path}")
            return True
        except Exception as e:
            self.logger.error(f"Error exporting locations: {str(e)}")
            return False
    
    def import_locations_from_json(self, import_path: str) -> bool:
        """Import locations from JSON file"""
        try:
            import_path = Path(import_path)
            if not import_path.exists():
                self.logger.error(f"Import file not found: {import_path}")
                return False
            
            with open(import_path, 'r') as f:
                import_data = json.load(f)
            
            results = []
            
            if 'current_location' in import_data:
                results.append(self.save_current_location(import_data['current_location']))
            
            if 'geographic_settings' in import_data:
                results.append(self.save_geographic_settings(import_data['geographic_settings']))
            
            if 'locations' in import_data:
                # Merge with existing locations
                existing_locations = self.load_locations_database()
                existing_names = {loc.get('location_name') for loc in existing_locations if 'location_name' in loc}
                
                new_locations = []
                for location in import_data['locations']:
                    if location.get('location_name') not in existing_names:
                        new_locations.append(location)
                
                if new_locations:
                    results.append(self.save_locations_database(existing_locations + new_locations))
                    self.logger.info(f"Imported {len(new_locations)} new locations")
                else:
                    self.logger.info("No new locations to import")
                    results.append(True)
            
            return all(results)
        except Exception as e:
            self.logger.error(f"Error importing locations: {str(e)}")
            return False


# Singleton instance for easy access
_location_csv_manager = None

def get_location_csv_manager(data_dir: str = "data/raw/location") -> LocationCSVManager:
    """Get singleton instance of LocationCSVManager"""
    global _location_csv_manager
    if _location_csv_manager is None:
        _location_csv_manager = LocationCSVManager(data_dir)
    return _location_csv_manager


def initialize_location_data(data_dir: str = "data/raw/location") -> bool:
    """Convenience function to initialize all location data"""
    manager = get_location_csv_manager(data_dir)
    return manager.initialize_all_csvs()
