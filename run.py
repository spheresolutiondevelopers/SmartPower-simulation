#!/usr/bin/env python3
"""
Run script for Smart Grid Optimization Application
"""

import sys
import os
from pathlib import Path
os.environ["QT_DEBUG_PLUGIN"] = "1"

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from app import main

if __name__ == "__main__":
    main()