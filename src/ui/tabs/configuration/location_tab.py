"""
Location Configuration Tab - Enhanced with Color Scheme
Now with CSV-based data management
"""

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QSpinBox, QDoubleSpinBox, QCheckBox, QComboBox,
                               QGroupBox, QFormLayout, QScrollArea, QFrame,
                               QPushButton, QLineEdit, QTextEdit, QTableWidget,
                               QTableWidgetItem, QHeaderView, QMessageBox, QFileDialog)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QDoubleValidator, QPixmap, QColor
import json
from pathlib import Path
import logging
import os


try:
    from src.models.map_integration import get_map_selector, GeoLocation
    MAP_INTEGRATION_AVAILABLE = True
except ImportError:
    MAP_INTEGRATION_AVAILABLE = False
    print("Warning: Map integration module not available.")

# Import the CSV manager
try:
    from src.models.location_csv import get_location_csv_manager, initialize_location_data
    LOCATION_CSV_AVAILABLE = True
except ImportError:
    LOCATION_CSV_AVAILABLE = False
    print("Warning: Location CSV manager not available. Using fallback data.")

class LocationTab(QWidget):
    """Location configuration tab with enhanced color scheme"""
    
    configuration_changed = Signal(str, dict)
    save_requested = Signal()
    load_requested = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.config = {}
        self.locations = []
        
        # Initialize CSV manager
        self.csv_manager = None
        if LOCATION_CSV_AVAILABLE:
            try:
                self.csv_manager = get_location_csv_manager()
                # Initialize CSV files if they don't exist
                initialize_location_data()
            except Exception as e:
                print(f"Error initializing location CSV manager: {e}")
                self.csv_manager = None
        
        self.setup_ui()
        self.load_data()
        self.apply_color_scheme()
    
    def setup_ui(self):
        """Setup the location tab UI"""
        # Main layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(15)
        
        # Scroll area with map gradient background
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("""
            QScrollArea {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #f0fdf4, stop:0.5 #ecfdf5, stop:1 #f0f9ff);
                border-radius: 8px;
            }
            QScrollArea > QWidget > QWidget {
                background: transparent;
            }
        """)
        
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(10, 10, 10, 10)
        content_layout.setSpacing(15)
        
        # Current Location - Blue theme
        current_group = self.create_colored_current_group()
        content_layout.addWidget(current_group)
        
        # Geographic Settings - Green theme
        geo_group = self.create_colored_geographic_group()
        content_layout.addWidget(geo_group)
        
        # Location Database - Purple theme
        database_group = self.create_colored_database_group()
        content_layout.addWidget(database_group)
        
        # Climate Zone - Orange theme
        climate_group = self.create_colored_climate_group()
        content_layout.addWidget(climate_group)
        
        # Control buttons
        control_group = self.create_control_buttons()
        content_layout.addWidget(control_group)
        
        # Spacer
        content_layout.addStretch()
        
        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll)
    
    def create_control_buttons(self):
        """Create control buttons for save/load/refresh"""
        group = QGroupBox("⚙️ Data Control")
        group.setStyleSheet("""
            QGroupBox {
                background: white;
                border: 1px solid #d1d5db;
                border-radius: 8px;
                margin-top: 6px;
                padding-top: 10px;
                font-weight: 600;
                color: #4b5563;
                font-size: 13px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 8px;
                padding: 4px 12px 4px 12px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #6b7280, stop:1 #4b5563);
                color: white;
                border-radius: 4px;
                font-weight: 600;
                font-size: 12px;
            }
        """)
        
        layout = QHBoxLayout()
        layout.setContentsMargins(12, 15, 12, 12)
        layout.setSpacing(10)
        
        # Save button
        save_button = QPushButton("💾 Save to CSV")
        save_button.clicked.connect(self.save_to_csv)
        save_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #10b981, stop:1 #059669);
                color: white;
                font-weight: 600;
                font-size: 11px;
                border-radius: 4px;
                border: none;
                padding: 8px 16px;
                min-height: 34px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #34d399, stop:1 #10b981);
            }
            QPushButton:pressed {
                background: #059669;
            }
            QPushButton:disabled {
                background: #cbd5e1;
                color: #94a3b8;
            }
        """)
        
        # Load button
        load_button = QPushButton("🔄 Refresh from CSV")
        load_button.clicked.connect(self.load_data)
        load_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #3b82f6, stop:1 #2563eb);
                color: white;
                font-weight: 600;
                font-size: 11px;
                border-radius: 4px;
                border: none;
                padding: 8px 16px;
                min-height: 34px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #60a5fa, stop:1 #3b82f6);
            }
            QPushButton:pressed {
                background: #2563eb;
            }
            QPushButton:disabled {
                background: #cbd5e1;
                color: #94a3b8;
            }
        """)
        
        # Export button
        export_button = QPushButton("📤 Export JSON")
        export_button.clicked.connect(self.export_to_json)
        export_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #8b5cf6, stop:1 #7c3aed);
                color: white;
                font-weight: 600;
                font-size: 11px;
                border-radius: 4px;
                border: none;
                padding: 8px 16px;
                min-height: 34px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #a78bfa, stop:1 #8b5cf6);
            }
            QPushButton:pressed {
                background: #7c3aed;
            }
            QPushButton:disabled {
                background: #cbd5e1;
                color: #94a3b8;
            }
        """)
        
        # Import button
        import_button = QPushButton("📥 Import JSON")
        import_button.clicked.connect(self.import_from_json)
        import_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #f59e0b, stop:1 #d97706);
                color: white;
                font-weight: 600;
                font-size: 11px;
                border-radius: 4px;
                border: none;
                padding: 8px 16px;
                min-height: 34px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #fbbf24, stop:1 #f59e0b);
            }
            QPushButton:pressed {
                background: #d97706;
            }
            QPushButton:disabled {
                background: #cbd5e1;
                color: #94a3b8;
            }
        """)
        
        # Status label
        self.status_label = QLabel("")
        self.status_label.setStyleSheet("""
            QLabel {
                color: #6b7280;
                font-size: 11px;
                font-style: italic;
                padding: 4px 8px;
            }
        """)
        
        layout.addWidget(save_button)
        layout.addWidget(load_button)
        layout.addWidget(export_button)
        layout.addWidget(import_button)
        layout.addStretch()
        layout.addWidget(self.status_label)
        
        group.setLayout(layout)
        return group
    
    def create_colored_current_group(self):
        """Create current location group with blue theme"""
        group = QGroupBox("📍 Current Location")
        group.setStyleSheet("""
            QGroupBox {
                background: white;
                border: 1px solid #dbeafe;
                border-radius: 8px;
                margin-top: 6px;
                padding-top: 10px;
                font-weight: 600;
                color: #1e40af;
                font-size: 13px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 8px;
                padding: 4px 12px 4px 12px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #3b82f6, stop:1 #2563eb);
                color: white;
                border-radius: 4px;
                font-weight: 600;
                font-size: 12px;
            }
        """)
        
        layout = QFormLayout()
        layout.setVerticalSpacing(10)
        layout.setHorizontalSpacing(20)
        layout.setContentsMargins(12, 15, 12, 12)
        
        # Location name - Blue input
        self.name_edit = QLineEdit()
        self.name_edit.textChanged.connect(self.on_config_changed)
        self.name_edit.setStyleSheet("""
            QLineEdit {
                background: white;
                border: 1px solid #93c5fd;
                border-radius: 4px;
                padding: 6px 10px;
                color: #1e40af;
                font-weight: 600;
                font-size: 12px;
                selection-background-color: #dbeafe;
            }
            QLineEdit:hover {
                border: 2px solid #60a5fa;
                padding: 5px 9px;
            }
            QLineEdit:focus {
                border: 2px solid #3b82f6;
                padding: 5px 9px;
                background-color: #eff6ff;
            }
        """)
        self.name_edit.setFixedHeight(30)
        layout.addRow("Location Name:", self.name_edit)
        
        # City - Blue input
        self.city_edit = QLineEdit()
        self.city_edit.textChanged.connect(self.on_config_changed)
        self.city_edit.setStyleSheet("""
            QLineEdit {
                background: white;
                border: 1px solid #93c5fd;
                border-radius: 4px;
                padding: 6px 10px;
                color: #1e40af;
                font-weight: 600;
                font-size: 12px;
                selection-background-color: #dbeafe;
            }
            QLineEdit:hover {
                border: 2px solid #60a5fa;
                padding: 5px 9px;
            }
            QLineEdit:focus {
                border: 2px solid #3b82f6;
                padding: 5px 9px;
                background-color: #eff6ff;
            }
        """)
        self.city_edit.setFixedHeight(30)
        layout.addRow("City:", self.city_edit)
        
        # Country - Blue input
        self.country_edit = QLineEdit()
        self.country_edit.textChanged.connect(self.on_config_changed)
        self.country_edit.setStyleSheet("""
            QLineEdit {
                background: white;
                border: 1px solid #93c5fd;
                border-radius: 4px;
                padding: 6px 10px;
                color: #1e40af;
                font-weight: 600;
                font-size: 12px;
                selection-background-color: #dbeafe;
            }
            QLineEdit:hover {
                border: 2px solid #60a5fa;
                padding: 5px 9px;
            }
            QLineEdit:focus {
                border: 2px solid #3b82f6;
                padding: 5px 9px;
                background-color: #eff6ff;
            }
        """)
        self.country_edit.setFixedHeight(30)
        layout.addRow("Country:", self.country_edit)
        
        # Region - Blue combo
        self.region_combo = self.create_colored_combobox([], "🌎 North America", "#3b82f6")
        layout.addRow("Region:", self.region_combo)
        
        # Description - Blue text edit
        self.description_edit = QTextEdit()
        self.description_edit.setMaximumHeight(80)
        self.description_edit.setPlaceholderText("Enter location description...")
        self.description_edit.textChanged.connect(self.on_config_changed)
        self.description_edit.setStyleSheet("""
            QTextEdit {
                background: white;
                border: 1px solid #93c5fd;
                border-radius: 4px;
                padding: 8px 10px;
                color: #1e40af;
                font-size: 12px;
                selection-background-color: #dbeafe;
            }
            QTextEdit:focus {
                border: 2px solid #3b82f6;
                padding: 7px 9px;
                background-color: #eff6ff;
            }
            QScrollBar:vertical {
                background: #dbeafe;
                width: 8px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background: #93c5fd;
                border-radius: 4px;
                min-height: 20px;
            }
        """)
        layout.addRow("Description:", self.description_edit)
        
        group.setLayout(layout)
        return group
    
    def create_colored_geographic_group(self):
        """Create geographic settings group with green theme"""
        group = QGroupBox("🗺️ Geographic Settings")
        group.setStyleSheet("""
            QGroupBox {
                background: white;
                border: 1px solid #bbf7d0;
                border-radius: 8px;
                margin-top: 6px;
                padding-top: 10px;
                font-weight: 600;
                color: #166534;
                font-size: 13px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 8px;
                padding: 4px 12px 4px 12px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #22c55e, stop:1 #16a34a);
                color: white;
                border-radius: 4px;
                font-weight: 600;
                font-size: 12px;
            }
        """)
        
        layout = QFormLayout()
        layout.setVerticalSpacing(10)
        layout.setHorizontalSpacing(20)
        layout.setContentsMargins(12, 15, 12, 12)
        
        # Coordinates - Green inputs
        coords_layout = QHBoxLayout()
        coords_layout.setSpacing(8)
        
        lat_label = QLabel("Lat:")
        lat_label.setStyleSheet("color: #166534; font-weight: 600;")
        
        self.latitude_edit = QLineEdit()
        self.latitude_edit.setPlaceholderText("Latitude")
        self.latitude_edit.textChanged.connect(self.on_config_changed)
        self.latitude_edit.setStyleSheet("""
            QLineEdit {
                background: white;
                border: 1px solid #86efac;
                border-radius: 4px;
                padding: 6px 10px;
                color: #166534;
                font-weight: 600;
                font-size: 12px;
                selection-background-color: #bbf7d0;
            }
            QLineEdit:hover {
                border: 2px solid #4ade80;
                padding: 5px 9px;
            }
            QLineEdit:focus {
                border: 2px solid #22c55e;
                padding: 5px 9px;
                background-color: #f0fdf4;
            }
        """)
        self.latitude_edit.setFixedHeight(30)
        self.latitude_edit.setFixedWidth(100)
        
        lon_label = QLabel("Lon:")
        lon_label.setStyleSheet("color: #166534; font-weight: 600;")
        
        self.longitude_edit = QLineEdit()
        self.longitude_edit.setPlaceholderText("Longitude")
        self.longitude_edit.textChanged.connect(self.on_config_changed)
        self.longitude_edit.setStyleSheet("""
            QLineEdit {
                background: white;
                border: 1px solid #86efac;
                border-radius: 4px;
                padding: 6px 10px;
                color: #166534;
                font-weight: 600;
                font-size: 12px;
                selection-background-color: #bbf7d0;
            }
            QLineEdit:hover {
                border: 2px solid #4ade80;
                padding: 5px 9px;
            }
            QLineEdit:focus {
                border: 2px solid #22c55e;
                padding: 5px 9px;
                background-color: #f0fdf4;
            }
        """)
        self.longitude_edit.setFixedHeight(30)
        self.longitude_edit.setFixedWidth(100)
        
        # Get from Map button - Green
        self.get_location_button = QPushButton("🗺️ Get from Map")
        self.get_location_button.setMaximumWidth(120)
        self.get_location_button.clicked.connect(self.get_from_map)
        self.get_location_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #22c55e, stop:1 #16a34a);
                color: white;
                font-weight: 600;
                font-size: 11px;
                border-radius: 4px;
                border: none;
                padding: 6px 10px;
                min-height: 30px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #4ade80, stop:1 #22c55e);
            }
            QPushButton:pressed {
                background: #16a34a;
            }
        """)
        
        coords_layout.addWidget(lat_label)
        coords_layout.addWidget(self.latitude_edit)
        coords_layout.addWidget(lon_label)
        coords_layout.addWidget(self.longitude_edit)
        coords_layout.addWidget(self.get_location_button)
        coords_layout.addStretch()
        
        layout.addRow("Coordinates:", coords_layout)
        
        # Elevation - Green spinbox
        self.elevation_spin = self.create_colored_spinbox(10, " m", "#22c55e", -100, 5000)
        layout.addRow("Elevation:", self.elevation_spin)
        
        # Timezone - Green combo
        self.timezone_combo = self.create_colored_combobox([], "🇺🇸 America/New_York", "#22c55e")
        layout.addRow("Timezone:", self.timezone_combo)
        
        # UTC Offset - Green spinbox
        self.utc_spin = self.create_colored_spinbox(-5, " hours", "#22c55e", -12, 14)
        layout.addRow("UTC Offset:", self.utc_spin)
        
        group.setLayout(layout)
        return group

    def get_from_map(self):
        """REAL implementation: Get location from map/address search"""
        try:
            if not MAP_INTEGRATION_AVAILABLE:
                QMessageBox.information(
                    self,
                    "🗺️ Map Integration",
                    "Map integration module not available.\n\n"
                    "Install required dependencies and ensure map_integration.py exists."
                )
                return
        
            # Create a dialog for location search
            from PySide6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QListWidget, QListWidgetItem
        
            dialog = QDialog(self)
            dialog.setWindowTitle("📍 Search Location")
            dialog.setMinimumWidth(500)
            dialog.setMinimumHeight(400)
        
            layout = QVBoxLayout(dialog)
        
            # Search input
            search_layout = QHBoxLayout()
            search_input = QLineEdit()
            search_input.setPlaceholderText("Enter address, city, or coordinates...")
            search_input.setStyleSheet("""
                QLineEdit {
                    padding: 8px;
                    font-size: 12px;
                    border: 1px solid #3b82f6;
                    border-radius: 4px;
                }
            """)
        
            search_button = QPushButton("🔍 Search")
            search_button.setStyleSheet("""
                QPushButton {
                    background: #3b82f6;
                    color: white;
                    padding: 8px 16px;
                    border-radius: 4px;
                    font-weight: 600;
                }
                QPushButton:hover {
                    background: #2563eb;
                }
            """)
        
            search_layout.addWidget(search_input)
            search_layout.addWidget(search_button)
        
            # Results list
            results_list = QListWidget()
            results_list.setStyleSheet("""
                QListWidget {
                    border: 1px solid #d1d5db;
                    border-radius: 4px;
                    padding: 4px;
                    font-size: 11px;
                }
                QListWidget::item {
                    padding: 8px;
                    border-bottom: 1px solid #e5e7eb;
                }
                QListWidget::item:selected {
                    background-color: #dbeafe;
                    color: #1e40af;
                }
            """)
        
            # Buttons
            button_layout = QHBoxLayout()
            select_button = QPushButton("✅ Select Location")
            select_button.setStyleSheet("""
                QPushButton {
                    background: #10b981;
                    color: white;
                    padding: 8px 16px;
                    border-radius: 4px;
                    font-weight: 600;
                }
                QPushButton:hover {
                    background: #059669;
                }
                QPushButton:disabled {
                    background: #cbd5e1;
                }
            """)
        
            cancel_button = QPushButton("❌ Cancel")
            cancel_button.setStyleSheet("""
                QPushButton {
                    background: #ef4444;
                    color: white;
                    padding: 8px 16px;
                    border-radius: 4px;
                    font-weight: 600;
                }
                QPushButton:hover {
                    background: #dc2626;
                }
            """)
        
            button_layout.addWidget(select_button)
            button_layout.addWidget(cancel_button)
        
            # Status label
            status_label = QLabel("Enter a location to search...")
            status_label.setStyleSheet("color: #6b7280; font-size: 11px;")
        
            # Add to layout
            layout.addLayout(search_layout)
            layout.addWidget(results_list)
            layout.addWidget(status_label)
            layout.addLayout(button_layout)
        
            # Store selected location
            selected_location = None
        
            def perform_search():
                """Perform location search"""
                query = search_input.text().strip()
                if not query:
                    status_label.setText("⚠️ Please enter a search term")
                    return
            
                status_label.setText("🔍 Searching...")
                results_list.clear()
                search_button.setEnabled(False)
            
                # Use a thread to avoid UI freezing
                from PySide6.QtCore import QThread, Signal
            
                class SearchThread(QThread):
                    finished = Signal(list, str)
                
                    def __init__(self, query):
                        super().__init__()
                        self.query = query
                
                    def run(self):
                        try:
                            selector = get_map_selector()
                            locations = selector.search_locations(self.query, limit=10)
                            self.finished.emit(locations, "✅ Search complete")
                        except Exception as e:
                            self.finished.emit([], f"❌ Error: {str(e)[:50]}")
            
                thread = SearchThread(query)
                thread.finished.connect(lambda locations, msg: on_search_complete(locations, msg))
                thread.start()
        
            def on_search_complete(locations, message):
                """Handle search completion"""
                search_button.setEnabled(True)
                status_label.setText(message)
            
                if not locations:
                    item = QListWidgetItem("No locations found. Try a different search.")
                    item.setFlags(item.flags() & ~Qt.ItemIsSelectable)
                    results_list.addItem(item)
                    return
            
                for location in locations:
                    item_text = f"{location.name}\n📍 {location.latitude:.4f}, {location.longitude:.4f}"
                    if location.city:
                        item_text += f" | 🏙️ {location.city}"
                    if location.country:
                        item_text += f" | {location.country}"
                
                    item = QListWidgetItem(item_text)
                    item.setData(Qt.UserRole, location)  # Store location object
                    results_list.addItem(item)
            
                results_list.setCurrentRow(0)
        
            def on_item_selected():
                """Handle location selection"""
                current_item = results_list.currentItem()
                if not current_item:
                    return
            
                location = current_item.data(Qt.UserRole)
                if isinstance(location, GeoLocation):
                    nonlocal selected_location
                    selected_location = location
                    select_button.setEnabled(True)
        
            def on_select():
                """Apply selected location"""
                if selected_location:
                    # Update UI with selected location
                    self.name_edit.setText(selected_location.name)
                    self.city_edit.setText(selected_location.city)
                    self.country_edit.setText(selected_location.country)
                    self.latitude_edit.setText(f"{selected_location.latitude:.6f}")
                    self.longitude_edit.setText(f"{selected_location.longitude:.6f}")
                
                    # Get detailed info (timezone, elevation)
                    try:
                        selector = get_map_selector()
                        detailed_location = selector.get_address_from_coordinates(
                            selected_location.latitude,
                            selected_location.longitude
                        )
                    
                        if detailed_location:
                            if detailed_location.timezone:
                                # Find matching timezone in combo
                                for i in range(self.timezone_combo.count()):
                                    if detailed_location.timezone in self.timezone_combo.itemText(i):
                                        self.timezone_combo.setCurrentIndex(i)
                                        break
                        
                            if detailed_location.elevation:
                                self.elevation_spin.setValue(int(detailed_location.elevation))
                    except:
                        pass  # Use default values if detailed lookup fails
                
                    dialog.accept()
                    self.status_label.setText(f"📍 Location set: {selected_location.name}")
        
            # Connect signals
            search_button.clicked.connect(perform_search)
            search_input.returnPressed.connect(perform_search)
            results_list.itemSelectionChanged.connect(on_item_selected)
            select_button.clicked.connect(on_select)
            cancel_button.clicked.connect(dialog.reject)
            select_button.setEnabled(False)
        
            # Show dialog
            dialog.exec()
        
        except Exception as e:
            QMessageBox.critical(
                self,
                "Error",
                f"Failed to get location from map:\n{str(e)}"
            )
    
    def create_colored_database_group(self):
        """Create location database group with purple theme"""
        group = QGroupBox("🗄️ Location Database")
        group.setStyleSheet("""
            QGroupBox {
                background: white;
                border: 1px solid #e9d5ff;
                border-radius: 8px;
                margin-top: 6px;
                padding-top: 10px;
                font-weight: 600;
                color: #7e22ce;
                font-size: 13px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 8px;
                padding: 4px 12px 4px 12px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #a855f7, stop:1 #9333ea);
                color: white;
                border-radius: 4px;
                font-weight: 600;
                font-size: 12px;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(12, 15, 12, 12)
        layout.setSpacing(10)
        
        # Locations table with enhanced styling
        self.locations_table = QTableWidget()
        self.locations_table.setColumnCount(5)
        self.locations_table.setHorizontalHeaderLabels([
            "📍 Name", "🏙️ City", "🇺🇳 Country", "📍 Latitude", "📍 Longitude"
        ])
        self.locations_table.horizontalHeader().setStretchLastSection(True)
        self.locations_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.locations_table.setMinimumHeight(180)
        self.locations_table.itemSelectionChanged.connect(self.on_location_selected)
        
        # Style the table
        self.locations_table.setStyleSheet("""
            QTableWidget {
                background: white;
                border: 1px solid #e9d5ff;
                border-radius: 6px;
                gridline-color: #f3e8ff;
                alternate-background-color: #faf5ff;
                selection-background-color: #f3e8ff;
                selection-color: #7e22ce;
                font-size: 11px;
            }
            QTableWidget::item {
                padding: 6px 8px;
                border-bottom: 1px solid #f3e8ff;
            }
            QTableWidget::item:selected {
                background-color: #f3e8ff;
                color: #7e22ce;
                font-weight: 600;
            }
            QHeaderView::section {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #a855f7, stop:1 #9333ea);
                color: white;
                padding: 8px 8px;
                border: none;
                font-weight: 600;
                font-size: 11px;
            }
            QTableWidget QScrollBar:vertical {
                background-color: #faf5ff;
                width: 8px;
                border-radius: 4px;
            }
            QTableWidget QScrollBar::handle:vertical {
                background-color: #d8b4fe;
                border-radius: 4px;
                min-height: 20px;
            }
        """)
        
        layout.addWidget(self.locations_table)
        
        # Colorful buttons for location management
        button_layout = QHBoxLayout()
        button_layout.setSpacing(8)
        
        # Add Current button - Green
        add_button = QPushButton("➕ Add Current")
        add_button.clicked.connect(self.add_current_location)
        add_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #10b981, stop:1 #059669);
                color: white;
                font-weight: 600;
                font-size: 11px;
                border-radius: 4px;
                border: none;
                padding: 6px 12px;
                min-height: 30px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #34d399, stop:1 #10b981);
            }
            QPushButton:pressed {
                background: #059669;
            }
        """)
        
        # Remove Selected button - Red
        remove_button = QPushButton("🗑️ Remove Selected")
        remove_button.clicked.connect(self.remove_location)
        remove_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #ef4444, stop:1 #dc2626);
                color: white;
                font-weight: 600;
                font-size: 11px;
                border-radius: 4px;
                border: none;
                padding: 6px 12px;
                min-height: 30px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #f87171, stop:1 #ef4444);
            }
            QPushButton:pressed {
                background: #dc2626;
            }
        """)
        
        # Load Presets button - Blue
        load_preset_button = QPushButton("📂 Load Presets")
        load_preset_button.clicked.connect(self.load_preset_locations)
        load_preset_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #3b82f6, stop:1 #2563eb);
                color: white;
                font-weight: 600;
                font-size: 11px;
                border-radius: 4px;
                border: none;
                padding: 6px 12px;
                min-height: 30px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #60a5fa, stop:1 #3b82f6);
            }
            QPushButton:pressed {
                background: #2563eb;
            }
        """)
        
        # Save Database button - Orange
        save_db_button = QPushButton("💾 Save Database")
        save_db_button.clicked.connect(self.save_location_database)
        save_db_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #f97316, stop:1 #ea580c);
                color: white;
                font-weight: 600;
                font-size: 11px;
                border-radius: 4px;
                border: none;
                padding: 6px 12px;
                min-height: 30px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #fb923c, stop:1 #f97316);
            }
            QPushButton:pressed {
                background: #ea580c;
            }
        """)
        
        button_layout.addWidget(add_button)
        button_layout.addWidget(remove_button)
        button_layout.addWidget(load_preset_button)
        button_layout.addWidget(save_db_button)
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        group.setLayout(layout)
        return group
    
    def create_colored_climate_group(self):
        """Create climate zone group with orange theme"""
        group = QGroupBox("☀️ Climate Zone")
        group.setStyleSheet("""
            QGroupBox {
                background: white;
                border: 1px solid #fed7aa;
                border-radius: 8px;
                margin-top: 6px;
                padding-top: 10px;
                font-weight: 600;
                color: #9a3412;
                font-size: 13px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 8px;
                padding: 4px 12px 4px 12px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #f97316, stop:1 #ea580c);
                color: white;
                border-radius: 4px;
                font-weight: 600;
                font-size: 12px;
            }
        """)
        
        layout = QFormLayout()
        layout.setVerticalSpacing(10)
        layout.setHorizontalSpacing(20)
        layout.setContentsMargins(12, 15, 12, 12)
        
        # Climate zone - Orange combo
        self.climate_combo = self.create_colored_combobox([], "🌤️ Temperate", "#f97316")
        layout.addRow("Climate Zone:", self.climate_combo)
        
        # Köppen classification - Orange combo
        self.koppen_combo = self.create_colored_combobox([], "🌳 Cfa - Humid subtropical", "#f97316")
        layout.addRow("Köppen Classification:", self.koppen_combo)
        
        # Average temperature - Orange inputs
        temp_layout = QHBoxLayout()
        temp_layout.setSpacing(8)
        
        min_label = QLabel("❄️ Min:")
        min_label.setStyleSheet("color: #0ea5e9; font-weight: 600; font-size: 11px;")
        
        self.temp_min_spin = self.create_colored_double_spinbox(0, "°C", "#0ea5e9", -50, 50)
        self.temp_min_spin.setDecimals(1)
        
        max_label = QLabel("🔥 Max:")
        max_label.setStyleSheet("color: #ef4444; font-weight: 600; font-size: 11px;")
        
        self.temp_max_spin = self.create_colored_double_spinbox(25, "°C", "#ef4444", -50, 50)
        self.temp_max_spin.setDecimals(1)
        
        avg_label = QLabel("🌡️ Avg:")
        avg_label.setStyleSheet("color: #f97316; font-weight: 600; font-size: 11px;")
        
        self.temp_avg_spin = self.create_colored_double_spinbox(12, "°C", "#f97316", -50, 50)
        self.temp_avg_spin.setDecimals(1)
        
        temp_layout.addWidget(min_label)
        temp_layout.addWidget(self.temp_min_spin)
        temp_layout.addWidget(max_label)
        temp_layout.addWidget(self.temp_max_spin)
        temp_layout.addWidget(avg_label)
        temp_layout.addWidget(self.temp_avg_spin)
        temp_layout.addStretch()
        
        layout.addRow("Temperature Range:", temp_layout)
        
        # Annual precipitation - Orange spinbox
        self.precipitation_spin = self.create_colored_spinbox(1200, " mm/year", "#f97316", 0, 10000)
        layout.addRow("💧 Annual Precipitation:", self.precipitation_spin)
        
        # Solar potential - Orange/Yellow spinbox
        self.solar_potential_spin = self.create_colored_double_spinbox(4.5, " kWh/m²/day", "#f59e0b", 0, 8)
        self.solar_potential_spin.setDecimals(1)
        layout.addRow("☀️ Solar Potential:", self.solar_potential_spin)
        
        group.setLayout(layout)
        return group
    
    def create_colored_spinbox(self, value, suffix, color, min_val, max_val):
        """Create a colored spinbox"""
        spinbox = QSpinBox()
        spinbox.setRange(min_val, max_val)
        spinbox.setValue(value)
        spinbox.setSuffix(suffix)
        spinbox.valueChanged.connect(self.on_config_changed)
        spinbox.setFixedHeight(30)
        
        spinbox.setStyleSheet(f"""
            QSpinBox {{
                background: white;
                border: 1px solid {color}80;
                border-radius: 4px;
                padding: 6px 10px;
                color: {color};
                font-weight: 600;
                font-size: 12px;
                selection-background-color: {color}30;
            }}
            QSpinBox:hover {{
                border: 2px solid {color};
                padding: 5px 9px;
            }}
            QSpinBox::up-button, QSpinBox::down-button {{
                background-color: {color}30;
                border: none;
                border-radius: 2px;
                width: 18px;
            }}
            QSpinBox::up-button:hover, QSpinBox::down-button:hover {{
                background-color: {color}50;
            }}
        """)
        
        return spinbox
    
    def create_colored_double_spinbox(self, value, suffix, color, min_val, max_val):
        """Create a colored double spinbox"""
        spinbox = QDoubleSpinBox()
        spinbox.setRange(min_val, max_val)
        spinbox.setValue(value)
        spinbox.setSuffix(suffix)
        spinbox.valueChanged.connect(self.on_config_changed)
        spinbox.setFixedHeight(30)
        
        spinbox.setStyleSheet(f"""
            QDoubleSpinBox {{
                background: white;
                border: 1px solid {color}80;
                border-radius: 4px;
                padding: 6px 10px;
                color: {color};
                font-weight: 600;
                font-size: 12px;
                selection-background-color: {color}30;
            }}
            QDoubleSpinBox:hover {{
                border: 2px solid {color};
                padding: 5px 9px;
            }}
            QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {{
                background-color: {color}30;
                border: none;
                border-radius: 2px;
                width: 18px;
            }}
            QDoubleSpinBox::up-button:hover, QDoubleSpinBox::down-button:hover {{
                background-color: {color}50;
            }}
        """)
        
        return spinbox
    
    def create_colored_combobox(self, items, default, color):
        """Create a colored combobox"""
        combobox = QComboBox()
        combobox.addItems(items)
        combobox.setCurrentText(default)
        combobox.currentTextChanged.connect(self.on_config_changed)
        combobox.setFixedHeight(30)
        
        combobox.setStyleSheet(f"""
            QComboBox {{
                background: white;
                border: 1px solid {color}80;
                border-radius: 4px;
                padding: 6px 10px;
                color: {color};
                font-weight: 600;
                font-size: 12px;
            }}
            QComboBox:hover {{
                border: 2px solid {color};
                padding: 5px 9px;
            }}
            QComboBox::drop-down {{
                border-color: {color}80;
                width: 20px;
            }}
            QComboBox::down-arrow {{
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid {color};
                width: 0;
                height: 0;
            }}
            QComboBox QAbstractItemView {{
                background-color: white;
                border: 1px solid {color}80;
                border-radius: 4px;
                selection-background-color: {color}30;
                selection-color: {color};
                outline: none;
                font-size: 11px;
            }}
        """)
        
        return combobox
    
    def apply_color_scheme(self):
        """Apply overall color scheme to the tab"""
        self.setStyleSheet("""
            QWidget {
                background-color: #f8fafc;
                font-family: 'Segoe UI', 'Arial', sans-serif;
            }
            
            QLabel {
                color: #374151;
                font-size: 12px;
                font-weight: 500;
            }
            
            QScrollBar:vertical {
                border: none;
                background-color: #f1f5f9;
                width: 10px;
                border-radius: 5px;
            }
            
            QScrollBar::handle:vertical {
                background-color: #cbd5e1;
                border-radius: 5px;
                min-height: 20px;
            }
            
            QScrollBar::handle:vertical:hover {
                background-color: #94a3b8;
            }
        """)
    
    def load_data(self):
        """Load data from CSV files"""
        if not self.csv_manager:
            self.status_label.setText("❌ CSV manager not available")
            self.load_preset_locations()  # Fallback to old method
            return
        
        try:
            # Get all configuration from CSV
            config_data = self.csv_manager.get_all_configuration()
            
            if not config_data:
                self.status_label.setText("⚠️ No data loaded from CSV")
                return
            
            # Load current location
            current_location = config_data.get('current_location', {})
            if current_location:
                self.name_edit.setText(current_location.get('location_name', ''))
                self.city_edit.setText(current_location.get('city', ''))
                self.country_edit.setText(current_location.get('country', ''))
                self.region_combo.setCurrentText(current_location.get('region', '🌎 North America'))
                self.description_edit.setText(current_location.get('description', ''))
            
            # Load geographic settings
            geo_settings = config_data.get('geographic_settings', {})
            if geo_settings:
                self.latitude_edit.setText(str(geo_settings.get('latitude', 40.7128)))
                self.longitude_edit.setText(str(geo_settings.get('longitude', -74.0060)))
                self.elevation_spin.setValue(int(geo_settings.get('elevation_m', 10)))
                self.timezone_combo.setCurrentText(geo_settings.get('timezone', '🇺🇸 America/New_York'))
                self.utc_spin.setValue(int(geo_settings.get('utc_offset_hours', -5)))
            
            # Load locations database
            locations = config_data.get('locations_database', [])
            if locations:
                self.locations = []
                for loc in locations:
                    self.locations.append([
                        loc.get('location_name', ''),
                        loc.get('city', ''),
                        loc.get('country', ''),
                        float(loc.get('latitude', 0)),
                        float(loc.get('longitude', 0))
                    ])
                self.update_locations_table()
            
            # Load climate zones and populate combobox
            climate_zones = config_data.get('climate_zones', [])
            if climate_zones:
                climate_items = [zone.get('climate_zone', '') for zone in climate_zones]
                self.climate_combo.clear()
                self.climate_combo.addItems(climate_items)
                self.climate_combo.setCurrentText("🌤️ Temperate")
            
            # Load Köppen classifications
            koppen_classes = config_data.get('koppen_classifications', [])
            if koppen_classes:
                koppen_items = [cls.get('display_name', '') for cls in koppen_classes]
                self.koppen_combo.clear()
                self.koppen_combo.addItems(koppen_items)
                self.koppen_combo.setCurrentText("🌳 Cfa - Humid subtropical")
            
            # Load regions
            regions = config_data.get('regions', [])
            if regions:
                region_items = [region.get('region_name', '') for region in regions]
                self.region_combo.clear()
                self.region_combo.addItems(region_items)
                self.region_combo.setCurrentText("🌎 North America")
            
            # Load timezones
            timezones = config_data.get('timezones', [])
            if timezones:
                timezone_items = [tz.get('timezone_display', '') for tz in timezones]
                self.timezone_combo.clear()
                self.timezone_combo.addItems(timezone_items)
                self.timezone_combo.setCurrentText("🇺🇸 America/New_York")
            
            self.status_label.setText("✅ Data loaded from CSV")
            self.on_config_changed()
            
        except Exception as e:
            self.status_label.setText(f"❌ Error loading data: {str(e)[:50]}")
            print(f"Error loading location data: {e}")
            self.load_preset_locations()  # Fallback
    
    def save_to_csv(self):
        """Save current data to CSV files"""
        if not self.csv_manager:
            QMessageBox.warning(self, "Warning", "CSV manager not available")
            return
        
        try:
            # Get current configuration
            config = self.get_config()
            
            # Prepare data for CSV
            current_location = {
                'location_name': config.get('name', ''),
                'city': config.get('city', ''),
                'country': config.get('country', ''),
                'region': config.get('region', ''),
                'description': config.get('description', ''),
                'is_active': True
            }
            
            geographic_settings = {
                'latitude': config.get('latitude', 40.7128),
                'longitude': config.get('longitude', -74.0060),
                'elevation_m': config.get('elevation', 10),
                'timezone': config.get('timezone', '🇺🇸 America/New_York'),
                'utc_offset_hours': config.get('utc_offset', -5),
                'timezone_mode': 'preset',
                'coordinates_source': 'manual'
            }
            
            # Save to CSV
            self.csv_manager.save_current_location(current_location)
            self.csv_manager.save_geographic_settings(geographic_settings)
            
            # Save locations database if modified
            if hasattr(self, 'locations') and self.locations:
                locations_data = []
                for loc in self.locations:
                    locations_data.append({
                        'location_name': loc[0] if len(loc) > 0 else '',
                        'city': loc[1] if len(loc) > 1 else '',
                        'country': loc[2] if len(loc) > 2 else '',
                        'latitude': float(loc[3]) if len(loc) > 3 else 0,
                        'longitude': float(loc[4]) if len(loc) > 4 else 0,
                        'description': '',
                        'is_preset': False
                    })
                self.csv_manager.save_locations_database(locations_data)
            
            self.status_label.setText("✅ Data saved to CSV")
            QMessageBox.information(self, "Success", "Location data saved to CSV files")
            
        except Exception as e:
            self.status_label.setText(f"❌ Error saving: {str(e)[:50]}")
            QMessageBox.critical(self, "Error", f"Failed to save data: {str(e)}")
    
    def export_to_json(self):
        """Export data to JSON file"""
        if not self.csv_manager:
            QMessageBox.warning(self, "Warning", "CSV manager not available")
            return
        
        try:
            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "Export Location Data",
                os.path.expanduser("~/location_data_export.json"),
                "JSON Files (*.json);;All Files (*)"
            )
            
            if file_path:
                if self.csv_manager.export_locations_to_json(file_path):
                    self.status_label.setText(f"✅ Exported to {os.path.basename(file_path)}")
                    QMessageBox.information(
                        self,
                        "Export Successful",
                        f"Location data exported to:\n{file_path}"
                    )
                else:
                    raise Exception("Export failed")
            
        except Exception as e:
            self.status_label.setText(f"❌ Export failed: {str(e)[:50]}")
            QMessageBox.critical(self, "Export Error", f"Failed to export data: {str(e)}")
    
    def import_from_json(self):
        """Import data from JSON file"""
        if not self.csv_manager:
            QMessageBox.warning(self, "Warning", "CSV manager not available")
            return
        
        try:
            file_path, _ = QFileDialog.getOpenFileName(
                self,
                "Import Location Data",
                os.path.expanduser("~"),
                "JSON Files (*.json);;All Files (*)"
            )
            
            if file_path:
                reply = QMessageBox.question(
                    self,
                    "Confirm Import",
                    "Importing will overwrite current location data. Continue?",
                    QMessageBox.Yes | QMessageBox.No
                )
                
                if reply == QMessageBox.Yes:
                    if self.csv_manager.import_locations_from_json(file_path):
                        # Reload data from CSV
                        self.load_data()
                        self.status_label.setText(f"✅ Imported from {os.path.basename(file_path)}")
                        QMessageBox.information(
                            self,
                            "Import Successful",
                            f"Location data imported from:\n{file_path}"
                        )
                    else:
                        raise Exception("Import failed")
            
        except Exception as e:
            self.status_label.setText(f"❌ Import failed: {str(e)[:50]}")
            QMessageBox.critical(self, "Import Error", f"Failed to import data: {str(e)}")
    
    def update_locations_table(self):
        """Update locations table with current data"""
        self.locations_table.blockSignals(True)
        self.locations_table.setRowCount(len(self.locations))
        
        for row, location in enumerate(self.locations):
            for col, value in enumerate(location):
                item = QTableWidgetItem(str(value))
                
                # Color code based on column
                if col == 2:  # Country column
                    if "🇺🇸" in str(value):
                        item.setForeground(QColor("#3b82f6"))
                    elif "🇬🇧" in str(value):
                        item.setForeground(QColor("#ef4444"))
                    elif "🇯🇵" in str(value):
                        item.setForeground(QColor("#dc2626"))
                    elif "🇦🇺" in str(value):
                        item.setForeground(QColor("#f59e0b"))
                    elif "🇩🇪" in str(value):
                        item.setForeground(QColor("#000000"))
                    elif "🇦🇪" in str(value):
                        item.setForeground(QColor("#22c55e"))
                    elif "🇮🇳" in str(value):
                        item.setForeground(QColor("#f97316"))
                    item.setFont(QFont("Arial", 10, QFont.Bold))
                elif col in [3, 4]:  # Latitude/Longitude columns
                    try:
                        coord = float(value)
                        if -90 <= coord <= 90:  # Latitude
                            if abs(coord) <= 30:
                                item.setForeground(QColor("#22c55e"))  # Tropical
                            elif abs(coord) <= 60:
                                item.setForeground(QColor("#f59e0b"))  # Temperate
                            else:
                                item.setForeground(QColor("#0ea5e9"))  # Polar
                        else:  # Longitude
                            item.setForeground(QColor("#8b5cf6"))
                        item.setFont(QFont("Arial", 10, QFont.Bold))
                    except:
                        pass
                
                self.locations_table.setItem(row, col, item)
        
        self.locations_table.blockSignals(False)
    
    def add_current_location(self):
        """Add current location to database"""
        try:
            lat = float(self.latitude_edit.text() or 0)
            lon = float(self.longitude_edit.text() or 0)
            
            current_location = [
                self.name_edit.text(),
                self.city_edit.text(),
                self.country_edit.text(),
                lat,
                lon
            ]
            
            self.locations.append(current_location)
            self.update_locations_table()
            
            # Also save to CSV if manager available
            if self.csv_manager:
                location_data = {
                    'location_name': self.name_edit.text(),
                    'city': self.city_edit.text(),
                    'country': self.country_edit.text(),
                    'latitude': lat,
                    'longitude': lon,
                    'description': self.description_edit.toPlainText(),
                    'is_preset': False
                }
                self.csv_manager.add_location_to_database(location_data)
            
            self.status_label.setText("✅ Location added to database")
            
        except Exception as e:
            self.status_label.setText(f"❌ Error adding location: {str(e)[:50]}")
            QMessageBox.warning(self, "Error", f"Failed to add location: {str(e)}")
    
    def remove_location(self):
        """Remove selected location"""
        selected = self.locations_table.currentRow()
        if selected >= 0:
            location_name = self.locations[selected][0]
            self.locations.pop(selected)
            self.update_locations_table()
            
            # Also remove from CSV if manager available
            if self.csv_manager:
                self.csv_manager.remove_location_from_database(location_name)
            
            self.status_label.setText("✅ Location removed from database")
    
    def on_location_selected(self):
        """Handle location selection from table"""
        selected = self.locations_table.currentRow()
        if selected >= 0 and selected < len(self.locations):
            location = self.locations[selected]
            
            self.name_edit.setText(location[0])
            self.city_edit.setText(location[1])
            self.country_edit.setText(location[2])
            self.latitude_edit.setText(str(location[3]))
            self.longitude_edit.setText(str(location[4]))
            
            self.on_config_changed()
    
    def get_from_map(self):
        """Get location from map (placeholder)"""
        QMessageBox.information(
            self,
            "🗺️ Map Integration",
            "Map integration would be implemented here.\n\n"
            "In a full implementation, this would open a map widget "
            "to select location coordinates interactively."
        )
    
    def save_location_database(self):
        """Save location database to file"""
        if not self.csv_manager:
            # Fallback to original method
            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "💾 Save Location Database",
                os.path.expanduser("~/locations.json"),
                "JSON Files (*.json);;All Files (*)"
            )
            
            if file_path:
                data = {
                    'locations': self.locations,
                    'current_config': self.get_config()
                }
                
                try:
                    with open(file_path, 'w') as f:
                        json.dump(data, f, indent=4)
                    
                    QMessageBox.information(
                        self,
                        "✅ Database Saved",
                        f"Location database saved to:\n{file_path}"
                    )
                except Exception as e:
                    QMessageBox.critical(
                        self,
                        "❌ Save Failed",
                        f"Failed to save database:\n{str(e)}"
                    )
            return
        
        # Use CSV manager method
        self.save_to_csv()
    
    def load_preset_locations(self):
        """Load preset locations with enhanced colors"""
        preset_locations = [
            ["🗽 New York Microgrid", "New York", "🇺🇸 USA", 40.7128, -74.0060],
            ["🏰 London Test Grid", "London", "🇬🇧 UK", 51.5074, -0.1278],
            ["🗼 Tokyo Smart Grid", "Tokyo", "🇯🇵 Japan", 35.6762, 139.6503],
            ["🎡 Sydney Renewable", "Sydney", "🇦🇺 Australia", -33.8688, 151.2093],
            ["🇩🇪 Berlin Microgrid", "Berlin", "🇩🇪 Germany", 52.5200, 13.4050],
            ["🌞 California Solar Farm", "Los Angeles", "🇺🇸 USA", 34.0522, -118.2437],
            ["💨 Texas Wind Grid", "Austin", "🇺🇸 USA", 30.2672, -97.7431],
            ["☀️ Dubai Solar Project", "Dubai", "🇦🇪 UAE", 25.2048, 55.2708]
        ]
        
        self.locations = preset_locations.copy()
        self.update_locations_table()
        self.status_label.setText("📂 Loaded preset locations")
    
    def on_config_changed(self):
        """Handle configuration changes"""
        self.config = self.get_config()
        self.configuration_changed.emit('location', self.config)
    
    def get_config(self):
        """Get current configuration"""
        try:
            lat = float(self.latitude_edit.text())
        except:
            lat = 40.7128
        
        try:
            lon = float(self.longitude_edit.text())
        except:
            lon = -74.0060
        
        # Clean emojis from stored values
        def clean_text(text):
            if not isinstance(text, str):
                return text
            # Remove common emojis and flags
            emojis = ["🗽", "🏰", "🗼", "🎡", "🇩🇪", "🌞", "💨", "☀️", 
                     "🇺🇸", "🇬🇧", "🇯🇵", "🇦🇺", "🇦🇪", "🌎", "🇪🇺", 
                     "🌏", "🇧🇷", "🌍", "🇦🇺", "🇸🇦", "🌴", "🏜️", "🌤️",
                     "❄️", "🧊", "🍋", "🌴", "⛰️", "🌧️", "🌿", "🔥",
                     "🏜️", "🌵", "🌳", "🌊", "🌫️", "☀️", "🌦️", "🏔️",
                     "📍", "🗺️", "🗄️", "☀️", "❄️", "🔥", "🌡️", "💧"]
            for emoji in emojis:
                text = text.replace(emoji, "").strip()
            return text
        
        return {
            'name': clean_text(self.name_edit.text()),
            'city': clean_text(self.city_edit.text()),
            'country': clean_text(self.country_edit.text()),
            'region': clean_text(self.region_combo.currentText()),
            'description': self.description_edit.toPlainText(),
            'latitude': lat,
            'longitude': lon,
            'elevation': self.elevation_spin.value(),
            'timezone': clean_text(self.timezone_combo.currentText()),
            'utc_offset': self.utc_spin.value(),
            'climate_zone': clean_text(self.climate_combo.currentText()),
            'koppen_class': clean_text(self.koppen_combo.currentText()),
            'temp_min': self.temp_min_spin.value(),
            'temp_max': self.temp_max_spin.value(),
            'temp_avg': self.temp_avg_spin.value(),
            'precipitation': self.precipitation_spin.value(),
            'solar_potential': self.solar_potential_spin.value(),
            'location_database': [[clean_text(item) for item in loc] for loc in self.locations]
        }
    
    def update_from_config(self, config_data):
        """Update from configuration data"""
        location_config = config_data.get('location', {})
        
        if location_config:
            # Update current location
            name = location_config.get('name', 'New York Microgrid')
            self.name_edit.setText(self.add_name_emoji(name))
            
            self.city_edit.setText(location_config.get('city', 'New York'))
            
            country = location_config.get('country', 'USA')
            self.country_edit.setText(self.add_country_emoji(country))
            
            region = location_config.get('region', 'North America')
            self.region_combo.setCurrentText(self.add_region_emoji(region))
            
            self.description_edit.setText(location_config.get('description', ''))
            
            # Update geographic settings
            self.latitude_edit.setText(str(location_config.get('latitude', 40.7128)))
            self.longitude_edit.setText(str(location_config.get('longitude', -74.0060)))
            self.elevation_spin.setValue(location_config.get('elevation', 10))
            
            timezone = location_config.get('timezone', 'America/New_York')
            self.timezone_combo.setCurrentText(self.add_timezone_emoji(timezone))
            
            self.utc_spin.setValue(location_config.get('utc_offset', -5))
            
            # Update climate zone
            climate = location_config.get('climate_zone', 'Temperate')
            self.climate_combo.setCurrentText(self.add_climate_emoji(climate))
            
            koppen = location_config.get('koppen_class', 'Cfa - Humid subtropical')
            self.koppen_combo.setCurrentText(self.add_koppen_emoji(koppen))
            
            self.temp_min_spin.setValue(location_config.get('temp_min', 0))
            self.temp_max_spin.setValue(location_config.get('temp_max', 25))
            self.temp_avg_spin.setValue(location_config.get('temp_avg', 12))
            self.precipitation_spin.setValue(location_config.get('precipitation', 1200))
            self.solar_potential_spin.setValue(location_config.get('solar_potential', 4.5))
            
            # Update location database with emojis
            locations = location_config.get('location_database', [])
            if locations:
                self.locations = []
                for loc in locations:
                    name = loc[0] if len(loc) > 0 else ''
                    city = loc[1] if len(loc) > 1 else ''
                    country = loc[2] if len(loc) > 2 else ''
                    lat = loc[3] if len(loc) > 3 else 0
                    lon = loc[4] if len(loc) > 4 else 0
                    
                    # Add appropriate emojis
                    emoji_name = self.add_name_emoji(name)
                    emoji_country = self.add_country_emoji(country)
                    self.locations.append([emoji_name, city, emoji_country, lat, lon])
                self.update_locations_table()
            
            # Update internal config
            self.config = location_config
    
    def add_name_emoji(self, name):
        """Add appropriate emoji to location name"""
        name_lower = name.lower()
        if 'new york' in name_lower:
            return "🗽 " + name
        elif 'london' in name_lower:
            return "🏰 " + name
        elif 'tokyo' in name_lower:
            return "🗼 " + name
        elif 'sydney' in name_lower:
            return "🎡 " + name
        elif 'berlin' in name_lower:
            return "🇩🇪 " + name
        elif 'california' in name_lower or 'los angeles' in name_lower:
            return "🌞 " + name
        elif 'texas' in name_lower or 'austin' in name_lower:
            return "💨 " + name
        elif 'dubai' in name_lower:
            return "☀️ " + name
        return "📍 " + name
    
    def add_country_emoji(self, country):
        """Add appropriate emoji to country name"""
        country_lower = country.lower()
        if 'usa' in country_lower or 'united states' in country_lower:
            return "🇺🇸 " + country
        elif 'uk' in country_lower or 'united kingdom' in country_lower:
            return "🇬🇧 " + country
        elif 'japan' in country_lower:
            return "🇯🇵 " + country
        elif 'australia' in country_lower:
            return "🇦🇺 " + country
        elif 'germany' in country_lower:
            return "🇩🇪 " + country
        elif 'uae' in country_lower or 'united arab emirates' in country_lower:
            return "🇦🇪 " + country
        elif 'india' in country_lower:
            return "🇮🇳 " + country
        elif 'brazil' in country_lower:
            return "🇧🇷 " + country
        elif 'egypt' in country_lower:
            return "🇪🇬 " + country
        return country
    
    def add_region_emoji(self, region):
        """Add appropriate emoji to region name"""
        region_lower = region.lower()
        if 'north america' in region_lower:
            return "🌎 " + region
        elif 'europe' in region_lower:
            return "🇪🇺 " + region
        elif 'asia' in region_lower:
            return "🌏 " + region
        elif 'south america' in region_lower:
            return "🇧🇷 " + region
        elif 'africa' in region_lower:
            return "🌍 " + region
        elif 'australia' in region_lower or 'oceania' in region_lower:
            return "🇦🇺 " + region
        elif 'middle east' in region_lower:
            return "🇸🇦 " + region
        return region
    
    def add_timezone_emoji(self, timezone):
        """Add appropriate emoji to timezone"""
        timezone_lower = timezone.lower()
        if 'auto' in timezone_lower:
            return "🌍 Auto-detect"
        elif 'new york' in timezone_lower:
            return "🇺🇸 America/New_York"
        elif 'chicago' in timezone_lower:
            return "🇺🇸 America/Chicago"
        elif 'denver' in timezone_lower:
            return "🇺🇸 America/Denver"
        elif 'los angeles' in timezone_lower:
            return "🇺🇸 America/Los_Angeles"
        elif 'london' in timezone_lower:
            return "🇬🇧 Europe/London"
        elif 'paris' in timezone_lower:
            return "🇫🇷 Europe/Paris"
        elif 'berlin' in timezone_lower:
            return "🇩🇪 Europe/Berlin"
        elif 'tokyo' in timezone_lower:
            return "🇯🇵 Asia/Tokyo"
        elif 'shanghai' in timezone_lower:
            return "🇨🇳 Asia/Shanghai"
        elif 'sydney' in timezone_lower:
            return "🇦🇺 Australia/Sydney"
        return timezone
    
    def add_climate_emoji(self, climate):
        """Add appropriate emoji to climate zone"""
        climate_lower = climate.lower()
        if 'tropical' in climate_lower:
            return "🌴 " + climate
        elif 'arid' in climate_lower or 'desert' in climate_lower:
            return "🏜️ " + climate
        elif 'temperate' in climate_lower:
            return "🌤️ " + climate
        elif 'continental' in climate_lower:
            return "❄️ " + climate
        elif 'polar' in climate_lower:
            return "🧊 " + climate
        elif 'mediterranean' in climate_lower:
            return "🍋 " + climate
        elif 'subtropical' in climate_lower:
            return "🌴 " + climate
        elif 'highland' in climate_lower:
            return "⛰️ " + climate
        return climate
    
    def add_koppen_emoji(self, koppen):
        """Add appropriate emoji to Köppen classification"""
        koppen_lower = koppen.lower()
        if 'tropical rainforest' in koppen_lower:
            return "🌴 " + koppen
        elif 'tropical monsoon' in koppen_lower:
            return "🌧️ " + koppen
        elif 'tropical savanna' in koppen_lower:
            return "🌿 " + koppen
        elif 'hot desert' in koppen_lower:
            return "🔥 " + koppen
        elif 'cold desert' in koppen_lower:
            return "❄️ " + koppen
        elif 'hot semi-arid' in koppen_lower:
            return "🏜️ " + koppen
        elif 'cold semi-arid' in koppen_lower:
            return "🌵 " + koppen
        elif 'humid subtropical' in koppen_lower:
            return "🌳 " + koppen
        elif 'temperate oceanic' in koppen_lower:
            return "🌊 " + koppen
        elif 'subpolar oceanic' in koppen_lower:
            return "🌫️ " + koppen
        elif 'hot-summer mediterranean' in koppen_lower:
            return "☀️ " + koppen
        elif 'warm-summer mediterranean' in koppen_lower:
            return "🌤️ " + koppen
        elif 'monsoon-influenced' in koppen_lower:
            return "🌦️ " + koppen
        elif 'subtropical highland' in koppen_lower:
            return "⛰️ " + koppen
        elif 'hot-summer humid continental' in koppen_lower:
            return "🔥 " + koppen
        elif 'warm-summer humid continental' in koppen_lower:
            return "🌡️ " + koppen
        elif 'subarctic' in koppen_lower:
            return "❄️ " + koppen
        elif 'extremely cold subarctic' in koppen_lower:
            return "🥶 " + koppen
        elif 'tundra' in koppen_lower:
            return "🏔️ " + koppen
        elif 'ice cap' in koppen_lower:
            return "🧊 " + koppen
        return koppen