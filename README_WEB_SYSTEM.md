# Retail AI Tracking System - Web Interface

A comprehensive multi-camera retail tracking system with zone-based monitoring and modern web interface.

## 🎯 System Overview

This system provides intelligent retail monitoring across three distinct zones:

- **ENTRANCE ZONE**: Single camera for customer face registration
- **SHOPPING ZONE**: Multiple CCTV cameras for item pickup tracking
- **BILLING ZONE**: Dual cameras (face recognition + item detection)

## 🚀 Quick Start

### 1. Start the Complete Web System

```bash
python start_web_system.py
```

This will:
- Check dependencies
- Start the backend server
- Open the web interface in your browser
- Display system status and controls

### 2. Access the Web Interface

- **Main Interface**: http://localhost:8001
- **API Documentation**: http://localhost:8001/docs
- **System Health**: http://localhost:8001/health

## 📱 Web Interface Features

### Dashboard
- Real-time system statistics
- Live activity feed
- Zone status monitoring
- Camera connection status

### Camera Zones
- **Entrance**: Customer registration with face detection
- **Shopping**: Multi-camera CCTV grid view with item tracking
- **Billing**: Split-screen view (face recognition + item verification)

### Customer Management
- Register new customers
- View customer profiles
- Track shopping sessions
- Monitor cart contents

### Billing System
- Generate bills for customers
- Process payments
- View transaction history
- Item verification workflow

### Analytics
- Sales performance metrics
- Popular items tracking
- Customer behavior analysis
- System usage statistics

## 🏗️ System Architecture

### Backend (FastAPI)
- **File**: `backend.py`
- **Port**: 8001
- **Features**: REST API, WebSocket support, SQLite database
- **Endpoints**: 
  - Customer management
  - Billing operations
  - Camera feeds
  - Analytics data

### Frontend (HTML/CSS/JavaScript)
- **Directory**: `frontend/`
- **Framework**: Vanilla JavaScript with modern CSS
- **Features**: Responsive design, real-time updates, zone-based interface

### Multi-Camera System
- **File**: `multi_camera_retail_system.py`
- **Config**: `camera_config.json`
- **Features**: Zone-based camera management, threading, real-time processing

## 📹 Camera Configuration

### Default Setup
```json
{
  "entrance": {
    "camera_ids": [0],
    "purpose": "face_registration"
  },
  "shopping": {
    "camera_ids": [1, 2, 3, 4],
    "purpose": "item_tracking"
  },
  "billing": {
    "camera_ids": [5, 6],
    "purpose": "billing_verification"
  }
}
```

### Camera Functions
- **Camera 0**: Entrance face registration
- **Cameras 1-4**: Shopping area CCTV monitoring
- **Camera 5**: Billing face recognition
- **Camera 6**: Billing item detection

## 🔧 Development & Customization

### Adding New Features

1. **Backend API Endpoints**:
   ```python
   @app.get("/your-endpoint")
   async def your_function():
       return {"data": "your_response"}
   ```

2. **Frontend Components**:
   - Add HTML to `frontend/index.html`
   - Style in `frontend/styles.css`
   - JavaScript in `frontend/app.js`

3. **Camera Processing**:
   - Modify `multi_camera_retail_system.py`
   - Update zone processing functions
   - Add custom detection logic

### Database Schema

The system uses SQLite with these main tables:
- `customers`: Customer information
- `carts`: Shopping cart items
- `bills`: Generated bills
- `bill_items`: Bill line items
- `item_prices`: Product pricing

### API Integration

The system provides RESTful APIs for:
- Customer CRUD operations
- Billing and payment processing
- Real-time camera feeds
- Analytics and reporting

## 🛠️ Installation & Dependencies

### Required Packages
```bash
pip install fastapi uvicorn opencv-python ultralytics torch sqlite3 pillow requests numpy
```

### Optional Packages
```bash
pip install face-recognition  # For enhanced face recognition
```

### System Requirements
- Python 3.8+
- OpenCV-compatible cameras
- Minimum 4GB RAM
- GPU recommended for AI processing

## 🔒 Security Considerations

### Production Deployment
- Configure CORS for specific domains
- Add authentication middleware
- Use HTTPS in production
- Secure database connections
- Implement rate limiting

### Data Privacy
- Face recognition data is stored locally
- Customer information is anonymized where possible
- GDPR compliance considerations included

## 🚨 Troubleshooting

### Common Issues

1. **No Cameras Detected**:
   ```bash
   # Check camera permissions
   sudo chmod 666 /dev/video*
   
   # Add user to video group
   sudo usermod -a -G video $USER
   ```

2. **Backend Won't Start**:
   ```bash
   # Check port availability
   lsof -i :8001
   
   # Install missing dependencies
   pip install -r requirements.txt
   ```

3. **Frontend Not Loading**:
   - Check that `frontend/` directory exists
   - Verify file permissions
   - Check browser console for errors

### Debug Mode

Start with debug logging:
```bash
python backend.py --log-level debug
```

## 📊 Performance Optimization

### Camera Processing
- Adjust frame rates for performance
- Use GPU acceleration when available
- Implement frame skipping for slower systems

### Web Interface
- Enable browser caching
- Optimize image sizes
- Use WebSocket for real-time updates

## 🤝 Contributing

1. Fork the repository
2. Create feature branches
3. Add tests for new functionality
4. Submit pull requests with clear descriptions

## 📄 License

This project is licensed under the MIT License. See LICENSE file for details.

## 🆘 Support

For support and questions:
- Check the troubleshooting section above
- Review API documentation at `/docs`
- Check system logs for error details

---

**Built with ❤️ for retail innovation**