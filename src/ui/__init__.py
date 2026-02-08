"""
UI package initialization
"""

# Export main components
from .main_window import MainWindow
from .title_bar import TitleBar
from .navigation import NavigationSidebar
from .status_bar import StatusBar

# Export sub-packages
from . import styles
from . import widgets
from . import pages
from . import utils

__all__ = [
    'MainWindow',
    'TitleBar', 
    'NavigationSidebar',
    'StatusBar',
    'styles',
    'widgets',
    'pages',
    'utils'
]