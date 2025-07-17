import 'dart:async';
import 'dart:convert';
import 'dart:html' as html;
import 'package:flutter/material.dart';
import 'dart:ui_web' as ui_web;
import 'package:http/http.dart' as http;

class LpDetectionScreen extends StatefulWidget {
  @override
  State<LpDetectionScreen> createState() => _LpDetectionScreenState();
}

class _LpDetectionScreenState extends State<LpDetectionScreen> {
  html.VideoElement? _videoElement;
  Timer? _timer;
  bool _live = false;
  List plates = [];
  bool _loading = false;
  int cameraId = 0;
  int videoWidth = 640, videoHeight = 480;

  @override
  void initState() {
    super.initState();
    _initCamera();
  }

  void _initCamera() async {
    _videoElement = html.VideoElement()
      ..autoplay = true
      ..width = videoWidth
      ..height = videoHeight;

    ui_web.platformViewRegistry.registerViewFactory(
      'lpWebcamVideo',
      (int viewId) => _videoElement!,
    );

    try {
      final stream = await html.window.navigator.mediaDevices!.getUserMedia({'video': true});
      _videoElement!.srcObject = stream;
      setState(() {});
    } catch (e) {
      print('Error accessing webcam: $e');
    }
  }

  void _startLiveDetection() {
    if (_live || _videoElement == null) return;
    _live = true;
    _timer = Timer.periodic(Duration(milliseconds: 900), (_) => _captureAndSend());
    setState(() {});
  }

  void _stopLiveDetection() {
    _live = false;
    _timer?.cancel();
    setState(() {});
  }

  Future<void> _captureAndSend() async {
    if (_videoElement == null || _loading) return;
    if (_videoElement!.videoWidth == 0 || _videoElement!.videoHeight == 0) {
      print("Video not ready, skipping frame.");
      return;
    }
    setState(() => _loading = true);

    try {
      final canvas = html.CanvasElement(
        width: _videoElement!.videoWidth,
        height: _videoElement!.videoHeight,
      );
      final ctx = canvas.context2D;
      ctx.drawImage(_videoElement!, 0, 0);

      String base64Image = canvas.toDataUrl('image/jpeg');

      final url = Uri.parse('http://207.180.240.202:6966/LP_Detection_From_Image');
      final payload = jsonEncode({
        'image': base64Image,
        'camera_id': cameraId,
      });

      final response = await http.post(
        url,
        headers: {'Content-Type': 'application/json'},
        body: payload,
      );

      if (response.statusCode == 200) {
        final jsonResponse = jsonDecode(response.body);
        print("Backend response: $jsonResponse"); // Debug print!
        setState(() {
          plates = jsonResponse["plates"];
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
      appBar: AppBar(title: Text('License Plate Detection Live')),
      body: Center(
        child: SizedBox(
          width: videoWidth.toDouble(),
          height: videoHeight.toDouble(),
          child: Stack(
            children: [
              // Webcam video
              HtmlElementView(viewType: 'lpWebcamVideo'),
              // Drawing bounding boxes and labels
              IgnorePointer(
                child: CustomPaint(
                  size: Size(videoWidth.toDouble(), videoHeight.toDouble()),
                  painter: PlateDetectionPainter(plates),
                ),
              ),
              // Loading spinner
              if (_loading)
                Center(child: CircularProgressIndicator()),
              // Start/Stop buttons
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
      ),
    );
  }
}

/// Painter class to draw plates on top of video
class PlateDetectionPainter extends CustomPainter {
  final List plates;
  PlateDetectionPainter(this.plates);

  @override
  void paint(Canvas canvas, Size size) {
    final paintBox = Paint()
      ..strokeWidth = 3
      ..style = PaintingStyle.stroke;
    for (var plate in plates) {
      final box = plate['bounding_box'];
      final number = plate['plate_number'] ?? '';
      // Debug print
      print("Drawing box: $box, plate: '$number'");

      // Use blue for detected plates, red if no plate
      paintBox.color = (number != null && number.toString().trim().isNotEmpty)
        ? Colors.blue : Colors.red;

      final rect = Rect.fromLTRB(
        (box[0] as int).toDouble(),
        (box[1] as int).toDouble(),
        (box[2] as int).toDouble(),
        (box[3] as int).toDouble(),
      );
      canvas.drawRect(rect, paintBox);

      // Draw plate number or "No Plate"
      final textSpan = TextSpan(
        text: (number != null && number.toString().trim().isNotEmpty) ? number : "No Plate",
        style: TextStyle(color: Colors.black, fontSize: 18, backgroundColor: Colors.white),
      );
      final textPainter = TextPainter(
        text: textSpan,
        textDirection: TextDirection.ltr,
      );
      textPainter.layout();
      textPainter.paint(canvas, Offset(rect.left, rect.top - 24));
    }
  }

  @override
  bool shouldRepaint(covariant PlateDetectionPainter oldDelegate) =>
      oldDelegate.plates != plates;
}
