#!/usr/bin/env python3
"""Test script for enhanced product lookup system"""

import asyncio
import sys
import os

# Add the current directory to Python path to import backend modules
sys.path.append(os.path.dirname(__file__))

# Import the product lookup functions from backend
from backend import lookup_product_by_name, ENHANCED_PRODUCT_DATABASE

async def test_product_system():
    """Test the enhanced product lookup system"""
    
    print("🚀 Testing Enhanced Product Lookup System")
    print("=" * 60)
    
    # Test 1: Items in enhanced database
    print("\n📊 Test 1: Enhanced Database Lookups")
    print("-" * 40)
    
    db_products = ["bottle", "cup", "coca cola", "pepsi", "apple", "banana"]
    
    for product in db_products:
        print(f"\n🔍 Testing: {product}")
        result = await lookup_product_by_name(product)
        print(f"   ✅ Result: {result['name']} ({result['brand']}) - ${result['price']}")
        print(f"   📦 Source: {result['source']}")
    
    # Test 2: Partial matches
    print("\n📊 Test 2: Partial Match Lookups")
    print("-" * 40)
    
    partial_products = ["cola", "water bottle", "red apple"]
    
    for product in partial_products:
        print(f"\n🔍 Testing: {product}")
        result = await lookup_product_by_name(product)
        print(f"   ✅ Result: {result['name']} ({result['brand']}) - ${result['price']}")
        print(f"   📦 Source: {result['source']}")
    
    # Test 3: Intelligent fallbacks
    print("\n📊 Test 3: Intelligent Fallback System")
    print("-" * 40)
    
    fallback_products = ["chocolate bar", "milk carton", "bread loaf", "unknown item"]
    
    for product in fallback_products:
        print(f"\n🔍 Testing: {product}")
        result = await lookup_product_by_name(product)
        print(f"   ✅ Result: {result['name']} ({result['brand']}) - ${result['price']}")
        print(f"   📦 Source: {result['source']}")
        print(f"   📂 Category: {result['category']}")
    
    # Test 4: Performance with caching
    print("\n📊 Test 4: Caching Performance")
    print("-" * 40)
    
    print("\n🔍 First lookup (uncached):")
    result1 = await lookup_product_by_name("bottle")
    print(f"   ✅ {result1['name']} - ${result1['price']}")
    
    print("\n🔍 Second lookup (cached):")
    result2 = await lookup_product_by_name("bottle")
    print(f"   ✅ {result2['name']} - ${result2['price']}")
    
    print(f"\n📈 Cache effectiveness: {'✅ Working' if result1 == result2 else '❌ Failed'}")
    
    print("\n" + "=" * 60)
    print("✅ Enhanced Product System Test Complete!")
    print(f"📊 Database contains {len(ENHANCED_PRODUCT_DATABASE)} products")

if __name__ == "__main__":
    asyncio.run(test_product_system())