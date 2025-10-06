import React, { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Badge } from './ui/badge';
import { Eye, EyeOff, Shield, Camera, Users, BarChart3, Lock, User } from 'lucide-react';

const LoginScreen = ({ onLogin }) => {
  const [credentials, setCredentials] = useState({
    username: '',
    password: ''
  });
  const [showPassword, setShowPassword] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsLoading(true);
    setError('');

    try {
      // Simulate authentication delay
      await new Promise(resolve => setTimeout(resolve, 1000));

      // Simple authentication check (in real app, this would be API call)
      if (credentials.username === 'admin' && credentials.password === 'retail2024') {
        onLogin({ 
          username: credentials.username, 
          role: 'administrator',
          permissions: ['all']
        });
      } else if (credentials.username === 'operator' && credentials.password === 'cctv123') {
        onLogin({ 
          username: credentials.username, 
          role: 'operator',
          permissions: ['view', 'monitor']
        });
      } else {
        setError('Invalid username or password');
      }
    } catch (err) {
      setError('Login failed. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleInputChange = (field, value) => {
    setCredentials(prev => ({
      ...prev,
      [field]: value
    }));
    if (error) setError(''); // Clear error when user types
  };

  const demoCredentials = [
    { username: 'admin', password: 'retail2024', role: 'Administrator' },
    { username: 'operator', password: 'cctv123', role: 'Operator' }
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 via-gray-800 to-black flex items-center justify-center p-4">
      {/* Background Pattern */}
      <div className="absolute inset-0 opacity-5">
        <div className="absolute inset-0" style={{
          backgroundImage: `url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%23059669' fill-opacity='1'%3E%3Ccircle cx='30' cy='30' r='2'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E")`,
          backgroundSize: '60px 60px'
        }} />
      </div>

      <div className="relative z-10 w-full max-w-md">
        {/* Logo and Title */}
        <div className="text-center mb-8">
          <div className="mx-auto w-20 h-20 bg-primary/20 rounded-full flex items-center justify-center mb-4 border-2 border-primary/30">
            <Camera className="h-10 w-10 text-primary" />
          </div>
          <h1 className="text-3xl font-bold text-white mb-2">Retail AI System</h1>
          <p className="text-gray-400">CCTV Surveillance & Analytics Platform</p>
        </div>

        {/* Main Login Card */}
        <Card className="bg-gray-800/50 backdrop-blur border-gray-700 shadow-2xl">
          <CardHeader className="space-y-1 pb-4">
            <CardTitle className="text-2xl font-bold text-center text-white flex items-center justify-center space-x-2">
              <Shield className="h-6 w-6 text-primary" />
              <span>Secure Access</span>
            </CardTitle>
            <p className="text-gray-400 text-center text-sm">
              Enter your credentials to access the system
            </p>
          </CardHeader>
          
          <CardContent className="space-y-6">
            <form onSubmit={handleSubmit} className="space-y-4">
              {/* Username Input */}
              <div className="space-y-2">
                <label className="text-sm font-medium text-gray-300">Username</label>
                <div className="relative">
                  <User className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
                  <Input
                    type="text"
                    placeholder="Enter username"
                    value={credentials.username}
                    onChange={(e) => handleInputChange('username', e.target.value)}
                    className="pl-10 bg-gray-700/50 border-gray-600 text-white placeholder-gray-400 focus:border-primary"
                    required
                  />
                </div>
              </div>

              {/* Password Input */}
              <div className="space-y-2">
                <label className="text-sm font-medium text-gray-300">Password</label>
                <div className="relative">
                  <Lock className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
                  <Input
                    type={showPassword ? 'text' : 'password'}
                    placeholder="Enter password"
                    value={credentials.password}
                    onChange={(e) => handleInputChange('password', e.target.value)}
                    className="pl-10 pr-10 bg-gray-700/50 border-gray-600 text-white placeholder-gray-400 focus:border-primary"
                    required
                  />
                  <button
                    type="button"
                    onClick={() => setShowPassword(!showPassword)}
                    className="absolute right-3 top-1/2 transform -translate-y-1/2 text-gray-400 hover:text-gray-300"
                  >
                    {showPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                  </button>
                </div>
              </div>

              {/* Error Message */}
              {error && (
                <div className="p-3 bg-red-500/20 border border-red-500/30 rounded-lg text-red-400 text-sm">
                  {error}
                </div>
              )}

              {/* Login Button */}
              <Button 
                type="submit" 
                className="w-full bg-primary hover:bg-primary/90 text-white font-medium py-2.5"
                disabled={isLoading || !credentials.username || !credentials.password}
              >
                {isLoading ? (
                  <div className="flex items-center space-x-2">
                    <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
                    <span>Authenticating...</span>
                  </div>
                ) : (
                  <div className="flex items-center space-x-2">
                    <Shield className="h-4 w-4" />
                    <span>Access System</span>
                  </div>
                )}
              </Button>
            </form>

            {/* Demo Credentials */}
            <div className="border-t border-gray-700 pt-4">
              <p className="text-xs text-gray-400 mb-3 text-center">Demo Credentials:</p>
              <div className="space-y-2">
                {demoCredentials.map((cred, index) => (
                  <button
                    key={index}
                    onClick={() => setCredentials({ username: cred.username, password: cred.password })}
                    className="w-full p-2 bg-gray-700/30 hover:bg-gray-700/50 rounded border border-gray-600 transition-colors text-left"
                  >
                    <div className="flex items-center justify-between">
                      <div>
                        <div className="text-sm text-white font-medium">{cred.username}</div>
                        <div className="text-xs text-gray-400">{cred.password}</div>
                      </div>
                      <Badge variant="outline" className="text-xs border-primary/30 text-primary">
                        {cred.role}
                      </Badge>
                    </div>
                  </button>
                ))}
              </div>
            </div>
          </CardContent>
        </Card>

        {/* System Features */}
        <div className="mt-8 grid grid-cols-3 gap-4 text-center">
          <div className="flex flex-col items-center space-y-2">
            <div className="w-10 h-10 bg-primary/20 rounded-lg flex items-center justify-center">
              <Camera className="h-5 w-5 text-primary" />
            </div>
            <span className="text-xs text-gray-400">Multi-Camera</span>
          </div>
          <div className="flex flex-col items-center space-y-2">
            <div className="w-10 h-10 bg-success/20 rounded-lg flex items-center justify-center">
              <Users className="h-5 w-5 text-success" />
            </div>
            <span className="text-xs text-gray-400">Face Recognition</span>
          </div>
          <div className="flex flex-col items-center space-y-2">
            <div className="w-10 h-10 bg-warning/20 rounded-lg flex items-center justify-center">
              <BarChart3 className="h-5 w-5 text-warning" />
            </div>
            <span className="text-xs text-gray-400">Analytics</span>
          </div>
        </div>

        {/* Footer */}
        <div className="mt-8 text-center text-xs text-gray-500">
          <p>Retail AI Tracking System v1.0.0</p>
          <p className="mt-1">Secure • Reliable • Intelligent</p>
        </div>
      </div>
    </div>
  );
};

export default LoginScreen;