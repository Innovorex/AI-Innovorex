import React, { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Badge } from './ui/badge';
import { Camera, User, CheckCircle, XCircle, Clock } from 'lucide-react';

const EntranceZone = () => {
  const [customerName, setCustomerName] = useState('');
  const [registrationStatus, setRegistrationStatus] = useState(null);
  const [isRecording, setIsRecording] = useState(false);

  const recentRegistrations = [
    { name: 'John Doe', time: '14:32:15', status: 'success' },
    { name: 'Sarah Johnson', time: '14:28:42', status: 'success' },
    { name: 'Mike Chen', time: '14:25:18', status: 'success' },
    { name: 'Lisa Wilson', time: '14:22:33', status: 'success' },
    { name: 'David Brown', time: '14:19:45', status: 'failed' },
  ];

  const handleRegisterFace = () => {
    if (!customerName.trim()) {
      setRegistrationStatus({ type: 'error', message: 'Please enter a customer name' });
      return;
    }

    setIsRecording(true);
    setRegistrationStatus({ type: 'processing', message: 'Capturing face data...' });

    // Simulate face registration process
    setTimeout(() => {
      setIsRecording(false);
      const success = Math.random() > 0.2; // 80% success rate
      
      if (success) {
        setRegistrationStatus({ 
          type: 'success', 
          message: `Face registered successfully for ${customerName}!` 
        });
        setCustomerName('');
      } else {
        setRegistrationStatus({ 
          type: 'error', 
          message: 'Face registration failed. Please try again.' 
        });
      }
    }, 3000);
  };

  return (
    <div className="space-y-6">
      <div className="text-center">
        <h2 className="text-2xl font-semibold text-gray-900">Entrance Zone - Face Registration</h2>
        <p className="text-gray-600 mt-2">Register new customers for AI-powered recognition</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Video Feed Panel */}
        <Card className="rounded-xl shadow-sm">
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <Camera className="h-5 w-5 text-blue-600" />
              <span>Live Camera Feed</span>
              <Badge className={isRecording ? 'bg-red-100 text-red-800' : 'bg-green-100 text-green-800'}>
                {isRecording ? 'Recording' : 'Ready'}
              </Badge>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="relative bg-gray-900 rounded-lg overflow-hidden aspect-video">
              {/* Simulated video feed */}
              <div className="absolute inset-0 bg-gradient-to-br from-gray-800 to-gray-900 flex items-center justify-center">
                <div className="text-center text-white">
                  <Camera className="h-16 w-16 mx-auto mb-4 opacity-50" />
                  <p className="text-lg">Live Camera Feed</p>
                  <p className="text-sm opacity-75">Face Detection Active</p>
                </div>
              </div>

              {/* Face detection overlay */}
              <div className="absolute inset-0">
                {!isRecording && (
                  <div className="absolute top-8 left-8 w-32 h-40 border-2 border-green-400 rounded">
                    <div className="absolute -top-6 left-0 bg-green-400 text-black px-2 py-1 rounded text-xs">
                      Face Detected
                    </div>
                  </div>
                )}
                
                {isRecording && (
                  <div className="absolute top-8 left-8 w-32 h-40 border-2 border-red-400 rounded animate-pulse">
                    <div className="absolute -top-6 left-0 bg-red-400 text-white px-2 py-1 rounded text-xs">
                      Recording...
                    </div>
                  </div>
                )}
              </div>

              {/* Recording indicator */}
              {isRecording && (
                <div className="absolute top-4 right-4 flex items-center space-x-2 bg-red-600 text-white px-3 py-1 rounded-full">
                  <div className="w-2 h-2 bg-white rounded-full animate-pulse"></div>
                  <span className="text-sm">REC</span>
                </div>
              )}
            </div>

            {/* Camera controls */}
            <div className="mt-4 flex justify-center space-x-2">
              <Badge className="bg-blue-100 text-blue-800">Resolution: 1920x1080</Badge>
              <Badge className="bg-green-100 text-green-800">FPS: 30</Badge>
              <Badge className="bg-purple-100 text-purple-800">AI: Active</Badge>
            </div>
          </CardContent>
        </Card>

        {/* Registration Panel */}
        <div className="space-y-6">
          <Card className="rounded-xl shadow-sm">
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <User className="h-5 w-5 text-green-600" />
                <span>Face Registration</span>
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Enter Customer Name
                </label>
                <Input
                  type="text"
                  placeholder="e.g., John Smith"
                  value={customerName}
                  onChange={(e) => setCustomerName(e.target.value)}
                  disabled={isRecording}
                  className="rounded-lg"
                />
              </div>

              <Button 
                onClick={handleRegisterFace}
                disabled={isRecording || !customerName.trim()}
                className={`w-full rounded-lg ${isRecording ? 'bg-gray-400' : 'bg-blue-600 hover:bg-blue-700'}`}
              >
                {isRecording ? (
                  <div className="flex items-center space-x-2">
                    <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                    <span>Recording Face Data...</span>
                  </div>
                ) : (
                  'Register Face'
                )}
              </Button>

              {/* Status Message */}
              {registrationStatus && (
                <div className={`p-4 rounded-lg flex items-start space-x-3 ${
                  registrationStatus.type === 'success' ? 'bg-green-50 border border-green-200' :
                  registrationStatus.type === 'error' ? 'bg-red-50 border border-red-200' :
                  'bg-blue-50 border border-blue-200'
                }`}>
                  {registrationStatus.type === 'success' && <CheckCircle className="h-5 w-5 text-green-600 mt-0.5" />}
                  {registrationStatus.type === 'error' && <XCircle className="h-5 w-5 text-red-600 mt-0.5" />}
                  {registrationStatus.type === 'processing' && (
                    <div className="w-5 h-5 border-2 border-blue-600 border-t-transparent rounded-full animate-spin mt-0.5"></div>
                  )}
                  <div>
                    <p className={`text-sm font-medium ${
                      registrationStatus.type === 'success' ? 'text-green-800' :
                      registrationStatus.type === 'error' ? 'text-red-800' :
                      'text-blue-800'
                    }`}>
                      {registrationStatus.message}
                    </p>
                  </div>
                </div>
              )}
            </CardContent>
          </Card>

          {/* Recent Registrations */}
          <Card className="rounded-xl shadow-sm">
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <Clock className="h-5 w-5 text-gray-600" />
                <span>Recent Registrations</span>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {recentRegistrations.map((registration, index) => (
                  <div key={index} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                    <div className="flex items-center space-x-3">
                      <div className={`w-2 h-2 rounded-full ${
                        registration.status === 'success' ? 'bg-green-500' : 'bg-red-500'
                      }`}></div>
                      <span className="font-medium text-gray-900">{registration.name}</span>
                    </div>
                    <div className="text-right">
                      <p className="text-sm text-gray-600">{registration.time}</p>
                      <Badge className={registration.status === 'success' ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}>
                        {registration.status === 'success' ? 'Success' : 'Failed'}
                      </Badge>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
};

export default EntranceZone;