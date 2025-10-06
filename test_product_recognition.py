#!/usr/bin/env python3
"""Test script to verify product recognition and API checking"""

import requests
import json

# Test the product recognition system
def test_product_recognition():
    base_url = "http://localhost:8005"
    
    print("🧪 Testing Product Recognition System")
    print("=" * 50)
    
    # Test 1: Check detection status
    print("\n📊 1. Checking System Status...")
    try:
        response = requests.get(f"{base_url}/debug/detection_status")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Valid Products: {len(data['valid_product_classes'])}")
            print(f"✅ Database Products: {len(data['enhanced_database_products'])}")
            print(f"✅ Cached Products: {data['cache_size']}")
            print(f"✅ API Configured: {data['api_config']['has_api_key']}")
        else:
            print(f"❌ Status check failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Status check error: {e}")
    
    # Test 2: Test valid retail products
    print("\n📦 2. Testing Valid Retail Products...")
    valid_products = ["bottle", "apple", "coca cola", "cup"]
    
    for product in valid_products:
        print(f"\n🔍 Testing: {product}")
        try:
            response = requests.post(f"{base_url}/test_product_api", 
                                   json={"product_name": product})
            if response.status_code == 200:
                data = response.json()
                if data["status"] == "success":
                    print(f"   ✅ Found: {data['api_result']['name']} - ${data['api_result']['price']}")
                    print(f"   📦 Source: {data['lookup_source']}")
                else:
                    print(f"   ❌ Failed: {data['message']}")
            else:
                print(f"   ❌ HTTP Error: {response.status_code}")
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    # Test 3: Test invalid (non-retail) items
    print("\n🚫 3. Testing Non-Retail Items (should be rejected)...")
    invalid_items = ["tv", "refrigerator", "skateboard", "person"]
    
    for item in invalid_items:
        print(f"\n🔍 Testing: {item}")
        try:
            response = requests.post(f"{base_url}/test_product_api", 
                                   json={"product_name": item})
            if response.status_code == 200:
                data = response.json()
                if data["status"] == "invalid":
                    print(f"   ✅ Correctly rejected: {data['message']}")
                else:
                    print(f"   ⚠️ Unexpected result: {data['message']}")
            else:
                print(f"   ❌ HTTP Error: {response.status_code}")
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    print("\n" + "=" * 50)
    print("🏁 Product Recognition Test Complete!")
    print("\n💡 To monitor real-time detection:")
    print("   1. Run: python3 backend.py")
    print("   2. Open: http://localhost:8005")
    print("   3. Switch to Shopping zone")
    print("   4. Hold objects in front of camera")
    print("   5. Watch terminal for detection messages")

if __name__ == "__main__":
    test_product_recognition()