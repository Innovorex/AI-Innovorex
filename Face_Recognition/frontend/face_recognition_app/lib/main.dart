import 'package:flutter/material.dart';
import 'screens/home_screen.dart';

void main() {
  runApp(MyApp());
}

class MyApp extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Face Recognition System',
      debugShowCheckedModeBanner: false,
      theme: ThemeData.dark().copyWith(
        scaffoldBackgroundColor: Colors.black,
        cardColor: Color(0xFF18191A), // even darker
        dialogBackgroundColor: Color(0xFF232338),
        appBarTheme: AppBarTheme(
          backgroundColor: Color(0xFF232338),
          foregroundColor: Colors.white,
          elevation: 4,
        ),
        colorScheme: ColorScheme.dark(
          primary: Colors.indigo[700]!,
          secondary: Colors.indigoAccent,
          surface: Color(0xFF232338),
          background: Colors.black,
        ),
      ),
      home: HomeScreen(),
    );
  }
}
