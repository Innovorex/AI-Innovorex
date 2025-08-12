#!/usr/bin/env python3
"""
Debug script to test 12:00 PM cutoff time logic
"""

import sys
sys.path.append('.')

from datetime import date, datetime, time
import pytz
from api.attendance import get_ist_time, is_past_cutoff_time

def main():
    print("🕒 Testing 12:00 PM cutoff time logic")
    print("=" * 50)
    
    # Get current IST time
    current_ist = get_ist_time()
    print(f"Current IST Time: {current_ist}")
    print(f"Current IST Date: {current_ist.date()}")
    print(f"Current IST Time: {current_ist.time()}")
    
    # Test today's cutoff
    today = date.today()
    print(f"\nTesting cutoff for today ({today}):")
    
    # Manual calculation for verification
    cutoff_time = datetime.combine(today, time(12, 0, 0))  # 12:00 PM
    cutoff_time_ist = pytz.timezone('Asia/Kolkata').localize(cutoff_time)
    
    print(f"Cutoff time (naive): {cutoff_time}")
    print(f"Cutoff time (IST): {cutoff_time_ist}")
    print(f"Current time > cutoff: {current_ist > cutoff_time_ist}")
    
    # Test our function
    is_past = is_past_cutoff_time(today)
    print(f"is_past_cutoff_time(today): {is_past}")
    
    # Test a few specific dates
    test_dates = [
        date(2025, 8, 12),  # Today
        date(2025, 8, 11),  # Yesterday 
        date(2025, 8, 10),  # Day before
    ]
    
    print(f"\nTesting various dates:")
    for test_date in test_dates:
        is_past = is_past_cutoff_time(test_date)
        cutoff_for_date = datetime.combine(test_date, time(12, 0, 0))
        cutoff_for_date_ist = pytz.timezone('Asia/Kolkata').localize(cutoff_for_date)
        
        print(f"  {test_date}: Past cutoff = {is_past}")
        print(f"    Cutoff time: {cutoff_for_date_ist}")
        print(f"    Current > cutoff: {current_ist > cutoff_for_date_ist}")

if __name__ == "__main__":
    main()