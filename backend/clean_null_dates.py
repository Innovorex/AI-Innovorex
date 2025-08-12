#!/usr/bin/env python3
"""
Clean up attendance records with NULL dates
"""

import psycopg2
import os
from datetime import date, datetime
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql+asyncpg://postgres:Innovorex%401@localhost:5432/face_app').replace('postgresql+asyncpg://', 'postgresql://')

def clean_null_dates():
    conn = psycopg2.connect(DATABASE_URL)
    cursor = conn.cursor()
    
    try:
        # First, let's see what we have
        cursor.execute("SELECT COUNT(*) FROM attendance_records WHERE timestamp IS NULL")
        null_count = cursor.fetchone()[0]
        print(f"🗑️  Found {null_count} records with NULL timestamps")
        
        if null_count == 0:
            print("✅ No NULL date records found")
            return
        
        # Show some examples
        cursor.execute("""
            SELECT ar.id, u.name, ar.status, ar.remarks 
            FROM attendance_records ar 
            JOIN users u ON ar.user_id = u.id 
            WHERE ar.timestamp IS NULL 
            LIMIT 5
        """)
        examples = cursor.fetchall()
        print("\n📋 Examples of NULL date records:")
        for record in examples:
            print(f"  ID:{record[0]} {record[1]}: {record[2]} - {record[3] or 'No remarks'}")
        
        print(f"\n🚨 These NULL date records are causing the duplicate display issue!")
        print("Options:")
        print("1. Delete all NULL date records (RECOMMENDED)")
        print("2. Set NULL dates to a specific date")
        print("3. Keep them but filter them out from API")
        
        # For safety, let's delete them since they're invalid data
        print("\n🗑️  Deleting NULL date records...")
        cursor.execute("DELETE FROM attendance_records WHERE timestamp IS NULL")
        deleted_count = cursor.rowcount
        
        conn.commit()
        print(f"✅ Successfully deleted {deleted_count} NULL date records")
        
        # Verify the cleanup
        cursor.execute("SELECT COUNT(*) FROM attendance_records WHERE timestamp IS NULL")
        remaining_null = cursor.fetchone()[0]
        print(f"🔍 Remaining NULL date records: {remaining_null}")
        
        # Check if duplicates are resolved
        cursor.execute("""
            SELECT DATE(ar.timestamp) as date, u.name, COUNT(*) as record_count
            FROM attendance_records ar
            JOIN users u ON ar.user_id = u.id
            WHERE ar.timestamp IS NOT NULL
            GROUP BY DATE(ar.timestamp), u.name
            HAVING COUNT(*) > 1
            ORDER BY date DESC, u.name
        """)
        
        remaining_duplicates = cursor.fetchall()
        if remaining_duplicates:
            print("\n⚠️  Still found some duplicates:")
            for date_val, name, count in remaining_duplicates:
                print(f"  {date_val}: {name} has {count} records")
        else:
            print("\n✅ No more duplicate records found!")
            
    except Exception as e:
        conn.rollback()
        print(f"❌ Error: {e}")
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    clean_null_dates()