import 'dart:io';
import 'dart:async';
import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:camera/camera.dart';
import 'package:google_ml_kit/google_ml_kit.dart';
import 'package:provider/provider.dart';
import 'package:permission_handler/permission_handler.dart';
import '../services/api_service.dart';
import '../services/web_face_detection_service.dart';
import 'dart:js_interop' if (dart.library.io) 'dart:io' as js;
import 'dart:html' as html if (dart.library.html) 'dart:html';

class AttendanceScreen extends StatefulWidget {
  const AttendanceScreen({Key? key}) : super(key: key);

  @override
  State<AttendanceScreen> createState() => _AttendanceScreenState();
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

class _AttendanceScreenState extends State<AttendanceScreen> {
  CameraController? _controller;
  List<CameraDescription> _cameras = [];
  CameraDescription? _selectedCamera;
  bool _isCameraInitialized = false;
  bool _isProcessing = false;
  bool _isStreaming = false;
  String? _errorMessage;
  String _cameraSource = 'webcam'; // webcam, select_usb_camera, rtsp
  final TextEditingController _cameraPathController = TextEditingController();
  FaceDetector? _faceDetector;
  bool _faceDetected = false;
  Timer? _currentTimer;
  
  AttendanceRecord? _lastRecognition;

  final _orientations = {
    DeviceOrientation.portraitUp: 0,
    DeviceOrientation.landscapeLeft: 90,
    DeviceOrientation.portraitDown: 180,
    DeviceOrientation.landscapeRight: 270,
  };

  @override
  void initState() {
    super.initState();
    _initializeFaceDetector();
    _fetchCameras();
  }

  void _initializeFaceDetector() {
    // Skip face detector initialization on web platform
    if (kIsWeb) {
      print('Face detector not supported on web - using direct capture mode');
      _faceDetector = null;
    } else {
      _faceDetector = GoogleMlKit.vision.faceDetector(
        FaceDetectorOptions(
          performanceMode: FaceDetectorMode.fast,
          enableContours: true,
          enableClassification: true,
        ),
      );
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

      // Default selection logic as in RegisterUserScreen
      if (_cameraSource == 'webcam') {
        await _initCamera(_cameras[0]);
      } else if (_cameraSource == 'select_usb_camera') {
        setState(() {
          _selectedCamera = _cameras[0];
        });
        // Initialize the USB camera immediately
        await _initCamera(_cameras[0]);
      }
    } catch (e) {
      setState(() => _errorMessage = 'Failed to fetch cameras: $e');
    }
  }

  Future<void> _initCamera([CameraDescription? camera]) async {
    try {
      if (_cameras.isEmpty) {
        _cameras = await availableCameras();
      }
      CameraDescription? cameraToUse = camera;
      if (cameraToUse == null && _cameras.isNotEmpty) {
        cameraToUse = _cameras[0];
      }
      if (cameraToUse == null) {
        setState(() {
          _isCameraInitialized = false;
        });
        return;
      }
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
      // Don't start streaming immediately
    } catch (e) {
      setState(() {
        _isCameraInitialized = false;
        _errorMessage = 'Failed to initialize camera: $e';
      });
    }
  }

  void _onCameraSourceChanged(String? value) async {
    if (value == null) return;
    setState(() {
      _cameraSource = value;
      _isCameraInitialized = false;
      _selectedCamera = null;
      _errorMessage = null;
      _cameraPathController.clear();
    });
    await _controller?.dispose();

    if (_cameraSource == 'webcam' && _cameras.isNotEmpty) {
      await _initCamera(_cameras[0]);
    } else if (_cameraSource == 'select_usb_camera') {
      if (_cameras.isEmpty) await _fetchCameras();
      if (_cameras.isNotEmpty) {
        setState(() => _selectedCamera = _cameras[0]);
        await _initCamera(_cameras[0]);
      }
    } else if (_cameraSource == 'rtsp') {
      setState(() => _isCameraInitialized = false);
    }
  }

  void _onUsbCameraSelected(CameraDescription? camera) async {
    if (camera == null) return;
    await _controller?.dispose();
    setState(() {
      _selectedCamera = camera;
      _isCameraInitialized = false;
      _errorMessage = null;
    });
    await _initCamera(camera);
  }

