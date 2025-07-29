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
      images: List<String>.from(json['images']),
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
