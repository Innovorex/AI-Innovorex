import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'dashboard_screen.dart';
import 'employee_dashboard_screen.dart';
import 'register_user_screen.dart';
import 'users_list_screen.dart';
import 'recognition_reports_screen.dart';
import 'attendance_screen.dart';
import 'attendance_reports_screen.dart';
import 'login_screen.dart';

class MainLayout extends StatefulWidget {
  final String userRole;

  const MainLayout({Key? key, required this.userRole}) : super(key: key);

  @override
  _MainLayoutState createState() => _MainLayoutState();
}

class _MainLayoutState extends State<MainLayout> {
  String _currentPage = 'dashboard';
  bool _isCollapsed = false;

  final Map<String, Map<String, dynamic>> _menuItems = {
    'dashboard': {
      'label': 'Dashboard',
      'icon': Icons.dashboard,
      'description': 'Welcome to FaceGuard Pro',
    },
    'register': {
      'label': 'Register User',
      'icon': Icons.person_add,
      'description': 'Register new users for face recognition',
    },
    'users': {
      'label': 'All Users',
      'icon': Icons.people,
      'description': 'Manage registered users',
    },
    'recognition': {
      'label': 'Recognition Reports',
      'icon': Icons.analytics,
      'description': 'View recognition activity logs',
    },
    'attendance': {
      'label': 'Mark Attendance',
      'icon': Icons.access_time,
      'description': 'Mark attendance with face recognition',
    },
    'reports': {
      'label': 'Attendance Reports',
      'icon': Icons.bar_chart,
      'description': 'Generate and export attendance reports',
    },
    'settings': {
      'label': 'Settings',
      'icon': Icons.settings,
      'description': 'Configure system settings',
    },
  };

  @override
  void initState() {
    super.initState();
    _checkAuthentication();
  }