  // Timer for periodic face detection on web
  Timer? _webFaceDetectionTimer;
  
  // MediaPipe face detection service for web
  WebFaceDetectionService? _webFaceDetectionService;
  StreamSubscription<Uint8List>? _faceDetectionSubscription;

  void _startWebFaceDetection() {
    print('Starting MediaPipe web face detection...');
    
    // Initialize MediaPipe service if not already done
    if (_webFaceDetectionService == null) {
      _webFaceDetectionService = WebFaceDetectionService();
    }
    
    // Set up face detection stream subscription
    _faceDetectionSubscription = _webFaceDetectionService!.faceDetectedStream?.listen(
      (Uint8List imageBytes) async {
        if (!_isStreaming || _isProcessing) {
          return;
        }
        
        print('MediaPipe detected face, processing image...');
        _isProcessing = true;
        
        try {
          await _logAttendanceFromBytes(imageBytes);
        } catch (e) {
          print('Error processing MediaPipe face detection: $e');
          // Don't show face detection errors to user - they're handled in _logAttendanceFromBytes
        } finally {
          _isProcessing = false;
        }
      },
      onError: (error) {
        print('Error in MediaPipe face detection stream: $error');
        // Don't show stream errors to user - these are usually face detection failures
      }
    );
    
    // Start MediaPipe face detection
    _webFaceDetectionService!.startDetection().then((success) {
      if (success) {
        print('MediaPipe face detection started successfully');
      } else {
        print('Failed to start MediaPipe face detection');
        // Silently fallback to timer-based approach - no need to show error to user
        _startTimerBasedDetection();
      }
    });
  }
  
  // Fallback timer-based detection for when MediaPipe fails
  void _startTimerBasedDetection() {
    print('Starting fallback timer-based face detection...');
    _webFaceDetectionTimer = Timer.periodic(const Duration(seconds: 1), (timer) async {
      if (!_isStreaming || _isProcessing) {
        return;
      }
      
      if (_controller != null && _controller!.value.isInitialized) {
        _isProcessing = true;
        try {
          print('Taking photo for face detection...');
          final imageFile = await _controller!.takePicture();
          final imageBytes = await imageFile.readAsBytes();
          print('Photo captured, sending to backend for face recognition...');
          await _logAttendanceFromBytes(imageBytes);
          
          // Clean up temporary file
          try {
            if (!kIsWeb) {
              final file = File(imageFile.path);
              if (await file.exists()) {
                await file.delete();
              }
            }
          } catch (e) {
            // Ignore cleanup errors
          }
        } catch (e) {
          print('Error in timer-based face detection: $e');
          // Don't show face detection errors to user
        } finally {
          _isProcessing = false;
        }
      }
    });
  }

