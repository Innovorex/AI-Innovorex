import 'dart:convert';
import 'dart:typed_data';
import 'dart:io';
import 'package:flutter/material.dart'; // Import for ChangeNotifier
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';
import '../models/user.dart';
import '../models/attendance_record.dart';

class ApiService extends ChangeNotifier {
  static const String baseUrl = 'https://facebackend.innovorex.co.in';
  String? _accessToken;

  ApiService({String? accessToken}) : _accessToken = accessToken;
  
  // Method to update the access token
  void updateAccessToken(String? token) {
    _accessToken = token;
    notifyListeners();
  }

  Future<Map<String, String>> _getHeaders() async {
    // Always get the latest token from SharedPreferences
    final prefs = await SharedPreferences.getInstance();
    final token = prefs.getString('access_token');
    final Map<String, String> headers = {'Content-Type': 'application/json'};
    if (token != null) {
      headers['Authorization'] = 'Bearer $token';
    }
    return headers;
  }

  /// Get the list of all users
  Future<List<User>> getUsers() async {
    final headers = await _getHeaders();
    final response = await http.get(Uri.parse('$baseUrl/users/'), headers: headers);
    if (response.statusCode == 200) {
      List<dynamic> data = json.decode(response.body);
      return data.map((json) => User.fromJson(json)).toList();
    } else {
      throw Exception('Failed to load users: ${response.statusCode} ${response.body}');
    }
  }

  /// Search users by name
  Future<List<User>> searchUsers(String name) async {
    final headers = await _getHeaders();
    final response = await http.get(
      Uri.parse('$baseUrl/users/search?name=$name'), headers: headers
    );
    if (response.statusCode == 200) {
      List<dynamic> data = json.decode(response.body);
      return data.map((json) => User.fromJson(json)).toList();
    } else {
      throw Exception('Failed to search users: ${response.statusCode} ${response.body}');
    }
  }

  /// Register a user using a camera path or ID
  Future<Map<String, dynamic>> registerUser(String name, String cameraPath) async {
    final headers = await _getHeaders();
    final response = await http.post(
      Uri.parse('$baseUrl/users/register'),
      headers: headers,
      body: json.encode({
        'name': name,
        'camera_path': cameraPath,
      }),
    );
    if (response.statusCode == 200) {
      return json.decode(response.body);
    } else {
      throw Exception(json.decode(response.body)['detail'] ?? 'Registration failed: ${response.statusCode} ${response.body}');
    }
  }

  /// Register a user using an uploaded image (if you support that endpoint)
  Future<Map<String, dynamic>> registerUserWithImage(String name, Uint8List imageBytes) async {
    final headers = await _getHeaders();
    var request = http.MultipartRequest('POST', Uri.parse('$baseUrl/users/register_image'));
    request.headers.addAll(headers); // Add headers to multipart request
    request.fields['name'] = name;
    request.files.add(http.MultipartFile.fromBytes('image', imageBytes, filename: 'image.jpg'));
    var response = await request.send();
    if (response.statusCode == 200) {
      return json.decode(await response.stream.bytesToString());
    } else {
      throw Exception(json.decode(await response.stream.bytesToString())['detail'] ?? 'Image registration failed: ${response.statusCode} ${await response.stream.bytesToString()}');
    }
  }

