import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';

class FaceLogsScreenWithIntrusion extends StatefulWidget {
  @override
  _FaceLogsScreenWithIntrusionState createState() => _FaceLogsScreenWithIntrusionState();
}

class _FaceLogsScreenWithIntrusionState extends State<FaceLogsScreenWithIntrusion> {
  List logs = [];
  bool loading = false;
  late final ScrollController _scrollController;
  late final _timer;

  @override
  void initState() {
    super.initState();
    _scrollController = ScrollController();
    fetchLogs();
    // Auto-refresh every 3 seconds
    _timer = Future.delayed(Duration.zero, () {
      fetchLogs();
      _timer;
    });
    // Or, for real periodic updates:
    // _timer = Timer.periodic(Duration(seconds: 3), (_) => fetchLogs());
  }

  Future<void> fetchLogs() async {
    setState(() => loading = true);
    final url = Uri.parse('http://207.180.240.202:6966/Face_Recognition_logs');
    final response = await http.get(url);
    if (response.statusCode == 200) {
      final logData = jsonDecode(response.body)['logs'] as List;
      setState(() {
        logs = List.from(logData.reversed); // latest first
        loading = false;
      });
    } else {
      setState(() => loading = false);
    }
  }

  @override
  void dispose() {
    // _timer.cancel(); // If using Timer.periodic
    _scrollController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text('Face Logs')),
      body: Column(
        children: [
          if (loading) LinearProgressIndicator(),
          Expanded(
            child: RefreshIndicator(
              onRefresh: fetchLogs,
              child: ListView.builder(
                controller: _scrollController,
                itemCount: logs.length,
                itemBuilder: (context, idx) {
                  final log = logs[idx];
                  return Card(
                    child: ListTile(
                      leading: Icon(
                        log['has_access'] ? Icons.check_circle : Icons.cancel,
                        color: log['has_access'] ? Colors.green : Colors.red,
                      ),
                      title: Text(
                        '${log['name']}',
                        style: TextStyle(fontWeight: FontWeight.bold),
                      ),
                      subtitle: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text('Camera: ${log['camera_id']}'),
                          Text(
                            log['time'],
                            style: TextStyle(color: Colors.grey[700], fontSize: 13),
                          ),
                        ],
                      ),
                      trailing: Text(
                        log['has_access'] ? "Access" : "No Access",
                        style: TextStyle(
                          color: log['has_access'] ? Colors.green : Colors.red,
                          fontWeight: FontWeight.bold,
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
      floatingActionButton: FloatingActionButton(
        onPressed: fetchLogs,
        child: Icon(Icons.refresh),
        tooltip: 'Refresh logs',
      ),
    );
  }
}
