import 'package:flutter/material.dart';

class HomeScreen extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Row(
        children: [
          // Sidebar
          Container(
            width: 250,
            color: Color(0xFF1E1E2D),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.center,
              children: [
                SizedBox(height: 40),
                // Logo
                Container(
                  height: 80,
                  alignment: Alignment.center,
                  child: Text(
                    'Innovorex',
                    style: TextStyle(
                      color: Colors.white,
                      fontSize: 26,
                      fontWeight: FontWeight.w800,
                      letterSpacing: 1.5,
                    ),
                  ),
                ),
                SizedBox(height: 20),
                // Menu Items with navigation
                _buildMenuItem(context, Icons.person_add_alt_1, 'Register User', '/register'),
                _buildMenuItem(context, Icons.supervised_user_circle, 'All Users', '/users'),
                _buildMenuItem(context, Icons.face_retouching_natural, 'Face Recognition', '/face'),
                _buildMenuItem(context, Icons.assignment_turned_in, 'Face Logs', '/face-logs'),
                _buildMenuItem(context, Icons.directions_car_filled, 'License Plate Detection', '/lp'),
                _buildMenuItem(context, Icons.list_alt, 'License Plate Logs', '/lp-logs'),
                // --- Add Object Detection and Logs ---
                _buildMenuItem(context, Icons.extension, 'Object Detection', '/object-detection'),
                _buildMenuItem(context, Icons.receipt_long, 'Object Logs', '/object-logs'),
              ],
            ),
          ),
          // Main Content
          Expanded(
            child: Column(
              children: [
                // Top Bar
                Container(
                  height: 60,
                  color: Colors.white,
                  child: Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      Padding(
                        padding: const EdgeInsets.all(8.0),
                        child: Text(
                          'Recognition',
                          style: TextStyle(
                            fontSize: 24,
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                      ),
                      Row(
                        children: [
                          CircleAvatar(
                            child: Icon(Icons.person),
                          ),
                          SizedBox(width: 10),
                          Text('Username'),
                          SizedBox(width: 20),
                          IconButton(
                            icon: Icon(Icons.logout),
                            onPressed: () {},
                          ),
                          SizedBox(width: 20),
                        ],
                      ),
                    ],
                  ),
                ),
                // Dashboard Content
                Expanded(
                  child: Container(
                    color: Color(0xFFF5F5F5),
                    child: Center(
                      child: Text(
                        'Welcome to the Dashboard!',
                        style: TextStyle(
                          fontSize: 32,
                          fontWeight: FontWeight.bold,
                        ),
                      ),
                    ),
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildMenuItem(BuildContext context, IconData icon, String title, String route) {
    return InkWell(
      onTap: () {
        Navigator.pushNamed(context, route);
      },
      child: Padding(
        padding: const EdgeInsets.symmetric(vertical: 10, horizontal: 20),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Icon(icon, color: Colors.white),
            SizedBox(width: 20),
            Flexible(
              child: Text(
                title,
                style: TextStyle(
                  color: Colors.white,
                  fontSize: 15,
                ),
                maxLines: 2,
                softWrap: true,
                overflow: TextOverflow.ellipsis,
              ),
            ),
          ],
        ),
      ),
    );
  }
}
