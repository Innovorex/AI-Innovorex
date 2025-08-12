from fastapi import APIRouter, Depends, HTTPException, File, UploadFile, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import select, func as sql_func, and_, or_
from datetime import date, datetime, timedelta, time
import pytz
import calendar
from pydantic import BaseModel
import json
from sqlalchemy import and_, func, or_
import pandas as pd
import io
import cv2
import os
from core.database import get_db
from core.security import get_current_user
from models.user import User, AppUser, UserRole, UnknownFace, Notification
from models.attendance import AttendanceRecord, AttendanceStatus
from services.face_service import FaceService

router = APIRouter(prefix="/attendance", tags=["attendance"])

# Initialize face service
face_service = FaceService()

# Pydantic models
class AttendanceUpdateRequest(BaseModel):
    status: str
    remarks: str = None

# Helper functions
def get_ist_time():
    """Get current time in IST timezone"""
    ist = pytz.timezone('Asia/Kolkata')
    return datetime.now(ist)

def is_past_cutoff_time(target_date: date = None):
    """Check if current time is past 12:00 PM IST for the given date"""
    if target_date is None:
        target_date = date.today()
    
    current_time = get_ist_time()
    cutoff_time = datetime.combine(target_date, time(12, 0, 0))  # 12:00 PM
    cutoff_time = pytz.timezone('Asia/Kolkata').localize(cutoff_time)
    
    return current_time > cutoff_time

def can_edit_attendance_record(record: AttendanceRecord):
    """Check if an attendance record can be edited based on cutoff time and finalization status"""
    if record.is_finalized:
        return False
    
    if record.timestamp:
        attendance_date = record.timestamp.date()
        return not is_past_cutoff_time(attendance_date)
    
    # If no timestamp, check today's cutoff
    return not is_past_cutoff_time()

def finalize_daily_attendance(target_date: date, db: Session):
    """Finalize attendance records for a specific date after 12:00 PM cutoff"""
    if not is_past_cutoff_time(target_date):
        return  # Not past cutoff time yet
    
    # Get all attendance records for the target date that are not finalized
    records = db.query(AttendanceRecord).filter(
        and_(
            func.date(AttendanceRecord.timestamp) == target_date,
            AttendanceRecord.is_finalized != True
        )
    ).all()
    
    for record in records:
        record.is_finalized = True
        print(f"Finalized attendance for user {record.user_id} on {target_date}")
    
    try:
        db.commit()
        print(f"Finalized {len(records)} attendance records for {target_date}")
    except Exception as e:
        db.rollback()
        print(f"Error finalizing records: {e}")

def check_hr_permission(current_user: AppUser):
    """Check if the current user has HR role"""
    if current_user.role != UserRole.HR:
        raise HTTPException(status_code=403, detail="Only HR users can perform this action")

def get_default_status_for_date(target_date: date) -> str:
    """Determine default attendance status based on day of week"""
    day_of_week = target_date.weekday()  # Monday=0, Sunday=6
    
    if day_of_week == 4:  # Friday = 4
        return AttendanceStatus.WORK_FROM_HOME
    elif day_of_week == 5 or day_of_week == 6:  # Saturday=5, Sunday=6
        return AttendanceStatus.HOLIDAY  # Weekend holidays
    else:
        return AttendanceStatus.ABSENT  # Default for weekdays if no attendance

def determine_attendance_status(arrival_time: datetime) -> str:
    """Determine attendance status based on arrival time"""
    late_threshold = time(10, 30)  # 10:30 AM
    arrival_time_only = arrival_time.time()
    
    print(f"DEBUG: Checking attendance status for time {arrival_time_only}, threshold: {late_threshold}")
    
    if arrival_time_only <= late_threshold:
        print(f"DEBUG: Marking as PRESENT")
        return AttendanceStatus.PRESENT
    else:
        print(f"DEBUG: Marking as LATE")
        return AttendanceStatus.LATE

def ensure_all_attendance_records(target_date: date, db: Session, user_id: int = None):
    """Create attendance records for missing days - all users or specific user"""
    default_status = get_default_status_for_date(target_date)
    
    # Get users to process
    if user_id:
        users_to_process = [db.query(User).filter(User.id == user_id).first()]
        if not users_to_process[0]:
            return
    else:
        users_to_process = db.query(User).all()
    
    for user in users_to_process:
        # Check if attendance record already exists for this user and date (prevent duplicates)
        # Include both timestamped records and NULL timestamp records created on the same day
        existing_record = db.query(AttendanceRecord).filter(
            and_(
                AttendanceRecord.user_id == user.id,
                or_(
                    func.date(AttendanceRecord.timestamp) == target_date,
                    and_(
                        AttendanceRecord.timestamp.is_(None),
                        func.date(AttendanceRecord.created_at) == target_date
                    )
                )
            )
        ).first()
        
        # Only create if no record exists (prevent duplicates)
        if not existing_record:
            # Create record with appropriate status and timestamp
            if default_status in [AttendanceStatus.WORK_FROM_HOME, AttendanceStatus.HOLIDAY]:
                # For automatic days, create with timestamp
                record_time = datetime.combine(target_date, datetime.now().time())
                remarks = f"Automatic {default_status.replace('_', ' ').title()} - {target_date.strftime('%A')}"
            else:
                # For regular days with no attendance, mark as absent with no timestamp
                record_time = datetime.combine(target_date, datetime.now().time())
                default_status = AttendanceStatus.ABSENT
                remarks = f"No attendance logged - {target_date.strftime('%A')}"
            
            new_record = AttendanceRecord(
                user_id=user.id,
                status=default_status,
                timestamp=record_time,
                remarks=remarks
            )
            
            db.add(new_record)
            print(f"Created {default_status} record for {user.name} on {target_date}")
    
    try:
        db.commit()
    except Exception as e:
        db.rollback()
        print(f"Error creating attendance records: {e}")

