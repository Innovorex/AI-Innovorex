#!/usr/bin/env python3
"""
Debug username issue for attendance reports
"""

import requests
import json

BASE_URL = "https://facebackend.innovorex.co.in"

def debug_username_issue():
    print("=== Debugging Username Issue ===\n")
    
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
    
    # Check what attendance records exist
    print("\n1. Checking attendance reports with app username 'suraj_employee':")
    response = requests.get(f"{BASE_URL}/attendance/reports/?username=suraj_employee", headers=headers)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"Records found: {len(data)}")
    else:
        print(f"Error: {response.text}")
    
    print("\n2. Checking attendance reports with face username 'suraj':")
    response = requests.get(f"{BASE_URL}/attendance/reports/?username=suraj", headers=headers)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"Records found: {len(data)}")
        if data:
            print("Sample record:", json.dumps(data[0], indent=2))
    else:
        print(f"Error: {response.text}")
    
    print("\n3. Checking employee endpoints (should work):")
    response = requests.get(f"{BASE_URL}/attendance/employee/my-reports/?month=8&year=2025", headers=headers)
    print(f"Employee reports status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"Employee records found: {len(data)}")
        if data:
            print("Sample employee record:", json.dumps(data[0], indent=2))

if __name__ == "__main__":
    debug_username_issue()