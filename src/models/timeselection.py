"""
Time Selection Manager - Single Source of Truth for Time Management
Handles all time initialization, saving, and retrieval logic
"""

import json
from datetime import datetime, timedelta
from typing import Dict, Optional, Any, List, Tuple
from dataclasses import dataclass, asdict
from pathlib import Path
import logging

@dataclass
class TimeRange:
    """Represents a time range with start and end times - Single Source of Truth"""
    start: datetime
    end: datetime
    preset_name: str = "Custom"
    is_live: bool = False
    
    def __post_init__(self):
        """Round times to nearest minute to avoid integer/float errors"""
        self.start = self._round_to_minute(self.start)
        self.end = self._round_to_minute(self.end)
    
    def _round_to_minute(self, dt: datetime) -> datetime:
        """Round datetime to nearest minute to avoid precision errors"""
        # Round seconds and microseconds to zero
        return dt.replace(second=0, microsecond=0)
    
    @property
    def duration_hours(self) -> float:
        """Get duration in hours (rounded)"""
        duration = (self.end - self.start).total_seconds() / 3600
        return round(duration, 2)  # Round to 2 decimal places
    
    @property
    def duration_days(self) -> float:
        """Get duration in days (rounded)"""
        duration = (self.end - self.start).total_seconds() / 86400
        return round(duration, 2)  # Round to 2 decimal places
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'start': self.start.isoformat(),
            'end': self.end.isoformat(),
            'preset_name': self.preset_name,
            'is_live': self.is_live,
            'duration_hours': self.duration_hours,
            'duration_days': self.duration_days
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'TimeRange':
        """Create from dictionary"""
        return cls(
            start=datetime.fromisoformat(data['start']),
            end=datetime.fromisoformat(data['end']),
            preset_name=data.get('preset_name', 'Custom'),
            is_live=data.get('is_live', False)
        )
    
    def is_valid(self) -> bool:
        """Validate the time range"""
        if self.end <= self.start:
            return False
        if self.duration_days > 365:  # Max 1 year
            return False
        return True


