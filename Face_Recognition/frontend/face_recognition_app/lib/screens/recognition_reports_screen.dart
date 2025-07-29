import 'package:flutter/material.dart';
import '../models/user.dart';
import '../services/api_service.dart';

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

  @override
  void initState() {
    super.initState();
    _loadReports();
    _loadAvailableCameras();
  }

  Future<void> _loadReports() async {
    setState(() {
      _isLoading = true;
    });

    try {
      final reports = await ApiService.getRecognitionReports(
        name: _nameController.text.isNotEmpty ? _nameController.text : null,
        cameraId: _cameraIdController.text.isNotEmpty ? _cameraIdController.text : null,
        date: _dateController.text.isNotEmpty ? _dateController.text : null,
        startTime: _reportStartTimeController.text.isNotEmpty ? _reportStartTimeController.text : null,
        endTime: _reportEndTimeController.text.isNotEmpty ? _reportEndTimeController.text : null,
      );
      setState(() {
        _reports = reports;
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

  Future<void> _loadAvailableCameras() async {
    try {
      final cameras = await ApiService.getAvailableCameras();
      setState(() {
        _availableCameras = cameras;
        if (cameras.isNotEmpty) {
          _selectedRecognitionCameraId = cameras.keys.first;
        }
      });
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
      final result = await ApiService.recognizeFaces(
        _selectedRecognitionCameraId!,
        _recognitionDateController.text,
        _recognitionNameController.text,
        startTime: _startTimeController.text.isNotEmpty ? _startTimeController.text : null,
        endTime: _endTimeController.text.isNotEmpty ? _endTimeController.text : null,
      );

      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text(result['message'])),
      );

      _recognitionNameController.clear();
      _recognitionDateController.clear();
      _startTimeController.clear();
      _endTimeController.clear();

      // Reset recognition state immediately after API call completes successfully
      setState(() {
        _isRecognizing = false;
      });
      await _loadReports();
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Error during recognition: $e')),
      );
      // Ensure recognition state is reset even on error
      setState(() {
        _isRecognizing = false;
      });
    }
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
                          lastDate: DateTime.now(),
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
                          lastDate: DateTime.now(),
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
