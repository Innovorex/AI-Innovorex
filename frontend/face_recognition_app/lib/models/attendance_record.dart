class AttendanceRecord {
  final int? attendanceId;
  final String username;
  final int? userId;
  final String date;
  final String status;
  final String? remarks;
  final String? timestamp;
  final bool canEdit;

  AttendanceRecord({
    this.attendanceId,
    required this.username,
    this.userId,
    required this.date,
    required this.status,
    this.remarks,
    this.timestamp,
    this.canEdit = false,
  });

  factory AttendanceRecord.fromJson(Map<String, dynamic> json) {
    return AttendanceRecord(
      attendanceId: json['attendance_id'],
      username: json['username'] ?? '',
      userId: json['user_id'],
      date: json['date'] ?? '',
      status: json['status'] ?? '',
      remarks: json['remarks'],
      timestamp: json['timestamp'],
      canEdit: json['can_edit'] ?? false,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'attendance_id': attendanceId,
      'username': username,
      'user_id': userId,
      'date': date,
      'status': status,
      'remarks': remarks,
      'timestamp': timestamp,
      'can_edit': canEdit,
    };
  }

  // Helper methods
  bool get isLate => status.toLowerCase() == 'late';
  bool get isAbsent => status.toLowerCase() == 'absent';
  bool get isPresent => status.toLowerCase() == 'present';
  bool get isWorkFromHome => status.toLowerCase() == 'work_from_home';
  bool get isOnLeave => status.toLowerCase() == 'leave';
  
  String get displayStatus {
    switch (status.toLowerCase()) {
      case 'present':
        return 'Present';
      case 'late':
        return 'Late';
      case 'absent':
        return 'Absent';
      case 'work_from_home':
        return 'Work From Home';
      case 'leave':
        return 'Leave';
      default:
        return status;
    }
  }
}