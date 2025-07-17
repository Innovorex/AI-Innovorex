import 'package:flutter/material.dart';
import 'screens/home_screen.dart';
import 'screens/register_user_screen.dart';
import 'screens/all_users_screen.dart';
import 'screens/face_recognition_screen_with_intrusion.dart';
import 'screens/face_logs_screen_with_intrusion.dart';
import 'screens/lp_detection_screen.dart';
import 'screens/lp_logs_screen.dart';
import 'screens/object_detection_screen.dart';
import 'screens/face_logs_screen.dart';
import 'screens/face_recognition_screen.dart';

void main() {
  runApp(FaceLPApp());
}

class FaceLPApp extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Recognition',
      theme: ThemeData(primarySwatch: Colors.blue),
      initialRoute: '/',
      routes: {
        '/': (context) => HomeScreen(),
        '/register': (context) => RegisterUserScreen(),
        '/users': (context) => AllUsersScreen(),
        '/face': (context) => FaceRecognitionScreen(),
        '/face-logs': (context) => FaceLogsScreen(),
        '/face-intrusion': (context) => FaceRecognitionScreenWithIntrusion(),
        '/face-intrusion-logs': (context) => FaceLogsScreenWithIntrusion(),
        '/lp': (context) => LpDetectionScreen(),
        '/lp-logs': (context) => LpLogsScreen(),
        '/object-detection': (context) => ObjectDetectionScreen(),
      },
    );
  }
}
