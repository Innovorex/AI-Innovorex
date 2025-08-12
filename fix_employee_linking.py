#!/usr/bin/env python3
"""
Fix employee account linking by updating the user_id field
"""

import sqlite3
import json

def fix_employee_linking():
    print("=== Fixing Employee Account Linking ===\n")
    
    # Connect to the database (try both locations)
    db_paths = [
        '/home/ai_surveillance/Face_Recognition/backend/face_recognition.db',
        '/home/ai_surveillance/Face_Recognition/face_recognition.db'
    ]
    
    conn = None
    for db_path in db_paths:
        try:
            test_conn = sqlite3.connect(db_path)
            cursor = test_conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='app_users'")
            if cursor.fetchone():
                print(f"Found app_users table in: {db_path}")
                conn = test_conn
                break
            else:
                test_conn.close()
        except Exception as e:
            print(f"Could not access {db_path}: {e}")
    
    if not conn:
        print("Could not find database with app_users table")
        return
        
    try:
        cursor = conn.cursor()
        
        # Check current app users
        print("1. Current app users:")
        cursor.execute("SELECT id, username, email, role, user_id FROM app_users")
        app_users = cursor.fetchall()
        for user in app_users:
            print(f"  ID: {user[0]}, Username: {user[1]}, Email: {user[2]}, Role: {user[3]}, user_id: {user[4]}")
        
        # Check face recognition users
        print("\n2. Face recognition users:")
        cursor.execute("SELECT id, name FROM users")
        face_users = cursor.fetchall()
        for user in face_users:
            print(f"  ID: {user[0]}, Name: {user[1]}")
        
        # Find suraj face user ID
        cursor.execute("SELECT id FROM users WHERE name = 'suraj'")
        suraj_face = cursor.fetchone()
        
        if suraj_face:
            suraj_face_id = suraj_face[0]
            print(f"\n3. Found 'suraj' face user with ID: {suraj_face_id}")
            
            # Update suraj_employee account to link to suraj face user
            print(f"\n4. Updating suraj_employee account to link to face user ID {suraj_face_id}:")
            cursor.execute(
                "UPDATE app_users SET user_id = ? WHERE username = 'suraj_employee'",
                (suraj_face_id,)
            )
            
            if cursor.rowcount > 0:
                print("✓ Successfully linked suraj_employee to suraj face user")
                conn.commit()
            else:
                print("✗ No rows updated - suraj_employee account not found")
        else:
            print("✗ 'suraj' face user not found")
        
        # Verify the update
        print("\n5. Verification - Updated app users:")
        cursor.execute("SELECT id, username, email, role, user_id FROM app_users WHERE username = 'suraj_employee'")
        updated_user = cursor.fetchone()
        if updated_user:
            print(f"  Updated user: ID: {updated_user[0]}, Username: {updated_user[1]}, Role: {updated_user[3]}, user_id: {updated_user[4]}")
        
        conn.close()
        print("\n✓ Database update completed!")
        
    except Exception as e:
        print(f"✗ Database error: {e}")

if __name__ == "__main__":
    fix_employee_linking()