import 'package:flutter/material.dart';
import '../models/attendance_record.dart';
import '../services/api_service.dart';

class EnhancedAttendanceReportsScreen extends StatefulWidget {
  @override
  _EnhancedAttendanceReportsScreenState createState() => _EnhancedAttendanceReportsScreenState();
}

class _EnhancedAttendanceReportsScreenState extends State<EnhancedAttendanceReportsScreen> {
  List<AttendanceRecord> _reports = [];
  final TextEditingController _dateController = TextEditingController();
  final TextEditingController _usernameController = TextEditingController();
  bool _isLoading = false;
  bool _isHR = false;
  late ApiService _apiService;

  @override
  void initState() {
    super.initState();
    _apiService = ApiService();
    _checkUserRole();
    _loadReports();
  }

  Future<void> _checkUserRole() async {
    final isHR = await _apiService.isCurrentUserHR();
    setState(() {
      _isHR = isHR;
    });
  }

  Future<void> _loadReports() async {
    setState(() {
      _isLoading = true;
    });

    try {
      final reports = await _apiService.getAttendanceReport(
        date: _dateController.text.isNotEmpty ? DateTime.parse(_dateController.text) : null,
        username: _usernameController.text.isNotEmpty ? _usernameController.text : null,
      );
      
      setState(() {
        _reports = reports.map((report) => AttendanceRecord.fromJson(report)).toList();
        _isLoading = false;
      });
    } catch (e) {
      setState(() {
        _isLoading = false;
      });
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Error loading reports: $e')),
      );
    }
  }

  Future<void> _createAbsentRecords() async {
    if (!_isHR) return;
    
    try {
      final date = _dateController.text.isNotEmpty 
        ? DateTime.parse(_dateController.text) 
        : DateTime.now();
      
      final result = await _apiService.bulkUpdateAbsent(date);
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text(result['message'] ?? 'Absent records created')),
      );
      _loadReports();
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Error creating absent records: $e')),
      );
    }
  }

  void _showEditDialog(AttendanceRecord record) {
    if (!_isHR || record.attendanceId == null) return;

    final TextEditingController remarksController = TextEditingController(text: record.remarks ?? '');
    String selectedStatus = record.status;

    showDialog(
      context: context,
      builder: (BuildContext context) {
        return StatefulBuilder(
          builder: (context, setDialogState) {
            return AlertDialog(
              title: Text('Edit Attendance - ${record.username}'),
              content: SingleChildScrollView(
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text('Status:', style: TextStyle(fontWeight: FontWeight.bold)),
                    SizedBox(height: 8),
                    DropdownButtonFormField<String>(
                      value: selectedStatus,
                      decoration: InputDecoration(
                        border: OutlineInputBorder(),
                        contentPadding: EdgeInsets.symmetric(horizontal: 12, vertical: 8),
                      ),
                      items: [
                        DropdownMenuItem(value: 'present', child: Text('Present')),
                        DropdownMenuItem(value: 'late', child: Text('Late')),
                        DropdownMenuItem(value: 'absent', child: Text('Absent')),
                        DropdownMenuItem(value: 'work_from_home', child: Text('Work From Home')),
                        DropdownMenuItem(value: 'leave', child: Text('Leave')),
                      ],
                      onChanged: (value) {
                        setDialogState(() {
                          selectedStatus = value!;
                        });
                      },
                    ),
                    SizedBox(height: 16),
                    Text('Remarks:', style: TextStyle(fontWeight: FontWeight.bold)),
                    SizedBox(height: 8),
                    TextField(
                      controller: remarksController,
                      decoration: InputDecoration(
                        border: OutlineInputBorder(),
                        hintText: selectedStatus == 'late' 
                          ? 'Reason for being late (required)'
                          : selectedStatus == 'work_from_home' || selectedStatus == 'leave'
                            ? 'Reason (required)'
                            : 'Optional remarks',
                      ),
                      maxLines: 3,
                    ),
                    if ((selectedStatus == 'late' || selectedStatus == 'work_from_home' || selectedStatus == 'leave'))
                      Padding(
                        padding: EdgeInsets.only(top: 8),
                        child: Text(
                          'Remarks are required for this status',
                          style: TextStyle(color: Colors.orange, fontSize: 12),
                        ),
                      ),
                  ],
                ),
              ),
              actions: [
                TextButton(
                  onPressed: () => Navigator.of(context).pop(),
                  child: Text('Cancel'),
                ),
                ElevatedButton(
                  onPressed: () async {
                    // Validate required remarks
                    if ((selectedStatus == 'late' || selectedStatus == 'work_from_home' || selectedStatus == 'leave') &&
                        remarksController.text.trim().isEmpty) {
                      ScaffoldMessenger.of(context).showSnackBar(
                        SnackBar(content: Text('Remarks are required for this status')),
                      );
                      return;
                    }

                    try {
                      if (record.isLate && selectedStatus == 'late') {
                        // Use specific late remark endpoint
                        await _apiService.updateLateRemark(record.attendanceId!, remarksController.text.trim());
                      } else {
                        // Use general edit endpoint
                        await _apiService.editAttendanceStatus(
                          record.attendanceId!,
                          selectedStatus,
                          remarksController.text.trim(),
                        );
                      }
                      
                      Navigator.of(context).pop();
                      ScaffoldMessenger.of(context).showSnackBar(
                        SnackBar(content: Text('Attendance updated successfully')),
                      );
                      _loadReports();
                    } catch (e) {
                      ScaffoldMessenger.of(context).showSnackBar(
                        SnackBar(content: Text('Error updating attendance: $e')),
                      );
                    }
                  },
                  child: Text('Update'),
                ),
              ],
            );
          },
        );
      },
    );
  }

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
      default:
        return Colors.grey;
    }
  }

  IconData _getStatusIcon(String status) {
    switch (status.toLowerCase()) {
      case 'present':
        return Icons.check_circle;
      case 'late':
        return Icons.schedule;
      case 'absent':
        return Icons.cancel;
      case 'work_from_home':
        return Icons.home;
      case 'leave':
        return Icons.time_to_leave;
      default:
        return Icons.help;
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('Attendance Reports'),
        backgroundColor: Colors.teal,
        actions: [
          if (_isHR)
            IconButton(
              onPressed: _createAbsentRecords,
              icon: Icon(Icons.group_add),
              tooltip: 'Create Absent Records',
            ),
        ],
      ),
      body: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          children: [
            Card(
              child: Padding(
                padding: const EdgeInsets.all(16.0),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        Text(
                          'Filter Reports',
                          style: TextStyle(
                            fontSize: 18,
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                        Spacer(),
                        if (_isHR)
                          Container(
                            padding: EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                            decoration: BoxDecoration(
                              color: Colors.blue.withOpacity(0.2),
                              borderRadius: BorderRadius.circular(12),
                            ),
                            child: Text(
                              'HR Mode',
                              style: TextStyle(
                                color: Colors.blue[700],
                                fontSize: 12,
                                fontWeight: FontWeight.bold,
                              ),
                            ),
                          ),
                      ],
                    ),
                    SizedBox(height: 16),
                    TextField(
                      controller: _usernameController,
                      decoration: InputDecoration(
                        labelText: 'Filter by Username',
                        border: OutlineInputBorder(),
                        prefixIcon: Icon(Icons.person),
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
                          lastDate: DateTime.now().add(const Duration(days: 365)),
                        );
                        if (date != null) {
                          _dateController.text = date.toIso8601String().split('T').first;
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
                      ],
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 16),
            Expanded(
              child: _isLoading
                  ? const Center(child: CircularProgressIndicator())
                  : _reports.isEmpty
                      ? const Center(
                          child: Column(
                            mainAxisAlignment: MainAxisAlignment.center,
                            children: [
                              Icon(Icons.search_off, size: 48, color: Colors.grey),
                              SizedBox(height: 8),
                              Text('No reports found', style: TextStyle(color: Colors.grey)),
                            ],
                          ),
                        )
                      : ListView.builder(
                          itemCount: _reports.length,
                          itemBuilder: (context, index) {
                            final record = _reports[index];
                            final statusColor = _getStatusColor(record.status);
                            
                            return Card(
                              elevation: 3,
                              margin: EdgeInsets.symmetric(vertical: 4, horizontal: 8),
                              child: ListTile(
                                leading: Container(
                                  width: 50,
                                  height: 50,
                                  decoration: BoxDecoration(
                                    shape: BoxShape.circle,
                                    color: statusColor,
                                  ),
                                  child: Icon(
                                    _getStatusIcon(record.status),
                                    color: Colors.white,
                                    size: 24,
                                  ),
                                ),
                                title: Text(
                                  record.username,
                                  style: TextStyle(
                                    fontWeight: FontWeight.bold,
                                    fontSize: 16,
                                  ),
                                ),
                                subtitle: Column(
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: [
                                    SizedBox(height: 4),
                                    Container(
                                      padding: EdgeInsets.symmetric(horizontal: 8, vertical: 2),
                                      decoration: BoxDecoration(
                                        color: statusColor.withOpacity(0.2),
                                        borderRadius: BorderRadius.circular(12),
                                        border: Border.all(color: statusColor),
                                      ),
                                      child: Text(
                                        record.displayStatus,
                                        style: TextStyle(
                                          color: statusColor.withOpacity(0.9),
                                          fontWeight: FontWeight.bold,
                                          fontSize: 12,
                                        ),
                                      ),
                                    ),
                                    if (record.remarks != null && record.remarks!.isNotEmpty)
                                      Padding(
                                        padding: EdgeInsets.only(top: 4),
                                        child: Text(
                                          'Remarks: ${record.remarks}',
                                          style: TextStyle(
                                            fontSize: 12,
                                            color: Colors.grey[600],
                                            fontStyle: FontStyle.italic,
                                          ),
                                          maxLines: 2,
                                          overflow: TextOverflow.ellipsis,
                                        ),
                                      ),
                                    if (record.timestamp != null)
                                      Padding(
                                        padding: EdgeInsets.only(top: 4),
                                        child: Row(
                                          children: [
                                            Icon(Icons.access_time, size: 12, color: Colors.grey[600]),
                                            SizedBox(width: 4),
                                            Text(
                                              DateTime.parse(record.timestamp!).toLocal().toString().split(' ')[1].substring(0, 5),
                                              style: TextStyle(
                                                fontSize: 12,
                                                color: Colors.grey[600],
                                              ),
                                            ),
                                          ],
                                        ),
                                      ),
                                  ],
                                ),
                                trailing: _isHR && record.canEdit
                                    ? IconButton(
                                        onPressed: () => _showEditDialog(record),
                                        icon: Icon(Icons.edit, color: Colors.blue),
                                        tooltip: 'Edit Attendance',
                                      )
                                    : null,
                                onTap: _isHR && record.canEdit
                                    ? () => _showEditDialog(record)
                                    : null,
                              ),
                            );
                          },
                        ),
            ),
          ],
        ),
      ),
    );
  }
}