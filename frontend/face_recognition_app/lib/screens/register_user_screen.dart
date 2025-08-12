import 'dart:io' show File;
import 'dart:typed_data';
import 'package:flutter/material.dart';
import 'package:camera/camera.dart';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart'; // Import shared_preferences

class RegisterUserScreen extends StatefulWidget {
  @override
  _RegisterUserScreenState createState() => _RegisterUserScreenState();
}

class _RegisterUserScreenState extends State<RegisterUserScreen> {
  CameraController? _cameraController;
  List<CameraDescription> _cameras = [];
  CameraDescription? _selectedCamera;
  bool _isCameraInitialized = false;

  final TextEditingController _nameController = TextEditingController();
  final TextEditingController _cameraPathController = TextEditingController();

  List<XFile> _capturedImages = [];
  bool _isRegistering = false;

  String _cameraSource = 'webcam'; // webcam, rtsp, or select_usb_camera

  final String _backendUrl = 'https://facebackend.innovorex.co.in'; // Backend URL

  @override
  void initState() {
    super.initState();
    _fetchCameras();
  }

  Future<Map<String, String>> _getAuthHeaders() async {
    final prefs = await SharedPreferences.getInstance();
    final accessToken = prefs.getString('access_token');
    if (accessToken == null) {
      throw Exception('Access token not found. Please log in.');
    }
    return {
      'Authorization': 'Bearer $accessToken',
    };
  }

  Future<void> _fetchCameras() async {
    try {
      _cameras = await availableCameras();
      if (_cameras.isNotEmpty && _cameraSource == 'webcam') {
        await _initCamera();
      }
      if (_cameraSource == 'select_usb_camera' && _cameras.isNotEmpty) {
        setState(() {
          _selectedCamera = _cameras[0];
        });
      }
    } catch (e) {
      _showMessage('Failed to fetch cameras: $e', isError: true);
    }
  }

  Future<void> _initCamera([CameraDescription? camera]) async {
    try {
      if (_cameras.isEmpty) {
        _cameras = await availableCameras();
      }
      CameraDescription? cameraToUse = camera;
      if (cameraToUse == null && _cameraSource == 'webcam' && _cameras.isNotEmpty) {
        cameraToUse = _cameras[0]; // Default: first camera
      }
      if (cameraToUse == null) {
        setState(() {
          _isCameraInitialized = false;
        });
        return;
      }
      await _cameraController?.dispose();
      _selectedCamera = cameraToUse;

      _cameraController = CameraController(
        cameraToUse,
        ResolutionPreset.medium,
        enableAudio: false,
      );
      await _cameraController!.initialize();
      setState(() {
        _isCameraInitialized = true;
      });
    } catch (e) {
      setState(() {
        _isCameraInitialized = false;
      });
      _showMessage('Failed to initialize camera: $e', isError: true);
    }
  }

  void _onCameraSourceChanged(String? value) async {
    if (value == null) return;
    setState(() {
      _cameraSource = value;
      _capturedImages.clear();
      _cameraPathController.clear();
      _isCameraInitialized = false;
      _selectedCamera = null;
    });
    await _cameraController?.dispose();

    if (_cameraSource == 'webcam') {
      await _initCamera(); // Default to first camera
    } else if (_cameraSource == 'rtsp') {
      setState(() {
        _isCameraInitialized = false;
      });
    } else if (_cameraSource == 'select_usb_camera') {
      if (_cameras.isEmpty) {
        await _fetchCameras();
      }
      if (_cameras.isNotEmpty) {
        setState(() {
          _selectedCamera = _cameras[0];
        });
      }
      setState(() {
        _isCameraInitialized = false;
      });
    }
  }

  Future<void> _captureImage() async {
    if (_cameraController != null && _cameraController!.value.isInitialized) {
      try {
        final XFile file = await _cameraController!.takePicture();
        setState(() {
          if (_capturedImages.length < 5) {
            _capturedImages.add(file);
          }
        });
      } catch (e) {
        _showMessage('Failed to capture image: $e', isError: true);
      }
    }
  }

