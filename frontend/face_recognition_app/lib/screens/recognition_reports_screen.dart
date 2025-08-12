import 'dart:convert';
import 'dart:html' as html;
import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';
import '../models/user.dart'; // Contains RecognitionReport model

class RecognitionReportsScreen extends StatefulWidget {
  @override
  _RecognitionReportsScreenState createState() => _RecognitionReportsScreenState();
}

class _RecognitionReportsScreenState extends State<RecognitionReportsScreen> {
  List<RecognitionReport> _reports = [];
  final TextEditingController _nameController = TextEditingController();
  final TextEditingController _cameraIdController = TextEditingController();
  final TextEditingController _dateController = TextEditingController();
  final TextEditingController _reportStartTimeController = TextEditingController();
  final TextEditingController _reportEndTimeController = TextEditingController();
  final TextEditingController _recognitionNameController = TextEditingController();
  final TextEditingController _recognitionDateController = TextEditingController();
  final TextEditingController _startTimeController = TextEditingController();
  final TextEditingController _endTimeController = TextEditingController();
  String? _selectedRecognitionCameraId;
  Map<String, String> _availableCameras = {};
  bool _isLoading = false;
  bool _isRecognizing = false;

  final String _backendUrl = 'https://facebackend.innovorex.co.in'; // Backend URL

  @override
  void initState() {
    super.initState();
    _loadReports();
    _loadAvailableCameras();
  }

