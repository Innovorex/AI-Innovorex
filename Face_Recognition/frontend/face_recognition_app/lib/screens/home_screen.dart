import 'package:flutter/material.dart';
import 'register_user_screen.dart';
import 'users_list_screen.dart';
import 'recognition_reports_screen.dart';

class HomeScreen extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    final double cardPadding = 24;
    final double minCardSize = 150;

    return Scaffold(
      appBar: AppBar(
        title: Text('Face Recognition System', style: TextStyle(color: Colors.white)),
        backgroundColor: Theme.of(context).appBarTheme.backgroundColor,
        centerTitle: true,
        elevation: 4,
      ),
      body: LayoutBuilder(
        builder: (context, constraints) {
          double totalSpacing = cardPadding * 5;
          double cardSize = ((constraints.maxWidth - totalSpacing) / 4).clamp(minCardSize, 250);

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
                  Row(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      _buildMenuCard(
                        context,
                        'Register User',
                        Icons.person_add,
                        Colors.blueAccent,
                        () => Navigator.push(
                          context,
                          MaterialPageRoute(
                            builder: (context) => RegisterUserScreen(),
                          ),
                        ),
                        size: cardSize,
                      ),
                      SizedBox(width: cardPadding),
                      _buildMenuCard(
                        context,
                        'View Users',
                        Icons.people,
                        Colors.greenAccent,
                        () => Navigator.push(
                          context,
                          MaterialPageRoute(
                            builder: (context) => UsersListScreen(),
                          ),
                        ),
                        size: cardSize,
                      ),
                      SizedBox(width: cardPadding),
                      _buildMenuCard(
                        context,
                        'Recognition Reports',
                        Icons.analytics,
                        Colors.purpleAccent,
                        () => Navigator.push(
                          context,
                          MaterialPageRoute(
                            builder: (context) => RecognitionReportsScreen(),
                          ),
                        ),
                        size: cardSize,
                      ),
                      SizedBox(width: cardPadding),
                      _buildMenuCard(
                        context,
                        'Settings',
                        Icons.settings,
                        Colors.orangeAccent,
                        () => _showComingSoon(context),
                        size: cardSize,
                      ),
                    ],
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
        backgroundColor: Theme.of(context).dialogBackgroundColor,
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
