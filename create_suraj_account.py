#!/usr/bin/env python3
"""
Create account for username 'suraj' linked to face recognition user
"""

import requests
import json

BASE_URL = "https://facebackend.innovorex.co.in"

def create_suraj_account():
    print("=== Creating Account for 'suraj' ===\n")
    
    # Check if suraj face user exists
    response = requests.get(f"{BASE_URL}/users/check_face_user?name=suraj")
    if response.status_code == 200:
        data = response.json()
        if data['found']:
            user_id = data['user']['id']
            print(f"✓ Face user 'suraj' found with ID: {user_id}")
        else:
            print("✗ Face user 'suraj' not found")
            return
    else:
        print(f"Error checking face user: {response.text}")
        return
    
    # Create app account for suraj
    print(f"\nCreating app account for 'suraj'...")
    employee_data = {
        "username": "suraj",
        "email": "suraj.employee@test.com",
        "password": "password123",  # Use a simple password
        "role": "employee",
        "user_id": user_id
    }
    
    response = requests.post(f"{BASE_URL}/users/app_register", json=employee_data)
    if response.status_code == 200:
        reg_data = response.json()
        print(f"✓ Account created successfully!")
        print(f"  Username: suraj")
        print(f"  Password: password123")
        print(f"  Role: {reg_data['role']}")
        print(f"  Linked to face user ID: {user_id}")
    else:
        error_text = response.text
        if "already registered" in error_text:
            print("✓ Account already exists")
        else:
            print(f"✗ Failed to create account: {error_text}")
            return
    
    # Test login
    print(f"\nTesting login...")
    login_data = {
        "username_or_email": "suraj",
        "password": "password123"
    }
    
    response = requests.post(f"{BASE_URL}/users/app_login", json=login_data)
    if response.status_code == 200:
        login_resp = response.json()
        print(f"✓ Login successful!")
        print(f"  Role: {login_resp['role']}")
        print(f"  Username: {login_resp['username']}")
        
        # Test attendance API
        token = login_resp['access_token']
        headers = {"Authorization": f"Bearer {token}"}
        
        response = requests.get(f"{BASE_URL}/attendance/employee/my-reports/?month=8&year=2025", headers=headers)
        if response.status_code == 200:
            reports = response.json()
            print(f"✓ Attendance API working - found {len(reports)} records")
        else:
            print(f"✗ Attendance API failed: {response.text}")
    else:
        print(f"✗ Login failed: {response.text}")

if __name__ == "__main__":
    create_suraj_account()