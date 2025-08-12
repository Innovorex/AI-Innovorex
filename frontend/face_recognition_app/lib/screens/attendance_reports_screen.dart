import 'dart:convert';
import 'dart:html' as html;
import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';
import '../models/user.dart';

class AttendanceReportsScreen extends StatefulWidget {
  @override
  _AttendanceReportsScreenState createState() => _AttendanceReportsScreenState();
}

class _AttendanceReportsScreenState extends State<AttendanceReportsScreen> {
  List<AttendanceReport> _reports = [];
  Map<String, dynamic>? _summary;
  final TextEditingController _dateController = TextEditingController();
  final TextEditingController _usernameController = TextEditingController();
  bool _isLoading = false;

  String? _userRole; // Will be loaded from SharedPreferences
  String? _currentUsername; // Current user's username
  String? _faceRecognitionUsername; // Face recognition username for employees

  final String _backendUrl = 'https://facebackend.innovorex.co.in'; // Backend URL

  @override
  void initState() {
    super.initState();
    _loadUserRole();
    _loadReports();
  }

  Future<void> _loadUserRole() async {
    final prefs = await SharedPreferences.getInstance();
    _userRole = prefs.getString('user_role') ?? 'admin';
    _currentUsername = prefs.getString('username');
    
    // If user is employee, get their face recognition username from employee reports
    if (_userRole?.toLowerCase() == 'employee') {
      try {
        final headers = await _getAuthHeaders();
        final response = await http.get(
          Uri.parse('$_backendUrl/attendance/employee/my-reports/?month=${DateTime.now().month}&year=${DateTime.now().year}'),
          headers: headers,
        );
        
        if (response.statusCode == 200) {
          final reports = json.decode(response.body) as List;
          if (reports.isNotEmpty) {
            _faceRecognitionUsername = reports[0]['username'];
            print('Debug: Employee face recognition username: $_faceRecognitionUsername');
          }
        } else {
          print('Debug: Could not get employee reports: ${response.statusCode}');
        }
      } catch (e) {
        print('Error getting employee reports: $e');
      }
    }
    
    setState(() {
      // If user is employee, auto-fill with face recognition username
      if (_userRole?.toLowerCase() == 'employee' && _faceRecognitionUsername != null) {
        _usernameController.text = _faceRecognitionUsername!;
      } else if (_userRole?.toLowerCase() == 'employee' && _currentUsername != null) {
        // Fallback to app username if face username not available
        _usernameController.text = _currentUsername!;
      }
    });
  }

  Future<Map<String, String>> _getAuthHeaders() async {
    final prefs = await SharedPreferences.getInstance();
    final accessToken = prefs.getString('access_token');
    if (accessToken == null) {
      throw Exception('Access token not found. Please log in.');
    }
    return {
      'Content-Type': 'application/json',
      'Authorization': 'Bearer $accessToken',
    };
  }