def ensure_automatic_attendance_records(target_date: date, db: Session):
    """Create automatic attendance records for dates with automatic rules (Friday=WFH, Weekend=Holiday)"""
    default_status = get_default_status_for_date(target_date)
    
    # Only create automatic records for days with automatic rules
    if default_status not in [AttendanceStatus.WORK_FROM_HOME, AttendanceStatus.HOLIDAY]:
        return
    
    # Get all users who need automatic records
    all_users = db.query(User).all()
    
    for user in all_users:
        # Check if attendance record already exists for this user and date
        # Include both timestamped records and NULL timestamp records created on the same day
        existing_record = db.query(AttendanceRecord).filter(
            and_(
                AttendanceRecord.user_id == user.id,
                or_(
                    func.date(AttendanceRecord.timestamp) == target_date,
                    and_(
                        AttendanceRecord.timestamp.is_(None),
                        func.date(AttendanceRecord.created_at) == target_date
                    )
                )
            )
        ).first()
        
        # Only create if no record exists
        if not existing_record:
            # Create automatic record with current time but for the target date
            record_time = datetime.combine(target_date, datetime.now().time())
            
            new_record = AttendanceRecord(
                user_id=user.id,
                status=default_status,
                timestamp=record_time,
                remarks=f"Automatic {default_status.replace('_', ' ').title()} - {target_date.strftime('%A')}"
            )
            
            db.add(new_record)
            print(f"Created automatic {default_status} record for {user.name} on {target_date}")
    
    try:
        db.commit()
    except Exception as e:
        db.rollback()
        print(f"Error creating automatic records: {e}")

