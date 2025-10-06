#!/usr/bin/env python3
"""Test script for product API integration"""

import asyncio
import requests
import json

# API Configuration (same as in backend)
PRODUCT_API_KEY = "BRC-2024-INNOV-7X9K-PROD"
PRODUCT_API_SECRET = "sk_live_9f8e7d6c5b4a3210_innovorex_barcode_2024"
PRODUCT_API_BASE_URL = "https://api.barcodelookup.com/v3"

async def test_product_lookup(product_name):
    """Test product lookup functionality"""
    try:
        print(f"🔍 Testing API lookup for: {product_name}")
        
        # Test multiple API endpoints
        headers = {
            "Authorization": f"Bearer {PRODUCT_API_SECRET}",
            "X-API-Key": PRODUCT_API_KEY,
            "Content-Type": "application/json"
        }
        
        # Method 1: Search by product name
        search_url = f"{PRODUCT_API_BASE_URL}/products"
        params = {
            "search": product_name,
            "formatted": "y",
            "key": PRODUCT_API_KEY
        }
        
        print(f"📡 Making API request to: {search_url}")
        print(f"📊 Parameters: {params}")
        print(f"🔑 Headers: {headers}")
        
        response = requests.get(search_url, params=params, headers=headers, timeout=10)
        
        print(f"📈 Response Status: {response.status_code}")
        print(f"📄 Response Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ API Response: {json.dumps(data, indent=2)}")
            
            if "products" in data and len(data["products"]) > 0:
                product = data["products"][0]
                print(f"🎯 Found product: {product.get('title', 'Unknown')}")
                print(f"💰 Price: {product.get('price', 'N/A')}")
                print(f"🏷️ Brand: {product.get('brand', 'Unknown')}")
                return True
            else:
                print("⚠️ No products found in API response")
                
        else:
            print(f"❌ API Error: {response.status_code}")
            print(f"📄 Error Response: {response.text}")
            
        return False
        
    except Exception as e:
        print(f"💥 Exception during API test: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_multiple_products():
    """Test multiple product lookups"""
    test_products = ["bottle", "coca cola", "pepsi", "water", "juice"]
    
    print("🚀 Starting Product API Tests")
    print("=" * 50)
    
    for product in test_products:
        print(f"\n📦 Testing: {product}")
        print("-" * 30)
        
        success = await test_product_lookup(product)
        if success:
            print(f"✅ {product}: SUCCESS")
        else:
            print(f"❌ {product}: FAILED")
        
        # Small delay between requests
        await asyncio.sleep(1)
    
    print("\n" + "=" * 50)
    print("🏁 Product API Tests Complete")

if __name__ == "__main__":
    asyncio.run(test_multiple_products())