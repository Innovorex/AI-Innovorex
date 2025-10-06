import React, { useState, useEffect, useRef } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Badge } from './ui/badge';
import { Camera, User, UserPlus, CheckCircle, XCircle, Users } from 'lucide-react';
import retailAPI from '../api/retailApi';

const CCTVEntranceZone = () => {
  const [newCustomerName, setNewCustomerName] = useState('');
  const [isRegistering, setIsRegistering] = useState(false);
  const [registrationStatus, setRegistrationStatus] = useState(null);
  const [detectedFaces, setDetectedFaces] = useState([]);
  const [cameraFrame, setCameraFrame] = useState(null);
  const [isCapturing, setIsCapturing] = useState(false);
  const videoRef = useRef(null);
  const canvasRef = useRef(null);

  // Mock detected faces (replace with real face detection data)
  const [mockFaces] = useState([
    { id: 1, name: 'John Doe', confidence: 0.94, status: 'recognized', thumbnail: '👤' },
    { id: 2, name: 'Sarah Johnson', confidence: 0.87, status: 'recognized', thumbnail: '👤' },
    { id: 3, name: 'Unknown Person', confidence: 0.72, status: 'unknown', thumbnail: '❓' },
    { id: 4, name: 'Mike Chen', confidence: 0.91, status: 'recognized', thumbnail: '👤' },
  ]);

  // Initialize camera feed
  useEffect(() => {
    const interval = setInterval(async () => {
      try {
        const frameBlob = await retailAPI.getCameraFrame('entrance');
        const frameUrl = URL.createObjectURL(frameBlob);
        setCameraFrame(frameUrl);
      } catch (error) {
        console.error('Failed to get camera frame:', error);
      }
    }, 500); // Update every 500ms

    return () => clearInterval(interval);
  }, []);

  // Load face detection data periodically
  useEffect(() => {
    // In a real implementation, this would fetch live face detection data
    setDetectedFaces(mockFaces);
    
    const interval = setInterval(() => {
      // Update with real-time face detection data
      setDetectedFaces(mockFaces);
    }, 2000);

    return () => clearInterval(interval);
  }, []);

  const capturePhoto = () => {
    return new Promise((resolve) => {
      if (!videoRef.current || !canvasRef.current) {
        resolve(null);
        return;
      }

      const canvas = canvasRef.current;
      const video = videoRef.current;
      const context = canvas.getContext('2d');

      canvas.width = video.videoWidth;
      canvas.height = video.videoHeight;
      context.drawImage(video, 0, 0);

      canvas.toBlob(resolve, 'image/jpeg', 0.8);
    });
  };

  const handleRegister = async () => {
    if (!newCustomerName.trim()) return;
    
    setIsRegistering(true);
    setRegistrationStatus({ type: 'processing', message: 'Capturing face data...' });
    
    try {
      // First, create customer record
      const customerData = {
        person_name: newCustomerName.trim(),
        email: null,
        phone: null
      };

      const customer = await retailAPI.createCustomer(customerData);

      // Then register face
      const formData = new FormData();
      formData.append('name', newCustomerName.trim());
      
      // If we have a photo capture, add it
      if (isCapturing) {
        const photoBlob = await capturePhoto();
        if (photoBlob) {
          formData.append('photo', photoBlob, 'face_capture.jpg');
        }
      }

      const result = await retailAPI.registerFace(formData);

      setRegistrationStatus({ 
        type: 'success', 
        message: `Successfully registered ${newCustomerName}` 
      });
      setNewCustomerName('');

      // Refresh face detection data
      setTimeout(() => {
        setDetectedFaces(prev => [...prev, {
          id: Date.now(),
          name: newCustomerName,
          confidence: 0.95,
          status: 'recognized',
          thumbnail: '👤'
        }]);
      }, 1000);

    } catch (error) {
      console.error('Registration failed:', error);
      setRegistrationStatus({ 
        type: 'error', 
        message: `Registration failed: ${error.message}` 
      });
    } finally {
      setIsRegistering(false);
      setTimeout(() => setRegistrationStatus(null), 5000);
    }
  };

  useEffect(() => {
    const handleKeyPress = (e) => {
      if (e.key === 'r' || e.key === 'R') {
        handleRegister();
      }
    };

    window.addEventListener('keydown', handleKeyPress);
    return () => window.removeEventListener('keydown', handleKeyPress);
  }, [newCustomerName]);

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Main Camera Feed */}
        <div className="lg:col-span-2">
          <Card className="bg-card border-primary/30 shadow-xl">
            <CardHeader className="pb-2">
              <CardTitle className="flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <Camera className="h-5 w-5 text-primary" />
                  <span className="text-foreground">ENTRANCE CAM-01</span>
                </div>
                <div className="flex items-center space-x-3">
                  <div className="flex items-center space-x-1">
                    <div className="w-2 h-2 bg-destructive rounded-full live-indicator"></div>
                    <span className="text-xs text-destructive">LIVE</span>
                  </div>
                  <Badge className="bg-success/20 text-success border-success/30">
                    1920x1080 • 30fps
                  </Badge>
                </div>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="relative bg-black rounded-lg overflow-hidden aspect-video cctv-border live">
                {/* Camera Feed */}
                {cameraFrame ? (
                  <img 
                    src={cameraFrame} 
                    alt="Entrance Camera Feed"
                    className="w-full h-full object-cover"
                  />
                ) : (
                  <div className="absolute inset-0 bg-gradient-to-br from-gray-900 via-black to-gray-800">
                    <div className="absolute inset-0 opacity-20">
                      <div className="grid grid-cols-8 grid-rows-6 h-full">
                        {Array.from({ length: 48 }).map((_, i) => (
                          <div key={i} className="border border-green-500/10"></div>
                        ))}
                      </div>
                    </div>
                  </div>
                )}

                {/* Face detection overlays */}
                <div className="absolute inset-0">
                  {/* Person 1 - Recognized */}
                  <div className="absolute top-16 left-20 w-24 h-32 border-2 border-success rounded-lg">
                    <div className="absolute -top-8 left-0 bg-success text-black px-2 py-1 rounded text-xs font-semibold">
                      John Doe (94%)
                    </div>
                  </div>

                  {/* Person 2 - Unknown */}
                  <div className="absolute top-24 right-32 w-20 h-28 border-2 border-warning rounded-lg animate-pulse">
                    <div className="absolute -top-8 left-0 bg-warning text-black px-2 py-1 rounded text-xs font-semibold">
                      Unknown (72%)
                    </div>
                  </div>

                  {/* Person 3 - Recognized */}
                  <div className="absolute bottom-20 left-32 w-22 h-30 border-2 border-success rounded-lg">
                    <div className="absolute -top-8 left-0 bg-success text-black px-2 py-1 rounded text-xs font-semibold">
                      Sarah (87%)
                    </div>
                  </div>
                </div>

                {/* Camera overlay info */}
                <div className="absolute top-4 left-4 bg-black/70 px-3 py-1 rounded text-xs text-primary">
                  CAM-01 | ENTRANCE
                </div>
                <div className="absolute top-4 right-4 bg-black/70 px-3 py-1 rounded text-xs text-foreground">
                  {new Date().toLocaleTimeString()}
                </div>
                
                {/* Detection counter */}
                <div className="absolute bottom-4 left-4 bg-black/70 px-3 py-2 rounded">
                  <div className="text-xs text-muted-foreground mb-1">FACES DETECTED</div>
                  <div className="text-lg font-semibold text-primary">{detectedFaces.length}</div>
                </div>
              </div>

              {/* Hidden video element for photo capture */}
              <video
                ref={videoRef}
                style={{ display: 'none' }}
                autoPlay
                muted
              />
              <canvas
                ref={canvasRef}
                style={{ display: 'none' }}
              />
            </CardContent>
          </Card>
        </div>

        {/* Right Sidebar */}
        <div className="space-y-6">
          {/* Detected Faces */}
          <Card className="bg-card border-primary/30 shadow-xl">
            <CardHeader className="pb-3">
              <CardTitle className="flex items-center space-x-2">
                <Users className="h-5 w-5 text-warning" />
                <span>Detected Faces</span>
                <Badge className="bg-warning/20 text-warning border-warning/30">
                  {detectedFaces.length}
                </Badge>
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              {detectedFaces.map((face) => (
                <div key={face.id} className="flex items-center space-x-3 p-3 bg-muted/50 rounded-lg border border-border">
                  <div className="text-2xl">{face.thumbnail}</div>
                  <div className="flex-1">
                    <div className="font-medium text-foreground">{face.name}</div>
                    <div className="text-xs text-muted-foreground">
                      Confidence: {(face.confidence * 100).toFixed(0)}%
                    </div>
                  </div>
                  <Badge className={
                    face.status === 'recognized' 
                      ? 'bg-success/20 text-success border-success/30'
                      : 'bg-warning/20 text-warning border-warning/30'
                  }>
                    {face.status}
                  </Badge>
                </div>
              ))}
            </CardContent>
          </Card>

          {/* Registration Panel */}
          <Card className="bg-card border-primary/30 shadow-xl">
            <CardHeader className="pb-3">
              <CardTitle className="flex items-center space-x-2">
                <UserPlus className="h-5 w-5 text-primary" />
                <span>Register New Customer</span>
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <Input
                  type="text"
                  placeholder="Enter customer name"
                  value={newCustomerName}
                  onChange={(e) => setNewCustomerName(e.target.value)}
                  disabled={isRegistering}
                  className="bg-input-background border-border focus:border-primary"
                />
              </div>
              
              <Button 
                onClick={handleRegister}
                disabled={isRegistering || !newCustomerName.trim()}
                className="w-full bg-primary hover:bg-primary/90 text-primary-foreground"
              >
                {isRegistering ? (
                  <div className="flex items-center space-x-2">
                    <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                    <span>Registering...</span>
                  </div>
                ) : (
                  <div className="flex items-center space-x-2">
                    <UserPlus className="h-4 w-4" />
                    <span>Register Face (R)</span>
                  </div>
                )}
              </Button>

              {registrationStatus && (
                <div className={`p-3 rounded-lg flex items-start space-x-3 ${
                  registrationStatus.type === 'success' ? 'bg-success/20 border border-success/30' :
                  registrationStatus.type === 'error' ? 'bg-destructive/20 border border-destructive/30' :
                  'bg-primary/20 border border-primary/30'
                }`}>
                  {registrationStatus.type === 'success' && <CheckCircle className="h-5 w-5 text-success mt-0.5" />}
                  {registrationStatus.type === 'error' && <XCircle className="h-5 w-5 text-destructive mt-0.5" />}
                  {registrationStatus.type === 'processing' && (
                    <div className="w-5 h-5 border-2 border-primary border-t-transparent rounded-full animate-spin mt-0.5"></div>
                  )}
                  <p className={`text-sm ${
                    registrationStatus.type === 'success' ? 'text-success' :
                    registrationStatus.type === 'error' ? 'text-destructive' :
                    'text-primary'
                  }`}>
                    {registrationStatus.message}
                  </p>
                </div>
              )}
            </CardContent>
          </Card>
        </div>
      </div>

      {/* Footer Instructions */}
      <Card className="bg-muted/20 border-muted/50">
        <CardContent className="py-3">
          <div className="flex items-center justify-center space-x-6 text-sm text-muted-foreground">
            <kbd className="px-2 py-1 bg-muted rounded text-xs">R</kbd>
            <span>Register Customer</span>
            <span className="text-border">|</span>
            <kbd className="px-2 py-1 bg-muted rounded text-xs">2</kbd>
            <span>Shopping Zone</span>
            <span className="text-border">|</span>
            <kbd className="px-2 py-1 bg-muted rounded text-xs">3</kbd>
            <span>Billing Zone</span>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default CCTVEntranceZone;