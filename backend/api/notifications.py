from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import and_, func, desc, or_
from datetime import datetime, timedelta
from typing import List, Optional, AsyncGenerator
import asyncio
import json
import uuid
import time
from pydantic import BaseModel

from core.database import get_db
from core.security import get_current_user
from models.user import User, AppUser, UserRole, UnknownFace, Notification

router = APIRouter(prefix="/notifications", tags=["notifications"])

# Global list to store connected HR clients for SSE
connected_clients: List[asyncio.Queue] = []

# Pydantic models for API requests/responses
class NotificationCreate(BaseModel):
    type: str
    title: str
    message: str
    camera_id: str
    image_path: Optional[str] = None
    unknown_face_id: Optional[int] = None
    expires_at: Optional[datetime] = None

class NotificationResponse(BaseModel):
    id: int
    alert_id: str
    type: str
    title: str
    message: str
    camera_id: str
    image_path: Optional[str]
    unknown_face_id: Optional[int]
    is_read: bool
    read_at: Optional[datetime]
    created_at: datetime
    expires_at: Optional[datetime]

class NotificationUpdate(BaseModel):
    is_read: bool

# Helper functions
def check_hr_permission(current_user: AppUser):
    """Check if the current user has HR or admin role"""
    if current_user.role.value not in ["admin", "HR"]:
        raise HTTPException(status_code=403, detail="Only HR and admin users can access notifications")

async def create_notification(
    db: Session, 
    notification_data: NotificationCreate,
    alert_id: str = None
) -> Notification:
    """Create a new notification and broadcast to connected clients"""
    if not alert_id:
        alert_id = str(uuid.uuid4())
    
    notification = Notification(
        alert_id=alert_id,
        type=notification_data.type,
        title=notification_data.title,
        message=notification_data.message,
        camera_id=notification_data.camera_id,
        image_path=notification_data.image_path,
        unknown_face_id=notification_data.unknown_face_id,
        expires_at=notification_data.expires_at
    )
    
    db.add(notification)
    db.commit()
    db.refresh(notification)
    
    # Broadcast to all connected SSE clients
    await broadcast_notification(notification)
    
    return notification

async def broadcast_notification(notification: Notification):
    """Broadcast notification to all connected SSE clients"""
    if not connected_clients:
        return
    
    # Prepare notification data for SSE
    notification_data = {
        "id": notification.id,
        "alert_id": notification.alert_id,
        "type": notification.type,
        "title": notification.title,
        "message": notification.message,
        "camera_id": notification.camera_id,
        "image_path": notification.image_path,
        "unknown_face_id": notification.unknown_face_id,
        "created_at": notification.created_at.isoformat(),
        "timestamp": notification.created_at.isoformat()
    }
    
    # Send to all connected clients
    disconnected_clients = []
    for client_queue in connected_clients:
        try:
            await client_queue.put(notification_data)
        except asyncio.QueueFull:
            # Client queue is full, mark for removal
            disconnected_clients.append(client_queue)
        except Exception as e:
            print(f"Error broadcasting to client: {e}")
            disconnected_clients.append(client_queue)
    
    # Remove disconnected clients
    for client in disconnected_clients:
        if client in connected_clients:
            connected_clients.remove(client)

# API Endpoints

@router.post("/", response_model=NotificationResponse)
async def create_notification_endpoint(
    notification: NotificationCreate,
    db: Session = Depends(get_db),
    current_user: AppUser = Depends(get_current_user)
):
    """Create a new notification (Admin/HR only)"""
    check_hr_permission(current_user)
    
    created_notification = await create_notification(db, notification)
    return created_notification

@router.get("/", response_model=List[NotificationResponse])
def get_notifications(
    limit: int = Query(50, description="Maximum number of notifications to return"),
    unread_only: bool = Query(False, description="Return only unread notifications"),
    type_filter: Optional[str] = Query(None, description="Filter by notification type"),
    db: Session = Depends(get_db),
    current_user: AppUser = Depends(get_current_user)
):
    """Get notifications for HR dashboard"""
    check_hr_permission(current_user)
    
    query = db.query(Notification).order_by(desc(Notification.created_at))
    
    if unread_only:
        query = query.filter(Notification.is_read == False)
    
    if type_filter:
        query = query.filter(Notification.type == type_filter)
    
    # Filter out expired notifications
    query = query.filter(
        or_(
            Notification.expires_at.is_(None),
            Notification.expires_at > datetime.utcnow()
        )
    )
    
    notifications = query.limit(limit).all()
    return notifications