@router.post("/recognize/", response_model=dict)
async def log_attendance(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: AppUser = Depends(get_current_user)
):
    print("Received request to log attendance")
    """
    Logs attendance for a recognized face or records unknown faces.
    Receives an image, recognizes the face, and records attendance or unknown face.
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="No image file provided.")

    try:
        image_bytes = file.file.read()
        
        # Get all users data for recognition
        users = db.query(User).all()
        all_users_data = []
        
        for user in users:
            try:
                # Handle embeddings: they might be stored as JSON string or already as list
                if isinstance(user.embeddings, str):
                    embeddings = json.loads(user.embeddings)
                elif isinstance(user.embeddings, list):
                    embeddings = user.embeddings
                else:
                    embeddings = []
                    
                all_users_data.append({
                    "id": user.id,
                    "name": user.name,
                    "embeddings": embeddings
                })
            except (json.JSONDecodeError, TypeError) as e:
                print(f"Error processing embeddings for user {user.name}: {e}")
                continue

        # Recognize face with unknown detection
        recognition_result = face_service.recognize_face_for_attendance_with_unknown_detection(image_bytes, all_users_data)
        
        if recognition_result["status"] == "error":
            raise HTTPException(status_code=400, detail=recognition_result["message"])
        
        elif recognition_result["status"] == "unknown":
            # Handle unknown face - save it to database
            try:
                # Save image to filesystem
                unknown_faces_dir = os.path.join("unknown_faces", "attendance")
                os.makedirs(unknown_faces_dir, exist_ok=True)
                
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                image_filename = f"unknown_attendance_{timestamp}.jpg"
                image_path = os.path.join(unknown_faces_dir, image_filename)
                
                # Save the image array to file
                cv2.imwrite(image_path, recognition_result["image_array"])
                
                # Save unknown face to database
                unknown_face = UnknownFace(
                    image_path=image_path,
                    embedding=recognition_result["face_embedding"],
                    camera_id="attendance_camera",
                    detected_time=get_ist_time(),
                    status="unidentified",
                    confidence_score=str(recognition_result["max_confidence_against_known"]),
                    notes="Detected during attendance check"
                )
                
                db.add(unknown_face)
                db.commit()
                db.refresh(unknown_face)
                
                # Create notification for HR dashboard
                try:
                    from api.notifications import create_unknown_face_notification
                    await create_unknown_face_notification(db, unknown_face)
                except Exception as e:
                    print(f"Warning: Failed to create notification for unknown face: {e}")
                
                return {
                    "message": "Unknown face detected and recorded",
                    "status": "unknown_face",
                    "unknown_face_id": unknown_face.id,
                    "detected_time": unknown_face.detected_time.isoformat(),
                    "confidence_against_known": recognition_result["max_confidence_against_known"],
                    "image_path": image_path
                }
                
            except Exception as e:
                db.rollback()
                raise HTTPException(status_code=500, detail=f"Error saving unknown face: {str(e)}")
        
        elif recognition_result["status"] == "recognized":
            recognized_user = recognition_result["user"]
        else:
            raise HTTPException(status_code=400, detail="Unexpected recognition result")

        user_id = recognized_user["user_id"]
        
        # Check if user exists in database
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="Recognized user not found in database.")

        # Check if attendance for this user has already been logged today
        today = date.today()
        existing_attendance = db.query(AttendanceRecord).filter(
            and_(
                AttendanceRecord.user_id == user_id,
                or_(
                    sql_func.date(AttendanceRecord.timestamp) == today,
                    and_(
                        AttendanceRecord.timestamp.is_(None),
                        func.date(AttendanceRecord.created_at) == today
                    )
                )
            )
        ).first()
        
        if existing_attendance:
            return {
                "message": "Attendance already logged for today.", 
                "user_id": user_id, 
                "username": user.name,
                "status": existing_attendance.status,
                "remarks": existing_attendance.remarks,
                "timestamp": existing_attendance.timestamp.isoformat() if existing_attendance.timestamp else None
            }

        # Determine attendance status based on arrival time
        current_time = get_ist_time()
        attendance_status = determine_attendance_status(current_time)
        
        # Log attendance
        new_attendance = AttendanceRecord(
            user_id=user_id,
            status=attendance_status,
            timestamp=current_time
        )
        db.add(new_attendance)
        db.commit()
        db.refresh(new_attendance)

        return {
            "message": "Attendance logged successfully.",
            "user_id": user_id,
            "username": user.name,
            "timestamp": new_attendance.timestamp.isoformat(),
            "status": new_attendance.status,
            "remarks": new_attendance.remarks,
            "confidence": recognized_user.get("confidence", 0.0)
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error processing attendance: {str(e)}")

@router.get("/reports/", response_model=dict)
def get_attendance_report(
    report_date: date | None = Query(None, alias="date"),
    username: str | None = Query(None, alias="username"),
    db: Session = Depends(get_db),
    current_user: AppUser = Depends(get_current_user)
):
    # Ensure automatic attendance records exist for today and requested date
    today = date.today()
    ensure_automatic_attendance_records(today, db)
    if report_date and report_date != today:
        ensure_automatic_attendance_records(report_date, db)
    
    report = []
    summary = {}
    
    # Case 1: Only username provided - return all historical records for that user with monthly summary
    if username and not report_date:
        user = db.query(User).filter(User.name == username).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # First, ensure automatic attendance records for the current month
        current_month = date.today().month
        current_year = date.today().year
        
        # Create missing records for all days in current month
        from datetime import datetime, timedelta
        import calendar
        
        # Get all days in the current month
        days_in_month = calendar.monthrange(current_year, current_month)[1]
        for day in range(1, days_in_month + 1):
            target_date = date(current_year, current_month, day)
            if target_date <= date.today():  # Only create records for past/current days
                ensure_all_attendance_records(target_date, db, user.id)
        
        attendance_records = db.query(AttendanceRecord).filter(
            AttendanceRecord.user_id == user.id
        ).order_by(AttendanceRecord.timestamp.desc()).all()
        
        monthly_records = db.query(AttendanceRecord).filter(
            and_(
                AttendanceRecord.user_id == user.id,
                sql_func.extract('month', AttendanceRecord.timestamp) == current_month,
                sql_func.extract('year', AttendanceRecord.timestamp) == current_year
            )
        ).all()
        
        # Count status types for current month
        monthly_counts = {
            "present": 0,
            "late": 0, 
            "absent": 0,
            "work_from_home": 0,
            "leave": 0,
            "holiday": 0,
            "total_days": 0
        }
        
        for record in monthly_records:
            if record.status in monthly_counts:
                monthly_counts[record.status] += 1
            monthly_counts["total_days"] += 1
        
        summary = {
            "type": "monthly_user_summary",
            "username": user.name,
            "month": current_month,
            "year": current_year,
            "present_count": monthly_counts["present"],
            "late_count": monthly_counts["late"],
            "absent_count": monthly_counts["absent"],
            "work_from_home_count": monthly_counts["work_from_home"],
            "leave_count": monthly_counts["leave"],
            "holiday_count": monthly_counts["holiday"],
            "total_days": monthly_counts["total_days"]
        }
        
        for record in attendance_records:
            # For username-only queries, use record's created date or current date as fallback
            record_date = None
            if record.timestamp:
                record_date = record.timestamp.date().isoformat()
            elif hasattr(record, 'created_at') and record.created_at:
                record_date = record.created_at.date().isoformat()
            else:
                record_date = date.today().isoformat()
                
            report.append({
                "attendance_id": record.id,
                "username": user.name,
                "user_id": user.id,
                "date": record_date,
                "status": record.status,
                "remarks": record.remarks,
                "timestamp": record.timestamp.isoformat() if record.timestamp else None,
                "can_edit": can_edit_attendance_record(record)
            })
    
    # Case 2: Only date provided - return all users for that specific date with daily totals
    elif report_date and not username:
        target_date = report_date
        all_users = db.query(User).all()
        
        # Get existing attendance records for that date
        existing_attendance = db.query(AttendanceRecord).filter(
            func.date(AttendanceRecord.timestamp) == target_date
        ).all()
        
        # Create a map of user_id to attendance record
        attendance_map = {record.user_id: record for record in existing_attendance}
        existing_user_ids = {record.user_id for record in existing_attendance}
        
        # Create default status records for users who don't have attendance for that date
        absent_users = [user for user in all_users if user.id not in existing_user_ids]
        new_records = []
        
        for user in absent_users:
            default_status = get_default_status_for_date(target_date)
            attendance_record = AttendanceRecord(
                user_id=user.id,
                status=default_status,
                timestamp=None,
                remarks="Auto-assigned: " + ("Holiday" if default_status == AttendanceStatus.HOLIDAY else 
                        "WFH" if default_status == AttendanceStatus.WORK_FROM_HOME else "Absent")
            )
            db.add(attendance_record)
            new_records.append(attendance_record)
            attendance_map[user.id] = attendance_record
        
        if new_records:
            db.commit()
            for r in new_records:
                db.refresh(r)
        
        # Calculate daily totals
        daily_counts = {
            "present": 0,
            "late": 0,
            "absent": 0,
            "work_from_home": 0,
            "leave": 0,
            "holiday": 0,
            "total_users": len(all_users)
        }
        
        for user in all_users:
            record = attendance_map.get(user.id)
            if record and record.status in daily_counts:
                daily_counts[record.status] += 1
        
        summary = {
            "type": "daily_summary",
            "date": target_date.isoformat(),
            "present_count": daily_counts["present"],
            "late_count": daily_counts["late"],
            "absent_count": daily_counts["absent"],
            "work_from_home_count": daily_counts["work_from_home"],
            "leave_count": daily_counts["leave"],
            "holiday_count": daily_counts["holiday"],
            "total_users": daily_counts["total_users"]
        }
        
        # Build report for all users
        for user in all_users:
            record = attendance_map.get(user.id)
            if record:
                report.append({
                    "attendance_id": record.id,
                    "username": user.name,
                    "user_id": user.id,
                    "date": target_date.isoformat(),
                    "status": record.status,
                    "remarks": record.remarks,
                    "timestamp": record.timestamp.isoformat() if record.timestamp else None,
                    "can_edit": can_edit_attendance_record(record)
                })
    
    # Case 3: Both username and date provided - return specific user's record for that date
    elif username and report_date:
        user = db.query(User).filter(User.name == username).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        target_date = report_date
        
        # Check for existing attendance record
        existing_record = db.query(AttendanceRecord).filter(
            and_(
                AttendanceRecord.user_id == user.id,
                func.date(AttendanceRecord.timestamp) == target_date
            )
        ).first()
        
        if existing_record:
            report.append({
                "attendance_id": existing_record.id,
                "username": user.name,
                "user_id": user.id,
                "date": target_date.isoformat(),
                "status": existing_record.status,
                "remarks": existing_record.remarks,
                "timestamp": existing_record.timestamp.isoformat() if existing_record.timestamp else None,
                "can_edit": True
            })
        else:
            # Create default status record for that date
            default_status = get_default_status_for_date(target_date)
            absent_record = AttendanceRecord(
                user_id=user.id,
                status=default_status,
                timestamp=None,
                remarks="Auto-assigned: " + ("Holiday" if default_status == AttendanceStatus.HOLIDAY else 
                        "WFH" if default_status == AttendanceStatus.WORK_FROM_HOME else "Absent")
            )
            db.add(absent_record)
            db.commit()
            db.refresh(absent_record)
            
            report.append({
                "attendance_id": absent_record.id,
                "username": user.name,
                "user_id": user.id,
                "date": target_date.isoformat(),
                "status": absent_record.status,
                "remarks": absent_record.remarks,
                "timestamp": absent_record.timestamp.isoformat() if absent_record.timestamp else None,
                "can_edit": True
            })
        
        # No summary needed for single user single date query
        summary = {
            "type": "single_record",
            "username": user.name,
            "date": target_date.isoformat()
        }
    
    # Case 4: No filters - return today's records for all users (default behavior) with daily totals
    else:
        target_date = date.today()
        all_users = db.query(User).all()
        
        # Get existing attendance records for today
        existing_attendance = db.query(AttendanceRecord).filter(
            func.date(AttendanceRecord.timestamp) == target_date
        ).all()
        
        # Create a map of user_id to attendance record
        attendance_map = {record.user_id: record for record in existing_attendance}
        existing_user_ids = {record.user_id for record in existing_attendance}
        
        # Create default status records for users who don't have attendance for today
        absent_users = [user for user in all_users if user.id not in existing_user_ids]
        new_records = []
        
        for user in absent_users:
            default_status = get_default_status_for_date(target_date)
            attendance_record = AttendanceRecord(
                user_id=user.id,
                status=default_status,
                timestamp=None,
                remarks="Auto-assigned: " + ("Holiday" if default_status == AttendanceStatus.HOLIDAY else 
                        "WFH" if default_status == AttendanceStatus.WORK_FROM_HOME else "Absent")
            )
            db.add(attendance_record)
            new_records.append(attendance_record)
            attendance_map[user.id] = attendance_record
        
        if new_records:
            db.commit()
            for r in new_records:
                db.refresh(r)
        
        # Calculate daily totals for today
        daily_counts = {
            "present": 0,
            "late": 0,
            "absent": 0,
            "work_from_home": 0,
            "leave": 0,
            "holiday": 0,
            "total_users": len(all_users)
        }
        
        for user in all_users:
            record = attendance_map.get(user.id)
            if record and record.status in daily_counts:
                daily_counts[record.status] += 1
        
        summary = {
            "type": "daily_summary",
            "date": target_date.isoformat(),
            "present_count": daily_counts["present"],
            "late_count": daily_counts["late"],
            "absent_count": daily_counts["absent"],
            "work_from_home_count": daily_counts["work_from_home"],
            "leave_count": daily_counts["leave"],
            "holiday_count": daily_counts["holiday"],
            "total_users": daily_counts["total_users"]
        }
        
        # Build report for all users
        for user in all_users:
            record = attendance_map.get(user.id)
            if record:
                report.append({
                    "attendance_id": record.id,
                    "username": user.name,
                    "user_id": user.id,
                    "date": target_date.isoformat(),
                    "status": record.status,
                    "remarks": record.remarks,
                    "timestamp": record.timestamp.isoformat() if record.timestamp else None,
                    "can_edit": can_edit_attendance_record(record)
                })

    return {"reports": report, "summary": summary}

@router.get("/reports/download")
def download_attendance_report(
    report_date: date | None = Query(None, alias="date"),
    username: str | None = Query(None, alias="username"),
    db: Session = Depends(get_db),
    current_user: AppUser = Depends(get_current_user)
):
    """Download attendance report as Excel file with same filters as the reports endpoint"""
    
    # Ensure automatic attendance records exist for today and requested date
    today = date.today()
    ensure_automatic_attendance_records(today, db)
    if report_date and report_date != today:
        ensure_automatic_attendance_records(report_date, db)
    
    report_data = []
    
    # Use same logic as reports endpoint but collect data for Excel
    if username and not report_date:
        # Single user, all records
        user = db.query(User).filter(User.name == username).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        attendance_records = db.query(AttendanceRecord).filter(
            AttendanceRecord.user_id == user.id,
            AttendanceRecord.timestamp.isnot(None)  # Exclude NULL timestamps
        ).order_by(AttendanceRecord.timestamp.desc()).all()
        
        for record in attendance_records:
            report_data.append({
                "Name": user.name,
                "Date": record.timestamp.strftime("%Y-%m-%d"),
                "Time": record.timestamp.strftime("%H:%M:%S"),
                "Status": record.status.replace("_", " ").title(),
                "Remarks": record.remarks or ""
            })
        
        filename = f"attendance_report_{username}_{date.today().strftime('%Y%m%d')}.xlsx"
        
    elif report_date:
        # Specific date, all users
        all_users = db.query(User).all()
        
        for user in all_users:
            record = db.query(AttendanceRecord).filter(
                and_(
                    AttendanceRecord.user_id == user.id,
                    func.date(AttendanceRecord.timestamp) == report_date
                )
            ).first()
            
            if record:
                report_data.append({
                    "Name": user.name,
                    "Date": record.timestamp.strftime("%Y-%m-%d"),
                    "Time": record.timestamp.strftime("%H:%M:%S"),
                    "Status": record.status.replace("_", " ").title(),
                    "Remarks": record.remarks or ""
                })
            else:
                # Show default status for users with no record
                default_status = get_default_status_for_date(report_date)
                if default_status:
                    report_data.append({
                        "Name": user.name,
                        "Date": report_date.strftime("%Y-%m-%d"),
                        "Time": "N/A",
                        "Status": default_status.replace("_", " ").title(),
                        "Remarks": f"Default status for {report_date.strftime('%A')}"
                    })
                else:
                    report_data.append({
                        "Name": user.name,
                        "Date": report_date.strftime("%Y-%m-%d"),
                        "Time": "N/A",
                        "Status": "Absent",
                        "Remarks": "No attendance recorded"
                    })
        
        filename = f"attendance_report_{report_date.strftime('%Y%m%d')}.xlsx"
        
    else:
        # All users, today's records
        all_users = db.query(User).all()
        
        for user in all_users:
            record = db.query(AttendanceRecord).filter(
                and_(
                    AttendanceRecord.user_id == user.id,
                    func.date(AttendanceRecord.timestamp) == today
                )
            ).first()
            
            if record:
                report_data.append({
                    "Name": user.name,
                    "Date": record.timestamp.strftime("%Y-%m-%d"),
                    "Time": record.timestamp.strftime("%H:%M:%S"),
                    "Status": record.status.replace("_", " ").title(),
                    "Remarks": record.remarks or ""
                })
            else:
                # Show default status for users with no record
                default_status = get_default_status_for_date(today)
                if default_status:
                    report_data.append({
                        "Name": user.name,
                        "Date": today.strftime("%Y-%m-%d"),
                        "Time": "N/A",
                        "Status": default_status.replace("_", " ").title(),
                        "Remarks": f"Default status for {today.strftime('%A')}"
                    })
                else:
                    report_data.append({
                        "Name": user.name,
                        "Date": today.strftime("%Y-%m-%d"),
                        "Time": "N/A",
                        "Status": "Absent",
                        "Remarks": "No attendance recorded"
                    })
        
        filename = f"attendance_report_today_{today.strftime('%Y%m%d')}.xlsx"
    
    if not report_data:
        raise HTTPException(status_code=404, detail="No attendance data found for the specified filters")
    
    # Create Excel file
    df = pd.DataFrame(report_data)
    
    # Create Excel buffer
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='Attendance Report', index=False)
        
        # Get the workbook and worksheet
        workbook = writer.book
        worksheet = writer.sheets['Attendance Report']
        
        # Auto-adjust column widths
        for column in worksheet.columns:
            max_length = 0
            column = [cell for cell in column]
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(cell.value)
                except:
                    pass
            adjusted_width = (max_length + 2)
            worksheet.column_dimensions[column[0].column_letter].width = adjusted_width
    
    buffer.seek(0)
    
    # Return Excel file as response
    headers = {
        'Content-Disposition': f'attachment; filename="{filename}"',
        'Access-Control-Allow-Origin': '*',
        'Access-Control-Allow-Credentials': 'true',
        'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE, OPTIONS',
        'Access-Control-Allow-Headers': 'Accept, Content-Type, Authorization'
    }
    
    return StreamingResponse(
        io.BytesIO(buffer.read()),
        media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        headers=headers
    )

@router.get("/users/{user_id}/history/", response_model=list)
def get_user_attendance_history(
    user_id: int,
    days: int = Query(30, description="Number of days to look back"),
    db: Session = Depends(get_db),
    current_user: AppUser = Depends(get_current_user)
):
    """
    Get attendance history for a specific user.
    """
    # Check if user exists
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")

    # Get attendance records for the user within the specified days
    start_date = date.today() - timedelta(days=days)
    attendance_records = db.query(AttendanceRecord).filter(
        and_(
            AttendanceRecord.user_id == user_id,
            AttendanceRecord.timestamp >= start_date
        )
    ).order_by(AttendanceRecord.timestamp.desc()).all()

    return [
        {
            "date": record.timestamp.date().isoformat(),
            "timestamp": record.timestamp.isoformat(),
            "status": "Present"
        }
        for record in attendance_records
    ]

@router.post("/recognize_bytes/", response_model=dict)
def log_attendance_from_bytes(
    file: bytes = File(...),
    db: Session = Depends(get_db),
    current_user: AppUser = Depends(get_current_user)
):
    """
    Logs attendance for a recognized face from raw bytes.
    Receives an image as bytes, recognizes the face, and records attendance.
    """
    print("Received request to log attendance from bytes")
    try:
        image_bytes = file
        
        # Get all users data for recognition
        users = db.query(User).all()
        all_users_data = []
        
        for user in users:
            try:
                # Handle embeddings: they might be stored as JSON string or already as list
                if isinstance(user.embeddings, str):
                    embeddings = json.loads(user.embeddings)
                elif isinstance(user.embeddings, list):
                    embeddings = user.embeddings
                else:
                    embeddings = []
                    
                all_users_data.append({
                    "id": user.id,
                    "name": user.name,
                    "embeddings": embeddings
                })
            except (json.JSONDecodeError, TypeError) as e:
                print(f"Error processing embeddings for user {user.name}: {e}")
                continue

        # Recognize face
        recognized_user = face_service.recognize_face_from_bytes(image_bytes, all_users_data)
        
        if not recognized_user:
            raise HTTPException(status_code=400, detail="Face not recognized or invalid image.")

        user_id = recognized_user["user_id"]
        
        # Check if user exists in database
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="Recognized user not found in database.")

        # Check if attendance for this user has already been logged today
        today = date.today()
        existing_attendance = db.query(AttendanceRecord).filter(
            and_(
                AttendanceRecord.user_id == user_id,
                or_(
                    sql_func.date(AttendanceRecord.timestamp) == today,
                    and_(
                        AttendanceRecord.timestamp.is_(None),
                        func.date(AttendanceRecord.created_at) == today
                    )
                )
            )
        ).first()
        
        if existing_attendance:
            return {
                "message": "Attendance already logged for today.", 
                "user_id": user_id, 
                "username": user.name,
                "status": existing_attendance.status,
                "remarks": existing_attendance.remarks,
                "timestamp": existing_attendance.timestamp.isoformat() if existing_attendance.timestamp else None
            }

        # Determine attendance status based on arrival time
        current_time = get_ist_time()
        attendance_status = determine_attendance_status(current_time)
        
        # Log attendance
        new_attendance = AttendanceRecord(
            user_id=user_id,
            status=attendance_status,
            timestamp=current_time
        )
        db.add(new_attendance)
        db.commit()
        db.refresh(new_attendance)

        return {
            "message": "Attendance logged successfully.",
            "user_id": user_id,
            "username": user.name,
            "timestamp": new_attendance.timestamp.isoformat(),
            "status": new_attendance.status,
            "remarks": new_attendance.remarks,
            "confidence": recognized_user.get("confidence", 0.0)
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error processing attendance: {str(e)}")

@router.get("/summary/", response_model=dict)
def get_attendance_summary(
    report_date: date | None = Query(None, alias="date"),
    db: Session = Depends(get_db),
    current_user: AppUser = Depends(get_current_user)
):
    """
    Get attendance summary for a specific date.
    """
    target_date = report_date if report_date else date.today()
    
    # Get total users
    total_users = db.query(User).count()
    
    # Get present users for the date
    present_count = db.query(AttendanceRecord).filter(
        sql_func.date(AttendanceRecord.timestamp) == target_date
    ).count()
    
    absent_count = total_users - present_count
    
    return {
        "date": target_date.isoformat(),
        "total_users": total_users,
        "present_count": present_count,
        "absent_count": absent_count,
        "attendance_rate": round((present_count / total_users * 100), 2) if total_users > 0 else 0.0
    }

# HR-ONLY ENDPOINTS

@router.put("/edit/{attendance_id}", response_model=dict)
def edit_attendance_status(
    attendance_id: int,
    request: AttendanceUpdateRequest,
    db: Session = Depends(get_db),
    current_user: AppUser = Depends(get_current_user)
):
    """
    Edit attendance status and remarks (HR only).
    """
    check_hr_permission(current_user)
    
    # Validate status
    valid_statuses = AttendanceStatus.all_values()
    if request.status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"Invalid status. Valid options: {valid_statuses}")
    
    # Find attendance record
    attendance = db.query(AttendanceRecord).filter(AttendanceRecord.id == attendance_id).first()
    if not attendance:
        raise HTTPException(status_code=404, detail="Attendance record not found")
    
    # Check if record can be edited (before 12:00 PM cutoff or not finalized)
    if attendance.is_finalized:
        raise HTTPException(
            status_code=403, 
            detail="Cannot edit attendance record after 12:00 PM cutoff. Record is finalized."
        )
    
    # Check if current time is past 12:00 PM for the attendance date
    if attendance.timestamp:
        attendance_date = attendance.timestamp.date()
        if is_past_cutoff_time(attendance_date):
            # Auto-finalize the record and prevent editing
            attendance.is_finalized = True
            db.commit()
            raise HTTPException(
                status_code=403,
                detail="Cannot edit attendance record after 12:00 PM cutoff. Record has been automatically finalized."
            )
    
    # Update attendance
    attendance.status = request.status
    attendance.remarks = request.remarks
    attendance.modified_by = current_user.id
    attendance.modified_at = get_ist_time()
    
    db.commit()
    db.refresh(attendance)
    
    return {
        "message": "Attendance updated successfully",
        "attendance_id": attendance.id,
        "status": attendance.status,
        "remarks": attendance.remarks,
        "modified_by": current_user.username,
        "modified_at": attendance.modified_at.isoformat()
    }

@router.put("/edit/late-remark/{attendance_id}", response_model=dict)
def update_late_remark(
    attendance_id: int,
    request: AttendanceUpdateRequest,
    db: Session = Depends(get_db),
    current_user: AppUser = Depends(get_current_user)
):
    """
    Update remark for late attendance (HR only).
    """
    check_hr_permission(current_user)
    
    # Find attendance record
    attendance = db.query(AttendanceRecord).filter(AttendanceRecord.id == attendance_id).first()
    if not attendance:
        raise HTTPException(status_code=404, detail="Attendance record not found")
    
    if attendance.status != AttendanceStatus.LATE:
        raise HTTPException(status_code=400, detail="This endpoint is only for late attendance records")
    
    if not request.remarks or request.remarks.strip() == "":
        raise HTTPException(status_code=400, detail="Remark is required for late attendance")
    
    # Update remarks
    attendance.remarks = request.remarks.strip()
    attendance.modified_by = current_user.id
    attendance.modified_at = get_ist_time()
    
    db.commit()
    db.refresh(attendance)
    
    return {
        "message": "Late remark updated successfully",
        "attendance_id": attendance.id,
        "remarks": attendance.remarks,
        "modified_by": current_user.username,
        "modified_at": attendance.modified_at.isoformat()
    }

@router.post("/bulk-update-absent", response_model=dict)
def bulk_update_absent_to_wfh_or_leave(
    report_date: date = Query(..., alias="date"),
    db: Session = Depends(get_db),
    current_user: AppUser = Depends(get_current_user)
):
    """
    Create attendance records for absent users so HR can mark them as WFH or Leave.
    """
    check_hr_permission(current_user)
    
    # Get all users
    all_users = db.query(User).all()
    
    # Get users who already have attendance for this date
    existing_attendance = db.query(AttendanceRecord).filter(
        sql_func.date(AttendanceRecord.timestamp) == report_date
    ).all()
    
    existing_user_ids = {record.user_id for record in existing_attendance}
    absent_users = [user for user in all_users if user.id not in existing_user_ids]
    
    # Create default status attendance records
    created_records = []
    for user in absent_users:
        default_status = get_default_status_for_date(report_date)
        attendance_record = AttendanceRecord(
            user_id=user.id,
            status=default_status,
            timestamp=None,
            remarks="Auto-assigned: " + ("Holiday" if default_status == AttendanceStatus.LEAVE else 
                    "WFH" if default_status == AttendanceStatus.WORK_FROM_HOME else "Absent"),
            modified_by=current_user.id,
            modified_at=get_ist_time()
        )
        db.add(attendance_record)
        created_records.append({
            "user_id": user.id,
            "username": user.name,
            "status": default_status
        })
    
    db.commit()
    
    return {
        "message": f"Created {len(created_records)} absent attendance records",
        "date": report_date.isoformat(),
        "created_records": created_records
    }

@router.post("/fix-late-attendance", response_model=dict)
def fix_late_attendance_records(
    report_date: date = Query(..., alias="date"),
    db: Session = Depends(get_db),
    current_user: AppUser = Depends(get_current_user)
):
    """
    Fix attendance records that should be marked as late based on arrival time.
    """
    check_hr_permission(current_user)
    
    # Get all present attendance records for the date
    present_records = db.query(AttendanceRecord).filter(
        and_(
            sql_func.date(AttendanceRecord.timestamp) == report_date,
            AttendanceRecord.status == AttendanceStatus.PRESENT
        )
    ).all()
    
    late_threshold = time(10, 30)  # 10:30 AM
    updated_records = []
    
    for record in present_records:
        if record.timestamp and record.timestamp.time() > late_threshold:
            record.status = AttendanceStatus.LATE
            record.modified_by = current_user.id
            record.modified_at = get_ist_time()
            updated_records.append({
                "user_id": record.user_id,
                "username": db.query(User).filter(User.id == record.user_id).first().name,
                "arrival_time": record.timestamp.time().strftime("%H:%M"),
                "old_status": "present",
                "new_status": "late"
            })
    
    db.commit()
    
    return {
        "message": f"Updated {len(updated_records)} attendance records from present to late",
        "date": report_date.isoformat(),
        "updated_records": updated_records
    }

# EMPLOYEE-ONLY ENDPOINTS

@router.get("/employee/my-reports/", response_model=list)
def get_employee_attendance_reports(
    month: int = Query(None, description="Month (1-12)"),
    year: int = Query(None, description="Year (e.g., 2024)"),
    db: Session = Depends(get_db),
    current_user: AppUser = Depends(get_current_user)
):
    """
    Get attendance reports for the logged-in employee only.
    """
    if current_user.role != UserRole.employee:
        raise HTTPException(status_code=403, detail="Only employees can access this endpoint")
    
    # Ensure automatic attendance records exist for today
    today = date.today()
    ensure_automatic_attendance_records(today, db)
    
    # Get the linked user_id for this employee
    if not current_user.user_id:
        raise HTTPException(status_code=400, detail="Employee account not linked to a user profile")
    
    # Default to current month/year if not provided
    if not month or not year:
        today = date.today()
        month = month or today.month
        year = year or today.year
    
    # Get all attendance records for this user for the specified month/year
    attendance_records = db.query(AttendanceRecord).filter(
        and_(
            AttendanceRecord.user_id == current_user.user_id,
            sql_func.extract('month', AttendanceRecord.timestamp) == month,
            sql_func.extract('year', AttendanceRecord.timestamp) == year
        )
    ).order_by(AttendanceRecord.timestamp.desc()).all()
    
    # Get user info
    user = db.query(User).filter(User.id == current_user.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User profile not found")
    
    report = []
    for record in attendance_records:
        report.append({
            "attendance_id": record.id,
            "username": user.name,
            "user_id": user.id,
            "date": record.timestamp.date().isoformat() if record.timestamp else None,
            "status": record.status,
            "remarks": record.remarks,
            "timestamp": record.timestamp.isoformat() if record.timestamp else None,
            "can_edit": False  # Employees cannot edit their attendance
        })
    
    return report

@router.get("/employee/my-summary/", response_model=dict)
def get_employee_attendance_summary(
    month: int = Query(None, description="Month (1-12)"),
    year: int = Query(None, description="Year (e.g., 2024)"),
    db: Session = Depends(get_db),
    current_user: AppUser = Depends(get_current_user)
):
    """
    Get monthly attendance summary for the logged-in employee.
    """
    if current_user.role != UserRole.employee:
        raise HTTPException(status_code=403, detail="Only employees can access this endpoint")
    
    # Get the linked user_id for this employee
    if not current_user.user_id:
        raise HTTPException(status_code=400, detail="Employee account not linked to a user profile")
    
    # Default to current month/year if not provided
    if not month or not year:
        today = date.today()
        month = month or today.month
        year = year or today.year
    
    # Get all attendance records for this user for the specified month/year
    attendance_records = db.query(AttendanceRecord).filter(
        and_(
            AttendanceRecord.user_id == current_user.user_id,
            sql_func.extract('month', AttendanceRecord.timestamp) == month,
            sql_func.extract('year', AttendanceRecord.timestamp) == year
        )
    ).all()
    
    # Count different status types
    status_counts = {
        "present": 0,
        "late": 0,
        "absent": 0,
        "work_from_home": 0,
        "leave": 0,
        "holiday": 0
    }
    
    for record in attendance_records:
        if record.status in status_counts:
            status_counts[record.status] += 1
    
    total_working_days = sum(status_counts.values())
    attendance_rate = (status_counts["present"] + status_counts["late"] + status_counts["work_from_home"]) / total_working_days * 100 if total_working_days > 0 else 0
    
    return {
        "month": month,
        "year": year,
        "total_working_days": total_working_days,
        "present_count": status_counts["present"],
        "late_count": status_counts["late"],
        "absent_count": status_counts["absent"],
        "work_from_home_count": status_counts["work_from_home"],
        "leave_count": status_counts["leave"],
        "holiday_count": status_counts["holiday"],
        "attendance_rate": round(attendance_rate, 2)
    }

# UNKNOWN FACES ENDPOINTS

@router.get("/unknown-faces/", response_model=list)
def get_unknown_faces(
    limit: int = Query(50, description="Number of records to return"),
    status: str = Query(None, description="Filter by status: unidentified, reviewed, identified"),
    db: Session = Depends(get_db),
    current_user: AppUser = Depends(get_current_user)
):
    """
    Get list of unknown faces detected during attendance checks.
    """
    if current_user.role.value not in ["admin", "HR"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    query = db.query(UnknownFace).order_by(UnknownFace.detected_time.desc())
    
    if status:
        query = query.filter(UnknownFace.status == status)
    
    unknown_faces = query.limit(limit).all()
    
    results = []
    for face in unknown_faces:
        results.append({
            "id": face.id,
            "image_path": face.image_path,
            "camera_id": face.camera_id,
            "detected_time": face.detected_time.isoformat(),
            "status": face.status,
            "confidence_score": face.confidence_score,
            "frame_number": face.frame_number,
            "notes": face.notes
        })
    
    return results

@router.get("/unknown-faces/summary/", response_model=dict)
def get_unknown_faces_summary(
    db: Session = Depends(get_db),
    current_user: AppUser = Depends(get_current_user)
):
    """
    Get summary statistics for unknown faces.
    """
    if current_user.role.value not in ["admin", "HR"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    total_unknown = db.query(UnknownFace).count()
    unidentified_count = db.query(UnknownFace).filter(UnknownFace.status == "unidentified").count()
    reviewed_count = db.query(UnknownFace).filter(UnknownFace.status == "reviewed").count()
    identified_count = db.query(UnknownFace).filter(UnknownFace.status == "identified").count()
    
    # Get recent unknown faces (last 7 days)
    seven_days_ago = datetime.now() - timedelta(days=7)
    recent_unknown = db.query(UnknownFace).filter(
        UnknownFace.detected_time >= seven_days_ago
    ).count()
    
    return {
        "total_unknown_faces": total_unknown,
        "unidentified_count": unidentified_count,
        "reviewed_count": reviewed_count,
        "identified_count": identified_count,
        "recent_unknown_faces_7_days": recent_unknown
    }

@router.put("/unknown-faces/{unknown_face_id}/status", response_model=dict)
def update_unknown_face_status(
    unknown_face_id: int,
    status: str = Query(..., description="New status: unidentified, reviewed, identified"),
    notes: str = Query(None, description="Additional notes"),
    db: Session = Depends(get_db),
    current_user: AppUser = Depends(get_current_user)
):
    """
    Update the status of an unknown face (HR/Admin only).
    """
    if current_user.role.value not in ["admin", "HR"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Validate status
    valid_statuses = ["unidentified", "reviewed", "identified"]
    if status not in valid_statuses:
        raise HTTPException(
            status_code=400, 
            detail=f"Invalid status. Valid options: {valid_statuses}"
        )
    
    # Find unknown face record
    unknown_face = db.query(UnknownFace).filter(UnknownFace.id == unknown_face_id).first()
    if not unknown_face:
        raise HTTPException(status_code=404, detail="Unknown face record not found")
    
    # Update status and notes
    unknown_face.status = status
    if notes:
        unknown_face.notes = notes
    
    db.commit()
    db.refresh(unknown_face)
    
    return {
        "message": "Unknown face status updated successfully",
        "unknown_face_id": unknown_face.id,
        "status": unknown_face.status,
        "notes": unknown_face.notes,
        "updated_by": current_user.username
    }