  Future<void> _processCameraImage(CameraImage image) async {
    if (!_isStreaming) {
      _isProcessing = false;
      return;
    }
    
    print('Processing camera image...'); // Debug log
    
    // For web platform, use periodic capture with backend face detection
    if (kIsWeb || _faceDetector == null) {
      print('Web platform - using backend face detection'); // Debug log
      
      // Stop the image stream before taking picture to avoid conflicts  
      if (_controller!.value.isStreamingImages) {
        await _controller!.stopImageStream();
      }
      
      try {
        // Take a picture and let backend handle face detection
        final imageFile = await _controller!.takePicture();
        final imageBytes = await imageFile.readAsBytes();
        print('Image captured, sending to backend for face detection...'); // Debug log
        await _logAttendanceFromBytes(imageBytes);
        
        // Clean up temporary file
        try {
          if (!kIsWeb) {
            final file = File(imageFile.path);
            if (await file.exists()) {
              await file.delete();
            }
          }
        } catch (e) {
          // Ignore cleanup errors
        }
      } catch (e) {
        print('Error taking picture or logging attendance: $e'); // Debug log
        // Don't show errors in UI for face detection failures
      } finally {
        // Restart image stream after a shorter delay for continuous monitoring
        await Future.delayed(const Duration(milliseconds: 500));
        if (_isStreaming && _controller != null && _controller!.value.isInitialized) {
          _controller!.startImageStream((CameraImage image) {
            if (!_isProcessing) {
              _isProcessing = true;
              _processCameraImage(image);
            }
          });
        }
        _isProcessing = false;
      }
      return;
    }

    // For mobile platforms, use face detection
    final inputImage = _inputImageFromCameraImage(image);
    if (inputImage == null) {
      print('Failed to convert camera image to InputImage'); // Debug log
      _isProcessing = false;
      return;
    }

    try {
      final faces = await _faceDetector?.processImage(inputImage);
      print('Face detection result: ${faces?.length ?? 0} faces found'); // Debug log

      if (faces != null && faces.isNotEmpty) {
        print('Face detected! Taking picture and logging attendance...'); // Debug log
        setState(() {
          _faceDetected = true;
        });
        
        // Stop the image stream before taking picture to avoid conflicts
        if (_controller!.value.isStreamingImages) {
          await _controller!.stopImageStream();
        }
        
        try {
          // Take a high-quality picture when face is detected
          final imageFile = await _controller!.takePicture();
          final imageBytes = await imageFile.readAsBytes();
          print('Image captured, sending to backend...'); // Debug log
          await _logAttendanceFromBytes(imageBytes);
          
          // Clean up temporary file (XFile doesn't have delete method on web)
          try {
            if (!kIsWeb) {
              final file = File(imageFile.path);
              if (await file.exists()) {
                await file.delete();
              }
            }
          } catch (e) {
            // Ignore cleanup errors
          }
        } catch (e) {
          print('Error taking picture or logging attendance: $e'); // Debug log
          // Don't show errors in UI for face detection failures
        } finally {
          // Restart image stream after a shorter delay for continuous detection
          await Future.delayed(const Duration(milliseconds: 800));
          if (_isStreaming && _controller != null && _controller!.value.isInitialized) {
            _controller!.startImageStream((CameraImage image) {
              if (!_isProcessing) {
                _isProcessing = true;
                _processCameraImage(image);
              }
            });
          }
          _isProcessing = false;
        }
      } else {
        setState(() {
          _faceDetected = false;
        });
        await Future.delayed(const Duration(milliseconds: 100)); // Even shorter delay for continuous scanning
        _isProcessing = false;
      }
    } catch (e) {
      print('Error in face detection: $e'); // Debug log
      _isProcessing = false;
    }
  }

  InputImage? _inputImageFromCameraImage(CameraImage image) {
    if (_controller == null || _selectedCamera == null) return null;

    final camera = _selectedCamera!;
    final sensorOrientation = camera.sensorOrientation;

    InputImageRotation? rotation;
    if (Platform.isIOS) {
      rotation = InputImageRotationValue.fromRawValue(sensorOrientation);
    } else if (Platform.isAndroid) {
      var rotationCompensation =
          _orientations[_controller!.value.deviceOrientation];
      if (rotationCompensation == null) return null;
      if (camera.lensDirection == CameraLensDirection.front) {
        // front-facing
        rotationCompensation = (sensorOrientation + rotationCompensation) % 360;
      } else {
        // back-facing
        rotationCompensation =
            (sensorOrientation - rotationCompensation + 360) % 360;
      }
      rotation = InputImageRotationValue.fromRawValue(rotationCompensation);
    }
    if (rotation == null) return null;

    final format = InputImageFormatValue.fromRawValue(image.format.raw);

    if (format == null) return null;

    // The plugin expects a single byte buffer, so we concatenate the planes
    final WriteBuffer allBytes = WriteBuffer();
    for (final Plane plane in image.planes) {
      allBytes.putUint8List(plane.bytes);
    }
    final bytes = allBytes.done().buffer.asUint8List();

    return InputImage.fromBytes(
      bytes: bytes,
      metadata: InputImageMetadata(
        size: Size(image.width.toDouble(), image.height.toDouble()),
        rotation: rotation,
        format: format,
        // Use bytesPerRow from the first plane, as required by the plugin
        bytesPerRow: image.planes[0].bytesPerRow,
      ),
    );
  }