class TimeSelectionManager:
    """
    Single Source of Truth for Time Management
    All other components get time from here - NO defaults elsewhere
    """
    
    # Time preset definitions - Default: Past 7 days
    TIME_PRESETS = {
        "🔄 Current (Live)": {
            "description": "Real-time monitoring (last hour)",
            "is_live": True,
            "duration_hours": 1,
            "icon": "🔄"
        },
        "📅 Today": {
            "description": "Today's data (midnight to now)",
            "start_offset": {"days": 0, "at_midnight": True},
            "duration_hours": 24,
            "icon": "📅"
        },
        "📊 This Week": {
            "description": "Monday to current time",
            "is_custom_calculation": True,
            "icon": "📊"
        },
        "📈 Last 24 Hours": {
            "description": "Last 24 hours from now",
            "start_offset": {"hours": -24},
            "duration_hours": 24,
            "icon": "📈"
        },
        "📉 Last 7 Days": {
            "description": "Last 7 days from now",
            "start_offset": {"days": -7},
            "duration_hours": 168,
            "icon": "📉",
            "is_default": True  # Mark as default
        },
        "🗓️ Last 30 Days": {
            "description": "Last 30 days from now",
            "start_offset": {"days": -30},
            "duration_hours": 720,
            "icon": "🗓️"
        },
        "⚡ Next Week Forecast": {
            "description": "Next 7 days forecast",
            "start_offset": {"hours": 0},
            "end_offset": {"days": 7},
            "duration_hours": 168,
            "is_forecast": True,
            "icon": "⚡"
        },
        "🎯 Custom Range": {
            "description": "Custom date/time range",
            "is_custom": True,
            "icon": "🎯"
        }
    }
    
    def __init__(self, config_dir: str = "data/config"):
        """
        Initialize TimeSelectionManager - Single Source of Truth
        
        Args:
            config_dir: Directory to store time selection configurations
        """
        self.logger = logging.getLogger(__name__)
        self.config_dir = Path(config_dir)
        self.config_file = self.config_dir / "time_selection.json"
        
        # Current time range - NO DEFAULTS in other files
        self._current_range: Optional[TimeRange] = None
        self._current_preset: str = ""
        
        # Load saved configuration
        self._load_config()
        
        # If no configuration exists, initialize with default preset
        if self._current_range is None:
            self._initialize_default()
    
    def _initialize_default(self):
        """Initialize with default preset (Last 7 Days)"""
        try:
            default_preset = "📉 Last 7 Days"
            self.logger.info(f"Initializing with default preset: {default_preset}")
            self.set_preset_range(default_preset)
        except Exception as e:
            self.logger.error(f"Failed to initialize default: {e}")
            # Fallback to a safe range (past 24 hours)
            now = datetime.now()
            start = now - timedelta(hours=24)
            self._current_range = TimeRange(start=start, end=now, preset_name="📈 Last 24 Hours")
            self._current_preset = "📈 Last 24 Hours"
            self._save_config()
    
    def _load_config(self):
        """Load configuration from file - Single Source of Truth"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r') as f:
                    data = json.load(f)
                
                if 'current_range' in data and data['current_range']:
                    self._current_range = TimeRange.from_dict(data['current_range'])
                    self._current_preset = data.get('current_preset', '')
                    
                    # Validate loaded range
                    if not self._current_range.is_valid():
                        self.logger.warning("Loaded time range is invalid, reinitializing")
                        self._current_range = None
                        self._current_preset = ""
                
                self.logger.info(f"Loaded time selection configuration from {self.config_file}")
            else:
                self.logger.info("No time selection configuration found")
        except Exception as e:
            self.logger.error(f"Failed to load time selection configuration: {e}")
            self._current_range = None
            self._current_preset = ""
    
    def _save_config(self):
        """Save configuration to file"""
        try:
            self.config_dir.mkdir(parents=True, exist_ok=True)
            
            data = {
                'current_range': self._current_range.to_dict() if self._current_range else None,
                'current_preset': self._current_preset,
                'last_updated': datetime.now().isoformat()
            }
            
            with open(self.config_file, 'w') as f:
                json.dump(data, f, indent=2, default=str)
            
            self.logger.debug(f"Saved time selection configuration to {self.config_file}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to save time selection configuration: {e}")
            return False
    
    def get_default_range(self) -> TimeRange:
        """Get the default time range (Past 7 Days)"""
        return self.calculate_preset_range("📉 Last 7 Days")
    
    def calculate_preset_range(self, preset_name: str, reference_time: Optional[datetime] = None) -> TimeRange:
        """
        Calculate time range for a preset without changing state
        
        Args:
            preset_name: Name of the preset
            reference_time: Reference time (defaults to now)
        
        Returns:
            TimeRange: Calculated time range
        """
        if preset_name not in self.TIME_PRESETS:
            raise ValueError(f"Unknown preset: {preset_name}")
        
        preset = self.TIME_PRESETS[preset_name]
        
        if reference_time is None:
            reference_time = datetime.now()
        
        # Round reference time to avoid precision issues
        reference_time = reference_time.replace(second=0, microsecond=0)
        
        if preset.get('is_live', False):
            # Live mode: last hour
            start_time = reference_time - timedelta(hours=1)
            end_time = reference_time
            is_live = True
        
        elif preset_name == "📊 This Week":
            # Monday to current time
            days_since_monday = reference_time.weekday()  # 0=Monday
            start_time = reference_time - timedelta(days=days_since_monday)
            start_time = start_time.replace(hour=0, minute=0, second=0, microsecond=0)
            end_time = reference_time
            is_live = False
        
        elif preset_name == "📅 Today":
            # Today from midnight to now
            start_time = reference_time.replace(hour=0, minute=0, second=0, microsecond=0)
            end_time = reference_time
            is_live = False
        
        else:
            # Other presets with offsets
            if 'start_offset' in preset:
                offset = preset['start_offset']
                start_time = reference_time + timedelta(**offset)
            else:
                start_time = reference_time
            
            if 'end_offset' in preset:
                offset = preset['end_offset']
                end_time = reference_time + timedelta(**offset)
            elif 'duration_hours' in preset:
                duration = preset.get('duration_hours', 24)
                end_time = start_time + timedelta(hours=duration)
            else:
                end_time = reference_time
            
            is_live = False
        
        # Create and validate time range
        time_range = TimeRange(
            start=start_time,
            end=end_time,
            preset_name=preset_name,
            is_live=is_live
        )
        
        if not time_range.is_valid():
            raise ValueError(f"Invalid time range calculated for preset '{preset_name}'")
        
        return time_range
    
    def set_preset_range(self, preset_name: str, reference_time: Optional[datetime] = None) -> TimeRange:
        """
        Set time range based on preset and save to config
        
        Args:
            preset_name: Name of the preset
            reference_time: Reference time (defaults to now)
        
        Returns:
            TimeRange: The calculated time range
        """
        # Calculate the range
        time_range = self.calculate_preset_range(preset_name, reference_time)
        
        # Update state
        self._current_range = time_range
        self._current_preset = preset_name
        
        # Save to config
        self._save_config()
        
        self.logger.info(f"Set time range to preset '{preset_name}': {time_range.start} to {time_range.end}")
        
        return time_range
    
    def set_custom_range(self, start_time: datetime, end_time: datetime) -> TimeRange:
        """
        Set custom time range
        
        Args:
            start_time: Start datetime
            end_time: End datetime
        
        Returns:
            TimeRange: The custom time range
        """
        # Create time range (validation happens in TimeRange.__post_init__)
        time_range = TimeRange(
            start=start_time,
            end=end_time,
            preset_name="🎯 Custom Range",
            is_live=False
        )
        
        # Update state
        self._current_range = time_range
        self._current_preset = "🎯 Custom Range"
        
        # Save to config
        self._save_config()
        
        self.logger.info(f"Set custom time range: {start_time} to {end_time}")
        
        return time_range
    
    def get_current_range(self) -> TimeRange:
        """
        Get current time range - ALWAYS returns a valid range
        
        Returns:
            TimeRange: Current time range (never None)
        """
        if self._current_range is None:
            self.logger.warning("No time range set, returning default")
            return self.get_default_range()
        
        # Update live ranges if in live mode
        if self._current_range.is_live:
            updated_range = self.set_preset_range("🔄 Current (Live)")
            return updated_range
        
        return self._current_range
    
    def get_current_preset(self) -> str:
        """
        Get current preset name
        
        Returns:
            str: Current preset name
        """
        return self._current_preset if self._current_preset else "📉 Last 7 Days"
    
    def get_ui_initialization_data(self) -> Dict:
        """
        Get data for UI initialization - UI gets ALL time data from here
        
        Returns:
            Dict: Complete time data for UI
        """
        current_range = self.get_current_range()
        
        return {
            'preset': self.get_current_preset(),
            'start_date': current_range.start.date(),
            'start_time': current_range.start.time(),
            'end_date': current_range.end.date(),
            'end_time': current_range.end.time(),
            'is_live': current_range.is_live,
            'duration_hours': current_range.duration_hours,
            'description': self.get_preset_description(self.get_current_preset())
        }
    
    def update_from_ui(self, preset: str, start_dt: datetime, end_dt: datetime) -> bool:
        """
        Update time range from UI - Single entry point for UI updates
        
        Args:
            preset: Preset name
            start_dt: Start datetime
            end_dt: End datetime
        
        Returns:
            bool: True if successful
        """
        try:
            if preset == "🎯 Custom Range":
                time_range = self.set_custom_range(start_dt, end_dt)
            else:
                # For presets, calculate based on preset logic
                time_range = self.set_preset_range(preset)
            
            self.logger.info(f"Time range updated from UI: {preset}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to update time range from UI: {e}")
            return False
    
    def get_preset_description(self, preset_name: str) -> str:
        """
        Get human-readable description of preset
        
        Args:
            preset_name: Name of the preset
        
        Returns:
            str: Description
        """
        if preset_name not in self.TIME_PRESETS:
            return "Custom Range"
        
        return self.TIME_PRESETS[preset_name].get('description', '')
    
    def get_all_presets(self) -> List[Dict]:
        """
        Get all available presets for UI dropdown
        
        Returns:
            List[Dict]: Preset information
        """
        presets = []
        for name, info in self.TIME_PRESETS.items():
            preset_info = {
                'name': name,
                'description': info.get('description', ''),
                'icon': info.get('icon', ''),
                'is_default': info.get('is_default', False)
            }
            presets.append(preset_info)
        
        return presets
    
    def get_simulation_parameters(self) -> Dict[str, Any]:
        """
        Get time parameters for simulation - Simulation gets time ONLY from here
        
        Returns:
            Dict: Time parameters for simulation
        """
        current_range = self.get_current_range()
        
        return {
            'start_time': current_range.start,
            'end_time': current_range.end,
            'is_live': current_range.is_live,
            'preset_name': current_range.preset_name,
            'duration_hours': current_range.duration_hours
        }
    
    def validate_for_simulation(self) -> Tuple[bool, str]:
        """
        Validate time range for simulation
        
        Returns:
            Tuple[bool, str]: (is_valid, error_message)
        """
        current_range = self.get_current_range()
        
        if not current_range.is_valid():
            return False, "Time range is invalid (end must be after start)"
        
        if current_range.duration_hours <= 0:
            return False, "Time range duration must be positive"
        
        if current_range.duration_days > 365:
            return False, "Time range exceeds maximum of 1 year"
        
        # Check if in future (only allowed for forecast presets)
        if current_range.end > datetime.now() and current_range.preset_name != "⚡ Next Week Forecast":
            return False, "Future time ranges only allowed for forecast presets"
        
        return True, ""


# Singleton instance - Single Source of Truth
_time_manager_instance = None

def get_time_selection_manager() -> TimeSelectionManager:
    """
    Get singleton instance of TimeSelectionManager
    
    Returns:
        TimeSelectionManager: Singleton instance
    """
    global _time_manager_instance
    if _time_manager_instance is None:
        _time_manager_instance = TimeSelectionManager()
    return _time_manager_instance