  Future<void> _loadReports() async {
    setState(() {
      _isLoading = true;
    });

    try {
      final headers = await _getAuthHeaders();
      final Map<String, String> queryParams = {};
      if (_dateController.text.isNotEmpty) queryParams['date'] = _dateController.text;
      if (_usernameController.text.isNotEmpty) queryParams['username'] = _usernameController.text;

      final uri = Uri.parse('$_backendUrl/attendance/reports/').replace(queryParameters: queryParams);

      final response = await http.get(uri, headers: headers);

      if (response.statusCode == 200) {
        final responseData = json.decode(response.body);
        final List<dynamic> reportsJson = responseData['reports'] ?? [];
        final Map<String, dynamic>? summaryJson = responseData['summary'];
        
        print('DEBUG: Response data: $responseData');
        print('DEBUG: Reports count: ${reportsJson.length}');
        print('DEBUG: Summary: $summaryJson');
        
        setState(() {
          _reports = reportsJson.map((json) => AttendanceReport.fromJson(json)).toList();
          _summary = summaryJson;
          _isLoading = false;
        });
        
        print('DEBUG: Parsed reports count: ${_reports.length}');
        if (_reports.isNotEmpty) {
          print('DEBUG: First report: ${_reports.first.username}, ${_reports.first.status}, ${_reports.first.timestamp}');
        }
      } else {
        final errorData = json.decode(response.body);
        throw Exception(errorData['detail'] ?? 'Failed to load reports');
      }
    } catch (e) {
      setState(() {
        _isLoading = false;
      });
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Error loading reports: $e')),
      );
    }
  }

  Future<void> _downloadExcel() async {
    try {
      final headers = await _getAuthHeaders();
      
      // Build the download URL with same filters as the reports
      String downloadUrl = '$_backendUrl/attendance/reports/download';
      List<String> queryParams = [];
      
      if (_dateController.text.isNotEmpty) {
        queryParams.add('date=${_dateController.text}');
      }
      
      if (_usernameController.text.isNotEmpty) {
        queryParams.add('username=${_usernameController.text}');
      }
      
      if (queryParams.isNotEmpty) {
        downloadUrl += '?${queryParams.join('&')}';
      }
      
      print('Debug: Download URL: $downloadUrl');
      
      // Make the download request
      final response = await http.get(
        Uri.parse(downloadUrl),
        headers: headers,
      );
      
      if (response.statusCode == 200) {
        // For web platform, trigger file download
        if (kIsWeb) {
          final blob = html.Blob([response.bodyBytes]);
          final url = html.Url.createObjectUrlFromBlob(blob);
          final anchor = html.AnchorElement(href: url)
            ..setAttribute('download', _getDownloadFileName())
            ..click();
          html.Url.revokeObjectUrl(url);
          
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(
              content: Text('Excel file downloaded successfully!'),
              backgroundColor: Colors.green,
            ),
          );
        } else {
          // For mobile platforms, you might want to use a different approach
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(
              content: Text('Download feature is available on web version'),
              backgroundColor: Colors.orange,
            ),
          );
        }
      } else {
        final errorData = json.decode(response.body);
        throw Exception(errorData['detail'] ?? 'Failed to download report');
      }
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text('Error downloading Excel: $e'),
          backgroundColor: Colors.red,
        ),
      );
    }
  }

  String _getDownloadFileName() {
    // Generate filename based on current filters
    final now = DateTime.now();
    String filename = 'attendance_report';
    
    if (_usernameController.text.isNotEmpty) {
      filename += '_${_usernameController.text}';
    }
    
    if (_dateController.text.isNotEmpty) {
      filename += '_${_dateController.text.replaceAll('-', '')}';
    } else {
      filename += '_${now.year}${now.month.toString().padLeft(2, '0')}${now.day.toString().padLeft(2, '0')}';
    }
    
    return '$filename.xlsx';
  }

  Future<void> _editAttendanceStatus(
      AttendanceReport report, String newStatus, String remark) async {
    try {
      final headers = await _getAuthHeaders();
      final response = await http.put(
        Uri.parse('$_backendUrl/attendance/edit/${report.attendanceId}'),
        headers: headers,
        body: json.encode({
          "status": newStatus,
          "remarks": remark,
        }),
      );
      if (response.statusCode == 200) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text("Attendance updated successfully")),
        );
        _loadReports();
      } else {
        final errorData = json.decode(response.body);
        throw Exception(errorData['detail'] ?? 'Failed to update attendance');
      }
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Error editing attendance: $e')),
      );
    }
  }

  void showEditAttendanceDialog(AttendanceReport report) {
    String? _selectedStatus = report.status.toLowerCase();
    final _remarkController = TextEditingController();
    final statuses = [
      'present',
      'late',
      'absent',
      'work_from_home',
      'leave',
      'holiday',
    ];
    bool _requireRemark(String? status) =>
        status == 'work_from_home' || status == 'leave';

    showDialog(
      context: context,
      builder: (context) {
        return StatefulBuilder(
          builder: (context, setDialogState) {
            return AlertDialog(
              title: Text("Edit Attendance for ${report.username}"),
              content: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  DropdownButtonFormField<String>(
                    value: _selectedStatus,
                    onChanged: (val) => setDialogState(() {
                      _selectedStatus = val;
                    }),
                    items: statuses.map((status) {
                      return DropdownMenuItem(
                        value: status,
                        child: Text(
                          status.replaceAll('_', ' ').toUpperCase(),
                        ),
                      );
                    }).toList(),
                    decoration: InputDecoration(
                      labelText: "Status",
                      border: OutlineInputBorder(),
                    ),
                  ),
                  SizedBox(height: 12),
                  TextField(
                    controller: _remarkController,
                    minLines: 1,
                    maxLines: 3,
                    onChanged: (_) => setDialogState(() {}),
                    decoration: InputDecoration(
                      labelText: "Remark/Reason",
                      border: OutlineInputBorder(),
                      hintText: "Enter remark (required for Leave/WFH)",
                    ),
                  ),
                ],
              ),
              actions: [
                TextButton(
                  child: Text("Cancel"),
                  onPressed: () => Navigator.pop(context),
                ),
                ElevatedButton(
                  child: Text("Save"),
                  onPressed: (_requireRemark(_selectedStatus) &&
                          _remarkController.text.trim().isEmpty)
                      ? null
                      : () {
                          Navigator.pop(context);
                          _editAttendanceStatus(
                            report,
                            _selectedStatus ?? report.status,
                            _remarkController.text.trim(),
                          );
                        },
                ),
              ],
            );
          },
        );
      },
    );
  }

  // NEW: Show remark dialog
  void showRemarkDialog(String remark) {
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        title: Text('Remark'),
        content: Text(remark),
        actions: [
          TextButton(
            child: Text('Close'),
            onPressed: () => Navigator.pop(context),
          ),
        ],
      ),
    );
  }

  // Helper method to get status color
  Color _getStatusColor(String status) {
    switch (status.toLowerCase()) {
      case 'present':
        return Colors.green;
      case 'late':
        return Colors.orange;
      case 'absent':
        return Colors.red;
      case 'work_from_home':
        return Colors.blue;
      case 'leave':
        return Colors.purple;
      case 'holiday':
        return Colors.pink;
      default:
        return Colors.grey;
    }
  }

  // Helper method to get status emoji
  String _getStatusEmoji(String status) {
    switch (status.toLowerCase()) {
      case 'present':
        return '✅';
      case 'late':
        return '⏰';
      case 'absent':
        return '❌';
      case 'work_from_home':
        return '🏠';
      case 'leave':
        return '🌴';
      case 'holiday':
        return '🎉';
      default:
        return '❓';
    }
  }

  // Widget to build summary card
  Widget _buildSummaryCard() {
    if (_summary == null) return SizedBox.shrink();

    final summaryType = _summary!['type'];
    
    if (summaryType == 'daily_summary') {
      return Card(
        elevation: 4,
        margin: EdgeInsets.only(bottom: 16),
        child: Padding(
          padding: EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  Icon(Icons.calendar_today, color: Colors.teal, size: 20),
                  SizedBox(width: 8),
                  Text(
                    'Daily Summary - ${_summary!['date']}',
                    style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
                  ),
                ],
              ),
              SizedBox(height: 12),
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceAround,
                children: [
                  _buildSummaryItem('✅', 'Present', _summary!['present_count']?.toString() ?? '0', Colors.green),
                  _buildSummaryItem('⏰', 'Late', _summary!['late_count']?.toString() ?? '0', Colors.orange),
                  _buildSummaryItem('❌', 'Absent', _summary!['absent_count']?.toString() ?? '0', Colors.red),
                ],
              ),
              SizedBox(height: 8),
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceAround,
                children: [
                  _buildSummaryItem('🏠', 'WFH', _summary!['work_from_home_count']?.toString() ?? '0', Colors.blue),
                  _buildSummaryItem('🌴', 'Leave', _summary!['leave_count']?.toString() ?? '0', Colors.purple),
                  _buildSummaryItem('🎉', 'Holiday', _summary!['holiday_count']?.toString() ?? '0', Colors.pink),
                ],
              ),
              SizedBox(height: 8),
              Row(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  _buildSummaryItem('👥', 'Total', _summary!['total_users']?.toString() ?? '0', Colors.grey),
                ],
              ),
            ],
          ),
        ),
      );
    } else if (summaryType == 'monthly_user_summary') {
      return Card(
        elevation: 4,
        margin: EdgeInsets.only(bottom: 16),
        child: Padding(
          padding: EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  Icon(Icons.person, color: Colors.teal, size: 20),
                  SizedBox(width: 8),
                  Text(
                    '${_summary!['username']} - ${_summary!['month']}/${_summary!['year']}',
                    style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
                  ),
                ],
              ),
              SizedBox(height: 12),
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceAround,
                children: [
                  _buildSummaryItem('✅', 'Present', _summary!['present_count']?.toString() ?? '0', Colors.green),
                  _buildSummaryItem('⏰', 'Late', _summary!['late_count']?.toString() ?? '0', Colors.orange),
                  _buildSummaryItem('❌', 'Absent', _summary!['absent_count']?.toString() ?? '0', Colors.red),
                ],
              ),
              SizedBox(height: 8),
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceAround,
                children: [
                  _buildSummaryItem('🏠', 'WFH', _summary!['work_from_home_count']?.toString() ?? '0', Colors.blue),
                  _buildSummaryItem('🌴', 'Leave', _summary!['leave_count']?.toString() ?? '0', Colors.purple),
                  _buildSummaryItem('🎉', 'Holiday', _summary!['holiday_count']?.toString() ?? '0', Colors.pink),
                ],
              ),
              SizedBox(height: 8),
              Row(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  _buildSummaryItem('📅', 'Total Days', _summary!['total_days']?.toString() ?? '0', Colors.grey),
                ],
              ),
            ],
          ),
        ),
      );
    }
    
    return SizedBox.shrink();
  }

  Widget _buildSummaryItem(String emoji, String label, String count, Color color) {
    return Column(
      children: [
        Container(
          padding: EdgeInsets.all(8),
          decoration: BoxDecoration(
            color: color.withOpacity(0.2),
            borderRadius: BorderRadius.circular(8),
            border: Border.all(color: color.withOpacity(0.5)),
          ),
          child: Text(
            emoji,
            style: TextStyle(fontSize: 20),
          ),
        ),
        SizedBox(height: 4),
        Text(
          count,
          style: TextStyle(
            fontSize: 18,
            fontWeight: FontWeight.bold,
            color: color,
          ),
        ),
        Text(
          label,
          style: TextStyle(
            fontSize: 12,
            color: Colors.grey[600],
          ),
        ),
      ],
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('Attendance Reports'),
        backgroundColor: Colors.teal,
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          children: [
            Card(
              child: Padding(
                padding: const EdgeInsets.all(16.0),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      'Filter Reports',
                      style: TextStyle(
                        fontSize: 18,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                    SizedBox(height: 16),
                    TextField(
                      controller: _usernameController,
                      enabled: _userRole?.toLowerCase() != 'employee', // Disable for employees
                      decoration: InputDecoration(
                        labelText: _userRole?.toLowerCase() == 'employee' 
                          ? 'Your Username (Fixed)' 
                          : 'Filter by Username',
                        border: OutlineInputBorder(),
                        prefixIcon: Icon(Icons.person),
                        helperText: _userRole?.toLowerCase() == 'employee' 
                          ? 'Showing only your attendance records'
                          : null,
                      ),
                    ),
                    SizedBox(height: 12),
                    TextField(
                      controller: _dateController,
                      decoration: InputDecoration(
                        labelText: 'Filter by Date (YYYY-MM-DD)',
                        border: OutlineInputBorder(),
                        prefixIcon: Icon(Icons.calendar_today),
                      ),
                      onTap: () async {
                        DateTime? date = await showDatePicker(
                          context: context,
                          initialDate: DateTime.now(),
                          firstDate: DateTime(2020),
                          lastDate: DateTime.now().add(const Duration(days: 365 * 10)),
                        );
                        if (date != null) {
                          _dateController.text =
                              date.toIso8601String().split('T').first;
                        }
                      },
                    ),
                    SizedBox(height: 16),
                    Row(
                      children: [
                        Expanded(
                          child: ElevatedButton(
                            onPressed: _loadReports,
                            child: const Text('Apply Filters'),
                          ),
                        ),
                        const SizedBox(width: 8),
                        Expanded(
                          child: ElevatedButton(
                            onPressed: () {
                              _usernameController.clear();
                              _dateController.clear();
                              _loadReports();
                            },
                            child: const Text('Clear Filters'),
                            style: ElevatedButton.styleFrom(
                              backgroundColor: Colors.grey,
                            ),
                          ),
                        ),
                        const SizedBox(width: 8),
                        ElevatedButton.icon(
                          onPressed: _loadReports,
                          icon: const Icon(Icons.refresh, size: 18),
                          label: const Text('Refresh'),
                          style: ElevatedButton.styleFrom(
                            backgroundColor: Colors.blue,
                            foregroundColor: Colors.white,
                          ),
                        ),
                        const SizedBox(width: 8),
                        ElevatedButton.icon(
                          onPressed: _downloadExcel,
                          icon: const Icon(Icons.file_download, size: 18),
                          label: const Text('Download Excel'),
                          style: ElevatedButton.styleFrom(
                            backgroundColor: Colors.green,
                            foregroundColor: Colors.white,
                          ),
                        ),
                      ],
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 16),
            // Add summary card
            _buildSummaryCard(),
            // Add section header for individual records if we have data
            if (_reports.isNotEmpty) ...[
              Padding(
                padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                child: Row(
                  children: [
                    Icon(Icons.list, color: Colors.teal, size: 20),
                    SizedBox(width: 8),
                    Text(
                      'Individual Records (${_reports.length})',
                      style: TextStyle(
                        fontSize: 16,
                        fontWeight: FontWeight.bold,
                        color: Colors.teal,
                      ),
                    ),
                  ],
                ),
              ),
            ],
            // Reports list section
            _isLoading
                ? const Center(
                    child: Padding(
                      padding: EdgeInsets.all(50),
                      child: CircularProgressIndicator(),
                    ),
                  )
                : _reports.isEmpty
                    ? const Center(
                        child: Padding(
                          padding: EdgeInsets.all(50),
                          child: Column(
                            mainAxisAlignment: MainAxisAlignment.center,
                            children: [
                              Icon(Icons.search_off, size: 48, color: Colors.grey),
                              SizedBox(height: 8),
                              Text('No reports found', style: TextStyle(color: Colors.grey)),
                              SizedBox(height: 4),
                              Text('Try adjusting your filters', style: TextStyle(color: Colors.grey, fontSize: 12)),
                            ],
                          ),
                        ),
                      )
                    : Column(
                        children: _reports.map((report) => Card(
                          elevation: 3,
                          margin: EdgeInsets.symmetric(vertical: 4, horizontal: 8),
                          child: ListTile(
                            leading: Container(
                              width: 50,
                              height: 50,
                              decoration: BoxDecoration(
                                shape: BoxShape.circle,
                                color: _getStatusColor(report.status),
                              ),
                              child: Center(
                                child: Text(
                                  _getStatusEmoji(report.status),
                                  style: TextStyle(fontSize: 20),
                                ),
                              ),
                            ),
                            title: Text(
                              report.username,
                              style: TextStyle(
                                fontWeight: FontWeight.bold,
                                fontSize: 16,
                              ),
                            ),
                            subtitle: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                SizedBox(height: 4),
                                Row(
                                  children: [
                                    Container(
                                      padding: EdgeInsets.symmetric(horizontal: 8, vertical: 2),
                                      decoration: BoxDecoration(
                                        color: _getStatusColor(report.status).withOpacity(0.2),
                                        borderRadius: BorderRadius.circular(12),
                                        border: Border.all(
                                          color: _getStatusColor(report.status),
                                        ),
                                      ),
                                      child: Row(
                                        mainAxisSize: MainAxisSize.min,
                                        children: [
                                          Text(
                                            _getStatusEmoji(report.status),
                                            style: TextStyle(fontSize: 10),
                                          ),
                                          SizedBox(width: 4),
                                          Text(
                                            report.status.replaceAll('_', ' ').toUpperCase(),
                                            style: TextStyle(
                                              color: _getStatusColor(report.status).withOpacity(0.8),
                                              fontWeight: FontWeight.bold,
                                              fontSize: 12,
                                            ),
                                          ),
                                        ],
                                      ),
                                    ),
                                    if (report.remarks != null &&
                                        report.remarks!.isNotEmpty)
                                      Padding(
                                        padding: const EdgeInsets.only(left: 8.0),
                                        child: InkWell(
                                          onTap: () {
                                            showRemarkDialog(report.remarks!);
                                          },
                                          child: Icon(Icons.comment, size: 16, color: Colors.blueGrey),
                                        ),
                                      ),
                                  ],
                                ),
                                SizedBox(height: 4),
                                // Add date and time information
                                Row(
                                  children: [
                                    Icon(Icons.calendar_today, size: 14, color: Colors.grey[600]),
                                    SizedBox(width: 4),
                                    Text(
                                      report.timestamp != null 
                                        ? '${report.timestamp!.toLocal().toString().split(' ')[0]}' 
                                        : report.date ?? 'No date',
                                      style: TextStyle(
                                        fontSize: 12,
                                        color: Colors.grey[600],
                                      ),
                                    ),
                                    SizedBox(width: 16),
                                    Icon(Icons.access_time, size: 14, color: Colors.grey[600]),
                                    SizedBox(width: 4),
                                    Text(
                                      report.timestamp != null
                                        ? report.timestamp!.toLocal().toString().split(' ')[1].substring(0, 8)
                                        : 'Auto-assigned',
                                      style: TextStyle(
                                        fontSize: 12,
                                        color: report.timestamp != null ? Colors.grey[600] : Colors.blue[600],
                                        fontStyle: report.timestamp != null ? FontStyle.normal : FontStyle.italic,
                                      ),
                                    ),
                                  ],
                                ),
                              ],
                            ),
                            trailing: _userRole != null && _userRole!.toLowerCase() == "hr" 
                              ? IconButton(
                                  icon: Icon(Icons.edit, color: Colors.teal, size: 20),
                                  tooltip: 'Edit Status',
                                  onPressed: () {
                                    showEditAttendanceDialog(report);
                                  },
                                )
                              : null,
                          ),
                        )).toList(),
                      ),
            SizedBox(height: 20), // Add some bottom padding
          ],
        ),
      ),
    );
  }
}


// Dummy model, replace with your actual AttendanceReport model class and its fields
class AttendanceReport {
  final int? attendanceId; // <-- make it nullable
  final String username;
  final String status;
  final DateTime? timestamp;
  final String? remarks;
  final String? date; // Add date field

  AttendanceReport({
    required this.attendanceId,
    required this.username,
    required this.status,
    required this.timestamp,
    this.remarks,
    this.date,
  });

  factory AttendanceReport.fromJson(Map<String, dynamic> json) {
    return AttendanceReport(
      attendanceId: json['attendance_id'],
      username: json['username'],
      status: json['status'],
      timestamp: json['timestamp'] != null ? DateTime.parse(json['timestamp']) : null,
      remarks: json['remarks'],
      date: json['date'],
    );
  }
}
