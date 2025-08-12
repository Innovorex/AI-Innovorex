import 'dart:io';
import 'dart:async';
import 'package:flutter/material.dart';
import 'package:camera/camera.dart';
import 'package:google_ml_kit/google_ml_kit.dart';
import 'package:permission_handler/permission_handler.dart';
import '../services/api_service.dart';

class ModernAttendanceScreen extends StatefulWidget {
  const ModernAttendanceScreen({Key? key}) : super(key: key);

  @override
  State<ModernAttendanceScreen> createState() => _ModernAttendanceScreenState();
}

class _ModernAttendanceScreenState extends State<ModernAttendanceScreen> {
  CameraController? _controller;
  List<CameraDescription> _cameras = [];
  CameraDescription? _selectedCamera;
  bool _isCameraInitialized = false;
  bool _isProcessing = false;
  bool _isActive = false;
  String? _errorMessage;
  FaceDetector? _faceDetector;
  Timer? _currentTimer;

  // Today's stats
  int _todayPresentCount = 0;
  int _todayFailedCount = 0;
  int _todayTotalAttempts = 0;

  @override
  void initState() {
    super.initState();
    _initializeFaceDetector();
    _fetchCameras();
    _fetchTodayStats();
  }

  void _initializeFaceDetector() {
    _faceDetector = GoogleMlKit.vision.faceDetector(
      FaceDetectorOptions(
        performanceMode: FaceDetectorMode.fast,
        enableContours: true,
        enableClassification: true,
      ),
    );
  }

  Future<void> _fetchTodayStats() async {
    try {
      final apiService = ApiService();
      final attendanceSummary = await apiService.getAttendanceSummary(date: DateTime.now());
      setState(() {
        _todayPresentCount = attendanceSummary['present_count'] ?? 0;
        _todayTotalAttempts = _todayPresentCount + _todayFailedCount;
      });
    } catch (e) {
      // Keep defaults at 0
    }
  }

  Future<void> _fetchCameras() async {
    try {
      var status = await Permission.camera.request();
      if (!status.isGranted) {
        setState(() => _errorMessage = 'Camera permission is required to mark attendance.');
        return;
      }
      _cameras = await availableCameras();
      if (_cameras.isEmpty) {
        setState(() {
          _isCameraInitialized = false;
          _errorMessage = 'No cameras available on this device.';
        });
        return;
      }
      _selectedCamera = _cameras[0];
      await _initCamera(_cameras[0]);
    } catch (e) {
      setState(() => _errorMessage = 'Failed to fetch cameras: $e');
    }
  }

  Future<void> _initCamera([CameraDescription? camera]) async {
    try {
      if (_cameras.isEmpty) {
        _cameras = await availableCameras();
      }
      CameraDescription? cameraToUse = camera ?? _selectedCamera ?? _cameras.first;
      await _controller?.dispose();
      _selectedCamera = cameraToUse;
      _controller = CameraController(
        cameraToUse,
        ResolutionPreset.medium,
        enableAudio: false,
      );
      await _controller!.initialize();
      setState(() {
        _isCameraInitialized = true;
        _errorMessage = null;
      });
    } catch (e) {
      setState(() {
        _isCameraInitialized = false;
        _errorMessage = 'Failed to initialize camera: $e';
      });
    }
  }

  Future<void> _toggleAttendance() async {
    if (_isProcessing) return;
    setState(() {
      _isProcessing = true;
      _isActive = !_isActive;
    });
    try {
      final imageFile = await _controller!.takePicture();
      final imageBytes = await imageFile.readAsBytes();
      await _logAttendanceFromBytes(imageBytes);
    } catch (e) {
      _showSnackBar('Error taking picture: $e', isError: true);
    } finally {
      setState(() {
        _isProcessing = false;
      });
    }
  }

  Future<void> _logAttendanceFromBytes(Uint8List imageBytes) async {
    try {
      final apiService = ApiService();
      final result = await apiService.logAttendanceWithBytes(imageBytes);
      if (result['status'] == 'present' && result['message'] != 'Attendance already logged for today.') {
        _todayPresentCount++;
        _todayTotalAttempts++;
      } else if (result['status'] != 'present' && result['status'] != 'already_logged') {
        _todayFailedCount++;
        _todayTotalAttempts++;
      }
      String snackBarMessage = result['message'] ?? 'Processed';
      bool isSuccess = result['status'] == 'present' || result['status'] == 'already_logged';
      _showSnackBar(snackBarMessage, isError: !isSuccess);
      _fetchTodayStats();
    } catch (e) {
      _showSnackBar('Attendance logging failed: $e', isError: true);
    }
  }

