import React, { useState, useEffect } from 'react';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './components/ui/tabs';
import { Badge } from './components/ui/badge';
import { Card, CardContent } from './components/ui/card';
import { Monitor, Camera, ShoppingCart, CreditCard, Users, Receipt, Settings } from 'lucide-react';
import LoginScreen from './components/LoginScreen';
import CCTVEntranceZone from './components/CCTVEntranceZone';
import CCTVShoppingZone from './components/CCTVShoppingZone';
import CCTVBillingZone from './components/CCTVBillingZone';
import CartsManagement from './components/CartsManagement';
import BillsHistory from './components/BillsHistory';
import CCTVSystemMonitoring from './components/CCTVSystemMonitoring';

export default function App() {
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [activeZone, setActiveZone] = useState('entrance');
  const [currentTime, setCurrentTime] = useState(new Date());

  // Update time every second
  useEffect(() => {
    const timer = setInterval(() => setCurrentTime(new Date()), 1000);
    return () => clearInterval(timer);
  }, []);

  // Handle keyboard shortcuts for zone switching
  useEffect(() => {
    const handleKeyPress = (e) => {
      if (!isLoggedIn) return;
      
      switch (e.key) {
        case '1':
          setActiveZone('entrance');
          break;
        case '2':
          setActiveZone('shopping');
          break;
        case '3':
          setActiveZone('billing');
          break;
        case '4':
          setActiveZone('management');
          break;
        case '5':
          setActiveZone('history');
          break;
        case '6':
          setActiveZone('monitoring');
          break;
      }
    };

    window.addEventListener('keydown', handleKeyPress);
    return () => window.removeEventListener('keydown', handleKeyPress);
  }, [isLoggedIn]);

  if (!isLoggedIn) {
    return <LoginScreen onLogin={() => setIsLoggedIn(true)} />;
  }

  return (
    <div className="min-h-screen bg-background text-foreground">
      {/* Main Header */}
      <header className="bg-card border-b border-primary/30 shadow-xl">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center space-x-4">
              <div className="relative">
                <Monitor className="h-8 w-8 text-primary" />
                <div className="absolute -top-1 -right-1 w-3 h-3 bg-destructive rounded-full live-indicator"></div>
              </div>
              <div>
                <h1 className="text-xl font-bold text-foreground neon-glow">
                  Retail AI Multi-Camera System
                </h1>
                <p className="text-sm text-muted-foreground">
                  Advanced surveillance and tracking platform
                </p>
              </div>
            </div>
            
            <div className="flex items-center space-x-4">
              {/* System Status */}
              <div className="flex items-center space-x-3">
                <div className="flex items-center space-x-2 px-3 py-1 bg-success/20 text-success rounded-full border border-success/30">
                  <div className="w-2 h-2 bg-success rounded-full live-indicator"></div>
                  <span className="text-sm">All Systems Online</span>
                </div>
                
                {/* Current Time */}
                <div className="text-sm text-muted-foreground font-mono">
                  {currentTime.toLocaleTimeString()}
                </div>
              </div>
            </div>
          </div>
        </div>
      </header>

      {/* Main Control Panel */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        <Tabs value={activeZone} onValueChange={setActiveZone} className="space-y-6">
          {/* Zone Navigation */}
          <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between space-y-4 lg:space-y-0">
            <TabsList className="grid grid-cols-3 lg:grid-cols-6 bg-muted/30 border border-primary/20">
              <TabsTrigger 
                value="entrance" 
                className="flex items-center space-x-2 data-[state=active]:bg-primary data-[state=active]:text-primary-foreground"
              >
                <Camera className="h-4 w-4" />
                <span className="hidden sm:inline">Entrance</span>
                <kbd className="hidden lg:inline text-xs">1</kbd>
              </TabsTrigger>
              <TabsTrigger 
                value="shopping" 
                className="flex items-center space-x-2 data-[state=active]:bg-primary data-[state=active]:text-primary-foreground"
              >
                <ShoppingCart className="h-4 w-4" />
                <span className="hidden sm:inline">Shopping</span>
                <kbd className="hidden lg:inline text-xs">2</kbd>
              </TabsTrigger>
              <TabsTrigger 
                value="billing" 
                className="flex items-center space-x-2 data-[state=active]:bg-primary data-[state=active]:text-primary-foreground"
              >
                <CreditCard className="h-4 w-4" />
                <span className="hidden sm:inline">Billing</span>
                <kbd className="hidden lg:inline text-xs">3</kbd>
              </TabsTrigger>
              <TabsTrigger 
                value="management" 
                className="flex items-center space-x-2 data-[state=active]:bg-primary data-[state=active]:text-primary-foreground"
              >
                <Users className="h-4 w-4" />
                <span className="hidden sm:inline">Management</span>
                <kbd className="hidden lg:inline text-xs">4</kbd>
              </TabsTrigger>
              <TabsTrigger 
                value="history" 
                className="flex items-center space-x-2 data-[state=active]:bg-primary data-[state=active]:text-primary-foreground"
              >
                <Receipt className="h-4 w-4" />
                <span className="hidden sm:inline">History</span>
                <kbd className="hidden lg:inline text-xs">5</kbd>
              </TabsTrigger>
              <TabsTrigger 
                value="monitoring" 
                className="flex items-center space-x-2 data-[state=active]:bg-primary data-[state=active]:text-primary-foreground"
              >
                <Settings className="h-4 w-4" />
                <span className="hidden sm:inline">Monitor</span>
                <kbd className="hidden lg:inline text-xs">6</kbd>
              </TabsTrigger>
            </TabsList>

            {/* Quick Stats */}
            <div className="grid grid-cols-4 gap-4 lg:flex lg:space-x-4">
              <div className="text-center lg:text-left">
                <div className="text-lg font-semibold text-success">7</div>
                <div className="text-xs text-muted-foreground">Cameras</div>
              </div>
              <div className="text-center lg:text-left">
                <div className="text-lg font-semibold text-primary">12</div>
                <div className="text-xs text-muted-foreground">Customers</div>
              </div>
              <div className="text-center lg:text-left">
                <div className="text-lg font-semibold text-warning">8</div>
                <div className="text-xs text-muted-foreground">Active Carts</div>
              </div>
              <div className="text-center lg:text-left">
                <div className="text-lg font-semibold text-destructive">3</div>
                <div className="text-xs text-muted-foreground">Billing</div>
              </div>
            </div>
          </div>

          {/* Zone Content */}
          <TabsContent value="entrance" className="space-y-6">
            <div className="border-l-4 border-l-primary pl-4 mb-6">
              <h2 className="text-2xl font-semibold text-foreground mb-2">Entrance Zone - Face Registration</h2>
              <p className="text-muted-foreground">Monitor customer entry and register new faces for AI recognition</p>
            </div>
            <CCTVEntranceZone />
          </TabsContent>

          <TabsContent value="shopping" className="space-y-6">
            <div className="border-l-4 border-l-success pl-4 mb-6">
              <h2 className="text-2xl font-semibold text-foreground mb-2">Shopping Zone - Item Tracking</h2>
              <p className="text-muted-foreground">Real-time monitoring of customer shopping behavior and item interactions</p>
            </div>
            <CCTVShoppingZone />
          </TabsContent>

          <TabsContent value="billing" className="space-y-6">
            <div className="border-l-4 border-l-warning pl-4 mb-6">
              <h2 className="text-2xl font-semibold text-foreground mb-2">Billing Zone - Smart Checkout</h2>
              <p className="text-muted-foreground">Dual camera verification system for automated checkout processing</p>
            </div>
            <CCTVBillingZone />
          </TabsContent>

          <TabsContent value="management" className="space-y-6">
            <div className="border-l-4 border-l-destructive pl-4 mb-6">
              <h2 className="text-2xl font-semibold text-foreground mb-2">Customers & Carts Management</h2>
              <p className="text-muted-foreground">Comprehensive view of all customer data and shopping carts</p>
            </div>
            <CartsManagement />
          </TabsContent>

          <TabsContent value="history" className="space-y-6">
            <div className="border-l-4 border-l-chart-5 pl-4 mb-6">
              <h2 className="text-2xl font-semibold text-foreground mb-2">Transaction History</h2>
              <p className="text-muted-foreground">Complete billing records and transaction analytics</p>
            </div>
            <BillsHistory />
          </TabsContent>

          <TabsContent value="monitoring" className="space-y-6">
            <div className="border-l-4 border-l-chart-2 pl-4 mb-6">
              <h2 className="text-2xl font-semibold text-foreground mb-2">System Monitoring & Debug</h2>
              <p className="text-muted-foreground">Real-time system diagnostics, AI model status, and live logs</p>
            </div>
            <CCTVSystemMonitoring />
          </TabsContent>
        </Tabs>
      </main>

      {/* Footer Status Bar */}
      <footer className="bg-card border-t border-primary/30 mt-8">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-12 text-sm">
            <div className="flex items-center space-x-4 text-muted-foreground">
              <span>System Status: All Operational</span>
              <span>•</span>
              <span>Last Update: {currentTime.toLocaleTimeString()}</span>
            </div>
            
            <div className="flex items-center space-x-4">
              <div className="flex items-center space-x-1">
                <div className="w-2 h-2 bg-success rounded-full live-indicator"></div>
                <span className="text-success text-xs">AI Models Active</span>
              </div>
              <div className="flex items-center space-x-1">
                <div className="w-2 h-2 bg-primary rounded-full live-indicator"></div>
                <span className="text-primary text-xs">Real-time Monitoring</span>
              </div>
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
}