  Future<Map<String, String>> _getAuthHeaders() async {
    final prefs = await SharedPreferences.getInstance();
    final accessToken = prefs.getString('access_token');
    print("Using accessToken: $accessToken");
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
      final Map<String, dynamic> queryParams = {};
      if (_nameController.text.isNotEmpty) queryParams['name'] = _nameController.text;
      if (_cameraIdController.text.isNotEmpty) queryParams['camera_id'] = _cameraIdController.text;
      if (_dateController.text.isNotEmpty) queryParams['date'] = _dateController.text;
      if (_reportStartTimeController.text.isNotEmpty) queryParams['start_time'] = _reportStartTimeController.text;
      if (_reportEndTimeController.text.isNotEmpty) queryParams['end_time'] = _reportEndTimeController.text;

      final uri = Uri.parse('$_backendUrl/recognition/reports').replace(queryParameters: queryParams);

      final response = await http.get(uri, headers: headers);

      if (response.statusCode == 200) {
        final List<dynamic> reportsJson = json.decode(response.body);
        setState(() {
          _reports = reportsJson.map((json) => RecognitionReport.fromJson(json)).toList();
          _isLoading = false;
        });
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

  Future<void> _loadAvailableCameras() async {
    try {
      final headers = await _getAuthHeaders();
      final response = await http.get(
        Uri.parse('$_backendUrl/cameras/available'),
        headers: headers,
      );

      if (response.statusCode == 200) {
        final Map<String, dynamic> camerasJson = json.decode(response.body);
        setState(() {
          _availableCameras = Map<String, String>.from(camerasJson);
          if (camerasJson.isNotEmpty) {
            _selectedRecognitionCameraId = camerasJson.keys.first;
          }
        });
      } else {
        final errorData = json.decode(response.body);
        throw Exception(errorData['detail'] ?? 'Failed to load available cameras');
      }
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Error loading available cameras: $e')),
      );
    }
  }

  Future<void> _performRecognition() async {
    if (_selectedRecognitionCameraId == null ||
        _recognitionDateController.text.isEmpty ||
        _startTimeController.text.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Camera ID, Date, and Start Time are required.')),
      );
      return;
    }

    setState(() {
      _isRecognizing = true;
    });

    try {
      final headers = await _getAuthHeaders();
      final response = await http.post(
        Uri.parse('$_backendUrl/recognition/recognize'),
        headers: headers,
        body: json.encode({
          'camera_id': _selectedRecognitionCameraId,
          'date': _recognitionDateController.text,
          'start_time': _startTimeController.text,
          'user_name': _recognitionNameController.text.isNotEmpty ? _recognitionNameController.text : null,
          'end_time': _endTimeController.text.isNotEmpty ? _endTimeController.text : null,
        }),
      );

      if (response.statusCode == 200) {
        final result = json.decode(response.body);
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text(result['message'])),
        );

        _recognitionNameController.clear();
        _recognitionDateController.clear();
        _startTimeController.clear();
        _endTimeController.clear();

        setState(() {
          _isRecognizing = false;
        });
        await _loadReports();
      } else {
        final errorData = json.decode(response.body);
        throw Exception(errorData['detail'] ?? 'Recognition failed!');
      }
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Error during recognition: $e')),
      );
      setState(() {
        _isRecognizing = false;
      });
    }
  }

  Future<void> _downloadExcel() async {
    try {
      final headers = await _getAuthHeaders();
      
      // Build the download URL with same filters as the reports
      String downloadUrl = '$_backendUrl/recognition/reports/download';
      List<String> queryParams = [];
      
      if (_nameController.text.isNotEmpty) {
        queryParams.add('name=${_nameController.text}');
      }
      
      if (_cameraIdController.text.isNotEmpty) {
        queryParams.add('camera_id=${_cameraIdController.text}');
      }
      
      if (_dateController.text.isNotEmpty) {
        queryParams.add('date=${_dateController.text}');
      }
      
      if (_reportStartTimeController.text.isNotEmpty) {
        queryParams.add('start_time=${_reportStartTimeController.text}');
      }
      
      if (_reportEndTimeController.text.isNotEmpty) {
        queryParams.add('end_time=${_reportEndTimeController.text}');
      }
      
      if (queryParams.isNotEmpty) {
        downloadUrl += '?${queryParams.join('&')}';
      }
      
      print('Debug: Recognition Reports Download URL: $downloadUrl');
      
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
              content: Text('Recognition reports Excel file downloaded successfully!'),
              backgroundColor: Colors.green,
            ),
          );
        } else {
          // For mobile platforms
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(
              content: Text('Download feature is available on web version'),
              backgroundColor: Colors.orange,
            ),
          );
        }
      } else {
        final errorData = json.decode(response.body);
        throw Exception(errorData['detail'] ?? 'Failed to download recognition reports');
      }
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text('Error downloading Recognition Reports Excel: $e'),
          backgroundColor: Colors.red,
        ),
      );
    }
  }

  String _getDownloadFileName() {
    // Generate filename based on current filters
    final now = DateTime.now();
    String filename = 'recognition_reports';
    
    if (_nameController.text.isNotEmpty) {
      filename += '_${_nameController.text}';
    }
    
    if (_dateController.text.isNotEmpty) {
      filename += '_${_dateController.text.replaceAll('-', '')}';
    } else {
      filename += '_${now.year}${now.month.toString().padLeft(2, '0')}${now.day.toString().padLeft(2, '0')}';
    }
    
    return '$filename.xlsx';
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('Face Recognition'),
        backgroundColor: Colors.purple,
      ),
      body: SingleChildScrollView(
        padding: EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Card(
              child: Padding(
                padding: EdgeInsets.all(16.0),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      'Perform Recognition',
                      style: TextStyle(
                        fontSize: 18,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                    SizedBox(height: 16),
                    TextField(
                      controller: _recognitionNameController,
                      decoration: InputDecoration(
                        labelText: 'User Name',
                        border: OutlineInputBorder(),
                        prefixIcon: Icon(Icons.person),
                      ),
                    ),
                    SizedBox(height: 12),
                    DropdownButtonFormField<String>(
                      value: _selectedRecognitionCameraId,
                      decoration: InputDecoration(
                        labelText: 'Camera ID',
                        border: OutlineInputBorder(),
                        prefixIcon: Icon(Icons.camera),
                      ),
                      items: _availableCameras.keys.map((String cameraId) {
                        return DropdownMenuItem<String>(
                          value: cameraId,
                          child: Text(cameraId),
                        );
                      }).toList(),
                      onChanged: (String? newValue) {
                        setState(() {
                          _selectedRecognitionCameraId = newValue;
                        });
                      },
                    ),
                    SizedBox(height: 12),
                    TextField(
                      controller: _recognitionDateController,
                      decoration: InputDecoration(
                        labelText: 'Date (DD/MM/YYYY)',
                        border: OutlineInputBorder(),
                        prefixIcon: Icon(Icons.calendar_today),
                      ),
                      onTap: () async {
                        DateTime? date = await showDatePicker(
                          context: context,
                          initialDate: DateTime.now(),
                          firstDate: DateTime(2020),
                          lastDate: DateTime.now().add(const Duration(days: 365 * 10)), // Allow selecting future dates
                        );
                        if (date != null) {
                          String formattedDate = "${date.day.toString().padLeft(2, '0')}/${date.month.toString().padLeft(2, '0')}/${date.year}";
                          _recognitionDateController.text = formattedDate;
                        }
                      },
                    ),
                    SizedBox(height: 12),
                    Row(
                      children: [
                        Expanded(
                          child: TextField(
                            controller: _startTimeController,
                            decoration: InputDecoration(
                              labelText: 'Start Time (HH:MM:SS)',
                              border: OutlineInputBorder(),
                              prefixIcon: Icon(Icons.access_time),
                            ),
                          ),
                        ),
                        SizedBox(width: 12),
                        Expanded(
                          child: TextField(
                            controller: _endTimeController,
                            decoration: InputDecoration(
                              labelText: 'End Time (HH:MM:SS)',
                              border: OutlineInputBorder(),
                              prefixIcon: Icon(Icons.access_time),
                              hintText: 'Optional - for playback',
                            ),
                          ),
                        ),
                      ],
                    ),
                    SizedBox(height: 16),
                    SizedBox(
                      width: double.infinity,
                      child: ElevatedButton(
                        onPressed: _isRecognizing ? null : _performRecognition,
                        child: _isRecognizing
                            ? CircularProgressIndicator(
                                valueColor: AlwaysStoppedAnimation<Color>(Colors.white),
                              )
                            : Text('Get the Report'),
                        style: ElevatedButton.styleFrom(
                          backgroundColor: Colors.blueAccent,
                          padding: EdgeInsets.symmetric(vertical: 16),
                          textStyle: TextStyle(fontSize: 16),
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            ),
            SizedBox(height: 16),
            Card(
              child: Padding(
                padding: EdgeInsets.all(16.0),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        Expanded(
                          child: Text(
                            'Filter Reports',
                            style: TextStyle(
                              fontSize: 18,
                              fontWeight: FontWeight.bold,
                            ),
                          ),
                        ),
                        IconButton(
                          icon: Icon(Icons.refresh),
                          onPressed: _loadReports,
                        ),
                      ],
                    ),
                    SizedBox(height: 16),
                    Row(
                      children: [
                        Expanded(
                          child: TextField(
                            controller: _nameController,
                            decoration: InputDecoration(
                              labelText: 'Filter by Name',
                              border: OutlineInputBorder(),
                            ),
                          ),
                        ),
                        SizedBox(width: 8),
                        Expanded(
                          child: TextField(
                            controller: _cameraIdController,
                            decoration: InputDecoration(
                              labelText: 'Camera ID',
                              border: OutlineInputBorder(),
                            ),
                          ),
                        ),
                      ],
                    ),
                    SizedBox(height: 12),
                    TextField(
                      controller: _dateController,
                      decoration: InputDecoration(
                        labelText: 'Filter by Date (DD/MM/YYYY)',
                        border: OutlineInputBorder(),
                        prefixIcon: Icon(Icons.calendar_today),
                      ),
                      onTap: () async {
                        DateTime? date = await showDatePicker(
                          context: context,
                          initialDate: DateTime.now(),
                          firstDate: DateTime(2020),
                          lastDate: DateTime.now().add(const Duration(days: 365 * 10)), // Allow selecting future dates
                        );
                        if (date != null) {
                          String formattedDate = "${date.day.toString().padLeft(2, '0')}/${date.month.toString().padLeft(2, '0')}/${date.year}";
                          _dateController.text = formattedDate;
                        }
                      },
                    ),
                    SizedBox(height: 12),
                    Row(
                      children: [
                        Expanded(
                          child: TextField(
                            controller: _reportStartTimeController,
                            decoration: InputDecoration(
                              labelText: 'Start Time (HH:MM:SS)',
                              border: OutlineInputBorder(),
                              prefixIcon: Icon(Icons.access_time),
                            ),
                          ),
                        ),
                        SizedBox(width: 12),
                        Expanded(
                          child: TextField(
                            controller: _reportEndTimeController,
                            decoration: InputDecoration(
                              labelText: 'End Time (HH:MM:SS)',
                              border: OutlineInputBorder(),
                              prefixIcon: Icon(Icons.access_time),
                            ),
                          ),
                        ),
                      ],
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
                              _nameController.clear();
                              _cameraIdController.clear();
                              _dateController.clear();
                              _reportStartTimeController.clear();
                              _reportEndTimeController.clear();
                              _loadReports();
                            },
                            child: const Text('Clear Filters'),
                            style: ElevatedButton.styleFrom(
                              backgroundColor: Colors.grey,
                            ),
                          ),
                        ),
                        const SizedBox(width: 8),
                        Expanded(
                          child: ElevatedButton.icon(
                            onPressed: _downloadExcel,
                            icon: const Icon(Icons.file_download, size: 18),
                            label: const Text('Download Excel'),
                            style: ElevatedButton.styleFrom(
                              backgroundColor: Colors.green,
                              foregroundColor: Colors.white,
                            ),
                          ),
                        ),
                      ],
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 16),
            Card(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Padding(
                    padding: const EdgeInsets.all(16.0),
                    child: Text(
                      'Recognition Reports (${_reports.length})',
                      style: const TextStyle(
                        fontSize: 18,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                  ),
                  _isLoading
                      ? const Padding(
                          padding: EdgeInsets.all(32.0),
                          child: Center(child: CircularProgressIndicator()),
                        )
                      : _reports.isEmpty
                          ? const Padding(
                              padding: EdgeInsets.all(32.0),
                              child: Center(
                                child: Column(
                                  children: [
                                    Icon(Icons.search_off,
                                        size: 48, color: Colors.grey),
                                    SizedBox(height: 8),
                                    Text('No reports found',
                                        style: TextStyle(color: Colors.grey)),
                                  ],
                                ),
                              ),
                            )
                          : ListView.builder(
                              shrinkWrap: true,
                              physics: const NeverScrollableScrollPhysics(),
                              itemCount: _reports.length,
                              itemBuilder: (context, index) {
                                final report = _reports[index];
                                final createdAt = DateTime.parse(report.createdAt);
                                final formattedCreatedAt = 
                                    "${createdAt.day.toString().padLeft(2, '0')}/${createdAt.month.toString().padLeft(2, '0')}/${createdAt.year} "
                                    "${createdAt.hour.toString().padLeft(2, '0')}:${createdAt.minute.toString().padLeft(2, '0')}";

                                return ListTile(
                                  leading: CircleAvatar(
                                    child: Text(report.name[0].toUpperCase()),
                                    backgroundColor: Colors.purple,
                                  ),
                                  title: Text(report.name),
                                  subtitle: Text('Camera: ${report.cameraId}'),
                                  trailing: Text('${report.date}\n${report.time}'),
                                  isThreeLine: true,
                                );
                              },
                            ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  @override
  void dispose() {
    _nameController.dispose();
    _cameraIdController.dispose();
    _dateController.dispose();
    _recognitionNameController.dispose();
    _recognitionDateController.dispose();
    _startTimeController.dispose();
    _endTimeController.dispose();
    _reportStartTimeController.dispose();
    _reportEndTimeController.dispose();
    super.dispose();
  }
}
