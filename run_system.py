#!/usr/bin/env python3

"""
Simple run script for Zone-Based Retail System
This script just runs the retail system (backend should be started separately)
"""

import sys
import os

def main():
    print("🚀 Starting Zone-Based Retail System")
    print("Note: Make sure backend is running separately with: python3 backend.py")
    print()
    
    # Check if required files exist
    if not os.path.exists("zone_based_retail_system.py"):
        print("❌ zone_based_retail_system.py not found")
        return 1
    
    # Import and run the system
    try:
        from zone_based_retail_system import ZoneBasedRetailSystem
        
        # Create system (without action model for simplicity)
        system = ZoneBasedRetailSystem(
            action_model_path="models/best_action_model.pth" if os.path.exists("models/best_action_model.pth") else None,
            backend_url="http://127.0.0.1:8001"
        )
        
        print("System initialized successfully!")
        print("\n" + "="*50)
        print("Zone Controls:")
        print("  '1' - Entrance Zone (Customer Registration)")
        print("  '2' - Shopping Zone (Item Pickup Tracking)")
        print("  '3' - Billing Zone (Item Verification & Payment)")
        print("  'q' - Quit System")
        print("="*50)
        
        # Run the system
        system.run()
        
    except Exception as e:
        print(f"❌ Error running system: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())