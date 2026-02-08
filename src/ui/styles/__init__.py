"""
Styles module for the application
"""

import os
from pathlib import Path

def load_stylesheet(theme="dark"):
    """
    Load stylesheet by theme name
    
    Args:
        theme: "dark", "light", or "main"
    
    Returns:
        str: Stylesheet content
    """
    style_dir = Path(__file__).parent
    
    # Default to main style
    style_file = style_dir / f"{theme}_theme.qss"
    if not style_file.exists():
        style_file = style_dir / "main_style.qss"
    
    if style_file.exists():
        with open(style_file, 'r', encoding='utf-8') as f:
            return f.read()
    
    return ""

def get_available_themes():
    """Get list of available themes"""
    style_dir = Path(__file__).parent
    themes = []
    
    for file in style_dir.glob("*.qss"):
        theme_name = file.stem.replace("_theme", "")
        if theme_name != "main":
            themes.append(theme_name)
    
    return themes

__all__ = ['load_stylesheet', 'get_available_themes']