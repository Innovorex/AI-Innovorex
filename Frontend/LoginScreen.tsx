import React, { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Label } from './ui/label';
import { Camera, Lock, User, Monitor } from 'lucide-react';

interface LoginScreenProps {
  onLogin: () => void;
}

const LoginScreen: React.FC<LoginScreenProps> = ({ onLogin }) => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const handleLogin = () => {
    if (!username || !password) return;
    
    setIsLoading(true);
    
    // Simulate login process
    setTimeout(() => {
      onLogin();
    }, 3000);
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <div className="absolute inset-0 bg-gradient-to-br from-background via-card to-background"></div>
        <div className="scan-line w-full h-1 absolute"></div>
        
        <Card className="w-full max-w-md mx-4 bg-card/80 backdrop-blur-sm border-2 border-primary/30 shadow-2xl">
          <CardContent className="p-8 text-center">
            <div className="mb-6">
              <Monitor className="h-16 w-16 mx-auto text-primary mb-4 animate-pulse" />
              <h2 className="text-2xl font-semibold text-foreground mb-2">
                Initializing System...
              </h2>
              <p className="text-muted-foreground">Loading camera feeds and AI models</p>
            </div>
            
            <div className="space-y-3">
              <div className="flex items-center space-x-2 text-sm">
                <div className="w-2 h-2 bg-primary rounded-full animate-pulse"></div>
                <span className="text-muted-foreground">Connecting to cameras...</span>
              </div>
              <div className="flex items-center space-x-2 text-sm">
                <div className="w-2 h-2 bg-success rounded-full animate-pulse"></div>
                <span className="text-muted-foreground">Loading YOLO models...</span>
              </div>
              <div className="flex items-center space-x-2 text-sm">
                <div className="w-2 h-2 bg-warning rounded-full animate-pulse"></div>
                <span className="text-muted-foreground">Initializing face recognition...</span>
              </div>
              <div className="flex items-center space-x-2 text-sm">
                <div className="w-2 h-2 bg-destructive rounded-full animate-pulse"></div>
                <span className="text-muted-foreground">Starting monitoring systems...</span>
              </div>
            </div>
            
            <div className="mt-6">
              <div className="w-full bg-muted rounded-full h-2">
                <div className="bg-primary h-2 rounded-full animate-pulse" style={{ width: '75%' }}></div>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-background flex items-center justify-center relative overflow-hidden">
      {/* Background Effects */}
      <div className="absolute inset-0 bg-gradient-to-br from-background via-card to-background"></div>
      <div className="absolute inset-0">
        <div className="absolute top-10 left-10 w-32 h-32 border border-primary/20 rounded-full animate-pulse"></div>
        <div className="absolute bottom-20 right-20 w-48 h-48 border border-success/20 rounded-full animate-pulse delay-1000"></div>
        <div className="absolute top-1/2 left-1/4 w-24 h-24 border border-warning/20 rounded-full animate-pulse delay-500"></div>
      </div>
      
      <Card className="w-full max-w-lg mx-4 bg-card/90 backdrop-blur-sm border-2 border-primary/30 shadow-2xl relative z-10">
        <CardHeader className="text-center pb-4">
          <div className="flex justify-center mb-4">
            <div className="relative">
              <Camera className="h-16 w-16 text-primary" />
              <div className="absolute -top-1 -right-1 w-4 h-4 bg-destructive rounded-full live-indicator"></div>
            </div>
          </div>
          <CardTitle className="text-3xl font-bold text-foreground neon-glow">
            Retail AI Multi-Camera System
          </CardTitle>
          <p className="text-muted-foreground mt-2">
            Advanced surveillance and tracking platform
          </p>
        </CardHeader>
        
        <CardContent className="space-y-6 p-6">
          <div className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="username" className="text-foreground flex items-center space-x-2">
                <User className="h-4 w-4" />
                <span>Username</span>
              </Label>
              <Input
                id="username"
                type="text"
                placeholder="Enter username"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                className="bg-input-background border-border focus:border-primary focus:ring-primary/20"
              />
            </div>
            
            <div className="space-y-2">
              <Label htmlFor="password" className="text-foreground flex items-center space-x-2">
                <Lock className="h-4 w-4" />
                <span>Password</span>
              </Label>
              <Input
                id="password"
                type="password"
                placeholder="Enter password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="bg-input-background border-border focus:border-primary focus:ring-primary/20"
                onKeyPress={(e) => e.key === 'Enter' && handleLogin()}
              />
            </div>
          </div>
          
          <Button 
            onClick={handleLogin}
            disabled={!username || !password}
            className="w-full bg-primary hover:bg-primary/90 text-primary-foreground py-3 text-lg font-semibold shadow-lg hover:shadow-primary/20 transition-all duration-300"
          >
            Access Control Center
          </Button>
          
          <div className="text-center">
            <p className="text-xs text-muted-foreground">
              Authorized personnel only • All access logged
            </p>
          </div>
          
          {/* System Status Indicators */}
          <div className="grid grid-cols-4 gap-2 pt-4 border-t border-border">
            <div className="text-center">
              <div className="w-2 h-2 bg-success rounded-full mx-auto mb-1 animate-pulse"></div>
              <span className="text-xs text-muted-foreground">CAM-01</span>
            </div>
            <div className="text-center">
              <div className="w-2 h-2 bg-success rounded-full mx-auto mb-1 animate-pulse"></div>
              <span className="text-xs text-muted-foreground">CAM-02</span>
            </div>
            <div className="text-center">
              <div className="w-2 h-2 bg-success rounded-full mx-auto mb-1 animate-pulse"></div>
              <span className="text-xs text-muted-foreground">CAM-03</span>
            </div>
            <div className="text-center">
              <div className="w-2 h-2 bg-success rounded-full mx-auto mb-1 animate-pulse"></div>
              <span className="text-xs text-muted-foreground">AI-SYS</span>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default LoginScreen;