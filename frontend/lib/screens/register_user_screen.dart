import 'dart:convert';
import 'dart:html' as html;
import 'package:flutter/material.dart';
import 'dart:ui_web' as ui_web;
import 'package:http/http.dart' as http;

class RegisterUserScreen extends StatefulWidget {
  @override
  _RegisterUserScreenState createState() => _RegisterUserScreenState();
}

class _RegisterUserScreenState extends State<RegisterUserScreen> {
  final _formKey = GlobalKey<FormState>();
  String _name = '';
  String _message = '';
  int videoWidth = 640, videoHeight = 480;
  html.VideoElement? _videoElement;
  List<String> _capturedImages = [];
  bool _loading = false;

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
      'registerWebcamVideo',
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

  Future<void> _captureImage() async {
    if (_videoElement == null || _capturedImages.length >= 5) return;

    final canvas = html.CanvasElement(
      width: _videoElement!.videoWidth,
      height: _videoElement!.videoHeight,
    );
    final ctx = canvas.context2D;
    ctx.drawImage(_videoElement!, 0, 0);

    String base64Image = canvas.toDataUrl('image/jpeg');
    setState(() {
      _capturedImages.add(base64Image);
    });
  }

  Future<void> _registerUser() async {
    setState(() => _loading = true);
    final url = Uri.parse('http://207.180.240.202:6966/User_Registration_From_Images');
    final response = await http.post(
      url,
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({'name': _name, 'images': _capturedImages}),
    );
    setState(() {
      if (response.statusCode == 200) {
        _message = jsonDecode(response.body)['message'];
        _capturedImages.clear();
      } else {
        _message = jsonDecode(response.body)['detail'] ?? 'Error';
      }
      _loading = false;
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text('Register User')),
      body: LayoutBuilder(
        builder: (context, constraints) {
          return SingleChildScrollView(
            child: ConstrainedBox(
              constraints: BoxConstraints(minHeight: constraints.maxHeight),
              child: Center(
                child: Form(
                  key: _formKey,
                  child: Column(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      SizedBox(height: 24),
                      // Webcam Frame
                      SizedBox(
                        width: videoWidth.toDouble(),
                        height: videoHeight.toDouble(),
                        child: _videoElement != null
                            ? HtmlElementView(viewType: 'registerWebcamVideo')
                            : Center(child: Text('Loading webcam...')),
                      ),
                      SizedBox(height: 16),
                      Row(
                        mainAxisAlignment: MainAxisAlignment.center,
                        children: [
                          ElevatedButton(
                            child: Text('Capture (${_capturedImages.length}/5)'),
                            onPressed: _capturedImages.length < 5 ? _captureImage : null,
                          ),
                          SizedBox(width: 16),
                          if (_loading) CircularProgressIndicator(),
                        ],
                      ),
                      if (_capturedImages.isNotEmpty)
                        Padding(
                          padding: const EdgeInsets.symmetric(vertical: 12.0),
                          child: SizedBox(
                            height: 80,
                            child: ListView.separated(
                              scrollDirection: Axis.horizontal,
                              itemCount: _capturedImages.length,
                              itemBuilder: (context, idx) =>
                                  Image.memory(
                                    base64Decode(_capturedImages[idx].split(',').last),
                                    width: 70, height: 70,
                                  ),
                              separatorBuilder: (_, __) => SizedBox(width: 8),
                            ),
                          ),
                        ),
                      Padding(
                        padding: const EdgeInsets.symmetric(horizontal: 40, vertical: 4),
                        child: TextFormField(
                          decoration: InputDecoration(labelText: 'User Name'),
                          onChanged: (val) => _name = val,
                          validator: (val) => val!.isEmpty ? 'Enter a name' : null,
                        ),
                      ),
                      SizedBox(height: 8),
                      ElevatedButton(
                        child: Text('Register'),
                        onPressed: () {
                          if (_formKey.currentState!.validate() && _capturedImages.length == 5) {
                            _registerUser();
                          } else {
                            setState(() => _message = 'Capture 5 images before registering.');
                          }
                        },
                      ),
                      SizedBox(height: 16),
                      Text(_message, style: TextStyle(color: Colors.green)),
                      SizedBox(height: 24),
                    ],
                  ),
                ),
              ),
            ),
          );
        },
      ),
    );
  }
}
