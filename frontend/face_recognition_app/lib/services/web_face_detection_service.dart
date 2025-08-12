import 'dart:async';
import 'dart:convert';
import 'dart:html' as html;
import 'dart:js' as js;
import 'dart:typed_data';
import 'package:flutter/foundation.dart';

/// Web-specific face detection service using MediaPipe
class WebFaceDetectionService {
  static const String _channelName = 'web_face_detection';
  
  StreamController<Uint8List>? _faceDetectedController;
  Stream<Uint8List>? _faceDetectedStream;
  
  bool _isInitialized = false;
  bool _isRunning = false;
  
  /// Initialize the face detection service
  Future<bool> initialize() async {
    if (!kIsWeb) {
      print('WebFaceDetectionService: Not running on web platform');
      return false;
    }
    
    try {
      print('WebFaceDetectionService: Initializing...');
      
      // Initialize stream controller
      _faceDetectedController = StreamController<Uint8List>.broadcast();
      _faceDetectedStream = _faceDetectedController!.stream;
      
      // Set up message listener for face detection results
      _setupMessageListener();
      
      // Set up JavaScript callback
      _setupJavaScriptCallback();
      
      _isInitialized = true;
      print('WebFaceDetectionService: Initialized successfully');
      return true;
      
    } catch (e) {
      print('WebFaceDetectionService: Initialization failed - $e');
      return false;
    }
  }
  
  /// Start face detection
  Future<bool> startDetection() async {
    if (!_isInitialized) {
      final initialized = await initialize();
      if (!initialized) {
        return false;
      }
    }
    
    try {
      print('WebFaceDetectionService: Starting face detection...');
      
      // Call JavaScript function to start detection
      final result = await _callJavaScriptFunction('startFaceDetection');
      
      if (result == true) {
        _isRunning = true;
        print('WebFaceDetectionService: Face detection started');
        return true;
      } else {
        print('WebFaceDetectionService: Failed to start face detection');
        return false;
      }
      
    } catch (e) {
      print('WebFaceDetectionService: Error starting detection - $e');
      return false;
    }
  }
  
  /// Stop face detection
  Future<bool> stopDetection() async {
    try {
      print('WebFaceDetectionService: Stopping face detection...');
      
      // Call JavaScript function to stop detection
      final result = await _callJavaScriptFunction('stopFaceDetection');
      
      _isRunning = false;
      print('WebFaceDetectionService: Face detection stopped');
      return true;
      
    } catch (e) {
      print('WebFaceDetectionService: Error stopping detection - $e');
      return false;
    }
  }
  
  /// Get stream of detected faces (as image bytes)
  Stream<Uint8List>? get faceDetectedStream => _faceDetectedStream;
  
  /// Check if service is running
  bool get isRunning => _isRunning;
  
  /// Check if service is initialized
  bool get isInitialized => _isInitialized;
  
  /// Get detection statistics
  Future<Map<String, dynamic>> getStats() async {
    try {
      final stats = await _callJavaScriptFunction('getFaceDetectionStats');
      return Map<String, dynamic>.from(stats ?? {});
    } catch (e) {
      print('WebFaceDetectionService: Error getting stats - $e');
      return {};
    }
  }
  
  /// Setup message listener for communication with JavaScript
  void _setupMessageListener() {
    html.window.addEventListener('message', (html.Event event) {
      final messageEvent = event as html.MessageEvent;
      final data = messageEvent.data;
      
      if (data is Map && data['type'] == 'face_detected') {
        _handleFaceDetected(data['data']);
      }
    });
  }
  
  /// Setup JavaScript callback for face detection
  void _setupJavaScriptCallback() {
    try {
      // Set up callback function in JavaScript context
      js.context['flutterFaceDetectedCallback'] = (String base64Data) {
        _handleFaceDetected(base64Data);
      };
      
      // Register callback with MediaPipe service
      if (js.context.hasProperty('setFaceDetectedCallback')) {
        js.context.callMethod('setFaceDetectedCallback', [
          js.allowInterop((String base64Data) {
            _handleFaceDetected(base64Data);
          })
        ]);
      }
      
    } catch (e) {
      print('WebFaceDetectionService: Error setting up JS callback - $e');
    }
  }
  
  /// Handle face detection result from JavaScript
  void _handleFaceDetected(dynamic base64Data) {
    try {
      if (base64Data is String && base64Data.isNotEmpty) {
        print('WebFaceDetectionService: Face detected, processing image...');
        
        // Convert base64 to bytes
        final bytes = base64Decode(base64Data);
        
        // Send to stream listeners
        _faceDetectedController?.add(bytes);
        
        print('WebFaceDetectionService: Face image sent to stream (${bytes.length} bytes)');
      }
    } catch (e) {
      print('WebFaceDetectionService: Error processing face detection - $e');
    }
  }
  
  /// Call JavaScript function and return result
  Future<dynamic> _callJavaScriptFunction(String functionName, [List? args]) async {
    try {
      // Check if function exists
      if (!js.context.hasProperty(functionName)) {
        print('WebFaceDetectionService: JavaScript function $functionName not found');
        return null;
      }
      
      // Call function
      final result = js.context.callMethod(functionName, args ?? []);
      
      // Handle Promise results
      if (result != null && js.context['Promise'] != null) {
        // For async functions that return promises
        return await _convertJSPromise(result);
      }
      
      return result;
      
    } catch (e) {
      print('WebFaceDetectionService: Error calling JS function $functionName - $e');
      return null;
    }
  }
  
  /// Convert JavaScript Promise to Dart Future
  Future<dynamic> _convertJSPromise(dynamic jsPromise) {
    final completer = Completer<dynamic>();
    
    try {
      // Setup promise handlers
      final onResolve = js.allowInterop((result) {
        if (!completer.isCompleted) {
          completer.complete(result);
        }
      });
      
      final onReject = js.allowInterop((error) {
        if (!completer.isCompleted) {
          completer.completeError('JS Promise rejected: $error');
        }
      });
      
      // Attach handlers to promise
      js.context.callMethod('Promise.resolve', [jsPromise])
          .callMethod('then', [onResolve, onReject]);
          
    } catch (e) {
      completer.completeError('Error converting JS Promise: $e');
    }
    
    return completer.future;
  }
  
  /// Dispose of resources
  void dispose() {
    print('WebFaceDetectionService: Disposing...');
    
    stopDetection();
    _faceDetectedController?.close();
    _faceDetectedController = null;
    _faceDetectedStream = null;
    _isInitialized = false;
    _isRunning = false;
  }
}