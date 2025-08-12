#!/usr/bin/env python3
"""
Check employee linking and test attendance API
"""

import requests
import json

BASE_URL = "https://facebackend.innovorex.co.in"

def check_employee():
    print("=== Checking Employee suraj_employee ===\n")
    
    # Login as suraj_employee
    login_data = {"username_or_email": "suraj_employee", "password": "test123"}
    response = requests.post(f"{BASE_URL}/users/app_login", json=login_data)
    
    if response.status_code != 200:
        print(f"Login failed: {response.text}")
        return
        
    login_resp = response.json()
    token = login_resp['access_token']
    headers = {"Authorization": f"Bearer {token}"}
    
    print(f"✓ Logged in as: {login_resp['username']}")
    print(f"  Role: {login_resp['role']}")
    
    # Get detailed user info
    me_response = requests.get(f"{BASE_URL}/users/me", headers=headers)
    if me_response.status_code == 200:
        user_info = me_response.json()
        print(f"  User Info: {json.dumps(user_info, indent=2)}")
    
    # Test the employee attendance endpoints directly
    print("\n1. Testing my-reports endpoint:")
    response = requests.get(f"{BASE_URL}/attendance/employee/my-reports/?month=8&year=2025", headers=headers)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"✓ Success: Found {len(data)} records")
    else:
        print(f"✗ Error: {response.text}")
        
    print("\n2. Testing my-summary endpoint:")
    response = requests.get(f"{BASE_URL}/attendance/employee/my-summary/?month=8&year=2025", headers=headers) 
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"✓ Success: {json.dumps(data, indent=2)}")
    else:
        print(f"✗ Error: {response.text}")

if __name__ == "__main__":
    check_employee()