  Future<void> _registerUser() async {
    if (_nameController.text.isEmpty ||
        ((_cameraSource == 'webcam' || _cameraSource == 'select_usb_camera') && _capturedImages.length != 5) ||
        (_cameraSource == 'rtsp' && _cameraPathController.text.isEmpty)) {
      _showMessage('Please fill all required fields.', isError: true);
      return;
    }
    setState(() => _isRegistering = true);

    try {
      final headers = await _getAuthHeaders(); // Get authentication headers

      if (_cameraSource == 'webcam' || _cameraSource == 'select_usb_camera') {
        bool registered = false;
        String lastError = '';
        for (int i = 0; i < _capturedImages.length && !registered; i++) {
          try {
            var request = http.MultipartRequest('POST', Uri.parse('$_backendUrl/users/register_image'));
            request.headers.addAll(headers); // Add authentication headers
            request.fields['name'] = _nameController.text;
            Uint8List imgBytes = await _capturedImages[i].readAsBytes();
            request.files.add(
              http.MultipartFile.fromBytes('image', imgBytes, filename: 'image_$i.jpg'),
            );
            var response = await request.send();
            final respStr = await response.stream.bytesToString();
            if (response.statusCode == 200) {
              registered = true;
              _showMessage('User registered successfully using image ${i + 1}/5!', isError: false);
              setState(() {
                _capturedImages.clear();
                _nameController.clear();
                _cameraPathController.clear();
              });
              return;
            } else {
              lastError = respStr;
            }
          } catch (e) {
            lastError = e.toString();
          }
        }
        String detail = 'Registration failed with all 5 images';
        if (lastError.contains("already exists")) {
          detail = "User already exists!";
        } else if (lastError.contains("No face detected")) {
          detail = "No face detected in any of the 5 captured images. Please try again with clear face photos.";
        } else if (lastError.isNotEmpty) {
          detail = lastError;
        }
        _showMessage(detail, isError: true);

      } else if (_cameraSource == 'rtsp') {
        var request = http.MultipartRequest('POST', Uri.parse('$_backendUrl/users/register')); // Use _backendUrl
        request.headers.addAll(headers); // Add authentication headers
        request.fields['name'] = _nameController.text;
        request.fields['camera_path'] = _cameraPathController.text;
        var response = await request.send();
        final respStr = await response.stream.bytesToString();

        if (response.statusCode == 200) {
          _showMessage('User registered successfully!', isError: false);
          setState(() {
            _capturedImages.clear();
            _nameController.clear();
            _cameraPathController.clear();
          });
        } else {
          String detail = 'Registration failed';
          if (respStr.contains("already exists")) {
            detail = "User already exists!";
          } else if (respStr.isNotEmpty) {
            detail = respStr;
          }
          _showMessage(detail, isError: true);
        }
      }
    } catch (e) {
      _showMessage('Registration failed: $e', isError: true);
    } finally {
      setState(() => _isRegistering = false);
    }
  }

