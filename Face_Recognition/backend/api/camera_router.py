from fastapi import APIRouter

CAMERA_PATHS = {
    "cam1": "rtsp://admin:Cctv@007@192.168.29.248:554/cam/realmonitor?channel=1&subtype=0",
    "cam2": "rtsp://admin:Cctv@007@192.168.29.248:554/cam/realmonitor?channel=2&subtype=0",
    "cam3": "rtsp://admin:Cctv@007@192.168.29.248:554/cam/realmonitor?channel=3&subtype=0",
    "cam4": "rtsp://admin:Cctv@007@192.168.29.248:554/cam/realmonitor?channel=4&subtype=0",
    "cam5": "rtsp://admin:Cctv@007@192.168.29.248:554/cam/realmonitor?channel=5&subtype=0",
    "cam6": "rtsp://admin:Cctv@007@192.168.29.248:554/cam/realmonitor?channel=6&subtype=0",
}

camera_router = APIRouter(prefix="/cameras", tags=["cameras"])

@camera_router.get("/available")
def get_available_cameras():
    """Return a list of available camera IDs and their RTSP paths."""
    return CAMERA_PATHS
