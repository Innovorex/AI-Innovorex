import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Badge } from './ui/badge';
import { Camera, User, UserPlus, CheckCircle, XCircle, Users } from 'lucide-react';

const CCTVEntranceZone = () => {
  const [newCustomerName, setNewCustomerName] = useState('');
  const [isRegistering, setIsRegistering] = useState(false);
  const [registrationStatus, setRegistrationStatus] = useState(null);

  const detectedFaces = [
    { id: 1, name: 'John Doe', confidence: 0.94, status: 'recognized', thumbnail: '👤' },
    { id: 2, name: 'Sarah Johnson', confidence: 0.87, status: 'recognized', thumbnail: '👤' },
    { id: 3, name: 'Unknown Person', confidence: 0.72, status: 'unknown', thumbnail: '❓' },
    { id: 4, name: 'Mike Chen', confidence: 0.91, status: 'recognized', thumbnail: '👤' },
  ];

  const handleRegister = () => {
    if (!newCustomerName.trim()) return;
    
    setIsRegistering(true);
    setRegistrationStatus({ type: 'processing', message: 'Capturing face data...' });
    
    setTimeout(() => {
      const success = Math.random() > 0.2;
      setIsRegistering(false);
      
      if (success) {
        setRegistrationStatus({ 
          type: 'success', 
          message: `Successfully registered ${newCustomerName}` 
        });
        setNewCustomerName('');
      } else {
        setRegistrationStatus({ 
          type: 'error', 
          message: 'Registration failed - No clear face detected' 
        });
      }
      
      setTimeout(() => setRegistrationStatus(null), 5000);
    }, 3000);
  };

  useEffect(() => {
    const handleKeyPress = (e) => {
      if (e.key === 'r' || e.key === 'R') {
        handleRegister();
      } else if (e.key === '2') {
        // Switch to shopping zone
      } else if (e.key === '3') {
        // Switch to billing zone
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
                {/* Simulated camera feed */}
                <div className="absolute inset-0 bg-gradient-to-br from-gray-900 via-black to-gray-800">
                  <div className="absolute inset-0 opacity-20">
                    <div className="grid grid-cols-8 grid-rows-6 h-full">
                      {Array.from({ length: 48 }).map((_, i) => (
                        <div key={i} className="border border-green-500/10"></div>
                      ))}
                    </div>
                  </div>
                </div>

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
                  <div className="text-lg font-semibold text-primary">4</div>
                </div>
              </div>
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