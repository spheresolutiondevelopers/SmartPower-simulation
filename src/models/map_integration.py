"""
Map Integration Module - Real implementation with actual APIs
"""

import requests
from typing import Dict, List, Optional, Tuple
import json
from dataclasses import dataclass, asdict
import logging
from pathlib import Path
import time
from datetime import datetime
import os

@dataclass
class GeoLocation:
    """Represents a geographic location"""
    name: str
    latitude: float
    longitude: float
    address: str = ""
    city: str = ""
    country: str = ""
    country_code: str = ""
    region: str = ""
    timezone: str = ""
    elevation: float = 0.0
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'GeoLocation':
        """Create from dictionary"""
        return cls(**data)

class MapLocationSelector:
    """Handles location selection from maps and geocoding services with REAL APIs"""
    
    def __init__(self, cache_dir: str = "data/map_cache"):
        self.logger = logging.getLogger(__name__)
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        # Last request time for rate limiting
        self.last_request_time = 0
        
        # Available geocoding services
        self.services = {
            'nominatim': {
                'name': 'OpenStreetMap Nominatim',
                'url': 'https://nominatim.openstreetmap.org',
                'reverse_url': 'https://nominatim.openstreetmap.org/reverse',
                'search_url': 'https://nominatim.openstreetmap.org/search',
                'rate_limit': 1.0,  # 1 second between requests
                'requires_key': False,
                'is_available': True
            },
            'open_meteo': {
                'name': 'Open-Meteo Geocoding',
                'url': 'https://geocoding-api.open-meteo.com/v1',
                'search_url': 'https://geocoding-api.open-meteo.com/v1/search',
                'rate_limit': 0.1,  # 100ms
                'requires_key': False,
                'is_available': True
            },
            'google_maps': {
                'name': 'Google Maps API',
                'url': 'https://maps.googleapis.com/maps/api',
                'geocode_url': 'https://maps.googleapis.com/maps/api/geocode/json',
                'requires_key': True,
                'api_key': os.getenv('GOOGLE_MAPS_API_KEY', ''),
                'is_available': bool(os.getenv('GOOGLE_MAPS_API_KEY'))
            },
            'positionstack': {
                'name': 'PositionStack',
                'url': 'http://api.positionstack.com/v1',
                'forward_url': 'http://api.positionstack.com/v1/forward',
                'reverse_url': 'http://api.positionstack.com/v1/reverse',
                'requires_key': True,
                'api_key': os.getenv('POSITIONSTACK_API_KEY', ''),
                'is_available': bool(os.getenv('POSITIONSTACK_API_KEY'))
            }
        }
        
        # Primary service (will try others if this fails)
        self.primary_service = 'nominatim'
        self.fallback_service = 'open_meteo'
        
        # Cache for recent requests
        self.geocode_cache = {}
        self.reverse_cache = {}
        self.max_cache_size = 100
        
        # Test service availability
        self._test_service_availability()
    
    def _test_service_availability(self):
        """Test which services are available"""
        self.logger.info("Testing geocoding service availability...")
        
        # Test Nominatim
        try:
            test_params = {'q': 'test', 'format': 'json', 'limit': 1}
            headers = {'User-Agent': 'SmartGridOptimization/1.0'}
            
            response = requests.get(
                self.services['nominatim']['search_url'],
                params=test_params,
                headers=headers,
                timeout=5
            )
            self.services['nominatim']['is_available'] = (response.status_code == 200)
            self.logger.info(f"Nominatim available: {self.services['nominatim']['is_available']}")
        except:
            self.services['nominatim']['is_available'] = False
            self.logger.warning("Nominatim not available")
        
        # Test Open-Meteo
        try:
            test_params = {'name': 'test', 'count': 1}
            response = requests.get(
                self.services['open_meteo']['search_url'],
                params=test_params,
                timeout=5
            )
            self.services['open_meteo']['is_available'] = (response.status_code == 200)
            self.logger.info(f"Open-Meteo available: {self.services['open_meteo']['is_available']}")
        except:
            self.services['open_meteo']['is_available'] = False
            self.logger.warning("Open-Meteo not available")
    
    def _rate_limit(self, service_name: str):
        """Implement rate limiting for API calls"""
        service = self.services.get(service_name)
        if service and 'rate_limit' in service:
            current_time = time.time()
            time_since_last = current_time - self.last_request_time
            wait_time = service['rate_limit'] - time_since_last
            
            if wait_time > 0:
                time.sleep(wait_time)
            
            self.last_request_time = time.time()
    
    def _get_cache_key(self, service: str, operation: str, params: Dict) -> str:
        """Generate cache key for request"""
        import hashlib
        param_str = json.dumps(params, sort_keys=True)
        key_str = f"{service}:{operation}:{param_str}"
        return hashlib.md5(key_str.encode()).hexdigest()
    
    def _get_from_cache(self, cache_key: str, cache_dict: Dict, max_age_seconds: int = 3600) -> Optional[Dict]:
        """Get item from cache with expiration"""
        if cache_key in cache_dict:
            cache_time, data = cache_dict[cache_key]
            if time.time() - cache_time < max_age_seconds:
                return data
            else:
                # Remove expired cache entry
                del cache_dict[cache_key]
        return None
    
    def _add_to_cache(self, cache_key: str, data: Dict, cache_dict: Dict):
        """Add item to cache"""
        if len(cache_dict) >= self.max_cache_size:
            # Remove oldest entry
            oldest_key = next(iter(cache_dict))
            del cache_dict[oldest_key]
        
        cache_dict[cache_key] = (time.time(), data)
    
    def get_coordinates_from_address(self, address: str, service: str = None) -> Optional[GeoLocation]:
        """Get coordinates from address using real APIs"""
        if not address or not address.strip():
            return None
        
        # Try specified service or primary service
        service_name = service or self.primary_service
        
        # Check cache first
        cache_key = self._get_cache_key(service_name, 'geocode', {'address': address})
        cached = self._get_from_cache(cache_key, self.geocode_cache)
        if cached:
            return GeoLocation.from_dict(cached)
        
        # Rate limit
        self._rate_limit(service_name)
        
        try:
            if service_name == 'nominatim' and self.services['nominatim']['is_available']:
                location = self._nominatim_geocode(address)
            elif service_name == 'open_meteo' and self.services['open_meteo']['is_available']:
                location = self._openmeteo_geocode(address)
            elif service_name == 'google_maps' and self.services['google_maps']['is_available']:
                location = self._google_geocode(address)
            elif service_name == 'positionstack' and self.services['positionstack']['is_available']:
                location = self._positionstack_geocode(address)
            else:
                # Try fallback
                self.logger.warning(f"Service {service_name} not available, trying fallback")
                return self.get_coordinates_from_address(address, self.fallback_service)
            
            if location:
                # Cache the result
                self._add_to_cache(cache_key, location.to_dict(), self.geocode_cache)
            
            return location
            
        except Exception as e:
            self.logger.error(f"Error in forward geocoding ({service_name}): {str(e)}")
            
            # Try fallback service
            if service_name != self.fallback_service and self.services[self.fallback_service]['is_available']:
                self.logger.info(f"Trying fallback service: {self.fallback_service}")
                return self.get_coordinates_from_address(address, self.fallback_service)
            
            return None
    
    def get_address_from_coordinates(self, latitude: float, longitude: float, service: str = None) -> Optional[GeoLocation]:
        """Get address from coordinates using real APIs"""
        # Check cache first
        cache_key = self._get_cache_key(service or self.primary_service, 'reverse', 
                                       {'lat': latitude, 'lon': longitude})
        cached = self._get_from_cache(cache_key, self.reverse_cache)
        if cached:
            return GeoLocation.from_dict(cached)
        
        # Try primary service
        service_name = service or self.primary_service
        self._rate_limit(service_name)
        
        try:
            if service_name == 'nominatim' and self.services['nominatim']['is_available']:
                location = self._nominatim_reverse_geocode(latitude, longitude)
            elif service_name == 'google_maps' and self.services['google_maps']['is_available']:
                location = self._google_reverse_geocode(latitude, longitude)
            elif service_name == 'positionstack' and self.services['positionstack']['is_available']:
                location = self._positionstack_reverse_geocode(latitude, longitude)
            else:
                # Open-Meteo doesn't have reverse geocoding, use Nominatim as fallback
                if self.services['nominatim']['is_available']:
                    location = self._nominatim_reverse_geocode(latitude, longitude)
                else:
                    return None
            
            if location:
                # Get timezone and elevation
                location.timezone = self.get_timezone_from_coordinates(latitude, longitude)
                location.elevation = self.get_elevation_from_coordinates(latitude, longitude)
                
                # Cache the result
                self._add_to_cache(cache_key, location.to_dict(), self.reverse_cache)
            
            return location
            
        except Exception as e:
            self.logger.error(f"Error in reverse geocoding ({service_name}): {str(e)}")
            return None
    
    def _nominatim_geocode(self, address: str) -> Optional[GeoLocation]:
        """Geocode using Nominatim (OpenStreetMap) - REAL"""
        try:
            params = {
                'q': address,
                'format': 'json',
                'limit': 1,
                'addressdetails': 1,
                'namedetails': 1
            }
            
            headers = {
                'User-Agent': 'SmartGridOptimization/1.0 (contact@example.com)'
            }
            
            response = requests.get(
                self.services['nominatim']['search_url'],
                params=params,
                headers=headers,
                timeout=10
            )
            
            response.raise_for_status()
            
            data = response.json()
            if data and len(data) > 0:
                location = data[0]
                address_details = location.get('address', {})
                
                # Extract components
                city = (address_details.get('city') or 
                       address_details.get('town') or 
                       address_details.get('village') or 
                       address_details.get('municipality', ''))
                
                country = address_details.get('country', '')
                country_code = address_details.get('country_code', '').upper()
                
                # Add country flag emoji
                if country_code and len(country_code) == 2:
                    flag_emoji = self._get_flag_emoji(country_code)
                    country = f"{flag_emoji} {country}"
                
                return GeoLocation(
                    name=location.get('display_name', '').split(',')[0] or address,
                    latitude=float(location.get('lat', 0)),
                    longitude=float(location.get('lon', 0)),
                    address=location.get('display_name', ''),
                    city=city,
                    country=country,
                    country_code=country_code,
                    region=address_details.get('state', ''),
                    timezone=self.get_timezone_from_coordinates(
                        float(location.get('lat', 0)),
                        float(location.get('lon', 0))
                    )
                )
            
            return None
            
        except Exception as e:
            self.logger.error(f"Nominatim geocoding error: {str(e)}")
            return None
    
    def _openmeteo_geocode(self, address: str) -> Optional[GeoLocation]:
        """Geocode using Open-Meteo API - REAL"""
        try:
            params = {
                'name': address,
                'count': 1,
                'language': 'en',
                'format': 'json'
            }
            
            response = requests.get(
                self.services['open_meteo']['search_url'],
                params=params,
                timeout=10
            )
            
            response.raise_for_status()
            
            data = response.json()
            if data and 'results' in data and len(data['results']) > 0:
                location = data['results'][0]
                
                # Get country flag emoji
                country_code = location.get('country_code', '').upper()
                country_name = location.get('country', '')
                if country_code:
                    flag_emoji = self._get_flag_emoji(country_code)
                    country_name = f"{flag_emoji} {country_name}"
                
                return GeoLocation(
                    name=location.get('name', address),
                    latitude=location.get('latitude', 0),
                    longitude=location.get('longitude', 0),
                    address=f"{location.get('name', '')}, {location.get('admin1', '')}, {location.get('country', '')}",
                    city=location.get('name', ''),
                    country=country_name,
                    country_code=country_code,
                    region=location.get('admin1', ''),
                    timezone=location.get('timezone', ''),
                    elevation=location.get('elevation', 0)
                )
            
            return None
            
        except Exception as e:
            self.logger.error(f"Open-Meteo geocoding error: {str(e)}")
            return None
    
    def _nominatim_reverse_geocode(self, latitude: float, longitude: float) -> Optional[GeoLocation]:
        """Reverse geocode using Nominatim - REAL"""
        try:
            params = {
                'lat': latitude,
                'lon': longitude,
                'format': 'json',
                'addressdetails': 1,
                'zoom': 18
            }
            
            headers = {
                'User-Agent': 'SmartGridOptimization/1.0'
            }
            
            response = requests.get(
                self.services['nominatim']['reverse_url'],
                params=params,
                headers=headers,
                timeout=10
            )
            
            response.raise_for_status()
            
            data = response.json()
            address_details = data.get('address', {})
            
            # Build location name
            name_parts = []
            if address_details.get('road'):
                name_parts.append(address_details['road'])
            if address_details.get('city') or address_details.get('town') or address_details.get('village'):
                name_parts.append(address_details.get('city') or address_details.get('town') or address_details.get('village'))
            
            location_name = ', '.join(name_parts) if name_parts else f"{latitude:.4f}, {longitude:.4f}"
            
            # Get country flag emoji
            country_code = address_details.get('country_code', '').upper()
            country_name = address_details.get('country', '')
            if country_code:
                flag_emoji = self._get_flag_emoji(country_code)
                country_name = f"{flag_emoji} {country_name}"
            
            return GeoLocation(
                name=location_name,
                latitude=latitude,
                longitude=longitude,
                address=data.get('display_name', ''),
                city=address_details.get('city') or address_details.get('town') or address_details.get('village', ''),
                country=country_name,
                country_code=country_code,
                region=address_details.get('state', '')
            )
            
        except Exception as e:
            self.logger.error(f"Nominatim reverse geocoding error: {str(e)}")
            return None
    
    def _google_geocode(self, address: str) -> Optional[GeoLocation]:
        """Geocode using Google Maps API - REAL (requires API key)"""
        try:
            api_key = self.services['google_maps']['api_key']
            if not api_key:
                raise ValueError("Google Maps API key not configured")
            
            params = {
                'address': address,
                'key': api_key
            }
            
            response = requests.get(
                self.services['google_maps']['geocode_url'],
                params=params,
                timeout=10
            )
            
            response.raise_for_status()
            
            data = response.json()
            if data['status'] == 'OK' and data['results']:
                result = data['results'][0]
                geometry = result['geometry']['location']
                address_components = result.get('address_components', [])
                
                # Parse address components
                city = ''
                country = ''
                country_code = ''
                region = ''
                
                for component in address_components:
                    types = component['types']
                    if 'locality' in types:
                        city = component['long_name']
                    elif 'administrative_area_level_1' in types:
                        region = component['long_name']
                    elif 'country' in types:
                        country = component['long_name']
                        country_code = component['short_name']
                
                # Add flag emoji
                if country_code:
                    flag_emoji = self._get_flag_emoji(country_code)
                    country = f"{flag_emoji} {country}"
                
                return GeoLocation(
                    name=result['formatted_address'].split(',')[0],
                    latitude=geometry['lat'],
                    longitude=geometry['lng'],
                    address=result['formatted_address'],
                    city=city,
                    country=country,
                    country_code=country_code,
                    region=region
                )
            
            return None
            
        except Exception as e:
            self.logger.error(f"Google Maps geocoding error: {str(e)}")
            return None
    
    def _google_reverse_geocode(self, latitude: float, longitude: float) -> Optional[GeoLocation]:
        """Reverse geocode using Google Maps - REAL"""
        try:
            api_key = self.services['google_maps']['api_key']
            if not api_key:
                raise ValueError("Google Maps API key not configured")
            
            params = {
                'latlng': f"{latitude},{longitude}",
                'key': api_key
            }
            
            response = requests.get(
                self.services['google_maps']['geocode_url'],
                params=params,
                timeout=10
            )
            
            response.raise_for_status()
            
            data = response.json()
            if data['status'] == 'OK' and data['results']:
                result = data['results'][0]
                # Similar parsing as _google_geocode
                return self._google_geocode(result['formatted_address'])
            
            return None
            
        except Exception as e:
            self.logger.error(f"Google Maps reverse geocoding error: {str(e)}")
            return None
    
    def _positionstack_geocode(self, address: str) -> Optional[GeoLocation]:
        """Geocode using PositionStack - REAL (requires API key)"""
        try:
            api_key = self.services['positionstack']['api_key']
            if not api_key:
                raise ValueError("PositionStack API key not configured")
            
            params = {
                'access_key': api_key,
                'query': address,
                'limit': 1
            }
            
            response = requests.get(
                self.services['positionstack']['forward_url'],
                params=params,
                timeout=10
            )
            
            response.raise_for_status()
            
            data = response.json()
            if data.get('data') and len(data['data']) > 0:
                location = data['data'][0]
                
                # Get flag emoji
                country_code = location.get('country_code', '').upper()
                country_name = location.get('country', '')
                if country_code:
                    flag_emoji = self._get_flag_emoji(country_code)
                    country_name = f"{flag_emoji} {country_name}"
                
                return GeoLocation(
                    name=location.get('name') or location.get('label', address),
                    latitude=location.get('latitude', 0),
                    longitude=location.get('longitude', 0),
                    address=location.get('label', ''),
                    city=location.get('locality') or location.get('region', ''),
                    country=country_name,
                    country_code=country_code,
                    region=location.get('region', '')
                )
            
            return None
            
        except Exception as e:
            self.logger.error(f"PositionStack geocoding error: {str(e)}")
            return None
    
    def _positionstack_reverse_geocode(self, latitude: float, longitude: float) -> Optional[GeoLocation]:
        """Reverse geocode using PositionStack - REAL"""
        try:
            api_key = self.services['positionstack']['api_key']
            if not api_key:
                raise ValueError("PositionStack API key not configured")
            
            params = {
                'access_key': api_key,
                'query': f"{latitude},{longitude}",
                'limit': 1
            }
            
            response = requests.get(
                self.services['positionstack']['reverse_url'],
                params=params,
                timeout=10
            )
            
            response.raise_for_status()
            
            data = response.json()
            if data.get('data') and len(data['data']) > 0:
                location = data['data'][0]
                # Similar parsing as _positionstack_geocode
                return self._positionstack_geocode(location.get('label', ''))
            
            return None
            
        except Exception as e:
            self.logger.error(f"PositionStack reverse geocoding error: {str(e)}")
            return None
    
    def search_locations(self, query: str, limit: int = 5) -> List[GeoLocation]:
        """Search for multiple locations using real APIs"""
        if not query or len(query.strip()) < 2:
            return []
        
        try:
            # Use Open-Meteo for searching (faster and more results)
            if self.services['open_meteo']['is_available']:
                return self._openmeteo_search(query, limit)
            elif self.services['nominatim']['is_available']:
                return self._nominatim_search(query, limit)
            else:
                # Fallback: single result from any available service
                location = self.get_coordinates_from_address(query)
                return [location] if location else []
                
        except Exception as e:
            self.logger.error(f"Error searching locations: {str(e)}")
            return []
    
    def _openmeteo_search(self, query: str, limit: int = 5) -> List[GeoLocation]:
        """Search using Open-Meteo - REAL"""
        try:
            params = {
                'name': query,
                'count': limit,
                'language': 'en',
                'format': 'json'
            }
            
            self._rate_limit('open_meteo')
            response = requests.get(
                self.services['open_meteo']['search_url'],
                params=params,
                timeout=10
            )
            
            response.raise_for_status()
            
            data = response.json()
            locations = []
            
            if data and 'results' in data:
                for loc_data in data['results']:
                    # Get flag emoji
                    country_code = loc_data.get('country_code', '').upper()
                    country_name = loc_data.get('country', '')
                    if country_code:
                        flag_emoji = self._get_flag_emoji(country_code)
                        country_name = f"{flag_emoji} {country_name}"
                    
                    location = GeoLocation(
                        name=loc_data.get('name', query),
                        latitude=loc_data.get('latitude', 0),
                        longitude=loc_data.get('longitude', 0),
                        address=f"{loc_data.get('name', '')}, {loc_data.get('admin1', '')}, {loc_data.get('country', '')}",
                        city=loc_data.get('name', ''),
                        country=country_name,
                        country_code=country_code,
                        region=loc_data.get('admin1', ''),
                        timezone=loc_data.get('timezone', ''),
                        elevation=loc_data.get('elevation', 0)
                    )
                    locations.append(location)
            
            return locations
            
        except Exception as e:
            self.logger.error(f"Open-Meteo search error: {str(e)}")
            return []
    
    def _nominatim_search(self, query: str, limit: int = 5) -> List[GeoLocation]:
        """Search using Nominatim - REAL"""
        try:
            params = {
                'q': query,
                'format': 'json',
                'limit': limit,
                'addressdetails': 1
            }
            
            headers = {
                'User-Agent': 'SmartGridOptimization/1.0'
            }
            
            self._rate_limit('nominatim')
            response = requests.get(
                self.services['nominatim']['search_url'],
                params=params,
                headers=headers,
                timeout=10
            )
            
            response.raise_for_status()
            
            data = response.json()
            locations = []
            
            for loc_data in data:
                address_details = loc_data.get('address', {})
                
                # Get flag emoji
                country_code = address_details.get('country_code', '').upper()
                country_name = address_details.get('country', '')
                if country_code:
                    flag_emoji = self._get_flag_emoji(country_code)
                    country_name = f"{flag_emoji} {country_name}"
                
                city = (address_details.get('city') or 
                       address_details.get('town') or 
                       address_details.get('village') or 
                       address_details.get('municipality', ''))
                
                location = GeoLocation(
                    name=loc_data.get('display_name', '').split(',')[0] or query,
                    latitude=float(loc_data.get('lat', 0)),
                    longitude=float(loc_data.get('lon', 0)),
                    address=loc_data.get('display_name', ''),
                    city=city,
                    country=country_name,
                    country_code=country_code,
                    region=address_details.get('state', '')
                )
                locations.append(location)
            
            return locations
            
        except Exception as e:
            self.logger.error(f"Nominatim search error: {str(e)}")
            return []
    
    def get_timezone_from_coordinates(self, latitude: float, longitude: float) -> str:
        """Get real timezone from coordinates using TimezoneDB API"""
        try:
            # Use TimezoneDB API (free tier: 1 request per second)
            params = {
                'key': os.getenv('TIMEZONEDB_API_KEY', 'demo'),  # 'demo' key works but limited
                'lat': latitude,
                'lng': longitude,
                'format': 'json'
            }
            
            response = requests.get(
                'http://api.timezonedb.com/v2.1/get-time-zone',
                params=params,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('status') == 'OK':
                    return data.get('zoneName', 'UTC')
            
            # Fallback: Use GeoNames (no API key required for small usage)
            params = {
                'lat': latitude,
                'lng': longitude,
                'username': 'demo'  # Use 'demo' for testing
            }
            
            response = requests.get(
                'http://api.geonames.org/timezoneJSON',
                params=params,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get('timezoneId', 'UTC')
            
            # Final fallback: approximation based on longitude
            return self._approximate_timezone(longitude)
            
        except Exception as e:
            self.logger.error(f"Error getting timezone: {str(e)}")
            return self._approximate_timezone(longitude)
    
    def get_elevation_from_coordinates(self, latitude: float, longitude: float) -> float:
        """Get real elevation from coordinates using Open-Elevation API"""
        try:
            # Use Open-Elevation API (free)
            params = {
                'locations': f"{latitude},{longitude}"
            }
            
            response = requests.get(
                'https://api.open-elevation.com/api/v1/lookup',
                params=params,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('results') and len(data['results']) > 0:
                    return float(data['results'][0]['elevation'])
            
            # Fallback: Use GeoNames
            params = {
                'lat': latitude,
                'lng': longitude,
                'username': 'demo'
            }
            
            response = requests.get(
                'http://api.geonames.org/astergdemJSON',
                params=params,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                return float(data.get('astergdem', 0))
            
            return 0.0
            
        except Exception as e:
            self.logger.error(f"Error getting elevation: {str(e)}")
            return 0.0
    
    def _approximate_timezone(self, longitude: float) -> str:
        """Approximate timezone from longitude"""
        import math
        
        # Each timezone is ~15 degrees
        utc_offset = int(round(longitude / 15))
        
        # Clamp to valid range
        utc_offset = max(-12, min(14, utc_offset))
        
        # Generate timezone string
        sign = '+' if utc_offset >= 0 else '-'
        hours = abs(utc_offset)
        
        # Map to common timezone names
        timezone_map = {
            -5: 'America/New_York',
            -6: 'America/Chicago',
            -7: 'America/Denver',
            -8: 'America/Los_Angeles',
            0: 'Europe/London',
            1: 'Europe/Paris',
            2: 'Europe/Athens',
            3: 'Europe/Moscow',
            5.5: 'Asia/Kolkata',
            8: 'Asia/Shanghai',
            9: 'Asia/Tokyo',
            10: 'Australia/Sydney'
        }
        
        # Find closest match
        closest_offset = min(timezone_map.keys(), key=lambda x: abs(x - utc_offset))
        if abs(closest_offset - utc_offset) <= 1:  # Within 1 hour
            return timezone_map[closest_offset]
        
        return f"UTC{sign}{hours:02d}:00"
    
    def _get_flag_emoji(self, country_code: str) -> str:
        """Convert country code to flag emoji"""
        if len(country_code) != 2:
            return "🇺🇳"  # United Nations flag as default
        
        # Convert letters to regional indicator symbols
        offset = 127397  # Difference between 'A' and '🇦'
        emoji = ''.join(chr(ord(char.upper()) + offset) for char in country_code)
        return emoji
    
    def get_service_status(self) -> Dict[str, bool]:
        """Get status of all geocoding services"""
        return {
            name: service['is_available']
            for name, service in self.services.items()
        }


# Singleton instance
_map_selector = None

def get_map_selector(cache_dir: str = "data/map_cache") -> MapLocationSelector:
    """Get singleton instance of MapLocationSelector"""
    global _map_selector
    if _map_selector is None:
        _map_selector = MapLocationSelector(cache_dir)
    return _map_selector
