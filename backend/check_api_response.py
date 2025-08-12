#!/usr/bin/env python3
"""
Check what the attendance API returns for purushotham filter
"""

import psycopg2
import os
from datetime import date
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql+asyncpg://postgres:Innovorex%401@localhost:5432/face_app').replace('postgresql+asyncpg://', 'postgresql://')

conn = psycopg2.connect(DATABASE_URL)
cursor = conn.cursor()

# Simulate what the API does when filtering by username "purushotham"
print("🔍 Checking what API returns for username filter 'purushotham'...")

# Find the user
cursor.execute("SELECT id, name FROM users WHERE name = %s", ("purushotham",))
user = cursor.fetchone()

if user:
    user_id, user_name = user
    print(f"Found user: {user_name} (ID: {user_id})")
    
    # Get all attendance records for this user (same as API does)
    cursor.execute("""
        SELECT ar.id, ar.user_id, ar.status, ar.timestamp, ar.remarks
        FROM attendance_records ar
        WHERE ar.user_id = %s
        ORDER BY ar.timestamp DESC
    """, (user_id,))
    
    records = cursor.fetchall()
    print(f"\n📊 Total records found: {len(records)}")
    
    # Group by date to see the distribution
    date_counts = {}
    null_date_count = 0
    
    print("\n📋 First 10 records:")
    for i, record in enumerate(records[:10]):
        record_id, user_id, status, timestamp, remarks = record
        if timestamp:
            date_str = timestamp.strftime("%Y-%m-%d")
            date_counts[date_str] = date_counts.get(date_str, 0) + 1
            print(f"  {i+1}. ID:{record_id} {status.upper()} on {date_str} at {timestamp.strftime('%H:%M')} - {remarks or 'No remarks'}")
        else:
            null_date_count += 1
            print(f"  {i+1}. ID:{record_id} {status.upper()} on NULL DATE - {remarks or 'No remarks'}")
    
    if len(records) > 10:
        print(f"  ... and {len(records) - 10} more records")
    
    print(f"\n📅 Records by date:")
    for date_str, count in sorted(date_counts.items(), reverse=True):
        if count > 1:
            print(f"  ❌ {date_str}: {count} records (DUPLICATE)")
        else:
            print(f"  ✅ {date_str}: {count} record")
    
    if null_date_count > 0:
        print(f"  ❌ NULL dates: {null_date_count} records")

else:
    print("❌ User 'purushotham' not found")

cursor.close()
conn.close()