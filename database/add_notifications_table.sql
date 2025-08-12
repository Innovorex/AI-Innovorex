-- Add notifications table for real-time alerts
CREATE TABLE IF NOT EXISTS notifications (
    id SERIAL PRIMARY KEY,
    type VARCHAR NOT NULL,  -- 'unknown_face', 'security_alert', etc.
    title VARCHAR NOT NULL,
    message TEXT NOT NULL,
    
    -- Notification payload
    alert_id VARCHAR NOT NULL UNIQUE,  -- UUID for tracking
    image_path VARCHAR,
    camera_id VARCHAR NOT NULL,
    
    -- Unknown face reference
    unknown_face_id INTEGER REFERENCES unknown_faces(id),
    
    -- Status tracking
    is_read BOOLEAN DEFAULT FALSE NOT NULL,
    read_at TIMESTAMP,
    read_by INTEGER REFERENCES app_users(id),
    
    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP  -- Optional expiration
);

-- Create indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_notifications_type ON notifications(type);
CREATE INDEX IF NOT EXISTS idx_notifications_is_read ON notifications(is_read);
CREATE INDEX IF NOT EXISTS idx_notifications_camera_id ON notifications(camera_id);
CREATE INDEX IF NOT EXISTS idx_notifications_created_at ON notifications(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_notifications_alert_id ON notifications(alert_id);

-- Create index on expires_at for cleanup queries
CREATE INDEX IF NOT EXISTS idx_notifications_expires_at ON notifications(expires_at) WHERE expires_at IS NOT NULL;