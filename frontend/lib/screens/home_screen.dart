import 'package:flutter/material.dart';

// Model for emoji menu
class _MenuItem {
  final String emoji;
  final String title;
  final String route;
  _MenuItem(this.emoji, this.title, this.route);
}

class HomeScreen extends StatefulWidget {
  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  int hoveredIndex = -1;

  @override
  Widget build(BuildContext context) {
    final currentRoute = ModalRoute.of(context)?.settings.name ?? '/';

    final menuItems = [
      _MenuItem('📝', 'Register User', '/register'),
      _MenuItem('🧑‍🤝‍🧑', 'All Users', '/users'),
      _MenuItem('🕵️‍♂️', 'Face Recognition', '/face'),
      _MenuItem('🗒️', 'Face Logs', '/face-logs'),
      _MenuItem('🛡️', 'Face Recognition with Intrusion', '/face-intrusion'),
      _MenuItem('📋', 'Face Logs with Intrusion', '/face-logs-intrusion'),
      _MenuItem('🚘', 'License Plate Recognition', '/lp'),
      _MenuItem('🧩', 'Object Recognition', '/object-detection'),
    ];

    return Scaffold(
      body: Row(
        children: [
          // Sidebar with scroll
          Container(
            width: 250,
            color: Color(0xFF1E1E2D),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.center,
              children: [
                SizedBox(height: 36),
                // Logo
                Container(
                  height: 60,
                  alignment: Alignment.center,
                  child: Text(
                    'Innovorex',
                    style: TextStyle(
                      color: Colors.white,
                      fontSize: 24,
                      fontWeight: FontWeight.w800,
                      letterSpacing: 1.5,
                    ),
                  ),
                ),
                SizedBox(height: 6),
                // FACE AI label and line
                Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 6),
                  child: Column(
                    children: [
                      Text(
                        "FACE AI",
                        style: TextStyle(
                          color: Colors.white70,
                          fontWeight: FontWeight.bold,
                          fontSize: 13,
                          letterSpacing: 1.1,
                        ),
                      ),
                      Divider(
                        color: Colors.white24,
                        thickness: 1,
                        height: 12,
                      ),
                    ],
                  ),
                ),
                // Menu Items with ScrollBar
                Expanded(
                  child: Scrollbar(
                    thumbVisibility: true,
                    child: ListView.builder(
                      itemCount: menuItems.length,
                      itemBuilder: (context, i) {
                        final item = menuItems[i];
                        final isActive = currentRoute == item.route;
                        final isHovered = hoveredIndex == i;
                        return MouseRegion(
                          onEnter: (_) => setState(() => hoveredIndex = i),
                          onExit: (_) => setState(() => hoveredIndex = -1),
                          child: InkWell(
                            onTap: () {
                              if (!isActive) Navigator.pushNamed(context, item.route);
                            },
                            borderRadius: BorderRadius.circular(10),
                            child: Container(
                              margin: EdgeInsets.symmetric(vertical: 3, horizontal: 7),
                              decoration: BoxDecoration(
                                color: isActive
                                    ? Colors.white.withOpacity(0.13)
                                    : isHovered
                                        ? Colors.white.withOpacity(0.07)
                                        : Colors.transparent,
                                borderRadius: BorderRadius.circular(10),
                                border: isActive
                                    ? Border.all(color: Color(0xFF4F82F7), width: 2)
                                    : isHovered
                                        ? Border.all(
                                            color: Color(0xFF4F82F7).withOpacity(0.65), width: 1)
                                        : null,
                              ),
                              child: Padding(
                                padding: const EdgeInsets.symmetric(vertical: 9, horizontal: 15),
                                child: Row(
                                  children: [
                                    Text(
                                      item.emoji,
                                      style: TextStyle(fontSize: 24),
                                    ),
                                    SizedBox(width: 18),
                                    Flexible(
                                      child: Text(
                                        item.title,
                                        style: TextStyle(
                                          color: isActive
                                              ? Color(0xFF4F82F7)
                                              : isHovered
                                                  ? Colors.white
                                                  : Colors.white,
                                          fontSize: 15,
                                          fontWeight: isActive ? FontWeight.bold : FontWeight.normal,
                                        ),
                                        maxLines: 2,
                                        softWrap: true,
                                        overflow: TextOverflow.ellipsis,
                                      ),
                                    ),
                                  ],
                                ),
                              ),
                            ),
                          ),
                        );
                      },
                    ),
                  ),
                ),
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
                          CircleAvatar(child: Icon(Icons.person)),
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
                // Main Content Area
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
}