  void _showMessage(String msg, {bool isError = false}) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(msg), backgroundColor: isError ? Colors.red : Colors.green),
    );
  }

  @override
  void dispose() {
    _cameraController?.dispose();
    _nameController.dispose();
    _cameraPathController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final borderColor = Colors.white.withOpacity(0.3);

    return Scaffold(
      appBar: AppBar(
        title: Text('Register User'),
        backgroundColor: Colors.blue,
      ),
      body: SingleChildScrollView(
        padding: EdgeInsets.all(24),
        child: Center(
          child: ConstrainedBox(
            constraints: BoxConstraints(maxWidth: 480),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                // CAMERA SOURCE SELECTOR
                DropdownButtonFormField<String>(
                  value: _cameraSource,
                  decoration: InputDecoration(
                    labelText: 'Select Camera Source',
                    border: OutlineInputBorder(),
                    filled: true,
                    fillColor: Color(0xFF222235),
                  ),
                  items: [
                    DropdownMenuItem(
                      value: 'webcam',
                      child: Row(
                        children: [
                          Icon(Icons.videocam, color: Colors.green, size: 20),
                          SizedBox(width: 8),
                          Text('Webcam'),
                        ],
                      ),
                    ),
                    DropdownMenuItem(
                      value: 'rtsp',
                      child: Row(
                        children: [
                          Icon(Icons.camera, color: Colors.blue, size: 20),
                          SizedBox(width: 8),
                          Text('DVR Camera (RTSP/HTTP)'),
                        ],
                      ),
                    ),
                    DropdownMenuItem(
                      value: 'select_usb_camera',
                      child: Row(
                        children: [
                          Icon(Icons.usb, color: Colors.orange, size: 20),
                          SizedBox(width: 8),
                          Text('Select USB Camera'),
                        ],
                      ),
                    ),
                  ],
                  onChanged: _onCameraSourceChanged,
                  style: TextStyle(color: Colors.white),
                  dropdownColor: Color(0xFF222235),
                ),
                SizedBox(height: 16),

                // CONDITIONAL DROPDOWN FOR SELECTING USB CAMERA
                if (_cameraSource == 'select_usb_camera' && _cameras.isNotEmpty)
                  Column(
                    children: [
                      DropdownButtonFormField<CameraDescription>(
                        value: _selectedCamera,
                        decoration: InputDecoration(
                          labelText: 'Select USB Camera',
                          border: OutlineInputBorder(),
                          filled: true,
                          fillColor: Color(0xFF222235),
                        ),
                        items: _cameras.map((CameraDescription camera) {
                          return DropdownMenuItem<CameraDescription>(
                            value: camera,
                            child: Text(
                              camera.name.isNotEmpty ? camera.name : camera.lensDirection.toString(),
                              style: TextStyle(color: Colors.white),
                            ),
                          );
                        }).toList(),
                        onChanged: (CameraDescription? newValue) async {
                          if (newValue != null) {
                            await _cameraController?.dispose();
                            setState(() {
                              _selectedCamera = newValue;
                              _isCameraInitialized = false;
                            });
                            await _initCamera(_selectedCamera);
                          }
                        },
                        style: TextStyle(color: Colors.white),
                        dropdownColor: Color(0xFF222235),
                      ),
                      SizedBox(height: 16),
                    ],
                  ),

                // IF WEBCAM OR SELECTED USB CAMERA, SHOW PREVIEW + CAPTURE
                if ((_cameraSource == 'webcam' || _cameraSource == 'select_usb_camera'))
                  Column(
                    children: [
                      AspectRatio(
                        aspectRatio: 16 / 9,
                        child: Container(
                          decoration: BoxDecoration(
                            border: Border.all(color: borderColor, width: 2),
                            borderRadius: BorderRadius.circular(10),
                            color: Colors.black,
                          ),
                          child: _isCameraInitialized && _cameraController != null
                              ? ClipRRect(
                                  borderRadius: BorderRadius.circular(10),
                                  child: CameraPreview(_cameraController!),
                                )
                              : Center(
                                  child: Text(
                                    'Camera Not Available',
                                    style: TextStyle(color: Colors.white54),
                                  ),
                                ),
                        ),
                      ),
                      SizedBox(height: 12),
                      Row(
                        mainAxisAlignment: MainAxisAlignment.center,
                        children: [
                          ElevatedButton.icon(
                            onPressed: _capturedImages.length < 5 && !_isRegistering && _isCameraInitialized
                                ? _captureImage
                                : null,
                            icon: Icon(Icons.camera, color: Colors.white),
                            label: Text(
                              _capturedImages.length < 5
                                  ? 'Capture (${_capturedImages.length}/5)'
                                  : 'Done',
                              style: TextStyle(color: Colors.white),
                            ),
                            style: ElevatedButton.styleFrom(
                              backgroundColor: Colors.deepPurple,
                              foregroundColor: Colors.white,
                              padding: EdgeInsets.symmetric(horizontal: 24, vertical: 12),
                              shape: StadiumBorder(),
                            ),
                          ),
                        ],
                      ),
                      SizedBox(height: 10),
                      Row(
                        mainAxisAlignment: MainAxisAlignment.center,
                        children: _capturedImages
                            .map((img) => Padding(
                                  padding: EdgeInsets.symmetric(horizontal: 3),
                                  child: FutureBuilder<Uint8List>(
                                    future: img.readAsBytes(),
                                    builder: (context, snapshot) {
                                      if (!snapshot.hasData) {
                                        return Container(
                                          width: 40,
                                          height: 40,
                                          color: Colors.black26,
                                          child: Center(
                                            child: CircularProgressIndicator(strokeWidth: 2),
                                          ),
                                        );
                                      }
                                      return ClipRRect(
                                        borderRadius: BorderRadius.circular(6),
                                        child: Image.memory(
                                          snapshot.data!,
                                          width: 40,
                                          height: 40,
                                          fit: BoxFit.cover,
                                        ),
                                      );
                                    },
                                  ),
                                ))
                            .toList(),
                      ),
                      SizedBox(height: 16),
                    ],
                  ),

                // IF RTSP, SHOW URL FIELD
                if (_cameraSource == 'rtsp')
                  Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      _buildInputField(
                        controller: _cameraPathController,
                        label: 'DVR Camera Path (RTSP/HTTP URL)',
                        icon: Icons.camera_alt,
                      ),
                      SizedBox(height: 8),
                      if (_cameraPathController.text.isNotEmpty)
                        Container(
                          padding: EdgeInsets.all(8),
                          decoration: BoxDecoration(
                            color: Colors.black26,
                            borderRadius: BorderRadius.circular(8),
                          ),
                          child: Row(
                            children: [
                              Icon(Icons.link, color: Colors.blue),
                              SizedBox(width: 8),
                              Expanded(
                                child: Text(
                                  'Camera ID/URL: ${_cameraPathController.text}',
                                  style: TextStyle(
                                    color: Colors.white,
                                    fontWeight: FontWeight.w500,
                                  ),
                                ),
                              ),
                            ],
                          ),
                        ),
                      SizedBox(height: 12),
                    ],
                  ),
                // COMMON FIELDS
                _buildInputField(
                  controller: _nameController,
                  label: 'User Name',
                  icon: Icons.person,
                ),
                SizedBox(height: 24),
                ElevatedButton(
                  onPressed: (_cameraSource == 'webcam' || _cameraSource == 'select_usb_camera') &&
                          _capturedImages.length == 5 &&
                          !_isRegistering && _isCameraInitialized ||
                      (_cameraSource == 'rtsp' && _cameraPathController.text.isNotEmpty && !_isRegistering)
                      ? _registerUser
                      : null,
                  child: _isRegistering
                      ? SizedBox(
                          width: 24,
                          height: 24,
                          child: CircularProgressIndicator(strokeWidth: 3),
                        )
                      : Text('Register User', style: TextStyle(fontSize: 16)),
                  style: ElevatedButton.styleFrom(
                    backgroundColor: Colors.blue,
                    foregroundColor: Colors.white,
                    padding: EdgeInsets.symmetric(vertical: 14),
                    shape: StadiumBorder(),
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }

  Widget _buildInputField({
    required TextEditingController controller,
    required String label,
    required IconData icon,
  }) {
    return TextField(
      controller: controller,
      style: TextStyle(color: Colors.white),
      onChanged: (_) => setState(() {}),
      decoration: InputDecoration(
        labelText: label,
        labelStyle: TextStyle(color: Colors.white),
        prefixIcon: Icon(icon, color: Colors.white),
        enabledBorder: OutlineInputBorder(
          borderSide: BorderSide(color: Colors.white24),
        ),
        focusedBorder: OutlineInputBorder(
          borderSide: BorderSide(color: Colors.blue),
        ),
        filled: true,
        fillColor: Color(0xFF222235),
      ),
    );
  }
}