  Future<void> _logAttendanceFromBytes(Uint8List imageBytes) async {
    try {
      print('Calling attendance API with ${imageBytes.length} bytes...'); // Debug log
      final apiService = Provider.of<ApiService>(context, listen: false);
      final result = await apiService.logAttendanceWithBytes(imageBytes);
      print('API response: $result'); // Debug log

      // Check if face was actually recognized and attendance was logged
      bool isSuccess = result['status'] == 'present' || result['status'] == 'already_logged';
      
      if (isSuccess) {
        // Only show UI updates and messages for successful recognitions
        final record = AttendanceRecord(
          id: DateTime.now().millisecondsSinceEpoch.toString(),
          userId: result['user_id']?.toString() ?? 'Unknown',
          userName: result['username'] ?? 'Unknown Person',
          time: DateTime.now(),
          status: AttendanceStatus.success,
          confidence: (result['confidence'] ?? 0.0) * 100,
        );

        setState(() {
          _lastRecognition = record;
        });

        String snackBarMessage = result['message'] ?? 'Attendance logged successfully';
        print('Attendance SUCCESS: $snackBarMessage'); // Debug log
        _showSnackBar(snackBarMessage, isError: false);
        
        // Refresh any attendance reports or summary data if needed
        _refreshAttendanceData();
      }
      // Continue detection regardless of success or failure - removed else block
      print('Continuing face detection for more faces...'); // Debug log
    } catch (e) {
      // Silently handle all errors - don't show any error messages to user
      String errorString = e.toString().toLowerCase();
      print('Face detection error (hidden from user): $e'); // Debug log only - no UI error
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

  void _refreshAttendanceData() {
    // This method can be called to refresh attendance data
    // For now, just notify that attendance was updated
    print('Attendance data refreshed - reports should now show updated status');
    
    // You could also trigger a rebuild of parent components here if needed
    // or call any attendance refresh callbacks
  }

  @override
  void dispose() {
    _controller?.dispose();
    // Only close face detector if it was initialized (not on web)
    if (_faceDetector != null && !kIsWeb) {
      _faceDetector?.close();
    }
    // Clean up MediaPipe resources
    _webFaceDetectionService?.dispose();
    _faceDetectionSubscription?.cancel();
    _cameraPathController.dispose();
    _currentTimer?.cancel();
    _webFaceDetectionTimer?.cancel();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xFFF8FAFC),
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(24.0),
          child: Column(
            children: [
              // Header
              _buildHeader(),
              const SizedBox(height: 24),
              
              // Main Content
              Expanded(
                child: LayoutBuilder(
                  builder: (context, constraints) {
                    if (constraints.maxWidth < 800) {
                      // Mobile layout - stack vertically
                      return SingleChildScrollView(
                        child: Column(
                          children: [
                            _buildCameraSection(),
                            const SizedBox(height: 24),
                            _buildTodayStats(),
                          ],
                        ),
                      );
                    } else {
                      // Desktop layout - side by side
                      return Row(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          // Camera Section
                          Expanded(
                            flex: 2,
                            child: _buildCameraSection(),
                          ),
                          const SizedBox(width: 24),
                          
                          // Sidebar
                          SizedBox(
                            width: 320,
                            child: Column(
                              children: [
                                _buildTodayStats(),
                              ],
                            ),
                          ),
                        ],
                      );
                    }
                  },
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildHeader() {
    return Row(
      children: [
        Container(
          padding: const EdgeInsets.all(12),
          decoration: BoxDecoration(
            color: const Color(0xFFF59E0B).withValues(alpha: 0.1),
            borderRadius: BorderRadius.circular(12),
          ),
          child: const Icon(
            Icons.access_time,
            color: Color(0xFFF59E0B),
            size: 24,
          ),
        ),
        const SizedBox(width: 16),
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
          padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
          decoration: BoxDecoration(
            color: _isStreaming ? const Color(0xFF10B981).withValues(alpha: 0.1) : const Color(0xFF64748B).withValues(alpha: 0.1),
            borderRadius: BorderRadius.circular(20),
            border: Border.all(color: _isStreaming ? const Color(0xFF10B981) : const Color(0xFF64748B)),
          ),
          child: Text(
            _isStreaming ? 'Active' : 'Stopped',
            style: TextStyle(
              color: _isStreaming ? const Color(0xFF10B981) : const Color(0xFF64748B),
              fontWeight: FontWeight.w600,
              fontSize: 12,
            ),
          ),
        ),
        const SizedBox(width: 12),
        PopupMenuButton<String>(
          child: Container(
            padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
            decoration: BoxDecoration(
              color: Colors.white,
              borderRadius: BorderRadius.circular(8),
              border: Border.all(color: const Color(0xFFE2E8F0)),
            ),
            child: const Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                Icon(Icons.settings, size: 16, color: Color(0xFF64748B)),
                SizedBox(width: 8),
                Text('Camera Settings', style: TextStyle(color: Color(0xFF64748B))),
              ],
            ),
          ),
          itemBuilder: (context) => [
            const PopupMenuItem(value: 'webcam', child: Text('Browser Camera (Local)')),
            const PopupMenuItem(value: 'select_usb_camera', child: Text('USB Camera (Local)')),
            const PopupMenuItem(value: 'rtsp', child: Text('RTSP Camera (Remote)')),
          ],
          onSelected: _onCameraSourceChanged,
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
            color: Colors.black.withValues(alpha: 0.05),
            blurRadius: 10,
            offset: const Offset(0, 4),
          ),
        ],
      ),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Padding(
            padding: const EdgeInsets.all(20),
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
              ],
            ),
          ),
          
          // Camera Preview
          Flexible(
            child: Padding(
              padding: const EdgeInsets.symmetric(horizontal: 20),
              child: Container(
                width: double.infinity,
                height: 400,
                decoration: BoxDecoration(
                  borderRadius: BorderRadius.circular(12),
                  border: Border.all(color: const Color(0xFFE2E8F0), width: 2),
                ),
                child: ClipRRect(
                  borderRadius: BorderRadius.circular(10),
                  child: Stack(
                    children: [
                      if (_isCameraInitialized && _controller != null)
                        AspectRatio(
                          aspectRatio: _controller!.value.aspectRatio,
                          child: CameraPreview(_controller!),
                        )
                      else if (_errorMessage != null)
                        Container(
                          color: const Color(0xFFF8FAFC),
                          child: const Center(
                            child: Column(
                              mainAxisAlignment: MainAxisAlignment.center,
                              children: [
                                Icon(Icons.camera_alt, size: 64, color: Color(0xFF64748B)),
                                SizedBox(height: 16),
                                Text(
                                  'Initializing Camera...',
                                  style: TextStyle(
                                    fontSize: 18,
                                    fontWeight: FontWeight.w600,
                                    color: Color(0xFF64748B),
                                  ),
                                ),
                                SizedBox(height: 8),
                                Text(
                                  'Please wait while camera is being set up',
                                  style: TextStyle(
                                    fontSize: 14,
                                    color: Color(0xFF64748B),
                                  ),
                                ),
                              ],
                            ),
                          ),
                        )
                      else
                        Container(
                          color: const Color(0xFFF8FAFC),
                          child: const Center(
                            child: Column(
                              mainAxisAlignment: MainAxisAlignment.center,
                              children: [
                                Icon(Icons.camera_alt, size: 64, color: Color(0xFF64748B)),
                                SizedBox(height: 16),
                                Text(
                                  'Camera Stopped',
                                  style: TextStyle(
                                    fontSize: 18,
                                    fontWeight: FontWeight.w600,
                                    color: Color(0xFF64748B),
                                  ),
                                ),
                                SizedBox(height: 8),
                                Text(
                                  'Click start to begin attendance marking',
                                  style: TextStyle(
                                    fontSize: 14,
                                    color: Color(0xFF64748B),
                                  ),
                                ),
                              ],
                            ),
                          ),
                        ),
                      
                      // Status Indicator
                      Positioned(
                        top: 16,
                        right: 16,
                        child: Container(
                          padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
                          decoration: BoxDecoration(
                            color: _isStreaming ? const Color(0xFF10B981).withValues(alpha: 0.9) : const Color(0xFF64748B).withValues(alpha: 0.9),
                            borderRadius: BorderRadius.circular(20),
                          ),
                          child: Row(
                            mainAxisSize: MainAxisSize.min,
                            children: [
                              Container(
                                width: 8,
                                height: 8,
                                decoration: const BoxDecoration(
                                  color: Colors.white,
                                  shape: BoxShape.circle,
                                ),
                              ),
                              const SizedBox(width: 6),
                              Text(
                                _isStreaming ? 'LIVE' : 'STOPPED',
                                style: const TextStyle(
                                  color: Colors.white,
                                  fontSize: 12,
                                  fontWeight: FontWeight.bold,
                                ),
                              ),
                            ],
                          ),
                        ),
                      ),
                      
                      // Face Detection Overlay
                      if (_faceDetected && _isProcessing)
                        Positioned.fill(
                          child: Container(
                            margin: const EdgeInsets.all(16),
                            decoration: BoxDecoration(
                              border: Border.all(color: Colors.green, width: 2),
                              borderRadius: BorderRadius.circular(8),
                            ),
                            child: const Center(
                              child: Column(
                                mainAxisAlignment: MainAxisAlignment.center,
                                children: [
                                  CircularProgressIndicator(color: Colors.green),
                                  SizedBox(height: 8),
                                  Text(
                                    'Processing...',
                                    style: TextStyle(
                                      color: Colors.green,
                                      fontWeight: FontWeight.bold,
                                    ),
                                  ),
                                ],
                              ),
                            ),
                          ),
                        ),
                    ],
                  ),
                ),
              ),
            ),
          ),
          
          // Controls
          Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              children: [
                // USB Camera Selection Dropdown
                if (_cameraSource == 'select_usb_camera' && _cameras.length > 1) ...[
                  Container(
                    width: double.infinity,
                    padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 4),
                    decoration: BoxDecoration(
                      border: Border.all(color: const Color(0xFFE2E8F0)),
                      borderRadius: BorderRadius.circular(8),
                      color: Colors.white,
                    ),
                    child: DropdownButton<CameraDescription>(
                      value: _selectedCamera,
                      isExpanded: true,
                      underline: Container(), // Remove default underline
                      hint: const Text('Select USB Camera'),
                      items: _cameras.map((camera) {
                        int index = _cameras.indexOf(camera);
                        return DropdownMenuItem(
                          value: camera,
                          child: Text('Camera ${index + 1} - ${camera.lensDirection.name}'),
                        );
                      }).toList(),
                      onChanged: _onUsbCameraSelected,
                    ),
                  ),
                  const SizedBox(height: 16),
                ],
                
                ElevatedButton.icon(
                  onPressed: () {
                    if (_isStreaming) {
                      // Stop attendance
                      print('Stopping attendance...'); // Debug log
                      if (kIsWeb) {
                        // For web, stop MediaPipe or timer
                        _webFaceDetectionService?.stopDetection();
                        _faceDetectionSubscription?.cancel();
                        _faceDetectionSubscription = null;
                        _webFaceDetectionTimer?.cancel();
                        _webFaceDetectionTimer = null;
                      } else {
                        // For mobile, stop image stream
                        if (_controller != null && _controller!.value.isStreamingImages) {
                          _controller!.stopImageStream();
                        }
                      }
                      setState(() {
                        _isStreaming = false;
                      });
                    } else {
                      // Start attendance
                      print('Starting attendance...'); // Debug log
                      print('Camera initialized: ${_controller?.value.isInitialized}'); // Debug log
                      print('Error message: $_errorMessage'); // Debug log
                      
                      if (_controller != null && _controller!.value.isInitialized && _errorMessage == null) {
                        if (kIsWeb) {
                          // For web, use timer-based capture
                          print('Starting timer-based face detection for web...'); // Debug log
                          _startWebFaceDetection();
                        } else {
                          // For mobile, use image stream
                          if (!_controller!.value.isStreamingImages) {
                            print('Starting image stream...'); // Debug log
                            _controller!.startImageStream((CameraImage image) {
                              if (!_isProcessing) {
                                _isProcessing = true;
                                _processCameraImage(image);
                              }
                            });
                          }
                        }
                        setState(() {
                          _isStreaming = true;
                        });
                        print('Attendance started successfully'); // Debug log
                      } else {
                        print('Cannot start attendance - camera not ready'); // Debug log
                      }
                    }
                  },
                  icon: Icon(_isStreaming ? Icons.stop : Icons.play_arrow),
                  label: Text(_isStreaming ? 'Stop Attendance' : 'Start Attendance'),
                  style: ElevatedButton.styleFrom(
                    backgroundColor: _isStreaming ? Colors.red : const Color(0xFF10B981),
                    foregroundColor: Colors.white,
                    padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 16),
                    minimumSize: const Size(200, 48),
                    shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(8)),
                  ),
                ),
                
