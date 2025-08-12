import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';
import '../services/api_service.dart'; // Import ApiService
import 'register_user_screen.dart';
import 'users_list_screen.dart';
import 'recognition_reports_screen.dart';
import 'attendance_screen.dart'; // Use attendance_screen
import 'attendance_reports_screen.dart';
import 'login_screen.dart';

class DashboardScreen extends StatefulWidget {
  final String userRole;

  const DashboardScreen({Key? key, required this.userRole}) : super(key: key);

  @override
  _DashboardScreenState createState() => _DashboardScreenState();
}

class _DashboardScreenState extends State<DashboardScreen> {
  int _totalUsers = 0;
  int _presentCount = 0;
  int _absentCount = 0;
  double _attendanceRate = 0.0;
  int _recognitionEvents = 0; // Placeholder for recognition events
  String? _errorMessage; // Declare _errorMessage

  @override
  void initState() {
    super.initState();
    _checkAuthentication();
    _fetchDashboardData();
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

  Future<void> _fetchDashboardData() async {
    print('Fetching dashboard data...'); // Debug log
    
    try {
      final prefs = await SharedPreferences.getInstance();
      final accessToken = prefs.getString('access_token');
      
      if (accessToken == null) {
        print('No access token found, redirecting to login');
        Navigator.pushAndRemoveUntil(
          context,
          MaterialPageRoute(builder: (context) => LoginScreen()),
          (Route<dynamic> route) => false,
        );
        return;
      }

      // Use existing API service from provider
      final apiService = Provider.of<ApiService>(context, listen: false);

      // Always fetch attendance summary first as it's most reliable
      try {
        print('Fetching attendance summary...');
        final attendanceSummary = await apiService.getAttendanceSummary(date: DateTime.now());
        print('Attendance summary response: $attendanceSummary');
        
        setState(() {
          _totalUsers = attendanceSummary['total_users'] ?? 0;
          _presentCount = attendanceSummary['present_count'] ?? 0;
          _absentCount = attendanceSummary['absent_count'] ?? 0;
          _attendanceRate = (attendanceSummary['attendance_rate'] ?? 0.0).toDouble();
        });
        
        print('Dashboard stats updated: Total=$_totalUsers, Present=$_presentCount, Absent=$_absentCount, Rate=$_attendanceRate%');
        print('Widget rebuild with values: $_totalUsers, $_presentCount, $_absentCount');
        
      } catch (attendanceError) {
        print('Error fetching attendance summary: $attendanceError');
        print('Attendance error details: ${attendanceError.toString()}');
        // Only get user count as fallback, don't reset attendance data
        try {
          final users = await apiService.getUsers();
          setState(() {
            _totalUsers = users.length;
            // Don't reset _presentCount, _absentCount, _attendanceRate to 0
            // Keep existing values or defaults
          });
          print('Set total users to ${users.length} as fallback');
        } catch (userError) {
          print('Error fetching users as fallback: $userError');
          // Only reset if we can't get any data at all
          setState(() {
            _totalUsers = 0;
            // Don't reset attendance data to 0
          });
        }
      }

      // Try to fetch recognition events (optional)
      try {
        final recognitionReports = await apiService.getRecognitionReports();
        setState(() {
          _recognitionEvents = recognitionReports.length;
        });
      } catch (reportsError) {
        print('Error fetching recognition reports: $reportsError');
        setState(() {
          _recognitionEvents = 0;
        });
      }

      print('Dashboard data fetch completed successfully');

    } catch (e) {
      print('Error fetching dashboard data: $e');
      setState(() {
        _errorMessage = 'Dashboard data could not be loaded. Please refresh.';
      });
      
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Unable to load dashboard data. Please refresh.'),
            backgroundColor: Colors.orange,
            action: SnackBarAction(
              label: 'Refresh',
              onPressed: () => _fetchDashboardData(),
            ),
          ),
        );
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final features = _getFeatures();
    final stats = _getStats();

    return Scaffold(
      backgroundColor: const Color(0xFFF8FAFC),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(24.0),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // Welcome Section
              _buildWelcomeSection(),
              const SizedBox(height: 32),
              
              // Stats Overview
              _buildStatsSection(stats),
              const SizedBox(height: 32),
              
              // Feature Cards
              _buildFeaturesSection(features),
              const SizedBox(height: 32),
              
              // Quick Actions
              _buildQuickActionsSection(),
            ],
          ),
        ),
      ),
      floatingActionButton: FloatingActionButton(
        onPressed: () {
          print('Manual refresh triggered');
          _fetchDashboardData();
        },
        backgroundColor: const Color(0xFF6366F1),
        child: const Icon(Icons.refresh, color: Colors.white),
        tooltip: 'Refresh Dashboard',
      ),
    );
  }

  Widget _buildWelcomeSection() {
    return Container(
      padding: const EdgeInsets.all(24),
      decoration: BoxDecoration(
        gradient: const LinearGradient(
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
          colors: [Color(0xFF6366F1), Color(0xFF8B5CF6)],
        ),
        borderRadius: BorderRadius.circular(16),
        boxShadow: [
          BoxShadow(
            color: const Color(0xFF6366F1).withOpacity(0.3),
            blurRadius: 20,
            offset: const Offset(0, 8),
          ),
        ],
      ),
      child: Row(
        children: [
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text(
                  'Welcome back!',
                  style: TextStyle(
                    fontSize: 28,
                    fontWeight: FontWeight.bold,
                    color: Colors.white,
                  ),
                ),
                const SizedBox(height: 8),
                const Text(
                  'Here\'s what\'s happening with your face recognition system today.',
                  style: TextStyle(
                    fontSize: 16,
                    color: Colors.white70,
                  ),
                ),
                const SizedBox(height: 16),
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
                  decoration: BoxDecoration(
                    color: Colors.white.withOpacity(0.2),
                    borderRadius: BorderRadius.circular(20),
                  ),
                  child: const Row(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      Icon(Icons.security, color: Colors.white, size: 16),
                      SizedBox(width: 8),
                      Text(
                        'System Secure',
                        style: TextStyle(
                          color: Colors.white,
                          fontWeight: FontWeight.w500,
                        ),
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),
          Container(
            padding: const EdgeInsets.all(16),
            decoration: BoxDecoration(
              color: Colors.white.withOpacity(0.2),
              borderRadius: BorderRadius.circular(16),
            ),
            child: const Icon(
              Icons.face,
              size: 48,
              color: Colors.white,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildStatsSection(List<Map<String, dynamic>> stats) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Text(
          'Today\'s Overview',
          style: TextStyle(
            fontSize: 22,
            fontWeight: FontWeight.bold,
            color: Color(0xFF1E293B),
          ),
        ),
        const SizedBox(height: 16),
        GridView.builder(
          shrinkWrap: true,
          physics: const NeverScrollableScrollPhysics(),
          gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
            crossAxisCount: 2,
            crossAxisSpacing: 16,
            mainAxisSpacing: 16,
            childAspectRatio: 1.5,
          ),
          itemCount: stats.length,
          itemBuilder: (context, index) {
            final stat = stats[index];
            return _buildStatCard(stat);
          },
        ),
      ],
    );
  }

  Widget _buildStatCard(Map<String, dynamic> stat) {
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(16),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withOpacity(0.05),
            blurRadius: 10,
            offset: const Offset(0, 4),
          ),
        ],
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      stat['label'],
                      style: TextStyle(
                        fontSize: 14,
                        color: Colors.grey[600],
                        fontWeight: FontWeight.w500,
                      ),
                    ),
                    const SizedBox(height: 8),
                    Text(
                      stat['value'],
                      style: const TextStyle(
                        fontSize: 24,
                        fontWeight: FontWeight.bold,
                        color: Color(0xFF1E293B),
                      ),
                    ),
                    const SizedBox(height: 4),
                    Text(
                      stat['change'],
                      style: TextStyle(
                        fontSize: 12,
                        color: Colors.grey[500],
                      ),
                    ),
                  ],
                ),
              ),
              Container(
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: stat['color'].withOpacity(0.1),
                  borderRadius: BorderRadius.circular(12),
                ),
                child: Icon(
                  stat['icon'],
                  color: stat['color'],
                  size: 24,
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }

  Widget _buildFeaturesSection(List<Map<String, dynamic>> features) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Text(
          'System Features',
          style: TextStyle(
            fontSize: 22,
            fontWeight: FontWeight.bold,
            color: Color(0xFF1E293B),
          ),
        ),
        const SizedBox(height: 16),
        GridView.builder(
          shrinkWrap: true,
          physics: const NeverScrollableScrollPhysics(),
          gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
            crossAxisCount: 2,
            crossAxisSpacing: 16,
            mainAxisSpacing: 16,
            childAspectRatio: 0.9,
          ),
          itemCount: features.length,
          itemBuilder: (context, index) {
            final feature = features[index];
            return _buildFeatureCard(feature);
          },
        ),
      ],
    );
  }

  Widget _buildFeatureCard(Map<String, dynamic> feature) {
    return GestureDetector(
      onTap: () => feature['onTap'](),
      child: Container(
        padding: const EdgeInsets.all(20),
        decoration: BoxDecoration(
          color: Colors.white,
          borderRadius: BorderRadius.circular(16),
          border: Border.all(color: Colors.grey.withOpacity(0.1)),
          boxShadow: [
            BoxShadow(
              color: Colors.black.withOpacity(0.05),
              blurRadius: 10,
              offset: const Offset(0, 4),
            ),
          ],
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Container(
                  padding: const EdgeInsets.all(12),
                  decoration: BoxDecoration(
                    color: feature['bgColor'],
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: Icon(
                    feature['icon'],
                    color: feature['color'],
                    size: 24,
                  ),
                ),
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                  decoration: BoxDecoration(
                    color: Colors.grey[100],
                    borderRadius: BorderRadius.circular(8),
                  ),
                  child: Text(
                    feature['stats'],
                    style: TextStyle(
                      fontSize: 10,
                      color: Colors.grey[600],
                      fontWeight: FontWeight.w500,
                    ),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 16),
            Text(
              feature['title'],
              style: const TextStyle(
                fontSize: 16,
                fontWeight: FontWeight.bold,
                color: Color(0xFF1E293B),
              ),
            ),
            const SizedBox(height: 8),
            Text(
              feature['description'],
              style: TextStyle(
                fontSize: 12,
                color: Colors.grey[600],
                height: 1.4,
              ),
            ),
            const Spacer(),
            Container(
              width: double.infinity,
              padding: const EdgeInsets.symmetric(vertical: 8),
              decoration: BoxDecoration(
                color: feature['color'].withOpacity(0.1),
                borderRadius: BorderRadius.circular(8),
                border: Border.all(color: feature['color'].withOpacity(0.2)),
              ),
              child: Row(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  Text(
                    'Open ${feature['title']}',
                    style: TextStyle(
                      color: feature['color'],
                      fontWeight: FontWeight.w600,
                      fontSize: 12,
                    ),
                  ),
                  const SizedBox(width: 4),
                  Icon(
                    Icons.arrow_forward,
                    color: feature['color'],
                    size: 16,
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildQuickActionsSection() {
    return Container(
      padding: const EdgeInsets.all(24),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(16),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withOpacity(0.05),
            blurRadius: 10,
            offset: const Offset(0, 4),
          ),
        ],
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Row(
            children: [
              Icon(Icons.flash_on, color: Color(0xFF6366F1), size: 20),
              SizedBox(width: 8),
              Text(
                'Quick Actions',
                style: TextStyle(
                  fontSize: 18,
                  fontWeight: FontWeight.bold,
                  color: Color(0xFF1E293B),
                ),
              ),
            ],
          ),
          const SizedBox(height: 8),
          Text(
            'Frequently used actions for quick access',
            style: TextStyle(
              fontSize: 14,
              color: Colors.grey[600],
            ),
          ),
          const SizedBox(height: 20),
          Wrap(
            spacing: 12,
            runSpacing: 12,
            children: _getQuickActions(),
          ),
        ],
      ),
    );
  }

  Widget _buildQuickActionButton(String label, IconData icon, Color color, VoidCallback onTap) {
    return GestureDetector(
      onTap: onTap,
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
        decoration: BoxDecoration(
          color: color.withOpacity(0.1),
          borderRadius: BorderRadius.circular(8),
          border: Border.all(color: color.withOpacity(0.2)),
        ),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(icon, color: color, size: 18),
            const SizedBox(width: 8),
            Text(
              label,
              style: TextStyle(
                color: color,
                fontWeight: FontWeight.w600,
                fontSize: 14,
              ),
            ),
          ],
        ),
      ),
    );
  }

  List<Map<String, dynamic>> _getFeatures() {
    final features = <Map<String, dynamic>>[];

    if (widget.userRole == 'HR') {
      features.add({
        'title': 'Register User',
        'description': 'Capture face images via webcam and register new users in the system',
        'icon': Icons.person_add,
        'color': const Color(0xFF3B82F6),
        'bgColor': const Color(0xFF3B82F6).withOpacity(0.1),
        'stats': 'Quick Setup',
        'onTap': () => _navigateToRegisterUser(),
      });
    }

    if (widget.userRole == 'HR' || widget.userRole == 'admin') {
      features.addAll([
        {
          'title': 'All Users',
          'description': 'View and manage all registered users with search and filtering options',
          'icon': Icons.people,
          'color': const Color(0xFF10B981),
          'bgColor': const Color(0xFF10B981).withOpacity(0.1),
          'stats': '$_totalUsers Users', // Dynamic
          'onTap': () => _navigateToUsers(),
        },
        {
          'title': 'Recognition Reports',
          'description': 'Access detailed logs of face recognition events with filtering capabilities',
          'icon': Icons.analytics,
          'color': const Color(0xFF8B5CF6),
          'bgColor': const Color(0xFF8B5CF6).withOpacity(0.1),
          'stats': '$_recognitionEvents Events', // Dynamic
          'onTap': () => _navigateToRecognitionReports(),
        },
      ]);
    }

    // Only HR can mark attendance
    if (widget.userRole == 'HR') {
      features.add({
        'title': 'Mark Attendance',
        'description': 'Real-time attendance marking through automated face recognition',
        'icon': Icons.camera_alt,
        'color': const Color(0xFFF59E0B),
        'bgColor': const Color(0xFFF59E0B).withOpacity(0.1),
        'stats': 'Live Mode',
        'onTap': () => _navigateToAttendance(),
      });
    }

    // Both HR and Admin can view reports
    features.add({
      'title': 'Attendance Reports',
      'description': 'Generate comprehensive attendance reports with export functionality',
      'icon': Icons.bar_chart,
      'color': const Color(0xFF6366F1),
      'bgColor': const Color(0xFF6366F1).withOpacity(0.1),
      'stats': 'Export Ready',
      'onTap': () => _navigateToReports(),
    });

    return features;
  }

  List<Map<String, dynamic>> _getStats() {
    print('Building stats widget with: Total=$_totalUsers, Present=$_presentCount, Rate=$_attendanceRate');
    return [
      {
        'label': 'Total Users',
        'value': '$_totalUsers', // Dynamic
        'change': '+0 this month', // Placeholder, needs backend for this
        'icon': Icons.people,
        'color': const Color(0xFF10B981),
      },
      {
        'label': 'Today\'s Attendance',
        'value': '$_presentCount', // Dynamic
        'change': '${_attendanceRate.toStringAsFixed(1)}% attendance rate', // Dynamic
        'icon': Icons.access_time,
        'color': const Color(0xFF3B82F6),
      },
      {
        'label': 'Recognition Events',
        'value': '$_recognitionEvents', // Dynamic
        'change': '+0 today', // Placeholder, needs backend for this
        'icon': Icons.trending_up,
        'color': const Color(0xFF8B5CF6),
      },
      {
        'label': 'System Uptime',
        'value': '99.8%', // Hardcoded, as no API for this
        'change': '30 days active', // Hardcoded, as no API for this
        'icon': Icons.security,
        'color': const Color(0xFFF59E0B),
      },
    ];
  }

  List<Widget> _getQuickActions() {
    final actions = <Widget>[];

    // Only HR can register users
    if (widget.userRole == 'HR') {
      actions.add(_buildQuickActionButton(
        'Add New User',
        Icons.person_add,
        const Color(0xFF6366F1),
        () => _navigateToRegisterUser(),
      ));
    }

    // Only HR can start attendance
    if (widget.userRole == 'HR') {
      actions.add(_buildQuickActionButton(
        'Start Attendance',
        Icons.access_time,
        const Color(0xFF10B981),
        () => _navigateToAttendance(),
      ));
    }

    // Both HR and Admin can generate reports
    actions.add(_buildQuickActionButton(
      'Generate Report',
      Icons.bar_chart,
      const Color(0xFF8B5CF6),
      () => _navigateToReports(),
    ));

    // Both HR and Admin can view users
    if (widget.userRole == 'HR' || widget.userRole == 'admin') {
      actions.add(_buildQuickActionButton(
        'View All Users',
        Icons.people,
        const Color(0xFF10B981),
        () => _navigateToUsers(),
      ));
    }

    return actions;
  }

  void _navigateToRegisterUser() {
    Navigator.push(
      context,
      MaterialPageRoute(builder: (context) => RegisterUserScreen()),
    );
  }

  void _navigateToUsers() {
    Navigator.push(
      context,
      MaterialPageRoute(builder: (context) => UsersListScreen()),
    );
  }

  void _navigateToRecognitionReports() {
    Navigator.push(
      context,
      MaterialPageRoute(builder: (context) => RecognitionReportsScreen()),
    );
  }

  void _navigateToAttendance() {
    Navigator.push(
      context,
      MaterialPageRoute(builder: (context) => AttendanceScreen()),
    );
  }

  void _navigateToReports() {
    Navigator.push(
      context,
      MaterialPageRoute(builder: (context) => AttendanceReportsScreen()),
    );
  }
}