  /// Get available cameras (API call version)
  Future<Map<String, String>> getAvailableCameras() async {
    final headers = await _getHeaders();
    final response = await http.get(Uri.parse('$baseUrl/cameras/available'), headers: headers);
    if (response.statusCode == 200) {
      Map<String, dynamic> data = json.decode(response.body);
      // Convert dynamic values to String if needed
      return data.map((key, value) => MapEntry(key, value.toString()));
    } else {
      throw Exception('Failed to load cameras: ${response.statusCode} ${response.body}');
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
  Future<Map<String, dynamic>> recognizeFaces( // Removed static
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
  Future<List<RecognitionReport>> getRecognitionReports({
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
    final headers = await _getHeaders();
    final response = await http.get(
      Uri.parse('$baseUrl/recognition/reports$queryParams'), headers: headers
    );
    if (response.statusCode == 200) {
      List<dynamic> data = json.decode(response.body);
      return data.map((json) => RecognitionReport.fromJson(json)).toList();
    } else {
      throw Exception('Failed to load recognition reports: ${response.statusCode} ${response.body}');
    }
  }

  /// Placeholder for face recognition login
  /// Assumes a backend endpoint '/users/login_face' that accepts username and image bytes.
  Future<bool> loginWithFace(String username, Uint8List imageBytes) async {
    // TODO: Implement actual API call to your backend for face recognition login.
    // This is a placeholder.
    print('Attempting face recognition login for user: $username');
    
    final headers = await _getHeaders();
    var request = http.MultipartRequest('POST', Uri.parse('$baseUrl/users/login_face'));
    request.headers.addAll(headers);
    request.fields['username'] = username;
    request.files.add(http.MultipartFile.fromBytes('image', imageBytes, filename: 'face_login.jpg'));

    try {
      var response = await request.send();
      if (response.statusCode == 200) {
        // Assuming a successful response means login is successful
        print('Face recognition login successful.');
        return true;
      } else {
        // Handle potential errors from the backend
        final responseBody = await response.stream.bytesToString();
        print('Face recognition login failed: ${response.statusCode} - $responseBody');
        return false;
      }
    } catch (e) {
      print('Error during face recognition login API call: $e');
      return false;
    }
  }

  // AUTHENTICATION METHODS
  
  /// Login with username/email and password
  Future<Map<String, dynamic>> login(String usernameOrEmail, String password) async {
    // Send as form data for OAuth2PasswordRequestForm
    final response = await http.post(
      Uri.parse('$baseUrl/users/app_login'),
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
        'Accept': 'application/json',
      },
      body: {
        'username': usernameOrEmail,
        'password': password,
      },
    );
    
    if (response.statusCode == 200) {
      final responseData = json.decode(response.body);
      
      // Store authentication tokens
      final prefs = await SharedPreferences.getInstance();
      await prefs.setString('access_token', responseData['access_token']);
      await prefs.setString('token_type', responseData['token_type']);
      await prefs.setString('user_role', responseData['role']);
      await prefs.setInt('user_id', responseData['user_id']);
      await prefs.setString('username', responseData['username']);
      
      // Update the access token in the service
      updateAccessToken(responseData['access_token']);
      
      return responseData;
    } else {
      final errorData = json.decode(response.body);
      throw Exception(errorData['detail'] ?? 'Login failed');
    }
  }

  /// Logout user
  Future<void> logout() async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove('access_token');
    await prefs.remove('token_type');
    await prefs.remove('user_role');
    await prefs.remove('user_id');
    await prefs.remove('username');
    
    updateAccessToken(null);
  }

  // ATTENDANCE METHODS

  /// Log attendance with captured image
  Future<Map<String, dynamic>> logAttendance(File imageFile) async {
    final headers = await _getHeaders();
    var request = http.MultipartRequest('POST', Uri.parse('$baseUrl/attendance/recognize/'));
    request.headers.addAll(headers);
    request.files.add(await http.MultipartFile.fromPath('file', imageFile.path));

    var response = await request.send();
    final responseBody = await response.stream.bytesToString();
    
    if (response.statusCode == 200) {
      return json.decode(responseBody);
    } else {
      final errorData = json.decode(responseBody);
      throw Exception(errorData['detail'] ?? 'Attendance logging failed');
    }
  }

  /// Log attendance with captured image bytes
  Future<Map<String, dynamic>> logAttendanceWithBytes(Uint8List imageBytes) async {
    final headers = await _getHeaders();
    var request = http.MultipartRequest('POST', Uri.parse('$baseUrl/attendance/recognize/'));
    request.headers.addAll(headers);
    request.files.add(http.MultipartFile.fromBytes('file', imageBytes, filename: 'image.jpg'));

    var response = await request.send();
    final responseBody = await response.stream.bytesToString();
    
    if (response.statusCode == 200) {
      return json.decode(responseBody);
    } else {
      final errorData = json.decode(responseBody);
      throw Exception(errorData['detail'] ?? 'Attendance logging failed');
    }
  }

  /// Get attendance report
  Future<List<dynamic>> getAttendanceReport({
    DateTime? date,
    String? username,
  }) async {
    String queryParams = '';
    List<String> params = [];
    
    if (date != null) {
      params.add('date=${date.toIso8601String().split('T')[0]}');
    }
    if (username != null && username.isNotEmpty) {
      params.add('username=$username');
    }
    
    if (params.isNotEmpty) {
      queryParams = '?${params.join('&')}';
    }

    final headers = await _getHeaders();
    final response = await http.get(
      Uri.parse('$baseUrl/attendance/reports/$queryParams'),
      headers: headers,
    );

    if (response.statusCode == 200) {
      return json.decode(response.body);
    } else {
      throw Exception('Failed to load attendance report');
    }
  }

  /// Get attendance summary
  Future<Map<String, dynamic>> getAttendanceSummary({
    DateTime? date,
  }) async {
    String queryParams = '';
    if (date != null) {
      queryParams = '?date=${date.toIso8601String().split('T')[0]}';
    }

    final headers = await _getHeaders();
    final response = await http.get(
      Uri.parse('$baseUrl/attendance/summary/$queryParams'),
      headers: headers,
    );

    if (response.statusCode == 200) {
      return json.decode(response.body);
    } else {
      throw Exception('Failed to load attendance summary: ${response.statusCode} ${response.body}');
    }
  }

  /// Get user attendance history
  Future<List<dynamic>> getUserAttendanceHistory(int userId, {int days = 30}) async {
    final headers = await _getHeaders();
    final response = await http.get(
      Uri.parse('$baseUrl/attendance/users/$userId/history/?days=$days'),
      headers: headers,
    );

    if (response.statusCode == 200) {
      return json.decode(response.body);
    } else {
      throw Exception('Failed to load user attendance history');
    }
  }

  // HR-ONLY METHODS

  /// Edit attendance status and remarks (HR only)
  Future<Map<String, dynamic>> editAttendanceStatus(
    int attendanceId,
    String status,
    String? remarks,
  ) async {
    final headers = await _getHeaders();
    final response = await http.put(
      Uri.parse('$baseUrl/attendance/edit/$attendanceId'),
      headers: headers,
      body: json.encode({
        'status': status,
        'remarks': remarks,
      }),
    );

    if (response.statusCode == 200) {
      return json.decode(response.body);
    } else {
      final errorData = json.decode(response.body);
      throw Exception(errorData['detail'] ?? 'Failed to edit attendance status');
    }
  }

  /// Update remark for late attendance (HR only)
  Future<Map<String, dynamic>> updateLateRemark(
    int attendanceId,
    String remarks,
  ) async {
    final headers = await _getHeaders();
    final response = await http.put(
      Uri.parse('$baseUrl/attendance/edit/late-remark/$attendanceId'),
      headers: headers,
      body: json.encode({
        'status': 'late', // Required field but not used for this endpoint
        'remarks': remarks,
      }),
    );

    if (response.statusCode == 200) {
      return json.decode(response.body);
    } else {
      final errorData = json.decode(response.body);
      throw Exception(errorData['detail'] ?? 'Failed to update late remark');
    }
  }

  /// Create absent attendance records for HR to edit (HR only)
  Future<Map<String, dynamic>> bulkUpdateAbsent(DateTime date) async {
    final headers = await _getHeaders();
    final response = await http.post(
      Uri.parse('$baseUrl/attendance/bulk-update-absent?date=${date.toIso8601String().split('T')[0]}'),
      headers: headers,
    );

    if (response.statusCode == 200) {
      return json.decode(response.body);
    } else {
      final errorData = json.decode(response.body);
      throw Exception(errorData['detail'] ?? 'Failed to bulk update absent records');
    }
  }

  /// Get current user role for permission checks
  Future<String> getCurrentUserRole() async {
    // This would typically come from a user profile endpoint
    // For now, return from stored token/preferences
    final prefs = await SharedPreferences.getInstance();
    return prefs.getString('user_role') ?? 'admin';
  }

  /// Check if current user is HR
  Future<bool> isCurrentUserHR() async {
    final role = await getCurrentUserRole();
    return role.toLowerCase() == 'hr';
  }

  /// Check if current user is Employee
  Future<bool> isCurrentUserEmployee() async {
    final role = await getCurrentUserRole();
    return role.toLowerCase() == 'employee';
  }

  // EMPLOYEE-ONLY METHODS

  /// Get employee's own attendance reports for a specific month/year
  Future<List<dynamic>> getEmployeeAttendanceReports({
    int? month,
    int? year,
  }) async {
    String queryParams = '';
    List<String> params = [];
    
    if (month != null) {
      params.add('month=$month');
    }
    if (year != null) {
      params.add('year=$year');
    }
    
    if (params.isNotEmpty) {
      queryParams = '?${params.join('&')}';
    }

    final headers = await _getHeaders();
    final response = await http.get(
      Uri.parse('$baseUrl/attendance/employee/my-reports/$queryParams'),
      headers: headers,
    );

    if (response.statusCode == 200) {
      return json.decode(response.body);
    } else {
      throw Exception('Failed to load employee attendance reports');
    }
  }

  /// Get employee's monthly attendance summary
  Future<Map<String, dynamic>> getEmployeeAttendanceSummary({
    int? month,
    int? year,
  }) async {
    String queryParams = '';
    List<String> params = [];
    
    if (month != null) {
      params.add('month=$month');
    }
    if (year != null) {
      params.add('year=$year');
    }
    
    if (params.isNotEmpty) {
      queryParams = '?${params.join('&')}';
    }

    final headers = await _getHeaders();
    final response = await http.get(
      Uri.parse('$baseUrl/attendance/employee/my-summary/$queryParams'),
      headers: headers,
    );

    if (response.statusCode == 200) {
      return json.decode(response.body);
    } else {
      throw Exception('Failed to load employee attendance summary');
    }
  }
}