  void _showSnackBar(String message, {bool isError = false}) {
    if (!mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(message),
        backgroundColor: isError ? Colors.red : Colors.green,
      ),
    );
  }

  @override
  void dispose() {
    _controller?.dispose();
    _faceDetector?.close();
    _currentTimer?.cancel();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Row(
      children: [
        // Sidebar (optional)
        _buildSidebar(),
        // Main content
        Expanded(
          child: Padding(
            padding: const EdgeInsets.all(24.0),
            child: Column(
              children: [
                _buildHeader(),
                const SizedBox(height: 24),
                Expanded(
                  child: Row(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      // Main camera and stats column
                      Expanded(
                        flex: 2,
                        child: ListView(
                          children: [
                            _buildCameraSection(),
                            const SizedBox(height: 24),
                          ],
                        ),
                      ),
                      const SizedBox(width: 24),
                      // Right stats only
                      SizedBox(
                        width: 320,
                        child: Column(
                          children: [
                            _buildTodayStats(),
                          ],
                        ),
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),
        ),
      ],
    );
  }

  Widget _buildSidebar() {
    return Container(
      width: 230,
      color: const Color(0xFFF8FAFC),
      child: Column(
        children: [
          const SizedBox(height: 32),
          const CircleAvatar(radius: 28, child: Icon(Icons.verified_user, size: 34)),
          const SizedBox(height: 8),
          const Text('FaceGuard Pro', style: TextStyle(fontWeight: FontWeight.bold, fontSize: 18)),
          const Text('Recognition System', style: TextStyle(fontSize: 13, color: Colors.grey)),
          const SizedBox(height: 36),
          _sidebarItem(Icons.dashboard, 'Dashboard'),
          _sidebarItem(Icons.person_add_alt, 'Register User'),
          _sidebarItem(Icons.people, 'All Users'),
          _sidebarItem(Icons.insert_chart, 'Recognition Reports'),
          _sidebarItem(Icons.check_circle, 'Mark Attendance', selected: true),
          _sidebarItem(Icons.bar_chart, 'Attendance Reports'),
          _sidebarItem(Icons.settings, 'Settings'),
          const Spacer(),
          const Divider(),
          ListTile(
            leading: const CircleAvatar(child: Text('HR', style: TextStyle(fontWeight: FontWeight.bold))),
            title: const Text('HR Manager', style: TextStyle(fontSize: 15)),
            subtitle: const Text('Human Resources', style: TextStyle(fontSize: 11)),
          ),
          const Padding(
            padding: EdgeInsets.only(bottom: 24, top: 8),
            child: ListTile(
              leading: Icon(Icons.logout, color: Colors.red),
              title: Text('Sign Out', style: TextStyle(color: Colors.red)),
            ),
          ),
        ],
      ),
    );
  }

  Widget _sidebarItem(IconData icon, String title, {bool selected = false}) {
    return ListTile(
      leading: Icon(icon, color: selected ? Colors.blue : Colors.black45),
      title: Text(
        title,
        style: TextStyle(
          color: selected ? Colors.blue : Colors.black87,
          fontWeight: selected ? FontWeight.bold : FontWeight.normal,
        ),
      ),
      tileColor: selected ? Colors.blue.withOpacity(0.12) : null,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(8)),
      contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 2),
    );
  }

  Widget _buildHeader() {
    return Row(
      children: [
        const Icon(Icons.schedule, color: Color(0xFFF59E0B)),
        const SizedBox(width: 8),
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Text(
                'Mark Attendance',
                style: TextStyle(
                  fontSize: 24,
                  fontWeight: FontWeight.bold,
                  color: Color(0xFF1E293B),
                ),
              ),
              Text(
                '${DateTime.now().toString().split(' ')[0]} • ${TimeOfDay.now().format(context)}',
                style: const TextStyle(
                  fontSize: 14,
                  color: Color(0xFF64748B),
                ),
              ),
            ],
          ),
        ),
        Container(
          padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 8),
          decoration: BoxDecoration(
            color: const Color(0xFF10B981).withOpacity(0.1),
            borderRadius: BorderRadius.circular(20),
            border: Border.all(color: const Color(0xFF10B981)),
          ),
          child: const Row(
            children: [
              Icon(Icons.circle, color: Color(0xFF10B981), size: 10),
              SizedBox(width: 6),
              Text('System Active', style: TextStyle(color: Color(0xFF10B981))),
            ],
          ),
        ),
      ],
    );
  }

  Widget _buildCameraSection() {
    return Container(
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(16),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withOpacity(0.03),
            blurRadius: 8,
            offset: const Offset(0, 3),
          ),
        ],
      ),
      child: Padding(
        padding: const EdgeInsets.all(22),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Row(
              children: [
                Icon(Icons.camera_alt, color: Color(0xFF6366F1), size: 20),
                SizedBox(width: 8),
                Text(
                  'Live Camera Feed',
                  style: TextStyle(
                    fontSize: 18,
                    fontWeight: FontWeight.bold,
                    color: Color(0xFF1E293B),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 4),
            const Text(
              'Face recognition is running automatically',
              style: TextStyle(
                fontSize: 14,
                color: Color(0xFF64748B),
              ),
            ),
            const SizedBox(height: 16),
            ClipRRect(
              borderRadius: BorderRadius.circular(12),
              child: Container(
                width: double.infinity,
                height: 240,
                color: Colors.grey[200],
                child: _isCameraInitialized && _controller != null
                  ? CameraPreview(_controller!)
                  : Center(
                      child: _errorMessage != null
                          ? Text(_errorMessage!, style: const TextStyle(color: Colors.red))
                          : const CircularProgressIndicator(),
                    ),
              ),
            ),
            const SizedBox(height: 12),
            Row(
              mainAxisAlignment: MainAxisAlignment.end,
              children: [
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 6),
                  decoration: BoxDecoration(
                    color: Colors.grey[200],
                    borderRadius: BorderRadius.circular(18),
                  ),
                  child: Text(
                    _isActive ? 'LIVE' : 'STOPPED',
                    style: TextStyle(
                      color: _isActive ? Colors.green : Colors.grey[600],
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 12),
            SizedBox(
              width: double.infinity,
              child: ElevatedButton.icon(
                onPressed: _isProcessing ? null : _toggleAttendance,
                icon: Icon(_isActive ? Icons.stop : Icons.play_arrow),
                label: Text(_isActive ? 'Stop Attendance' : 'Start Attendance'),
                style: ElevatedButton.styleFrom(
                  backgroundColor: _isActive ? Colors.red : const Color(0xFF10B981),
                  foregroundColor: Colors.white,
                  padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 14),
                  shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(8)),
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildTodayStats() {
    return Container(
      padding: const EdgeInsets.all(24),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(16),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withOpacity(0.05),
            blurRadius: 10,
            offset: const Offset(0, 4),
          ),
        ],
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              const Icon(Icons.calendar_today, color: Color(0xFF6366F1), size: 20),
              const SizedBox(width: 8),
              const Text(
                'Today\'s Summary',
                style: TextStyle(
                  fontSize: 18,
                  fontWeight: FontWeight.bold,
                  color: Color(0xFF1E293B),
                ),
              ),
              const Spacer(),
              IconButton(
                icon: const Icon(Icons.refresh, size: 18),
                onPressed: _fetchTodayStats,
                tooltip: 'Refresh Stats',
              ),
            ],
          ),
          const SizedBox(height: 20),
          Row(
            children: [
              Expanded(
                child: _buildStatItem('$_todayPresentCount', 'Present', const Color(0xFF10B981)),
              ),
              const SizedBox(width: 16),
              Expanded(
                child: _buildStatItem('$_todayFailedCount', 'Failed', Colors.red),
              ),
            ],
          ),
          const SizedBox(height: 16),
          _buildStatItem('$_todayTotalAttempts', 'Total Attempts', const Color(0xFFF59E0B)),
        ],
      ),
    );
  }

  Widget _buildStatItem(String value, String label, Color color) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: color.withOpacity(0.08),
        borderRadius: BorderRadius.circular(8),
      ),
      child: Column(
        children: [
          Text(
            value,
            style: TextStyle(
              fontSize: 24,
              fontWeight: FontWeight.bold,
              color: color,
            ),
          ),
          const SizedBox(height: 4),
          Text(
            label,
            style: TextStyle(
              fontSize: 12,
              color: color,
              fontWeight: FontWeight.w600,
            ),
          ),
        ],
      ),
    );
  }
}

enum AttendanceStatus { success, failed }

class AttendanceRecord {
  final String id;
  final String userId;
  final String userName;
  final DateTime time;
  final AttendanceStatus status;
  final double confidence;

  AttendanceRecord({
    required this.id,
    required this.userId,
    required this.userName,
    required this.time,
    required this.status,
    required this.confidence,
  });
}
