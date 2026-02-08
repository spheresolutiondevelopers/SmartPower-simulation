"""
Resource manager for icons, images, and other assets
"""

from pathlib import Path
from PySide6.QtGui import QIcon, QPixmap, QImage
from PySide6.QtCore import QFile, QIODevice

class ResourceManager:
    """Manages application resources"""
    
    def __init__(self):
        self.base_dir = Path(__file__).parent.parent.parent
        self.resource_dir = self.base_dir / "resources"
        self.icons_dir = self.resource_dir / "icons"
        self.images_dir = self.resource_dir / "images"
        
        # Create directories if they don't exist
        self.resource_dir.mkdir(exist_ok=True)
        self.icons_dir.mkdir(exist_ok=True)
        self.images_dir.mkdir(exist_ok=True)
    
    def get_icon(self, name: str, theme: str = "light") -> QIcon:
        """Get icon by name"""
        icon_path = self.icons_dir / theme / f"{name}.svg"
        if icon_path.exists():
            return QIcon(str(icon_path))
        
        # Fallback to PNG
        icon_path = self.icons_dir / theme / f"{name}.png"
        if icon_path.exists():
            return QIcon(str(icon_path))
        
        # Return empty icon if not found
        return QIcon()
    
    def get_pixmap(self, name: str) -> QPixmap:
        """Get pixmap by name"""
        image_path = self.images_dir / f"{name}.png"
        if image_path.exists():
            return QPixmap(str(image_path))
        return QPixmap()
    
    def load_style(self, name: str) -> str:
        """Load stylesheet by name"""
        style_path = self.base_dir / "src" / "ui" / "styles" / f"{name}.qss"
        if style_path.exists():
            with open(style_path, 'r', encoding='utf-8') as f:
                return f.read()
        return ""