import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:camera/camera.dart';
import 'register_user_screen.dart';
import 'users_list_screen.dart';
import 'recognition_reports_screen.dart';
import 'attendance_screen.dart';
import 'attendance_reports_screen.dart';
import 'login_screen.dart';

// Define a class to hold menu item data
class MenuItem {
  final String title;
  final IconData icon;
  final Color color;
  final VoidCallback onTap;

  MenuItem({required this.title, required this.icon, required this.color, required this.onTap});
}

class HomeScreen extends StatefulWidget {
  final String userRole; // Add userRole parameter

  const HomeScreen({Key? key, required this.userRole}) : super(key: key);

  @override
  _HomeScreenState createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  @override
  void initState() {
    super.initState();
    _checkAuthentication();
  }

  Future<void> _checkAuthentication() async {
    final prefs = await SharedPreferences.getInstance();
    final accessToken = prefs.getString('access_token');
    
    if (accessToken == null) {
      // No token found, redirect to login
      Navigator.pushAndRemoveUntil(
        context,
        MaterialPageRoute(builder: (context) => LoginScreen()),
        (Route<dynamic> route) => false,
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    final double cardPadding = 24;
    final double minCardSize = 150;

    // Define menu items based on role
    List<MenuItem> menuItems = [];

    if (widget.userRole == 'HR') {
      menuItems.add(
        MenuItem(
          title: 'Register User',
          icon: Icons.person_add,
          color: Colors.blueAccent,
          onTap: () => Navigator.push(
            context,
            MaterialPageRoute(
              builder: (context) => RegisterUserScreen(),
            ),
          ),
        ),
      );
    }

    if (widget.userRole == 'HR' || widget.userRole == 'admin') {
      menuItems.add(
        MenuItem(
          title: 'View Registered Users', // Changed from 'View App Users'
          icon: Icons.people,
          color: Colors.greenAccent,
          onTap: () => Navigator.push(
            context,
            MaterialPageRoute(
              builder: (context) => UsersListScreen(),
            ),
          ),
        ),
      );
      menuItems.add(
        MenuItem(
          title: 'Recognition Reports',
          icon: Icons.analytics,
          color: Colors.purpleAccent,
          onTap: () => Navigator.push(
            context,
            MaterialPageRoute(
              builder: (context) => RecognitionReportsScreen(),
            ),
          ),
        ),
      );
    }

    // Attendance features available to all users
    menuItems.add(
      MenuItem(
        title: 'Mark Attendance',
        icon: Icons.camera_alt,
        color: Colors.blueAccent,
        onTap: () async {
          try {
            final cameras = await availableCameras();
            Navigator.push(
              context,
              MaterialPageRoute(
                builder: (context) => AttendanceScreen(),
              ),
            );
          } catch (e) {
            ScaffoldMessenger.of(context).showSnackBar(
              SnackBar(content: Text('Error accessing camera: $e')),
            );
          }
        },
      ),
    );

    menuItems.add(
      MenuItem(
        title: 'Attendance Reports',
        icon: Icons.assignment,
        color: Colors.tealAccent,
        onTap: () => Navigator.push(
          context,
          MaterialPageRoute(
            builder: (context) => AttendanceReportsScreen(),
          ),
        ),
      ),
    );

    // Settings is available to all
    menuItems.add(
      MenuItem(
        title: 'Settings',
        icon: Icons.settings,
        color: Colors.orangeAccent,
        onTap: () => _showComingSoon(context),
      ),
    );

    return Scaffold(
      appBar: AppBar(
        title: Text('Face Recognition System', style: TextStyle(color: Colors.white)),
        backgroundColor: Theme.of(context).appBarTheme.backgroundColor,
        centerTitle: true,
        elevation: 4,
        actions: [
          IconButton(
            icon: Icon(Icons.logout, color: Colors.white),
            onPressed: () async {
              final prefs = await SharedPreferences.getInstance();
              await prefs.remove('access_token');
              await prefs.remove('token_type');
              await prefs.remove('user_role');
              await prefs.remove('user_id');
              await prefs.remove('username');

              Navigator.pushAndRemoveUntil(
                context,
                MaterialPageRoute(builder: (context) => LoginScreen()),
                (Route<dynamic> route) => false,
              );
            },
          ),
        ],
      ),
      body: LayoutBuilder(
        builder: (context, constraints) {
          // Adjust cardSize dynamically based on available width and number of cards
          double calculatedCardSize = ((constraints.maxWidth - (cardPadding * (menuItems.length + 1))) / menuItems.length).clamp(minCardSize, 250);
          
          // Apply calculatedCardSize to all cards
          List<Widget> adjustedMenuCards = menuItems.map((item) {
            return _buildMenuCard(
              context,
              item.title,
              item.icon,
              item.color,
              item.onTap,
              size: calculatedCardSize,
            );
          }).toList();


          return SingleChildScrollView(
            physics: NeverScrollableScrollPhysics(),
            child: Padding(
              padding: EdgeInsets.symmetric(vertical: 24, horizontal: cardPadding),
              child: Column(
                children: [
                  Card(
                    elevation: 3,
                    color: Theme.of(context).cardColor,
                    child: Padding(
                      padding: EdgeInsets.symmetric(vertical: 20.0, horizontal: 8),
                      child: Column(
                        children: [
                          Icon(Icons.face, size: 40, color: Colors.indigoAccent),
                          SizedBox(height: 8),
                          Text(
                            'Face Recognition System',
                            style: TextStyle(
                              fontSize: 20,
                              fontWeight: FontWeight.bold,
                              color: Colors.white,
                            ),
                          ),
                          SizedBox(height: 4),
                          Text(
                            'Manage users and perform face recognition',
                            style: TextStyle(
                              fontSize: 13,
                              color: Colors.white70,
                            ),
                            textAlign: TextAlign.center,
                          ),
                        ],
                      ),
                    ),
                  ),
                  SizedBox(height: 32),
                  Wrap( // Use Wrap for flexible layout
                    alignment: WrapAlignment.center,
                    spacing: cardPadding, // Horizontal spacing
                    runSpacing: cardPadding, // Vertical spacing
                    children: adjustedMenuCards, // Use the dynamically generated menu cards
                  ),
                ],
              ),
            ),
          );
        },
      ),
    );
  }

  Widget _buildMenuCard(
    BuildContext context,
    String title,
    IconData icon,
    Color color,
    VoidCallback onTap, {
    double size = 180,
  }) {
    return SizedBox(
      width: size,
      height: size,
      child: Card(
        color: Theme.of(context).cardColor,
        elevation: 5,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(14),
        ),
        shadowColor: Colors.black54,
        child: InkWell(
          onTap: onTap,
          borderRadius: BorderRadius.circular(12),
          child: Padding(
            padding: EdgeInsets.all(12.0),
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Icon(icon, size: 36, color: color),
                SizedBox(height: 16),
                Text(
                  title,
                  style: TextStyle(
                    fontSize: 15,
                    fontWeight: FontWeight.w600,
                    color: Colors.white, // WHITE TEXT!
                  ),
                  textAlign: TextAlign.center,
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }

  void _showComingSoon(BuildContext context) {
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        backgroundColor: const Color(0xFF232338),
        title: Text('Coming Soon', style: TextStyle(color: Colors.white)),
        content: Text('This feature will be available in a future update.',
            style: TextStyle(color: Colors.white70)),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: Text('OK', style: TextStyle(color: Colors.blueAccent)),
          ),
        ],
      ),
    );
  }
}
