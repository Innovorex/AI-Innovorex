# Face Recognition System

A comprehensive face recognition system using FastAPI backend and Flutter frontend that enables user registration and face recognition using images captured from DVR CCTV cameras.

## System Architecture

- **Backend**: FastAPI with InsightFace Buffalo_l model for face detection and embedding
- **Frontend**: Flutter application for dashboard and user management
- **Database**: PostgreSQL for storing user data, embeddings, and recognition reports

## Features

### 1. User Registration
- Capture 5 images from DVR camera stream
- Face detection and embedding extraction using InsightFace
- Duplicate prevention (name and face)
- Store user data and embeddings in PostgreSQL

### 2. User Management
- View all registered users
- Search users by name
- User profile details

### 3. Face Recognition
- Process video footage from DVR cameras
- Match faces against registered users
- Generate detailed recognition reports
- Filter reports by name, camera, and date

## Setup Instructions

### Prerequisites
- Python 3.8+
- PostgreSQL 12+
- Flutter 3.0+
- DVR camera with RTSP/HTTP stream access

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env file with your database credentials
```

5. Set up PostgreSQL database:
```bash
# Create database and run setup script
psql -U postgres -c "CREATE DATABASE face_recognition;"
psql -U postgres -d face_recognition -f ../database/setup.sql
```

6. Run the FastAPI server:
```bash
python main.py
```

The API will be available at `http://localhost:8000`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend/face_recognition_app
```

2. Install Flutter dependencies:
```bash
flutter pub get
```

3. Run the Flutter application:
```bash
flutter run
```

## API Endpoints

### User Management
- `POST /users/register` - Register a new user
- `GET /users/` - Get all users
- `GET /users/search` - Search users by name

### Face Recognition
- `POST /recognition/recognize` - Perform face recognition
- `GET /recognition/reports` - Get recognition reports with filters

## Database Schema

### Users Table
```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) UNIQUE NOT NULL,
    images TEXT[] NOT NULL,
    embeddings JSONB NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Recognition Reports Table
```sql
CREATE TABLE recognition_reports (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    name VARCHAR(255) NOT NULL,
    camera_id VARCHAR(255) NOT NULL,
    date VARCHAR(10) NOT NULL,
    time VARCHAR(8) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## Configuration

### Environment Variables (.env)
```
DATABASE_URL=postgresql://username:password@localhost:5432/face_recognition
SECRET_KEY=your-secret-key-here
DEBUG=True
```

### Flutter API Configuration
Update the base URL in `lib/services/api_service.dart`:
```dart
static const String baseUrl = 'http://your-backend-url:8000';
```

## Usage

### Registering a User
1. Open the Flutter app
2. Navigate to "Register User"
3. Enter user name and DVR camera stream URL
4. Click "Register User"
5. System will automatically capture 5 images and process face embeddings

### Performing Face Recognition
1. Navigate to "Recognition Reports"
2. Fill in the "Perform Recognition" section:
   - User Name: Name of registered user to search for
   - Camera ID: ID of the camera to analyze
   - Date: Date to analyze (YYYY-MM-DD format)
3. Click "Start Recognition"
4. View results in the reports section

### Viewing Reports
1. Navigate to "Recognition Reports"
2. Use filters to search by name, camera ID, or date
3. View all recognition matches with timestamps

## Security Considerations

- Store images and embeddings securely
- Implement authentication for production use
- Never expose sensitive information in error messages
- Use HTTPS in production
- Regular database backups

## Technology Stack

- **Backend**: Python, FastAPI, InsightFace, OpenCV, SQLAlchemy
- **Frontend**: Flutter, Dart
- **Database**: PostgreSQL
- **AI/ML**: InsightFace Buffalo_l model

## Deployment

### Backend Deployment
- Deploy on a Linux server with GPU support for faster inference
- Use a reverse proxy (nginx) for production
- Configure SSL/TLS certificates

### Frontend Deployment
- Build Flutter web app: `flutter build web`
- Deploy to web server or use Flutter mobile app

### Database Deployment
- Use managed PostgreSQL service or self-hosted with regular backups
- Configure connection pooling for high traffic

## Troubleshooting

### Common Issues

1. **Camera Connection Issues**
   - Verify RTSP/HTTP stream URL is accessible
   - Check network connectivity to DVR camera
   - Ensure proper authentication if required

2. **Face Detection Issues**
   - Ensure adequate lighting in camera feed
   - Check if faces are clearly visible
   - Verify InsightFace model is properly loaded

3. **Database Connection Issues**
   - Verify PostgreSQL is running
   - Check database credentials in .env file
   - Ensure database and tables are created

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is licensed under the MIT License.