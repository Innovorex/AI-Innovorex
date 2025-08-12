from fastapi import FastAPI, Depends, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List
import json

from core.database_simple import engine, get_db
from models.user_simple import Base, User, RecognitionReport
from services.face_service_simple import FaceService

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Face Recognition API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for now
    allow_credentials=False,  # Must be False when allow_origins is "*"
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],  # Allow all headers
)

face_service = FaceService()

# Pydantic models
class UserRegistration(BaseModel):
    name: str
    camera_path: str

class UserResponse(BaseModel):
    id: int
    name: str
    images: List[str]
    
    class Config:
        from_attributes = True

class RecognitionRequest(BaseModel):
    camera_id: str
    date: str
    user_name: str

class RecognitionReportResponse(BaseModel):
    id: int
    user_id: int
    name: str
    camera_id: str
    date: str
    time: str
    
    class Config:
        from_attributes = True

# Add explicit OPTIONS handler for CORS preflight  
@app.options("/{full_path:path}")
async def options_handler(request: Request, full_path: str):
    return Response(
        status_code=200,
        headers={
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, OPTIONS",
            "Access-Control-Allow-Headers": "*",
        }
    )

@app.get("/")
async def root():
    return {"message": "Face Recognition API is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.post("/users/register")
async def register_user(user_data: UserRegistration, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.name == user_data.name).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="User with this name already exists")
    
    try:
        frames = face_service.capture_frames_from_stream(user_data.camera_path, 5)
        images, embeddings = face_service.detect_and_extract_embeddings(frames)
        
        # Check for existing faces
        for existing_user in db.query(User).all():
            existing_embeddings = json.loads(existing_user.embeddings)
            for new_embedding in embeddings:
                for existing_embedding in existing_embeddings:
                    if face_service.compare_embeddings(new_embedding, existing_embedding):
                        raise HTTPException(status_code=400, detail="Face already registered")
        
        new_user = User(
            name=user_data.name,
            images=json.dumps(images),
            embeddings=json.dumps(embeddings)
        )
        
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        
        return {"message": "User registered successfully", "user_id": new_user.id}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/users/", response_model=List[UserResponse])
async def get_all_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    result = []
    for user in users:
        images = json.loads(user.images) if user.images else []
        result.append(UserResponse(id=user.id, name=user.name, images=images))
    return result

@app.get("/users/search")
async def search_users(name: str, db: Session = Depends(get_db)):
    users = db.query(User).filter(User.name.ilike(f"%{name}%")).all()
    result = []
    for user in users:
        images = json.loads(user.images) if user.images else []
        result.append({"id": user.id, "name": user.name, "images": images})
    return result

@app.post("/recognition/recognize")
async def recognize_faces(request: RecognitionRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.name == request.user_name).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    try:
        video_path = f"/path/to/dvr/videos/{request.camera_id}/{request.date}.mp4"
        user_embeddings = json.loads(user.embeddings)
        matches = face_service.process_video_for_recognition(video_path, user_embeddings)
        
        for match in matches:
            timestamp_seconds = match['timestamp']
            hours = int(timestamp_seconds // 3600)
            minutes = int((timestamp_seconds % 3600) // 60)
            seconds = int(timestamp_seconds % 60)
            time_str = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
            
            report = RecognitionReport(
                user_id=user.id,
                name=user.name,
                camera_id=request.camera_id,
                date=request.date,
                time=time_str
            )
            db.add(report)
        
        db.commit()
        
        return {
            "message": f"Recognition completed. Found {len(matches)} matches.",
            "matches": len(matches)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/recognition/reports", response_model=List[RecognitionReportResponse])
async def get_recognition_reports(
    name: str = None,
    camera_id: str = None,
    date: str = None,
    db: Session = Depends(get_db)
):
    query = db.query(RecognitionReport)
    
    if name:
        query = query.filter(RecognitionReport.name.ilike(f"%{name}%"))
    if camera_id:
        query = query.filter(RecognitionReport.camera_id == camera_id)
    if date:
        query = query.filter(RecognitionReport.date == date)
    
    reports = query.order_by(RecognitionReport.created_at.desc()).all()
    return reports

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)