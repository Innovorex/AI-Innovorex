from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import pandas as pd
import io
from core.database import get_db
from models.user import User, RecognitionReport, AppUser
from services.face_service import FaceService
from api.camera_router import CAMERA_PATHS
import json
from datetime import datetime
import os
from urllib.parse import quote_plus

router = APIRouter(prefix="/recognition", tags=["recognition"])
face_service = FaceService()

class RecognitionRequest(BaseModel):
    camera_id: str
    date: str
    start_time: str
    user_name: Optional[str] = None
    end_time: Optional[str] = None

class RecognitionReportResponse(BaseModel):
    id: int
    user_id: int
    name: str
    camera_id: str
    date: str
    time: str
    created_at: datetime
    
    class Config:
        from_attributes = True

from core.security import get_current_user, require_role # Import get_current_user and require_role

@router.post("/recognize")
async def recognize_faces(request: RecognitionRequest, db: Session = Depends(get_db), current_user: AppUser = Depends(get_current_user)):
    rtsp_url = CAMERA_PATHS.get(request.camera_id)
    if not rtsp_url:
        raise HTTPException(status_code=400, detail="Invalid camera_id")

    all_user_data: List[Dict[str, Any]] = []
    if request.user_name:
        user = db.query(User).filter(User.name == request.user_name).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        user_embeddings = json.loads(user.embeddings) if isinstance(user.embeddings, str) else user.embeddings
        all_user_data.append({
            "id": user.id,
            "name": user.name,
            "embeddings": user_embeddings
        })
    else:
        # Fetch all users and their embeddings for batch recognition
        for user in db.query(User).all():
            user_embeddings = json.loads(user.embeddings) if isinstance(user.embeddings, str) else user.embeddings
            all_user_data.append({
                "id": user.id,
                "name": user.name,
                "embeddings": user_embeddings
            })
        
        if not all_user_data:
            raise HTTPException(status_code=404, detail="No users in the database to recognize.")

    if not request.start_time:
        raise HTTPException(status_code=400, detail="Start time is required.")

    source = rtsp_url 
    if request.end_time:
        try:
            day, month, year = map(int, request.date.split('/'))
            formatted_date = f"{year:04d}_{month:02d}_{day:02d}"
            base_rtsp_url = CAMERA_PATHS.get(request.camera_id)
            if base_rtsp_url and "realmonitor" in base_rtsp_url:
                parts = base_rtsp_url.split('/cam/realmonitor')
                if len(parts) > 1:
                    base_url_prefix = parts[0]
                    channel_part = parts[1]
                    channel_id = channel_part.split("channel=")[1].split("&")[0] if "channel=" in channel_part else None
                    if channel_id:
                        start_time_formatted = f"{formatted_date}_{request.start_time.replace(':', '_')}"
                        end_time_formatted = f"{formatted_date}_{request.end_time.replace(':', '_')}"
                        source = f"{base_url_prefix}/cam/playback?channel={channel_id}&starttime={start_time_formatted}&endtime={end_time_formatted}"
                        source = source.replace("Cctv@007", quote_plus("Cctv@007"))
                        print(f"Constructed playback URL: {source}")
                    else:
                        raise HTTPException(status_code=400, detail="Could not extract channel ID for playback.")
                else:
                    raise HTTPException(status_code=400, detail="Invalid base RTSP URL format for playback.")
            else:
                raise HTTPException(status_code=400, detail="Camera ID does not have a valid RTSP realmonitor URL for playback.")
        except (ValueError, IndexError):
            raise HTTPException(status_code=400, detail="Invalid date or URL format.")
    else:
        # This case is for live recognition, which the user has indicated is no longer needed.
        # However, we will leave the source as the live rtsp_url as a fallback.
        print("No end time provided, using live feed.")

    try:
        # Pass all_user_data to the face_service for processing
        matches_data = face_service.process_video_for_recognition(
            source, 
            all_user_data, # Pass the aggregated user data
            start_time_str=request.start_time, 
            end_time_str=request.end_time
        )

        all_events = []
        total_matches = 0
        
        for match in matches_data:
            report = RecognitionReport(
                user_id=match['user_id'],
                name=match['name'],
                camera_id=request.camera_id,
                date=request.date,
                time=match['timestamp']
            )
            db.add(report)
            all_events.append({"user": match['name'], "time": match['timestamp'], "confidence": match.get("confidence")})
            total_matches += 1
        
        db.commit()

        return {
            "message": f"Recognition completed. Found {total_matches} matches.",
            "matches": total_matches,
            "events": all_events,
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/reports", response_model=List[RecognitionReportResponse])
async def get_recognition_reports(
    name: str = None,
    camera_id: str = None,
    date: str = None,
    start_time: str = None,
    end_time: str = None,
    db: Session = Depends(get_db),
    current_user: AppUser = Depends(get_current_user) # Allow both admin and HR to access recognition reports
):
    if current_user.role.value not in ["admin", "HR"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    query = db.query(RecognitionReport)
    
    if name:
        query = query.filter(RecognitionReport.name.ilike(f"%{name}%"))
    if camera_id:
        query = query.filter(RecognitionReport.camera_id == camera_id)
    if date:
        query = query.filter(RecognitionReport.date == date)
    
    if start_time:
        query = query.filter(RecognitionReport.time >= start_time)
    if end_time:
        query = query.filter(RecognitionReport.time <= end_time)
    
    reports = query.order_by(RecognitionReport.created_at.desc()).all()
    return reports

@router.get("/reports/download")
async def download_recognition_reports(
    name: str = Query(None),
    camera_id: str = Query(None),
    date: str = Query(None),
    start_time: str = Query(None),
    end_time: str = Query(None),
    db: Session = Depends(get_db),
    current_user: AppUser = Depends(get_current_user)
):
    """Download recognition reports as Excel file with same filters as the reports endpoint"""
    
    if current_user.role.value not in ["admin", "HR"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Use same filtering logic as the reports endpoint
    query = db.query(RecognitionReport)
    
    if name:
        query = query.filter(RecognitionReport.name.ilike(f"%{name}%"))
    if camera_id:
        query = query.filter(RecognitionReport.camera_id == camera_id)
    if date:
        query = query.filter(RecognitionReport.date == date)
    if start_time:
        query = query.filter(RecognitionReport.time >= start_time)
    if end_time:
        query = query.filter(RecognitionReport.time <= end_time)
    
    reports = query.order_by(RecognitionReport.created_at.desc()).all()
    
    if not reports:
        raise HTTPException(status_code=404, detail="No recognition reports found for the specified filters")
    
    # Prepare data for Excel
    report_data = []
    for report in reports:
        report_data.append({
            "ID": report.id,
            "User ID": report.user_id,
            "Name": report.name,
            "Camera ID": report.camera_id,
            "Date": report.date,
            "Time": report.time,
            "Created At": report.created_at.strftime("%Y-%m-%d %H:%M:%S") if report.created_at else "N/A"
        })
    
    # Create Excel file
    df = pd.DataFrame(report_data)
    
    # Create Excel buffer
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='Recognition Reports', index=False)
        
        # Get the workbook and worksheet
        workbook = writer.book
        worksheet = writer.sheets['Recognition Reports']
        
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
    
    # Generate filename
    filename_parts = ["recognition_reports"]
    if name:
        filename_parts.append(name.replace(" ", "_"))
    if date:
        filename_parts.append(date.replace("-", ""))
    
    filename = "_".join(filename_parts) + ".xlsx"
    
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
