import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';

class LpLogsScreen extends StatefulWidget {
  @override
  _LpLogsScreenState createState() => _LpLogsScreenState();
}

class _LpLogsScreenState extends State<LpLogsScreen> {
  List logs = [];

  Future<void> fetchLogs() async {
    final url = Uri.parse('http://207.180.240.202:6966/lp-logs');
    final response = await http.get(url);
    if (response.statusCode == 200) {
      setState(() {
        logs = jsonDecode(response.body)['logs'];
      });
    }
  }

  @override
  void initState() {
    super.initState();
    fetchLogs();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text('License Plate Logs')),
      body: ListView.builder(
        itemCount: logs.length,
        itemBuilder: (context, idx) => ListTile(
          title: Text(logs[idx].toString()),
        ),
      ),
    );
  }
}