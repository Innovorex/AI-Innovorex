import React, { useState, useEffect } from 'react';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './ui/tabs';
import { Badge } from './ui/badge';
import { Card, CardContent } from './ui/card';
import { Monitor, Camera, ShoppingCart, CreditCard, Users, Receipt, Settings } from 'lucide-react';
import CCTVEntranceZone from './CCTVEntranceZone';
import CCTVShoppingZone from './CCTVShoppingZone';
import CCTVBillingZone from './CCTVBillingZone';
import CartsManagement from './CartsManagement';
import BillsHistory from './BillsHistory';
import CCTVSystemMonitoring from './CCTVSystemMonitoring';
import retailAPI from '../api/retailApi';

export default function App() {
  const [activeZone, setActiveZone] = useState('entrance');
  const [currentTime, setCurrentTime] = useState(new Date());
  const [systemStatus, setSystemStatus] = useState('online');
  const [stats, setStats] = useState({
    cameras: 7,
    customers: 0,
    activeCarts: 0,
    billing: 0
  });
  const [modalData, setModalData] = useState(null);
  const [showModal, setShowModal] = useState(false);
  const [detailedData, setDetailedData] = useState({
    customers: [],
    carts: [],
    bills: []
  });

  // Update time every second
  useEffect(() => {
    const timer = setInterval(() => setCurrentTime(new Date()), 1000);
    return () => clearInterval(timer);
  }, []);

  // Load system stats
  useEffect(() => {
    const loadStats = async () => {
      try {
        const [customers, carts, bills] = await Promise.all([
          retailAPI.getCustomers().catch(() => []),
          retailAPI.getCarts().catch(() => []),
          retailAPI.getCurrentBills().catch(() => [])
        ]);

        setStats({
          cameras: 7, // Fixed number of cameras
          customers: customers.length,
          activeCarts: carts.length,
          billing: bills.length
        });

        setDetailedData({
          customers: customers,
          carts: carts,
          bills: bills
        });
      } catch (error) {
        console.error('Failed to load stats:', error);
      }
    };

    loadStats();
    const interval = setInterval(loadStats, 10000); // Update every 10 seconds
    return () => clearInterval(interval);
  }, []);

  // Check system health
  useEffect(() => {
    const checkHealth = async () => {
      try {
        await retailAPI.checkHealth();
        setSystemStatus('online');
      } catch (error) {
        setSystemStatus('offline');
      }
    };

    checkHealth();
    const interval = setInterval(checkHealth, 30000); // Check every 30 seconds
    return () => clearInterval(interval);
  }, []);

  // Handle stats card clicks
  const handleStatsClick = (type) => {
    let title, data, description;
    
    switch (type) {
      case 'customers':
        title = 'Active Customers';
        data = detailedData.customers;
        description = 'Customers currently in the store';
        break;
      case 'carts':
        title = 'Active Shopping Carts';
        data = detailedData.carts;
        description = 'Customers currently shopping with items in cart';
        break;
      case 'billing':
        title = 'Billing Zone Activity';
        data = detailedData.bills;
        description = 'Customers currently at checkout/billing';
        break;
      case 'cameras':
        title = 'Camera System Status';
        data = Array.from({length: 7}, (_, i) => ({
          id: i + 1,
          name: i === 0 ? 'Entrance Camera' : 
                i <= 4 ? `Shopping Camera ${i}` : 
                i === 5 ? 'Billing Face Camera' : 'Billing Item Camera',
          status: 'Online',
          location: i === 0 ? 'Entrance Zone' :
                   i <= 4 ? 'Shopping Zone' : 'Billing Zone'
        }));
        description = 'CCTV camera system status';
        break;
      default:
        return;
    }
    
    setModalData({ type, title, data, description });
    setShowModal(true);
  };

  // Handle keyboard shortcuts for zone switching
  useEffect(() => {
    const handleKeyPress = (e) => {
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
  }, []);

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
                <div className={`flex items-center space-x-2 px-3 py-1 rounded-full border ${
                  systemStatus === 'online' 
                    ? 'bg-success/20 text-success border-success/30' 
                    : 'bg-destructive/20 text-destructive border-destructive/30'
                }`}>
                  <div className={`w-2 h-2 rounded-full live-indicator ${
                    systemStatus === 'online' ? 'bg-success' : 'bg-destructive'
                  }`}></div>
                  <span className="text-sm">
                    {systemStatus === 'online' ? 'All Systems Online' : 'System Offline'}
                  </span>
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

            {/* Interactive Quick Stats */}
            <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
              <div 
                className="text-center lg:text-left p-3 rounded-lg bg-success/10 border border-success/20 cursor-pointer hover:bg-success/20 transition-colors"
                onClick={() => handleStatsClick('cameras')}
              >
                <div className="text-lg font-semibold text-success">{stats.cameras}</div>
                <div className="text-xs text-muted-foreground">Cameras</div>
                <div className="text-xs text-success mt-1">Click to view</div>
              </div>
              <div 
                className="text-center lg:text-left p-3 rounded-lg bg-primary/10 border border-primary/20 cursor-pointer hover:bg-primary/20 transition-colors"
                onClick={() => handleStatsClick('customers')}
              >
                <div className="text-lg font-semibold text-primary">{stats.customers}</div>
                <div className="text-xs text-muted-foreground">Customers</div>
                <div className="text-xs text-primary mt-1">Click to view</div>
              </div>
              <div 
                className="text-center lg:text-left p-3 rounded-lg bg-warning/10 border border-warning/20 cursor-pointer hover:bg-warning/20 transition-colors"
                onClick={() => handleStatsClick('carts')}
              >
                <div className="text-lg font-semibold text-warning">{stats.activeCarts}</div>
                <div className="text-xs text-muted-foreground">Active Carts</div>
                <div className="text-xs text-warning mt-1">Click to view</div>
              </div>
              <div 
                className="text-center lg:text-left p-3 rounded-lg bg-destructive/10 border border-destructive/20 cursor-pointer hover:bg-destructive/20 transition-colors"
                onClick={() => handleStatsClick('billing')}
              >
                <div className="text-lg font-semibold text-destructive">{stats.billing}</div>
                <div className="text-xs text-muted-foreground">Billing</div>
                <div className="text-xs text-destructive mt-1">Click to view</div>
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
              <span>System Status: {systemStatus === 'online' ? 'All Operational' : 'System Issues'}</span>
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

      {/* Stats Detail Modal */}
      {showModal && modalData && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-card border border-primary/30 rounded-lg shadow-xl max-w-2xl w-full mx-4 max-h-[80vh] overflow-hidden">
            <div className="flex items-center justify-between p-4 border-b border-primary/30">
              <div>
                <h3 className="text-lg font-semibold text-foreground">{modalData.title}</h3>
                <p className="text-sm text-muted-foreground">{modalData.description}</p>
              </div>
              <button 
                onClick={() => setShowModal(false)}
                className="text-muted-foreground hover:text-foreground transition-colors"
              >
                <span className="text-xl">×</span>
              </button>
            </div>
            
            <div className="p-4 overflow-y-auto max-h-96">
              {modalData.type === 'cameras' && (
                <div className="space-y-3">
                  {modalData.data.map((camera) => (
                    <div key={camera.id} className="flex items-center justify-between p-3 bg-muted/50 rounded-lg">
                      <div>
                        <div className="font-medium text-foreground">{camera.name}</div>
                        <div className="text-sm text-muted-foreground">{camera.location}</div>
                      </div>
                      <div className="flex items-center space-x-2">
                        <div className="w-2 h-2 bg-success rounded-full"></div>
                        <span className="text-success text-sm">{camera.status}</span>
                      </div>
                    </div>
                  ))}
                </div>
              )}
              
              {modalData.type === 'customers' && (
                <div className="space-y-3">
                  {modalData.data.length === 0 ? (
                    <div className="text-center py-8">
                      <div className="text-4xl mb-4">👥</div>
                      <div className="text-muted-foreground">No customers currently in store</div>
                    </div>
                  ) : (
                    modalData.data.map((customer) => (
                      <div key={customer.person_id} className="flex items-center justify-between p-3 bg-muted/50 rounded-lg">
                        <div>
                          <div className="font-medium text-foreground">{customer.person_name || `Customer ${customer.person_id}`}</div>
                          <div className="text-sm text-muted-foreground">ID: {customer.person_id}</div>
                        </div>
                        <div className="text-sm text-primary">In Store</div>
                      </div>
                    ))
                  )}
                </div>
              )}
              
              {modalData.type === 'carts' && (
                <div className="space-y-3">
                  {modalData.data.length === 0 ? (
                    <div className="text-center py-8">
                      <div className="text-4xl mb-4">🛒</div>
                      <div className="text-muted-foreground">No active shopping carts</div>
                    </div>
                  ) : (
                    modalData.data.map((cart) => (
                      <div key={cart.person_id} className="flex items-center justify-between p-3 bg-muted/50 rounded-lg">
                        <div>
                          <div className="font-medium text-foreground">{cart.person_name || `Customer ${cart.person_id}`}</div>
                          <div className="text-sm text-muted-foreground">ID: {cart.person_id}</div>
                        </div>
                        <div className="text-right">
                          <div className="font-medium text-warning">{cart.items?.total_items || 0} items</div>
                          <div className="text-xs text-muted-foreground">in cart</div>
                        </div>
                      </div>
                    ))
                  )}
                </div>
              )}
              
              {modalData.type === 'billing' && (
                <div className="space-y-3">
                  {modalData.data.length === 0 ? (
                    <div className="text-center py-8">
                      <div className="text-4xl mb-4">💳</div>
                      <div className="text-muted-foreground">No customers at billing counter</div>
                    </div>
                  ) : (
                    modalData.data.map((bill) => (
                      <div key={bill.id} className="flex items-center justify-between p-3 bg-muted/50 rounded-lg">
                        <div>
                          <div className="font-medium text-foreground">{bill.customer_name || `Customer ${bill.person_id}`}</div>
                          <div className="text-sm text-muted-foreground">Bill ID: {bill.id}</div>
                        </div>
                        <div className="text-right">
                          <div className="font-medium text-destructive">${bill.total_amount?.toFixed(2) || '0.00'}</div>
                          <div className="text-xs text-muted-foreground">{bill.status || 'processing'}</div>
                        </div>
                      </div>
                    ))
                  )}
                </div>
              )}
            </div>
            
            <div className="flex justify-end p-4 border-t border-primary/30">
              <button 
                onClick={() => setShowModal(false)}
                className="px-4 py-2 bg-primary hover:bg-primary/90 text-primary-foreground rounded-md transition-colors"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}