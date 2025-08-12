from fastapi import APIRouter, Depends, HTTPException, File, UploadFile, Form, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from core.database import get_db
from models.user import User, AppUser
from services.face_service import FaceService
import json
import cv2
import numpy as np
import os
from core.security import create_access_token, verify_password, get_password_hash, ACCESS_TOKEN_EXPIRE_MINUTES, get_current_user, require_role
from datetime import timedelta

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

# New Pydantic models for AppUser registration and login
class AppUserRegistration(BaseModel):
    username: str
    email: str
    password: str
    role: Optional[str] = "user" # Default role is 'user'
    user_id: Optional[int] = None # For linking employee to face recognition user

class AppUserLogin(BaseModel):
    username_or_email: str
    password: str

@router.post("/app_register")
async def register_app_user(user_data: AppUserRegistration, db: Session = Depends(get_db)):
    # Check if username or email already exists
    existing_user = db.query(AppUser).filter(
        (AppUser.username == user_data.username) | (AppUser.email == user_data.email)
    ).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Username or email already registered")
    
    # If employee role, check if the face recognition user is already linked to another account
    if user_data.role == "employee" and user_data.user_id:
        existing_link = db.query(AppUser).filter(AppUser.user_id == user_data.user_id).first()
        if existing_link:
            linked_user = db.query(User).filter(User.id == user_data.user_id).first()
            user_name = linked_user.name if linked_user else "Unknown"
            raise HTTPException(
                status_code=400, 
                detail=f"The user '{user_name}' already has a login account. Each person can only have one account."
            )

    hashed_password = get_password_hash(user_data.password)
    
    # Convert string role to UserRole enum
    from models.user import UserRole
    try:
        role_enum = UserRole(user_data.role)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid role: {user_data.role}")
    
    # Enforce role restrictions: Only one admin and one HR allowed
    if role_enum == UserRole.admin:
        existing_admin = db.query(AppUser).filter(AppUser.role == UserRole.admin).first()
        if existing_admin:
            raise HTTPException(
                status_code=400, 
                detail=f"Only one admin is allowed in the system. Current admin: {existing_admin.username}"
            )
    elif role_enum == UserRole.HR:
        existing_hr = db.query(AppUser).filter(AppUser.role == UserRole.HR).first()
        if existing_hr:
            raise HTTPException(
                status_code=400, 
                detail=f"Only one HR manager is allowed in the system. Current HR: {existing_hr.username}"
            )
    
    new_app_user = AppUser(
        username=user_data.username,
        email=user_data.email,
        password_hash=hashed_password,
        role=role_enum,
        user_id=user_data.user_id if role_enum == UserRole.employee else None
    )
    
    db.add(new_app_user)
    db.commit()
    db.refresh(new_app_user)
    
    return {"message": "App user registered successfully", "user_id": new_app_user.id, "role": new_app_user.role.value}

@router.post("/app_login")
async def login_app_user(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    app_user = db.query(AppUser).filter(
        (AppUser.username == form_data.username) | (AppUser.email == form_data.username)
    ).first()

    if not app_user or not verify_password(form_data.password, app_user.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": app_user.username, "role": app_user.role.value}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer", "user_id": app_user.id, "username": app_user.username, "role": app_user.role.value}

@router.get("/me", response_model=dict)
async def read_users_me(current_user: AppUser = Depends(get_current_user), db: Session = Depends(get_db)):
    response = {
        "username": current_user.username, 
        "email": current_user.email, 
        "role": current_user.role.value, 
        "id": current_user.id
    }
    
    # If employee, include linked face recognition user info
    if current_user.role == UserRole.employee and current_user.user_id:
        linked_user = db.query(User).filter(User.id == current_user.user_id).first()
        if linked_user:
            response["linked_user"] = {
                "id": linked_user.id,
                "name": linked_user.name
            }
    
    return response

@router.get("/app_users", response_model=List[dict], dependencies=[Depends(require_role("HR"))])
async def get_all_app_users(db: Session = Depends(get_db)):
    app_users = db.query(AppUser).all()
    return [{"id": user.id, "username": user.username, "email": user.email, "role": user.role.value} for user in app_users]

@router.post("/register", dependencies=[Depends(require_role("HR"))])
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

@router.post("/register_image", dependencies=[Depends(require_role("HR"))])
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
async def get_all_users(db: Session = Depends(get_db), current_user: AppUser = Depends(get_current_user)):
    if current_user.role.value not in ["admin", "HR", "employee"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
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


@router.get("/public_list")
async def public_list(db: Session = Depends(get_db)):
    users = db.query(User).all()
    return [{"id": user.id, "name": user.name} for user in users]

@router.get("/check_face_user")
async def check_face_user(name: str, db: Session = Depends(get_db)):
    """
    Check if a user with the given name exists in the face recognition system and has face data.
    Returns: {found: bool, user: {id, name, images} or None}
    """
    user = db.query(User).filter(User.name == name).first()
    if user and user.images and len(user.images) > 0:
        return {"found": True, "user": {"id": user.id, "name": user.name, "images": user.images}}
    return {"found": False, "user": None}
