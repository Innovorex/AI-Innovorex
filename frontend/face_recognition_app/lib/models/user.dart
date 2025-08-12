class User {
  final int id;
  final String name;
  final List<String> images;

  User({
    required this.id,
    required this.name,
    required this.images,
  });

  factory User.fromJson(Map<String, dynamic> json) {
    return User(
      id: json['id'],
      name: json['name'],
      images: (json['images'] as List?)?.map((x) => x.toString()).toList() ?? [],
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'name': name,
      'images': images,
    };
  }
}

class AppUser {
  final int id;
  final String username;
  final String email;
  final String role;

  AppUser({
    required this.id,
    required this.username,
    required this.email,
    required this.role,
  });

  factory AppUser.fromJson(Map<String, dynamic> json) {
    return AppUser(
      id: json['id'],
      username: json['username'],
      email: json['email'],
      role: json['role'],
    );
  }
}

class RecognitionReport {
  final String name;
  final String cameraId;
  final String date;
  final String time;
  final String createdAt;

  RecognitionReport({
    required this.name,
    required this.cameraId,
    required this.date,
    required this.time,
    required this.createdAt,
  });

  factory RecognitionReport.fromJson(Map<String, dynamic> json) {
    return RecognitionReport(
      name: json['name'] ?? '',
      cameraId: json['camera_id'] ?? '',
      date: json['date'] ?? '',
      time: json['time'] ?? '',
      createdAt: json['created_at'] ?? '',
    );
  }
}

class AttendanceReport {
  final String username;
  final int userId;
  final String date;
  final String status;
  final DateTime? timestamp;

  AttendanceReport({
    required this.username,
    required this.userId,
    required this.date,
    required this.status,
    this.timestamp,
  });

  factory AttendanceReport.fromJson(Map<String, dynamic> json) {
    return AttendanceReport(
      username: json['username'],
      userId: json['user_id'],
      date: json['date'],
      status: json['status'],
      timestamp: json['timestamp'] != null ? DateTime.parse(json['timestamp']) : null,
    );
  }
}
