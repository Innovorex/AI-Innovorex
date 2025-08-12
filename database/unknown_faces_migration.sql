-- Migration to add unknown_faces table for face detection system
-- Run this script to add unknown face detection capabilities

CREATE TABLE IF NOT EXISTS unknown_faces (
    id SERIAL PRIMARY KEY,
    image_path VARCHAR NOT NULL,
    embedding JSON NOT NULL,
    camera_id VARCHAR NOT NULL,
    detected_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR DEFAULT 'unidentified' NOT NULL,
    confidence_score VARCHAR,
    frame_number INTEGER,
    notes TEXT
);

-- Add indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_unknown_faces_detected_time ON unknown_faces(detected_time);
CREATE INDEX IF NOT EXISTS idx_unknown_faces_status ON unknown_faces(status);
CREATE INDEX IF NOT EXISTS idx_unknown_faces_camera_id ON unknown_faces(camera_id);

-- Add comments
COMMENT ON TABLE unknown_faces IS 'Stores information about unknown faces detected during attendance checks';
COMMENT ON COLUMN unknown_faces.image_path IS 'Path to the saved image file of the unknown face';
COMMENT ON COLUMN unknown_faces.embedding IS 'Face embedding vector in JSON format';
COMMENT ON COLUMN unknown_faces.camera_id IS 'Identifier of the camera/source where face was detected';
COMMENT ON COLUMN unknown_faces.detected_time IS 'Timestamp when the face was detected';
COMMENT ON COLUMN unknown_faces.status IS 'Status: unidentified, reviewed, identified';
COMMENT ON COLUMN unknown_faces.confidence_score IS 'Maximum confidence score against known faces';
COMMENT ON COLUMN unknown_faces.frame_number IS 'Frame number if applicable';
COMMENT ON COLUMN unknown_faces.notes IS 'Additional notes or remarks';