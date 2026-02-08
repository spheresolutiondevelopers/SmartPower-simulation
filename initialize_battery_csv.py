
#!/usr/bin/env python
"""
Standalone Battery CSV Data Initialization Script
Initialize the complete battery CSV data structure
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

try:
    from src.models.battery_csv import initialize_battery_data
    
    print("="*60)
    print("BATTERY CSV DATA INITIALIZATION")
    print("="*60)
    
    # Get base path
    data_path = project_root / 'data'
    print(f"Data path: {data_path}")
    
    # Initialize data structure
    print("\nInitializing battery CSV data structure...")
    results = initialize_battery_data(data_path, force=False)
    
    if results:
        print("\n✅ Initialization completed!")
        print("\nResults:")
        success_count = sum(1 for success in results.values() if success)
        print(f"Successful: {success_count}/{len(results)}")
        
        for file_name, success in results.items():
            status = "✓ SUCCESS" if success else "✗ FAILED"
            print(f"  {file_name}: {status}")
            
        print(f"\n📁 Folder structure created at: {data_path / 'raw' / 'battery'}")
    else:
        print("\n❌ Initialization failed!")
        
except ImportError as e:
    print(f"Error: Could not import battery CSV module: {e}")
    print("\nPlease ensure:")
    print("1. The script is run from the project root directory")
    print("2. battery_csv.py is in src/models/")
    print("3. The project structure is correct")
    
except Exception as e:
    print(f"Error during initialization: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*60)
print("SCRIPT COMPLETE")
print("="*60)

