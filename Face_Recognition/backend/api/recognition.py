from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from core.database import get_db
from models.user import User, RecognitionReport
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

@router.post("/recognize")
async def recognize_faces(request: RecognitionRequest, db: Session = Depends(get_db)):
    rtsp_url = CAMERA_PATHS.get(request.camera_id)
    if not rtsp_url:
        raise HTTPException(status_code=400, detail="Invalid camera_id")

    users_to_recognize = []
    if request.user_name:
        user = db.query(User).filter(User.name == request.user_name).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        users_to_recognize.append(user)
    else:
        users_to_recognize = db.query(User).all()
        if not users_to_recognize:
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
        all_events = []
        total_matches = 0
        
        for user in users_to_recognize:
            user_embeddings = json.loads(user.embeddings) if isinstance(user.embeddings, str) else user.embeddings
            
            matches = face_service.process_video_for_recognition(
                source, 
                user_embeddings, 
                start_time_str=request.start_time, 
                end_time_str=request.end_time
            )

            for match in matches:
                time_str = match['timestamp']
                
                report = RecognitionReport(
                    user_id=user.id,
                    name=user.name,
                    camera_id=request.camera_id,
                    date=request.date,
                    time=time_str
                )
                db.add(report)
                all_events.append({"user": user.name, "time": time_str, "confidence": match.get("confidence")})
            
            total_matches += len(matches)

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
    db: Session = Depends(get_db)
):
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