                // Last Recognition Result
                if (_lastRecognition != null) ...[
                  const SizedBox(height: 16),
                  Container(
                    padding: const EdgeInsets.all(16),
                    decoration: BoxDecoration(
                      color: _lastRecognition!.status == AttendanceStatus.success 
                          ? const Color(0xFF10B981).withValues(alpha: 0.1)
                          : Colors.red.withValues(alpha: 0.1),
                      borderRadius: BorderRadius.circular(8),
                      border: Border.all(
                        color: _lastRecognition!.status == AttendanceStatus.success 
                            ? const Color(0xFF10B981)
                            : Colors.red,
                      ),
                    ),
                    child: Row(
                      children: [
                        Icon(
                          _lastRecognition!.status == AttendanceStatus.success 
                              ? Icons.check_circle 
                              : Icons.cancel,
                          color: _lastRecognition!.status == AttendanceStatus.success 
                              ? const Color(0xFF10B981) 
                              : Colors.red,
                        ),
                        const SizedBox(width: 12),
                        CircleAvatar(
                          backgroundColor: const Color(0xFF6366F1).withValues(alpha: 0.1),
                          child: Text(
                            _lastRecognition!.userName.isNotEmpty 
                                ? _lastRecognition!.userName[0].toUpperCase()
                                : '?',
                            style: const TextStyle(
                              color: Color(0xFF6366F1),
                              fontWeight: FontWeight.bold,
                            ),
                          ),
                        ),
                        const SizedBox(width: 12),
                        Expanded(
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(
                                '${_lastRecognition!.userName} ${_lastRecognition!.status == AttendanceStatus.success ? 'marked present' : 'recognition failed'}',
                                style: TextStyle(
                                  fontWeight: FontWeight.w600,
                                  color: _lastRecognition!.status == AttendanceStatus.success 
                                      ? const Color(0xFF10B981) 
                                      : Colors.red,
                                ),
                              ),
                              Text(
                                '${_lastRecognition!.confidence.toStringAsFixed(1)}% confidence',
                                style: TextStyle(
                                  fontSize: 12,
                                  color: (_lastRecognition!.status == AttendanceStatus.success 
                                      ? const Color(0xFF10B981) 
                                      : Colors.red).withValues(alpha: 0.7),
                                ),
                              ),
                            ],
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
              ],
            ),
          ),
        ],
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
            color: Colors.black.withValues(alpha: 0.05),
            blurRadius: 10,
            offset: const Offset(0, 4),
          ),
        ],
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Row(
            children: [
              Icon(Icons.calendar_today, color: Color(0xFF6366F1), size: 20),
              SizedBox(width: 8),
              Text(
                'Today\'s Summary',
                style: TextStyle(
                  fontSize: 18,
                  fontWeight: FontWeight.bold,
                  color: Color(0xFF1E293B),
                ),
              ),
            ],
          ),
          const SizedBox(height: 20),
          Row(
            children: [
              Expanded(
                child: _buildStatItem('0', 'Present', const Color(0xFF10B981)),
              ),
              const SizedBox(width: 16),
              Expanded(
                child: _buildStatItem('0', 'Failed', Colors.red),
              ),
            ],
          ),
          const SizedBox(height: 16),
          _buildStatItem('0', 'Total Attempts', const Color(0xFFF59E0B)),
        ],
      ),
    );
  }

  Widget _buildStatItem(String value, String label, Color color) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: color.withValues(alpha: 0.1),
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
