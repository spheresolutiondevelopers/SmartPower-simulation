"""
Main application window
"""
from PySide6.QtCore import Signal
from PySide6.QtCore import QEvent

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QStackedWidget, QFrame, QSizePolicy
)
from PySide6.QtCore import Qt, QSize, QSettings
from PySide6.QtGui import QPalette, QColor, QFont

from src.ui.title_bar import TitleBar
from src.ui.navigation import NavigationSidebar
from src.ui.status_bar import StatusBar
from src.ui.pages import (
    DashboardPage, ConfigurationPage, 
    ReportPage, SettingsPage, HelpPage
)
from src.ui.utils.screen_utils import ScreenUtils

class MainWindow(QMainWindow):
    """Main application window"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Window properties
        self.setWindowTitle("Smart Grid Optimization")
        self.setMinimumSize(1200, 700)
        
        # Remove window frame for custom title bar
        self.setWindowFlags(Qt.FramelessWindowHint)
        
        # Set application icon (optional)
        # self.setWindowIcon(QIcon("path/to/icon.png"))
        
        # Settings
        self.settings = QSettings("EnergyTech", "SmartGridOptimization")
        
        # Setup UI
        self.setup_ui()
        self.setup_connections()
        
        # Load window state
        self.load_window_state()
    
    def setup_ui(self):
        """Setup main window UI"""
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Add title bar
        self.title_bar = TitleBar(self)
        main_layout.addWidget(self.title_bar)
        
        # Content area
        content_widget = QWidget()
        content_layout = QHBoxLayout(content_widget)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)
        
        # Add navigation sidebar
        self.navigation = NavigationSidebar()
        self.navigation.setObjectName("navigationSidebar")
        content_layout.addWidget(self.navigation)
        
        # Create page container
        self.page_container = QStackedWidget()
        self.page_container.setObjectName("pageContainer")
        content_layout.addWidget(self.page_container, 1)
        
        # Add pages
        self.setup_pages()
        
        main_layout.addWidget(content_widget, 1)
        
        # Add status bar
        self.status_bar = StatusBar()
        main_layout.addWidget(self.status_bar)
        
        # Apply initial styles
        self.apply_styles()
    
    def setup_pages(self):
        """Setup application pages"""
        # Create pages with main window as parent
        self.dashboard_page = DashboardPage(self)
        self.configuration_page = ConfigurationPage(self)
        self.report_page = ReportPage(self)
        self.settings_page = SettingsPage(self)
        self.help_page = HelpPage(self)
        
        # Add pages to container
        self.page_container.addWidget(self.dashboard_page)
        self.page_container.addWidget(self.configuration_page)
        self.page_container.addWidget(self.report_page)
        self.page_container.addWidget(self.settings_page)
        self.page_container.addWidget(self.help_page)
        
        # Set initial page
        self.page_container.setCurrentWidget(self.dashboard_page)
    
    def apply_styles(self):
        """Apply window styles"""
        # Set background color
        palette = self.palette()
        palette.setColor(QPalette.Window, QColor(236, 240, 241))  # Light gray background
        self.setPalette(palette)
        
        # Apply stylesheet to page container
        self.page_container.setStyleSheet("""
            QStackedWidget#pageContainer {
                background-color: #ecf0f1;
                border: none;
            }
        """)
    
    def setup_connections(self):
        """Setup signal connections"""
        # Navigation signals
        self.navigation.dashboard_clicked.connect(self.show_dashboard)
        self.navigation.configuration_clicked.connect(self.show_configuration)
        self.navigation.reports_clicked.connect(self.show_reports)
        self.navigation.settings_clicked.connect(self.show_settings)
        self.navigation.help_clicked.connect(self.show_help)
        
        # Window control signals from title bar
        self.title_bar.minimize_clicked.connect(self.showMinimized)
        self.title_bar.maximize_clicked.connect(self.toggle_maximized)
        self.title_bar.close_clicked.connect(self.close)
        
        # Update title bar maximize button when window state changes
        def changeEvent(self, event):
            """Handle window state changes"""
            if event.type() == QEvent.WindowStateChange:
                self.title_bar.update_maximize_button(self.isMaximized())
            super().changeEvent(event)
    
    def show_dashboard(self):
        """Show dashboard page"""
        self.page_container.setCurrentWidget(self.dashboard_page)
        self.status_bar.show_message("Dashboard loaded", 2000)
    
    def show_configuration(self):
        """Show configuration page"""
        self.page_container.setCurrentWidget(self.configuration_page)
        self.status_bar.show_message("Configuration loaded", 2000)
    
    def show_reports(self):
        """Show reports page"""
        self.page_container.setCurrentWidget(self.report_page)
        self.status_bar.show_message("Reports loaded", 2000)
    
    def show_settings(self):
        """Show settings page"""
        self.page_container.setCurrentWidget(self.settings_page)
        self.status_bar.show_message("Settings loaded", 2000)
    
    def show_help(self):
        """Show help page"""
        self.page_container.setCurrentWidget(self.help_page)
        self.status_bar.show_message("Help & Support loaded", 2000)
    
    def toggle_maximized(self):
        """Toggle window maximized state"""
        if self.isMaximized():
            self.showNormal()
        else:
            self.showMaximized()
    
    def on_window_state_changed(self, state):
        """Handle window state change"""
        self.title_bar.update_maximize_button(self.isMaximized())
    
    def load_window_state(self):
        """Load saved window state"""
        geometry = self.settings.value("geometry")
        if geometry:
            self.restoreGeometry(geometry)
        
        window_state = self.settings.value("windowState")
        if window_state == "maximized":
            self.showMaximized()
        else:
            # Set default size based on screen
            screen_size = ScreenUtils.get_screen_size()
            default_width = min(1400, screen_size.width() - 100)
            default_height = min(800, screen_size.height() - 100)
            self.resize(default_width, default_height)
            
            # Center window
            screen_geometry = ScreenUtils.get_screen_geometry()
            x = (screen_geometry.width() - default_width) // 2
            y = (screen_geometry.height() - default_height) // 2
            self.move(x, y)
    
    def save_window_state(self):
        """Save window state"""
        self.settings.setValue("geometry", self.saveGeometry())
        self.settings.setValue("windowState", 
                              "maximized" if self.isMaximized() else "normal")
    
    def closeEvent(self, event):
        """Handle window close event"""
        # Save window state
        self.save_window_state()
        
        # Accept the close event
        event.accept()
    
    def resizeEvent(self, event):
        """Handle window resize event"""
        super().resizeEvent(event)
        # Update title bar maximize button
        self.title_bar.update_maximize_button(self.isMaximized())