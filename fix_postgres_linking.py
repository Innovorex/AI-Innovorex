#!/usr/bin/env python3
"""
Fix employee account linking in PostgreSQL database
"""

import psycopg2
import os
from urllib.parse import urlparse

def fix_employee_linking():
    print("=== Fixing Employee Account Linking in PostgreSQL ===\n")
    
    # Database connection details from backend configuration
    db_configs = [
        # Try environment variables first
        os.getenv('DATABASE_URL'),
        # From backend/core/database.py
        "postgresql://postgres:Innovorex%401@localhost:5432/face_app",
        # Fallback configs
        {
            'host': 'localhost',
            'database': 'face_app',
            'user': 'postgres',
            'password': 'Innovorex@1'
        }
    ]
    
    conn = None
    
    for config in db_configs:
        if not config:
            continue
            
        try:
            if isinstance(config, str):
                # DATABASE_URL format
                conn = psycopg2.connect(config)
            else:
                # Dictionary format
                conn = psycopg2.connect(**config)
            
            print(f"✓ Connected to PostgreSQL database")
            break
            
        except Exception as e:
            print(f"Failed to connect with config {config}: {e}")
            continue
    
    if not conn:
        print("✗ Could not connect to PostgreSQL database")
        print("Please update the database connection details in this script")
        return
    
    try:
        cursor = conn.cursor()
        
        # Check current app users
        print("\n1. Current app users:")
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
        cursor.execute("SELECT id FROM users WHERE name = %s", ('suraj',))
        suraj_face = cursor.fetchone()
        
        if suraj_face:
            suraj_face_id = suraj_face[0]
            print(f"\n3. Found 'suraj' face user with ID: {suraj_face_id}")
            
            # Update suraj_employee account to link to suraj face user
            print(f"\n4. Updating suraj_employee account to link to face user ID {suraj_face_id}:")
            cursor.execute(
                "UPDATE app_users SET user_id = %s WHERE username = %s",
                (suraj_face_id, 'suraj_employee')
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
        cursor.execute("SELECT id, username, email, role, user_id FROM app_users WHERE username = %s", ('suraj_employee',))
        updated_user = cursor.fetchone()
        if updated_user:
            print(f"  Updated user: ID: {updated_user[0]}, Username: {updated_user[1]}, Role: {updated_user[3]}, user_id: {updated_user[4]}")
        
        cursor.close()
        conn.close()
        print("\n✓ Database update completed!")
        
    except Exception as e:
        print(f"✗ Database error: {e}")
        if conn:
            conn.rollback()
            conn.close()

if __name__ == "__main__":
    fix_employee_linking()