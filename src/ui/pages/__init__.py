"""
Pages package initialization
"""

# Import page classes
from .dashboard_page import DashboardPage
from .configuration_page import ConfigurationPage
from .report_page import ReportPage
from .settings_page import SettingsPage
from .help_page import HelpPage

# Do NOT import BasePage here to avoid circular imports
# BasePage should be imported directly from base_page.py

__all__ = [
    'DashboardPage',
    'ConfigurationPage', 
    'ReportsPage',
    'SettingsPage',
    'HelpPage'
]