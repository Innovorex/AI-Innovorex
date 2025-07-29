import 'dart:convert';
import 'dart:typed_data';
import 'package:http/http.dart' as http;
import '../models/user.dart';
// import '../models/re.dart'; // Ensure this exists

class ApiService {
  static const String baseUrl = 'https://facebackend.innovorex.co.in';

  /// Get the list of all users
  static Future<List<User>> getUsers() async {
    final response = await http.get(Uri.parse('$baseUrl/users/'));
    if (response.statusCode == 200) {
      List<dynamic> data = json.decode(response.body);
      return data.map((json) => User.fromJson(json)).toList();
    } else {
      throw Exception('Failed to load users');
    }
  }

  /// Search users by name
  static Future<List<User>> searchUsers(String name) async {
    final response = await http.get(
      Uri.parse('$baseUrl/users/search?name=$name'),
    );
    if (response.statusCode == 200) {
      List<dynamic> data = json.decode(response.body);
      return data.map((json) => User.fromJson(json)).toList();
    } else {
      throw Exception('Failed to search users');
    }
  }

  /// Register a user using a camera path or ID
  static Future<Map<String, dynamic>> registerUser(String name, String cameraPath) async {
    final response = await http.post(
      Uri.parse('$baseUrl/users/register'),
      headers: {'Content-Type': 'application/json'},
      body: json.encode({
        'name': name,
        'camera_path': cameraPath,
      }),
    );
    if (response.statusCode == 200) {
      return json.decode(response.body);
    } else {
      throw Exception(json.decode(response.body)['detail'] ?? 'Registration failed');
    }
  }

  /// Register a user using an uploaded image (if you support that endpoint)
  static Future<Map<String, dynamic>> registerUserWithImage(String name, Uint8List imageBytes) async {
    var request = http.MultipartRequest('POST', Uri.parse('$baseUrl/users/register_image'));
    request.fields['name'] = name;
    request.files.add(http.MultipartFile.fromBytes('image', imageBytes, filename: 'image.jpg'));
    var response = await request.send();
    if (response.statusCode == 200) {
      return json.decode(await response.stream.bytesToString());
    } else {
      throw Exception(json.decode(await response.stream.bytesToString())['detail'] ?? 'Image registration failed');
    }
  }

  /// Get available cameras (API call version)
  static Future<Map<String, String>> getAvailableCameras() async {
    final response = await http.get(Uri.parse('$baseUrl/cameras/available'));
    if (response.statusCode == 200) {
      Map<String, dynamic> data = json.decode(response.body);
      // Convert dynamic values to String if needed
      return data.map((key, value) => MapEntry(key, value.toString()));
    } else {
      throw Exception('Failed to load cameras');
    }
  }

  // /// (Optional) For development without API, you can use this mock:
  // static Future<Map<String, String>> getAvailableCameras() async {
  //   await Future.delayed(Duration(milliseconds: 300));
  //   return {
  //     'webcam': 'Webcam',
  //     'cam1': 'CCTV Camera 1',
  //     'cam2': 'CCTV Camera 2',
  //   };
  // }

  /// Recognize faces from camera/video for a specific user on a specific date
  static Future<Map<String, dynamic>> recognizeFaces(
    String cameraId,
    String date,
    String userName, {
    String? startTime,
    String? endTime,
  }) async {
    Map<String, dynamic> requestBody = {
      'camera_id': cameraId,
      'date': date,
    };

    if (userName.isNotEmpty) {
      requestBody['user_name'] = userName;
    }
    
    if (startTime != null && startTime.isNotEmpty) {
      requestBody['start_time'] = startTime;
      if (endTime == null || endTime.isEmpty) {
        final now = DateTime.now();
        requestBody['end_time'] = "${now.hour.toString().padLeft(2, '0')}:${now.minute.toString().padLeft(2, '0')}:${now.second.toString().padLeft(2, '0')}";
      }
    }
    if (endTime != null && endTime.isNotEmpty) {
      requestBody['end_time'] = endTime;
    }
    
    final response = await http.post(
      Uri.parse('$baseUrl/recognition/recognize'),
      headers: {'Content-Type': 'application/json'},
      body: json.encode(requestBody),
    );
    if (response.statusCode == 200) {
      return json.decode(response.body);
    } else {
      throw Exception(json.decode(response.body)['detail'] ?? 'Recognition failed');
    }
  }

  /// Get recognition reports with filters
  static Future<List<RecognitionReport>> getRecognitionReports({
    String? name,
    String? cameraId,
    String? date,
    String? startTime,
    String? endTime,
  }) async {
    String queryParams = '';
    List<String> params = [];
    if (name != null && name.isNotEmpty) {
      params.add('name=$name');
    }
    if (cameraId != null && cameraId.isNotEmpty) {
      params.add('camera_id=$cameraId');
    }
    if (date != null && date.isNotEmpty) {
      params.add('date=$date');
    }
    if (startTime != null && startTime.isNotEmpty) {
      params.add('start_time=$startTime');
    }
    if (endTime != null && endTime.isNotEmpty) {
      params.add('end_time=$endTime');
    }
    if (params.isNotEmpty) {
      queryParams = '?${params.join('&')}';
    }
    final response = await http.get(
      Uri.parse('$baseUrl/recognition/reports$queryParams'),
    );
    if (response.statusCode == 200) {
      List<dynamic> data = json.decode(response.body);
      return data.map((json) => RecognitionReport.fromJson(json)).toList();
    } else {
      throw Exception('Failed to load recognition reports');
    }
  }
}