@router.get("/unread-count")
def get_unread_count(
    db: Session = Depends(get_db),
    current_user: AppUser = Depends(get_current_user)
):
    """Get count of unread notifications"""
    check_hr_permission(current_user)
    
    count = db.query(Notification).filter(
        and_(
            Notification.is_read == False,
            or_(
                Notification.expires_at.is_(None),
                Notification.expires_at > datetime.utcnow()
            )
        )
    ).count()
    
    return {"unread_count": count}

@router.put("/{notification_id}/read")
def mark_notification_read(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user: AppUser = Depends(get_current_user)
):
    """Mark a notification as read"""
    check_hr_permission(current_user)
    
    notification = db.query(Notification).filter(Notification.id == notification_id).first()
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    
    notification.is_read = True
    notification.read_at = datetime.utcnow()
    notification.read_by = current_user.id
    
    db.commit()
    
    return {"message": "Notification marked as read", "id": notification_id}

@router.put("/mark-all-read")
def mark_all_notifications_read(
    db: Session = Depends(get_db),
    current_user: AppUser = Depends(get_current_user)
):
    """Mark all unread notifications as read"""
    check_hr_permission(current_user)
    
    updated_count = db.query(Notification).filter(
        Notification.is_read == False
    ).update({
        "is_read": True,
        "read_at": datetime.utcnow(),
        "read_by": current_user.id
    })
    
    db.commit()
    
    return {"message": f"Marked {updated_count} notifications as read"}

@router.delete("/{notification_id}")
def delete_notification(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user: AppUser = Depends(get_current_user)
):
    """Delete a notification (Admin only)"""
    if current_user.role.value != "admin":
        raise HTTPException(status_code=403, detail="Only admin users can delete notifications")
    
    notification = db.query(Notification).filter(Notification.id == notification_id).first()
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    
    db.delete(notification)
    db.commit()
    
    return {"message": "Notification deleted successfully"}

# SSE Stream Endpoint
@router.get("/stream")
async def notification_stream(
    current_user: AppUser = Depends(get_current_user)
):
    """Server-Sent Events stream for real-time notifications"""
    check_hr_permission(current_user)
    
    async def event_generator() -> AsyncGenerator[str, None]:
        # Create a queue for this client
        client_queue = asyncio.Queue(maxsize=100)
        connected_clients.append(client_queue)
        
        try:
            # Send initial connection confirmation
            yield f"data: {json.dumps({'type': 'connection', 'message': 'Connected to notification stream', 'timestamp': datetime.utcnow().isoformat()})}\n\n"
            
            # Send heartbeat every 30 seconds and listen for notifications
            while True:
                try:
                    # Wait for notification with timeout for heartbeat
                    notification_data = await asyncio.wait_for(client_queue.get(), timeout=30.0)
                    yield f"data: {json.dumps(notification_data)}\n\n"
                except asyncio.TimeoutError:
                    # Send heartbeat
                    yield f"data: {json.dumps({'type': 'heartbeat', 'timestamp': datetime.utcnow().isoformat()})}\n\n"
                except Exception as e:
                    print(f"SSE Error: {e}")
                    break
                    
        except Exception as e:
            print(f"SSE Client disconnected: {e}")
        finally:
            # Clean up
            if client_queue in connected_clients:
                connected_clients.remove(client_queue)
    
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Credentials": "true",
        }
    )

# Utility function to create notification from unknown face
async def create_unknown_face_notification(db: Session, unknown_face: UnknownFace) -> Notification:
    """Helper function to create notification when unknown face is detected"""
    notification_data = NotificationCreate(
        type="unknown_face",
        title="Unknown Face Detected",
        message=f"Unknown face detected at camera {unknown_face.camera_id} on {unknown_face.detected_time.strftime('%Y-%m-%d at %H:%M:%S')}",
        camera_id=unknown_face.camera_id,
        image_path=unknown_face.image_path,
        unknown_face_id=unknown_face.id,
        expires_at=datetime.utcnow() + timedelta(days=7)  # Expire after 7 days
    )
    
    return await create_notification(db, notification_data)

