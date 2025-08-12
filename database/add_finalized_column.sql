-- Migration to add is_finalized column for 12:00 PM cutoff functionality
-- Run this script to add attendance finalization support

-- Add is_finalized column to attendance_records table
ALTER TABLE attendance_records 
ADD COLUMN IF NOT EXISTS is_finalized BOOLEAN DEFAULT FALSE NOT NULL;

-- Create index for better query performance
CREATE INDEX IF NOT EXISTS idx_attendance_records_is_finalized ON attendance_records(is_finalized);
CREATE INDEX IF NOT EXISTS idx_attendance_records_date ON attendance_records(DATE(timestamp));

-- Add comments
COMMENT ON COLUMN attendance_records.is_finalized IS 'True if record is finalized after 12:00 PM cutoff and cannot be edited';

-- Update existing records to be editable (not finalized) by default
UPDATE attendance_records 
SET is_finalized = FALSE 
WHERE is_finalized IS NULL;

COMMIT;