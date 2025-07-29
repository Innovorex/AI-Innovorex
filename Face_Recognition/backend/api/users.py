from fastapi import APIRouter, Depends, HTTPException, File, UploadFile, Form
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List
from core.database import get_db
from models.user import User
from services.face_service import FaceService
import json
import cv2
import numpy as np
import os

router = APIRouter(prefix="/users", tags=["users"])
face_service = FaceService()

class UserRegistration(BaseModel):
    name: str
    camera_path: str

class UserResponse(BaseModel):
    id: int
    name: str
    images: List[str]
    
    class Config:
        from_attributes = True

@router.post("/register")
async def register_user(user_data: UserRegistration, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.name == user_data.name).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="User with this name already exists")
    
    try:
        frames = face_service.capture_frames_from_stream(user_data.camera_path, 5)
        
        images, embeddings = face_service.detect_and_extract_embeddings(frames, user_data.name)
        
        for existing_user in db.query(User).all():
            existing_embeddings = existing_user.embeddings
            for new_embedding in embeddings:
                for existing_embedding in existing_embeddings:
                    if face_service.compare_embeddings(new_embedding, existing_embedding):
                        raise HTTPException(status_code=400, detail="Face already registered")
        
        new_user = User(
            name=user_data.name,
            images=images, # Pass list directly, SQLAlchemy handles JSONB conversion
            embeddings=embeddings
        )
        
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        
        return {"message": "User registered successfully", "user_id": new_user.id}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/register_image")
async def register_user_with_image(name: str = Form(...), image: UploadFile = File(...), db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.name == name).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="User with this name already exists")
    
    try:
        contents = await image.read()
        nparr = np.frombuffer(contents, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if frame is None:
            raise HTTPException(status_code=400, detail="Invalid image format")
        
        images, embeddings = face_service.detect_and_extract_embeddings([frame], name)
        
        if not images:
            raise HTTPException(status_code=400, detail="No face detected in the image")

        for existing_user in db.query(User).all():
            existing_embeddings = existing_user.embeddings
            for new_embedding in embeddings:
                for existing_embedding in existing_embeddings:
                    if face_service.compare_embeddings(new_embedding, existing_embedding):
                        raise HTTPException(status_code=400, detail="Face already registered")
        
        new_user = User(
            name=name,
            images=images,  # Pass list directly, SQLAlchemy handles JSONB conversion
            embeddings=embeddings
        )
        
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        
        return {"message": "User registered successfully", "user_id": new_user.id}
        
    except HTTPException as e:
        # Re-raise HTTP exceptions (400 errors etc.)
        raise e
    except Exception as e:
        print(f"Error in register_user_with_image: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("/", response_model=List[UserResponse])
async def get_all_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    result = []
    for user in users:
        # If images is a string (JSON), decode it; if it's already a list, leave as is
        imgs = user.images
        if isinstance(imgs, str):
            try:
                imgs = json.loads(imgs)
            except Exception:
                imgs = []
        result.append({
            "id": user.id,
            "name": user.name,
            "images": imgs
        })
    return result


@router.get("/search")
async def search_users(name: str, db: Session = Depends(get_db)):
    users = db.query(User).filter(User.name.ilike(f"%{name}%")).all()
    return [{"id": user.id, "name": user.name, "images": user.images} for user in users]

@router.post("/test_face_detection")
async def test_face_detection(image: UploadFile = File(...)):
    """Test endpoint to check if face detection is working"""
    try:
        contents = await image.read()
        nparr = np.frombuffer(contents, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if frame is None:
            return {"error": "Invalid image format"}
        
        faces = face_service.app.get(frame)
        
        return {
            "image_shape": frame.shape,
            "faces_detected": len(faces),
            "face_info": [{"bbox": face.bbox.tolist(), "det_score": float(face.det_score)} for face in faces] if faces else []
        }
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {"error": str(e)}

@router.delete("/{user_id}")
async def delete_user(user_id: int, db: Session = Depends(get_db)):
    """Delete a user by ID"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    db.delete(user)
    db.commit()
    return {"message": f"User {user.name} deleted successfully"}

@router.delete("/clear/all") 
async def clear_all_users(db: Session = Depends(get_db)):
    """Clear all users from database (for testing)"""
    users = db.query(User).all()
    for user in users:
        db.delete(user)
    db.commit()
    return {"message": f"Deleted {len(users)} users from database"}
