from fastapi import APIRouter, Depends
from core.security import require_role # Import require_role

CAMERA_PATHS = {
    "cam1": "rtsp://admin:Cctv@007@192.168.29.249:554/cam/realmonitor?channel=1&subtype=0",
    "cam2": "rtsp://admin:Cctv@007@192.168.29.249:554/cam/realmonitor?channel=2&subtype=0",
    "cam3": "rtsp://admin:Cctv@007@192.168.29.249:554/cam/realmonitor?channel=3&subtype=0",
    "cam4": "rtsp://admin:Cctv@007@192.168.29.249:554/cam/realmonitor?channel=4&subtype=0",
    "cam5": "rtsp://admin:Cctv@007@192.168.29.249:554/cam/realmonitor?channel=5&subtype=0",
    "cam6": "rtsp://admin:Cctv@007@192.168.29.249:554/cam/realmonitor?channel=6&subtype=0",
    "local_usb": "rtsp://localhost:8554/local_camera",  # Your local USB camera stream
    "webcam": 0,  # Direct camera access on server (if any)
    "usb_camera": 2,  # USB camera on server (if any)
}

camera_router = APIRouter(prefix="/cameras", tags=["cameras"])

@camera_router.get("/available") # Removed role dependency for camera access
def get_available_cameras():
    """Return a list of available camera IDs and their RTSP paths."""
    return CAMERA_PATHS
