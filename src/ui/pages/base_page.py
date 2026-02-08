"""
Base page template for all application pages
"""

from PySide6.QtWidgets import QWidget, QVBoxLayout, QScrollArea, QFrame
from PySide6.QtCore import Qt

class BasePage(QWidget):
    """Base template for all application pages"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._initialized = False
        self.setup_base_layout()
    
    def setup_base_layout(self):
        """Setup base page layout - creates scrollable area"""
        if self._initialized:
            return
            
        # Main layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Create scroll area
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
            QScrollBar:vertical {
                border: none;
                background: #ecf0f1;
                width: 8px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background: #95a5a6;
                border-radius: 4px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background: #7f8c8d;
            }
        """)
        
        # Create container widget
        self.container = QWidget()
        self.container.setObjectName("pageContainer")
        
        # Set container to scroll area
        self.scroll_area.setWidget(self.container)
        
        # Add scroll area to main layout
        main_layout.addWidget(self.scroll_area)
        
        self._initialized = True
    
    def get_content_widget(self):
        """Get the content widget where child pages should add their content"""
        return self.container
    
    def set_content_layout(self, layout):
        """Set the layout for the content widget"""
        self.container.setLayout(layout)