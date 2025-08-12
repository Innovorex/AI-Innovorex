#!/usr/bin/env python3
"""
Script to delete specific AppUsers from the database using direct SQL
"""

import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

# Get database connection details
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:Innovorex%401@localhost:5432/face_app")
# Convert to psycopg2 format
DATABASE_URL = DATABASE_URL.replace("postgresql+asyncpg://", "postgresql://")

def delete_users():
    """Delete users purushotham and charan directly using SQL"""
    try:
        # Connect to database
        conn = psycopg2.connect(DATABASE_URL)
        cursor = conn.cursor()
        
        usernames_to_delete = ["purushotham", "charan"]
        
        print("🗑️  Starting user deletion process...")
        print(f"Users to delete: {usernames_to_delete}")
        print()
        
        for username in usernames_to_delete:
            # First, check if user exists
            cursor.execute("SELECT id, username, email, role FROM app_users WHERE username = %s", (username,))
            user = cursor.fetchone()
            
            if user:
                user_id, username_found, email, role = user
                print(f"Found user: {username_found} (email: {email}, role: {role}, id: {user_id})")
                
                # Check for foreign key references
                cursor.execute("SELECT COUNT(*) FROM attendance_records WHERE modified_by = %s", (user_id,))
                attendance_count = cursor.fetchone()[0]
                
                if attendance_count > 0:
                    print(f"⚠️  User has {attendance_count} attendance records referencing them")
                    print(f"🔄 Setting attendance records modified_by to NULL...")
                    
                    # Set foreign key references to NULL
                    cursor.execute("UPDATE attendance_records SET modified_by = NULL WHERE modified_by = %s", (user_id,))
                    print(f"✅ Updated {cursor.rowcount} attendance records")
                
                # Delete the user
                cursor.execute("DELETE FROM app_users WHERE username = %s", (username,))
                print(f"✅ Successfully deleted user: {username}")
            else:
                print(f"❌ User not found: {username}")
            print()
        
        # Commit changes
        conn.commit()
        
        # Verify deletion
        print("🔍 Verifying deletion...")
        for username in usernames_to_delete:
            cursor.execute("SELECT username FROM app_users WHERE username = %s", (username,))
            result = cursor.fetchone()
            if result is None:
                print(f"✅ Confirmed: {username} has been deleted")
            else:
                print(f"❌ Warning: {username} still exists!")
        
        print("\n✅ User deletion process completed!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        if 'conn' in locals():
            conn.rollback()
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    delete_users()