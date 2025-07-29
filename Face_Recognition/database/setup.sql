-- Face Recognition System Database Setup

-- Create database (run this as postgres superuser)
-- CREATE DATABASE face_recognition;
-- GRANT ALL PRIVILEGES ON DATABASE face_recognition TO your_username;

-- Connect to face_recognition database and run the following:

-- Create users table
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) UNIQUE NOT NULL,
    images JSONB NOT NULL,
    embeddings JSONB NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create recognition_reports table
CREATE TABLE IF NOT EXISTS recognition_reports (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    name VARCHAR(255) NOT NULL,
    camera_id VARCHAR(255) NOT NULL,
    date VARCHAR(10) NOT NULL,
    time VARCHAR(8) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_users_name ON users(name);
CREATE INDEX IF NOT EXISTS idx_recognition_reports_name ON recognition_reports(name);
CREATE INDEX IF NOT EXISTS idx_recognition_reports_camera_id ON recognition_reports(camera_id);
CREATE INDEX IF NOT EXISTS idx_recognition_reports_date ON recognition_reports(date);
CREATE INDEX IF NOT EXISTS idx_recognition_reports_user_id ON recognition_reports(user_id);
