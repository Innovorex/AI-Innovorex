#!/usr/bin/env python3
"""
Script to delete specific AppUsers from the database
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy.orm import Session
from core.database import init_database, SessionLocal
from models.user import AppUser

def delete_user_by_username(username: str):
    """Delete AppUser by username"""
    # Initialize database first
    init_database()
    db = SessionLocal()
    try:
        user = db.query(AppUser).filter(AppUser.username == username).first()
        if user:
            print(f"Found user: {user.username} (email: {user.email}, role: {user.role})")
            db.delete(user)
            db.commit()
            print(f"✅ Successfully deleted user: {username}")
            return True
        else:
            print(f"❌ User not found: {username}")
            return False
    except Exception as e:
        print(f"❌ Error deleting user {username}: {e}")
        db.rollback()
        return False
    finally:
        db.close()

def main():
    usernames_to_delete = ["purushotham", "charan"]
    
    print("🗑️  Starting user deletion process...")
    print(f"Users to delete: {usernames_to_delete}")
    print()
    
    for username in usernames_to_delete:
        delete_user_by_username(username)
        print()
    
    print("✅ User deletion process completed!")

if __name__ == "__main__":
    main()