  Future<void> _checkAuthentication() async {
    final prefs = await SharedPreferences.getInstance();
    final accessToken = prefs.getString('access_token');
    
    if (accessToken == null) {
      Navigator.pushAndRemoveUntil(
        context,
        MaterialPageRoute(builder: (context) => LoginScreen()),
        (Route<dynamic> route) => false,
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xFFF8FAFC),
      body: Row(
        children: [
          // Sidebar
          _buildSidebar(),
          // Main Content
          Expanded(
            child: Column(
              children: [
                _buildHeader(),
                Expanded(
                  child: Container(
                    color: const Color(0xFFF8FAFC),
                    child: _buildCurrentPage(),
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildSidebar() {
    final sidebarWidth = _isCollapsed ? 80.0 : 280.0;
    
    return AnimatedContainer(
      duration: const Duration(milliseconds: 300),
      width: sidebarWidth,
      decoration: const BoxDecoration(
        color: Colors.white,
        border: Border(
          right: BorderSide(color: Color(0xFFE2E8F0), width: 1),
        ),
      ),
      child: Column(
        children: [
          // Header
          Container(
            height: 80,
            padding: const EdgeInsets.all(16),
            decoration: const BoxDecoration(
              border: Border(
                bottom: BorderSide(color: Color(0xFFE2E8F0), width: 1),
              ),
            ),
            child: Row(
              children: [
                Container(
                  width: 48,
                  height: 48,
                  decoration: BoxDecoration(
                    gradient: const LinearGradient(
                      colors: [Color(0xFF6366F1), Color(0xFF8B5CF6)],
                    ),
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: const Icon(
                    Icons.face,
                    color: Colors.white,
                    size: 24,
                  ),
                ),
                if (!_isCollapsed) ...[
                  const SizedBox(width: 12),
                  const Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: [
                        Text(
                          'FaceGuard Pro',
                          style: TextStyle(
                            fontSize: 18,
                            fontWeight: FontWeight.bold,
                            color: Color(0xFF1E293B),
                          ),
                        ),
                        Text(
                          'Recognition System',
                          style: TextStyle(
                            fontSize: 12,
                            color: Color(0xFF64748B),
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
              ],
            ),
          ),
          
          // Navigation
          Expanded(
            child: Container(
              padding: const EdgeInsets.all(16),
              child: Column(
                children: [
                  ..._getVisibleMenuItems().map((item) => _buildMenuItem(item)),
                ],
              ),
            ),
          ),
          
          // Footer
          Container(
            padding: const EdgeInsets.all(16),
            decoration: const BoxDecoration(
              border: Border(
                top: BorderSide(color: Color(0xFFE2E8F0), width: 1),
              ),
            ),
            child: Column(
              children: [
                if (!_isCollapsed) ...[
                  Row(
                    children: [
                      CircleAvatar(
                        radius: 20,
                        backgroundColor: const Color(0xFF6366F1).withOpacity(0.1),
                        child: Text(
                          widget.userRole == 'HR'
                              ? 'HR'
                              : widget.userRole == 'employee'
                                  ? 'EM'
                                  : 'AD',
                          style: const TextStyle(
                            color: Color(0xFF6366F1),
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                      ),
                      const SizedBox(width: 12),
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              widget.userRole == 'HR'
                                  ? 'HR Manager'
                                  : widget.userRole == 'employee'
                                      ? 'Employee'
                                      : 'Admin User',
                              style: const TextStyle(
                                fontSize: 14,
                                fontWeight: FontWeight.w600,
                                color: Color(0xFF1E293B),
                              ),
                            ),
                            Text(
                              widget.userRole == 'HR'
                                  ? 'Human Resources'
                                  : widget.userRole == 'employee'
                                      ? 'Employee'
                                      : 'Administrator',
                              style: const TextStyle(
                                fontSize: 12,
                                color: Color(0xFF64748B),
                              ),
                            ),
                          ],
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 12),
                ],
                GestureDetector(
                  onTap: _handleLogout,
                  child: Container(
                    width: double.infinity,
                    padding: const EdgeInsets.symmetric(vertical: 12),
                    decoration: BoxDecoration(
                      color: Colors.red.withOpacity(0.1),
                      borderRadius: BorderRadius.circular(8),
                    ),
                    child: Row(
                      mainAxisAlignment: _isCollapsed ? MainAxisAlignment.center : MainAxisAlignment.start,
                      children: [
                        if (!_isCollapsed) const SizedBox(width: 12),
                        const Icon(Icons.logout, color: Colors.red, size: 18),
                        if (!_isCollapsed) ...[
                          const SizedBox(width: 8),
                          const Text(
                            'Sign Out',
                            style: TextStyle(
                              color: Colors.red,
                              fontWeight: FontWeight.w500,
                            ),
                          ),
                        ],
                      ],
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

  Widget _buildMenuItem(MapEntry<String, Map<String, dynamic>> item) {
    final isActive = _currentPage == item.key;
    
    return Container(
      margin: const EdgeInsets.only(bottom: 8),
      child: GestureDetector(
        onTap: () => setState(() => _currentPage = item.key),
        child: Container(
          height: 48,
          padding: const EdgeInsets.symmetric(horizontal: 12),
          decoration: BoxDecoration(
            color: isActive ? const Color(0xFF6366F1) : Colors.transparent,
            borderRadius: BorderRadius.circular(8),
          ),
          child: Row(
            children: [
              Icon(
                item.value['icon'],
                color: isActive ? Colors.white : const Color(0xFF64748B),
                size: 20,
              ),
              if (!_isCollapsed) ...[
                const SizedBox(width: 12),
                Expanded(
                  child: Text(
                    item.value['label'],
                    style: TextStyle(
                      color: isActive ? Colors.white : const Color(0xFF1E293B),
                      fontWeight: isActive ? FontWeight.w600 : FontWeight.w500,
                      fontSize: 14,
                    ),
                  ),
                ),
              ],
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildHeader() {
    final currentItem = _menuItems[_currentPage];
    
    return Container(
      height: 80,
      padding: const EdgeInsets.symmetric(horizontal: 24),
      decoration: const BoxDecoration(
        color: Colors.white,
        border: Border(
          bottom: BorderSide(color: Color(0xFFE2E8F0), width: 1),
        ),
      ),
      child: Row(
        children: [
          GestureDetector(
            onTap: () => setState(() => _isCollapsed = !_isCollapsed),
            child: Container(
              padding: const EdgeInsets.all(8),
              decoration: BoxDecoration(
                color: const Color(0xFFF8FAFC),
                borderRadius: BorderRadius.circular(8),
              ),
              child: const Icon(
                Icons.menu,
                color: Color(0xFF64748B),
                size: 20,
              ),
            ),
          ),
          const SizedBox(width: 16),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Text(
                  currentItem?['label'] ?? 'Dashboard',
                  style: const TextStyle(
                    fontSize: 20,
                    fontWeight: FontWeight.bold,
                    color: Color(0xFF1E293B),
                  ),
                ),
                Text(
                  currentItem?['description'] ?? 'Welcome to FaceGuard Pro',
                  style: const TextStyle(
                    fontSize: 14,
                    color: Color(0xFF64748B),
                  ),
                ),
              ],
            ),
          ),
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
            decoration: BoxDecoration(
              color: const Color(0xFF10B981).withOpacity(0.1),
              borderRadius: BorderRadius.circular(20),
              border: Border.all(color: const Color(0xFF10B981).withOpacity(0.2)),
            ),
            child: const Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                Icon(Icons.circle, color: Color(0xFF10B981), size: 8),
                SizedBox(width: 6),
                Text(
                  'System Active',
                  style: TextStyle(
                    color: Color(0xFF10B981),
                    fontSize: 12,
                    fontWeight: FontWeight.w500,
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildCurrentPage() {
    switch (_currentPage) {
      case 'dashboard':
        // Route employees to their specific dashboard
        if (widget.userRole == 'employee') {
          return EmployeeDashboardScreen();
        } else {
          return DashboardScreen(userRole: widget.userRole);
        }
      case 'register':
        return RegisterUserScreen();
      case 'users':
        return UsersListScreen();
      case 'recognition':
        return RecognitionReportsScreen();
      case 'attendance':
        return AttendanceScreen();
      case 'reports':
        return AttendanceReportsScreen();
      case 'settings':
        return _buildSettingsPlaceholder();
      default:
        // Route employees to their specific dashboard by default
        if (widget.userRole == 'employee') {
          return EmployeeDashboardScreen();
        } else {
          return DashboardScreen(userRole: widget.userRole);
        }
    }
  }

  Widget _buildSettingsPlaceholder() {
    return const Center(
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Icon(
            Icons.settings,
            size: 64,
            color: Color(0xFF64748B),
          ),
          SizedBox(height: 16),
          Text(
            'Settings',
            style: TextStyle(
              fontSize: 24,
              fontWeight: FontWeight.bold,
              color: Color(0xFF1E293B),
            ),
          ),
          SizedBox(height: 8),
          Text(
            'Settings screen will be implemented here',
            style: TextStyle(
              fontSize: 16,
              color: Color(0xFF64748B),
            ),
          ),
        ],
      ),
    );
  }

  List<MapEntry<String, Map<String, dynamic>>> _getVisibleMenuItems() {
    final items = <MapEntry<String, Map<String, dynamic>>>[];
    
    items.add(MapEntry('dashboard', _menuItems['dashboard']!));
    
    // Only HR can register users
    if (widget.userRole == 'HR') {
      items.add(MapEntry('register', _menuItems['register']!));
    }
    
    // Both HR and Admin can view users and recognition reports
    if (widget.userRole == 'HR' || widget.userRole == 'admin') {
      items.add(MapEntry('users', _menuItems['users']!));
      items.add(MapEntry('recognition', _menuItems['recognition']!));
    }
    
    // Only HR can mark attendance (Admin cannot access this)
    if (widget.userRole == 'HR') {
      items.add(MapEntry('attendance', _menuItems['attendance']!));
    }
    
    // Only HR and Admin can access attendance reports (NOT employees)
    if (widget.userRole == 'HR' || widget.userRole == 'admin') {
      items.add(MapEntry('reports', _menuItems['reports']!));
    }
    
    items.add(MapEntry('settings', _menuItems['settings']!));
    
    return items;
  }

  Future<void> _handleLogout() async {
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
  }
}
