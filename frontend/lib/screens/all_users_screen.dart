import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';

class AllUsersScreen extends StatefulWidget {
  @override
  _AllUsersScreenState createState() => _AllUsersScreenState();
}

class _AllUsersScreenState extends State<AllUsersScreen> {
  List<String> users = [];

  Future<void> fetchUsers() async {
    final url = Uri.parse('http://207.180.240.202:6966/All_Users');
    final response = await http.get(url);
    if (response.statusCode == 200) {
      setState(() {
        users = List<String>.from(jsonDecode(response.body));
      });
    }
  }

  @override
  void initState() {
    super.initState();
    fetchUsers();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text('All Users')),
      body: ListView.builder(
        itemCount: users.length,
        itemBuilder: (context, idx) => ListTile(title: Text(users[idx])),
      ),
    );
  }
}