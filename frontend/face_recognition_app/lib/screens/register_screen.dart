import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;

class RegisterScreen extends StatefulWidget {
  @override
  State<RegisterScreen> createState() => _RegisterScreenState();
}

class _RegisterScreenState extends State<RegisterScreen> {
  final _formKey = GlobalKey<FormState>();
  final TextEditingController _usernameController = TextEditingController();
  final TextEditingController _emailController = TextEditingController();
  final TextEditingController _passwordController = TextEditingController();

  bool _isLoading = false;
  bool _loadingUsers = false; // Loader for user list
  String _selectedRole = 'admin'; // Default role
  String? _selectedUserId; // For face user linking
  List<Map<String, dynamic>> _availableUsers = [];
  List<Map<String, dynamic>> _filteredUsers = [];

  final String _backendUrl = 'https://facebackend.innovorex.co.in';

  @override
  void initState() {
    super.initState();
    _loadAvailableUsers();
    _usernameController.addListener(_filterUsersByUsername);
  }

  @override
  void dispose() {
    _usernameController.removeListener(_filterUsersByUsername);
    _usernameController.dispose();
    _emailController.dispose();
    _passwordController.dispose();
    super.dispose();
  }

  Future<void> _loadAvailableUsers() async {
    setState(() => _loadingUsers = true);
    try {
      final response = await http.get(
        Uri.parse('$_backendUrl/users/'),
        headers: {'Content-Type': 'application/json'},
      );

      print('API status: ${response.statusCode}');
      print('API body: ${response.body}');

      if (response.statusCode == 200) {
        final List<dynamic> users = json.decode(response.body);
        setState(() {
          _availableUsers = users.map((user) => {
            'id': user['id'].toString(),
            'name': user['name'] ?? '',
          }).toList();
          _filterUsersByUsername(); // Apply initial filter
        });
      } else {
        setState(() {
          _availableUsers = [];
          _filteredUsers = [];
        });
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Failed to load face users.')),
        );
      }
    } catch (e) {
      setState(() {
        _availableUsers = [];
        _filteredUsers = [];
      });
      print('Error loading users: $e');
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Error loading face users.')),
      );
    } finally {
      setState(() => _loadingUsers = false);
    }
  }

  void _filterUsersByUsername() {
    final username = _usernameController.text.trim();
    setState(() {
      _filteredUsers = _availableUsers
          .where((user) => user['name'] != null && user['name'].toString().trim() == username)
          .toList();
      // If the selected ID is no longer in the filtered list, clear it
      if (!_filteredUsers.any((user) => user['id'] == _selectedUserId)) {
        _selectedUserId = null;
      }
    });
  }

  Future<void> _register() async {
    if (!_formKey.currentState!.validate()) return;
    setState(() => _isLoading = true);

    try {
      int? linkedUserId;
      if (_selectedRole == 'employee') {
        // Check if username exists in face recognition system via backend
        final username = _usernameController.text.trim();
        final checkResponse = await http.get(
          Uri.parse('$_backendUrl/users/check_face_user?name=$username'),
          headers: {'Content-Type': 'application/json'},
        );
        final checkData = json.decode(checkResponse.body);
        if (!checkData['found']) {
          ScaffoldMessenger.of(context).showSnackBar(
            SnackBar(content: Text('Reports not found: No face data registered for this username.')),
          );
          setState(() => _isLoading = false);
          return;
        }
        // Get the user_id for linking
        linkedUserId = checkData['user']['id'];
      }

      Map<String, dynamic> requestBody = {
        'username': _usernameController.text,
        'email': _emailController.text,
        'password': _passwordController.text,
        'role': _selectedRole,
      };

      // Add user_id for employee role
      if (_selectedRole == 'employee' && linkedUserId != null) {
        requestBody['user_id'] = linkedUserId;
      }

      final response = await http.post(
        Uri.parse('$_backendUrl/users/app_register'),
        headers: {'Content-Type': 'application/json'},
        body: json.encode(requestBody),
      );

      if (response.statusCode == 200) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Registration successful! Please login.')),
        );
        Navigator.pop(context);
      } else {
        final errorData = json.decode(response.body);
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text(errorData['detail'] ?? 'Registration failed!')),
        );
      }
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('An error occurred: $e')),
      );
    } finally {
      setState(() => _isLoading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text('Register')),
      body: Center(
        child: SingleChildScrollView(
          child: Card(
            margin: EdgeInsets.symmetric(horizontal: 32),
            elevation: 8,
            shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
            child: Padding(
              padding: const EdgeInsets.all(24.0),
              child: Form(
                key: _formKey,
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    TextFormField(
                      controller: _usernameController,
                      decoration: InputDecoration(labelText: 'Username'),
                      validator: (v) => v == null || v.isEmpty ? 'Enter username' : null,
                    ),
                    SizedBox(height: 18),
                    TextFormField(
                      controller: _emailController,
                      decoration: InputDecoration(labelText: 'Email'),
                      keyboardType: TextInputType.emailAddress,
                      validator: (v) => v == null || v.isEmpty || !v.contains('@') ? 'Enter a valid email' : null,
                    ),
                    SizedBox(height: 18),
                    TextFormField(
                      controller: _passwordController,
                      decoration: InputDecoration(labelText: 'Password'),
                      obscureText: true,
                      validator: (v) => v == null || v.isEmpty ? 'Enter password' : null,
                    ),
                    SizedBox(height: 18),
                    DropdownButtonFormField<String>(
                      value: _selectedRole,
                      decoration: InputDecoration(labelText: 'Role'),
                      items: <String>['HR', 'admin', 'employee'].map((String value) {
                        String displayText;
                        switch (value) {
                          case 'admin':
                            displayText = 'Admin';
                            break;
                          case 'HR':
                            displayText = 'HR Manager';
                            break;
                          case 'employee':
                            displayText = 'Employee';
                            break;
                          default:
                            displayText = value;
                        }
                        return DropdownMenuItem<String>(
                          value: value,
                          child: Text(displayText),
                        );
                      }).toList(),
                      onChanged: (String? newValue) {
                        setState(() {
                          _selectedRole = newValue!;
                          _selectedUserId = null;
                          if (_selectedRole == 'employee') {
                            _filterUsersByUsername();
                          }
                        });
                      },
                    ),

                    if (_selectedRole == 'employee') ...[
                      SizedBox(height: 8),
                      Container(
                        padding: EdgeInsets.all(12),
                        decoration: BoxDecoration(
                          color: Colors.blue.shade50,
                          borderRadius: BorderRadius.circular(8),
                          border: Border.all(color: Colors.blue.shade200),
                        ),
                        child: Row(
                          children: [
                            Icon(Icons.info, color: Colors.blue.shade600, size: 20),
                            SizedBox(width: 8),
                            Expanded(
                              child: Text(
                                'Your face must already be registered in the system. Enter your username as registered by HR. If not found, you will see "reports not found".',
                                style: TextStyle(
                                  color: Colors.blue.shade700,
                                  fontSize: 13,
                                ),
                              ),
                            ),
                          ],
                        ),
                      ),
                    ],

                    SizedBox(height: 24),
                    SizedBox(
                      width: double.infinity,
                      child: ElevatedButton(
                        onPressed: _isLoading ? null : _register,
                        child: _isLoading
                            ? CircularProgressIndicator(color: Colors.white)
                            : Text('Register'),
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ),
        ),
      ),
    );
  }
}
