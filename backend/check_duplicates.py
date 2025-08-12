#!/usr/bin/env python3
"""
Check for duplicate attendance records
"""

import psycopg2
import os
from datetime import date
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql+asyncpg://postgres:Innovorex%401@localhost:5432/face_app').replace('postgresql+asyncpg://', 'postgresql://')

conn = psycopg2.connect(DATABASE_URL)
cursor = conn.cursor()

# Check for duplicate records on 2025-08-08
target_date = '2025-08-08'
cursor.execute('''
    SELECT u.name, ar.status, ar.timestamp, ar.id, ar.remarks
    FROM attendance_records ar
    JOIN users u ON ar.user_id = u.id
    WHERE DATE(ar.timestamp) = %s
    ORDER BY u.name, ar.timestamp
''', (target_date,))

records = cursor.fetchall()
print(f'📅 All attendance records for {target_date}:')

current_user = None
count_per_user = {}

for record in records:
    name, status, timestamp, record_id, remarks = record
    
    if name != current_user:
        if current_user and current_user in count_per_user:
            print(f'  👤 {current_user}: {count_per_user[current_user]} records total')
        current_user = name
        count_per_user[name] = 0
    
    count_per_user[name] += 1
    print(f'  ID:{record_id} {name}: {status.upper()} at {timestamp.strftime("%H:%M")} - {remarks or "No remarks"}')

if current_user and current_user in count_per_user:
    print(f'  👤 {current_user}: {count_per_user[current_user]} records total')

print('\n🚨 Users with multiple records:')
for user, count in count_per_user.items():
    if count > 1:
        print(f'  ❌ {user}: {count} records (should be 1)')

# Also check for any other dates with duplicates
print('\n🔍 Checking all dates for duplicates...')
cursor.execute('''
    SELECT DATE(ar.timestamp) as date, u.name, COUNT(*) as record_count
    FROM attendance_records ar
    JOIN users u ON ar.user_id = u.id
    GROUP BY DATE(ar.timestamp), u.name
    HAVING COUNT(*) > 1
    ORDER BY date DESC, u.name
''')

duplicates = cursor.fetchall()
if duplicates:
    print('Found duplicates on other dates:')
    for date_val, name, count in duplicates:
        print(f'  {date_val}: {name} has {count} records')
else:
    print('✅ No other duplicate records found')

cursor.close()
conn.close()