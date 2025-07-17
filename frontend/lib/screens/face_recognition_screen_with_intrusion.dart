import 'dart:async';
import 'dart:convert';
import 'dart:html' as html;
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'dart:ui_web' as ui_web;

class FaceRecognitionScreenWithIntrusion extends StatefulWidget {
  @override
  State<FaceRecognitionScreenWithIntrusion> createState() => _FaceRecognitionScreenWithIntrusionState();
}

class _FaceRecognitionScreenWithIntrusionState extends State<FaceRecognitionScreenWithIntrusion> {
  html.VideoElement? _videoElement;
  Timer? _timer;
  bool _live = false;
  List detections = [];
  bool _loading = false;
  int cameraId = 0; // 0 = Webcam, >0 = RTSP
  int videoWidth = 640, videoHeight = 480;

  final List<Map<String, dynamic>> cameras = [
    {"label": "Webcam", "id": 0},
    {"label": "RTSP Camera 1", "id": 1},
    {"label": "RTSP Camera 2", "id": 2},
    {"label": "RTSP Camera 3", "id": 3},
    {"label": "RTSP Camera 4", "id": 4},
    {"label": "RTSP Camera 5", "id": 5},
    {"label": "RTSP Camera 6", "id": 6},
    // Add more as needed
  ];

  @override
  void initState() {
    super.initState();
    _initCamera();
  }

  void _initCamera() async {
    if (cameraId == 0) {
      _videoElement = html.VideoElement()
        ..autoplay = true
        ..width = videoWidth
        ..height = videoHeight;

      ui_web.platformViewRegistry.registerViewFactory(
        'webcamVideo',
        (int viewId) => _videoElement!,
      );

      try {
        final stream = await html.window.navigator.mediaDevices!.getUserMedia({'video': true});
        _videoElement!.srcObject = stream;
        setState(() {});
      } catch (e) {
        print('Error accessing webcam: $e');
      }
    } else {
      _videoElement = null; // Not used for RTSP
      setState(() {});
    }
  }

  void _onCameraChanged(int? val) {
  if (val == null) return;
  setState(() {
    cameraId = val;
    _live = false;
    _timer?.cancel();
    _initCamera();
    detections = [];
  });
}

  void _startLiveDetection() {
    if (_live || (cameraId == 0 && _videoElement == null)) return;
    _live = true;
    _timer = Timer.periodic(Duration(milliseconds: 1200), (_) => _captureAndSend());
    setState(() {});
  }

  void _stopLiveDetection() {
    _live = false;
    _timer?.cancel();
    setState(() {});
  }

  Future<void> _captureAndSend() async {
    if (cameraId == 0 && _videoElement == null) return;
    setState(() => _loading = true);

    try {
      String? base64Image;
      if (cameraId == 0) {
        if (_videoElement!.videoWidth == 0 || _videoElement!.videoHeight == 0) {
          setState(() => _loading = false);
          return;
        }
        final canvas = html.CanvasElement(
          width: _videoElement!.videoWidth,
          height: _videoElement!.videoHeight,
        );
        final ctx = canvas.context2D;
        ctx.drawImage(_videoElement!, 0, 0);
        base64Image = canvas.toDataUrl('image/jpeg');
      }

      final url = Uri.parse('http://207.180.240.202:6966/Face_Recognition_From_Image');
      final payload = cameraId == 0
          ? jsonEncode({'image': base64Image, 'camera_id': cameraId})
          : jsonEncode({'camera_id': cameraId}); // For RTSP, no image

      final response = await http.post(
        url,
        headers: {'Content-Type': 'application/json'},
        body: payload,
      );

      if (response.statusCode == 200) {
        final jsonResponse = jsonDecode(response.body);
        setState(() {
          detections = jsonResponse["detections"];
        });
      } else {
        print("Server error: ${response.body}");
      }
    } catch (e) {
      print("Capture/send error: $e");
    }
    setState(() => _loading = false);
  }

  @override
  void dispose() {
    _timer?.cancel();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text('Face Recognition Live')),
      body: Center(
        child: SizedBox(
          width: videoWidth.toDouble(),
          height: videoHeight.toDouble() + 60,
          child: Column(
            children: [
              // Camera selector
              Padding(
                padding: const EdgeInsets.symmetric(vertical: 8),
                child: DropdownButton<int>(
                  value: cameraId,
                  items: cameras.map<DropdownMenuItem<int>>((c) => DropdownMenuItem<int>(
                    value: c['id'] as int,
                    child: Text(c['label'] as String),
                  )).toList(),
                  onChanged: _onCameraChanged,
                ),
              ),
              Expanded(
                child: Stack(
                  children: [
                    if (cameraId == 0 && _videoElement != null)
                      HtmlElementView(viewType: 'webcamVideo'),
                    if (cameraId != 0)
                      Center(child: Icon(Icons.camera_alt, size: 100, color: Colors.grey[300])),
                    IgnorePointer(
                      child: CustomPaint(
                        size: Size(videoWidth.toDouble(), videoHeight.toDouble()),
                        painter: DetectionPainter(detections),
                      ),
                    ),
                    if (_loading)
                      Center(child: CircularProgressIndicator()),
                    Positioned(
                      left: 0, right: 0, bottom: 8,
                      child: Row(
                        mainAxisAlignment: MainAxisAlignment.center,
                        children: [
                          ElevatedButton(
                            onPressed: _live ? null : _startLiveDetection,
                            child: Text("Start Live"),
                          ),
                          SizedBox(width: 16),
                          ElevatedButton(
                            onPressed: _live ? _stopLiveDetection : null,
                            child: Text("Stop"),
                          ),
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
    );
  }
}

class DetectionPainter extends CustomPainter {
  final List detections;
  DetectionPainter(this.detections);

  @override
  void paint(Canvas canvas, Size size) {
    final paintBox = Paint()
      ..strokeWidth = 3
      ..style = PaintingStyle.stroke;

    for (var det in detections) {
      final box = det['box'];
      final hasAccess = det['has_access'] ?? false;
      paintBox.color = hasAccess ? Colors.green : Colors.red;

      // Draw rectangle
      final rect = Rect.fromLTRB(
        (box[0] as int).toDouble(),
        (box[1] as int).toDouble(),
        (box[2] as int).toDouble(),
        (box[3] as int).toDouble(),
      );
      canvas.drawRect(rect, paintBox);

      // Draw label background
      final textSpan = TextSpan(
        text: det['name'] != null
            ? "${det['name']}${hasAccess ? '' : ' (No Access)'}"
            : '',
        style: TextStyle(color: Colors.white, fontSize: 16, backgroundColor: paintBox.color),
      );
      final textPainter = TextPainter(
        text: textSpan,
        textDirection: TextDirection.ltr,
      );
      textPainter.layout();
      textPainter.paint(canvas, Offset(rect.left, rect.top - 20));
    }
  }

  @override
  bool shouldRepaint(covariant DetectionPainter oldDelegate) =>
      oldDelegate.detections != detections;
}
