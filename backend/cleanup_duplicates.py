#!/usr/bin/env python3
"""
Cleanup script to remove duplicate attendance records
"""

import sys
sys.path.append('.')

from datetime import date
from sqlalchemy.orm import sessionmaker
from sqlalchemy import func, and_
from core.database import init_database
from models.user import User
from models.attendance import AttendanceRecord

def cleanup_duplicate_records(target_date: date = None):
    """Remove duplicate attendance records for a specific date"""
    if target_date is None:
        target_date = date.today()
    
    # Initialize database
    engine = init_database()
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        print(f"🧹 Cleaning up duplicate attendance records for {target_date}...")
        
        # Get all users
        users = db.query(User).all()
        
        for user in users:
            # Find all records for this user on the target date
            user_records = db.query(AttendanceRecord).filter(
                and_(
                    AttendanceRecord.user_id == user.id,
                    func.date(AttendanceRecord.timestamp) == target_date
                )
            ).order_by(AttendanceRecord.created_at.desc()).all()
            
            if len(user_records) > 1:
                # Keep the most recent record, delete the rest
                keep_record = user_records[0]  # Most recent
                duplicate_records = user_records[1:]  # Older duplicates
                
                print(f"👤 {user.name}: Found {len(user_records)} records, keeping most recent (ID: {keep_record.id})")
                
                for duplicate in duplicate_records:
                    print(f"   🗑️  Deleting duplicate record ID: {duplicate.id} (Status: {duplicate.status}, Time: {duplicate.timestamp})")
                    db.delete(duplicate)
        
        # Commit changes
        db.commit()
        print("✅ Duplicate cleanup completed successfully!")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error during cleanup: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    # You can specify a date as command line argument
    if len(sys.argv) > 1:
        try:
            from datetime import datetime
            target_date = datetime.strptime(sys.argv[1], '%Y-%m-%d').date()
            cleanup_duplicate_records(target_date)
        except ValueError:
            print("❌ Invalid date format. Use YYYY-MM-DD")
    else:
        cleanup_duplicate_records()  # Today's date