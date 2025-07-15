import 'dart:async';
import 'dart:convert';
import 'dart:html' as html;
import 'package:flutter/material.dart';
import 'dart:ui_web' as ui_web;
import 'package:http/http.dart' as http;

class ObjectDetectionScreen extends StatefulWidget {
  @override
  State<ObjectDetectionScreen> createState() => _ObjectDetectionScreenState();
}

class _ObjectDetectionScreenState extends State<ObjectDetectionScreen> {
  html.VideoElement? _videoElement;
  Timer? _timer;
  bool _live = false;
  List detections = [];
  bool _loading = false;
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
      'objectWebcam',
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
    _timer = Timer.periodic(Duration(milliseconds: 1200), (_) => _captureAndSend());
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

      final url = Uri.parse('http://207.180.240.202:6966/Object_Detection_From_Image');
      final payload = jsonEncode({
        'image': base64Image,
      });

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
      appBar: AppBar(title: Text('Object Detection Live')),
      body: Center(
        child: SizedBox(
          width: videoWidth.toDouble(),
          height: videoHeight.toDouble(),
          child: Stack(
            children: [
              HtmlElementView(viewType: 'objectWebcam'),
              IgnorePointer(
                child: CustomPaint(
                  size: Size(videoWidth.toDouble(), videoHeight.toDouble()),
                  painter: ObjectDetectionPainter(detections),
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
      ),
    );
  }
}

class ObjectDetectionPainter extends CustomPainter {
  final List detections;
  ObjectDetectionPainter(this.detections);

  @override
  void paint(Canvas canvas, Size size) {
    final paintBox = Paint()
      ..strokeWidth = 3
      ..color = Colors.blue
      ..style = PaintingStyle.stroke;

    for (var det in detections) {
      final box = det['box'];
      final label = det['label'];
      final conf = (det['confidence'] as double).toStringAsFixed(2);

      final rect = Rect.fromLTRB(
        (box[0] as int).toDouble(),
        (box[1] as int).toDouble(),
        (box[2] as int).toDouble(),
        (box[3] as int).toDouble(),
      );
      canvas.drawRect(rect, paintBox);

      final textSpan = TextSpan(
        text: "$label ($conf)",
        style: TextStyle(color: Colors.white, fontSize: 14, backgroundColor: Colors.blue),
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
  bool shouldRepaint(covariant ObjectDetectionPainter oldDelegate) =>
      oldDelegate.detections != detections;
}
