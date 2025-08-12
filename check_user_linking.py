#!/usr/bin/env python3
"""
Check user linking status for debugging
"""

import requests
import json

BASE_URL = "https://facebackend.innovorex.co.in"

def check_users():
    print("=== Checking User Linking Status ===\n")
    
    # First, get all face users
    print("1. Face Recognition Users:")
    try:
        response = requests.get(f"{BASE_URL}/users/public_list")
        if response.status_code == 200:
            face_users = response.json()
            for user in face_users:
                print(f"  - ID: {user['id']}, Name: {user['name']}")
        else:
            print(f"Error getting face users: {response.status_code}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Try to login with suraj to see what user_id is linked
    print("\n2. Testing login with 'suraj' username:")
    login_data = {
        "username_or_email": "suraj", 
        "password": "test123"  # assuming this is the password
    }
    
    response = requests.post(f"{BASE_URL}/users/app_login", json=login_data)
    if response.status_code == 200:
        login_resp = response.json()
        print(f"  - Login successful")
        print(f"  - Role: {login_resp['role']}")
        print(f"  - Username: {login_resp['username']}")
        
        # Get user details to check user_id linking
        token = login_resp['access_token']
        headers = {"Authorization": f"Bearer {token}"}
        
        me_response = requests.get(f"{BASE_URL}/users/me", headers=headers)
        if me_response.status_code == 200:
            user_details = me_response.json()
            print(f"  - User details: {json.dumps(user_details, indent=4)}")
        
    else:
        print(f"  - Login failed: {response.status_code} - {response.text}")
    
    # Try alternative usernames
    print("\n3. Testing other possible usernames:")
    alternative_usernames = ["suraj_employee", "employee", "Employee"]
    
    for username in alternative_usernames:
        login_data = {"username_or_email": username, "password": "test123"}
        response = requests.post(f"{BASE_URL}/users/app_login", json=login_data)
        if response.status_code == 200:
            login_resp = response.json()
            print(f"  ✓ {username} - Role: {login_resp['role']}")
            
            # Check linking for this user
            token = login_resp['access_token'] 
            headers = {"Authorization": f"Bearer {token}"}
            me_response = requests.get(f"{BASE_URL}/users/me", headers=headers)
            if me_response.status_code == 200:
                user_details = me_response.json()
                if 'user_id' in user_details or 'linked_user' in user_details:
                    print(f"    - Has linking info: {user_details}")
        else:
            print(f"  ✗ {username} - Failed")

if __name__ == "__main__":
    check_users()