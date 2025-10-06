import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { Badge } from './ui/badge';
import { Camera, CreditCard, CheckCircle, Package, User } from 'lucide-react';
import retailAPI from '../api/retailApi';

const CCTVBillingZone = () => {
  const [billingStatus, setBillingStatus] = useState(null);
  const [scannedItems, setScannedItems] = useState([]);
  const [currentCustomer, setCurrentCustomer] = useState(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [isGeneratingBill, setIsGeneratingBill] = useState(false);
  const [currentBill, setCurrentBill] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    loadBillingStatus();
    loadCurrentCustomer();
    const interval = setInterval(() => {
      loadBillingStatus();
      loadCurrentCustomer();
    }, 2000);
    return () => clearInterval(interval);
  }, []);

  const loadBillingStatus = async () => {
    try {
      const status = await retailAPI.getBillingStatus();
      setBillingStatus(status);
      setError(null);
    } catch (error) {
      console.error('Failed to load billing status:', error);
      setError('Failed to connect to billing system');
    }
  };

  const loadCurrentCustomer = async () => {
    try {
      // Get the most recent customer detected at billing
      const customers = await retailAPI.getCustomers();
      if (customers.length > 0) {
        // Set the first customer as current for demo
        setCurrentCustomer(customers[0]);
      }
    } catch (error) {
      console.error('Failed to load current customer:', error);
    }
  };

  const handleItemScan = async () => {
    if (!currentCustomer) {
      setError('No customer detected for billing');
      return;
    }

    setIsProcessing(true);
    setError(null);
    
    try {
      // Call backend API to scan item
      const result = await retailAPI.scanBillingItem({
        person_id: currentCustomer.person_id
      });
      
      if (result.item) {
        const newItem = {
          id: Date.now(),
          name: result.item.name || 'Scanned Item',
          price: result.item.price || 0,
          verified: true,
          quantity: 1
        };
        setScannedItems(prev => [...prev, newItem]);
      } else {
        // Fallback demo item if no item detected
        const mockItem = {
          id: Date.now(),
          name: 'Sample Item',
          price: 2.99,
          verified: true,
          quantity: 1
        };
        setScannedItems(prev => [...prev, mockItem]);
      }
    } catch (error) {
      console.error('Failed to scan item:', error);
      setError(`Scan failed: ${error.message}`);
    } finally {
      setIsProcessing(false);
    }
  };

  const handleGenerateBill = async () => {
    if (!currentCustomer || scannedItems.length === 0) {
      setError('No customer or items for billing');
      return;
    }
    
    setIsGeneratingBill(true);
    setError(null);
    
    try {
      // First confirm all items
      for (const item of scannedItems) {
        await retailAPI.confirmBillingItem({
          person_id: currentCustomer.person_id,
          item_name: item.name,
          price: item.price,
          quantity: item.quantity
        });
      }
      
      // Generate the bill
      const bill = await retailAPI.generateBill(currentCustomer.person_id);
      setCurrentBill(bill);
      
      console.log('Bill generated successfully:', bill);
    } catch (error) {
      console.error('Failed to generate bill:', error);
      setError(`Billing failed: ${error.message}`);
    } finally {
      setIsGeneratingBill(false);
    }
  };

  const handleProcessPayment = async () => {
    if (!currentBill) {
      setError('No bill to process');
      return;
    }
    
    try {
      // Process payment through billing API
      const result = await retailAPI.processBilling(currentBill.id);
      
      // Clear the current session
      setScannedItems([]);
      setCurrentBill(null);
      setCurrentCustomer(null);
      
      console.log('Payment processed:', result);
    } catch (error) {
      console.error('Failed to process payment:', error);
      setError(`Payment failed: ${error.message}`);
    }
  };

  return (
    <div className="space-y-6">
      {/* Dual Camera Setup */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Face Recognition Camera */}
        <Card className="bg-card border-primary/30 shadow-xl">
          <CardHeader className="pb-2">
            <CardTitle className="flex items-center justify-between">
              <div className="flex items-center space-x-2">
                <User className="h-5 w-5 text-primary" />
                <span className="text-foreground">FACE RECOGNITION CAM</span>
              </div>
              <div className="flex items-center space-x-3">
                <div className="flex items-center space-x-1">
                  <div className="w-2 h-2 bg-destructive rounded-full live-indicator"></div>
                  <span className="text-xs text-destructive">LIVE</span>
                </div>
                <Badge className="bg-success/20 text-success border-success/30">
                  1920x1080
                </Badge>
              </div>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="relative bg-black rounded-lg overflow-hidden aspect-video cctv-border live">
              <div className="absolute inset-0 bg-gradient-to-br from-gray-900 via-black to-gray-800">
                <div className="absolute inset-0 opacity-20">
                  <div className="grid grid-cols-6 grid-rows-4 h-full">
                    {Array.from({ length: 24 }).map((_, i) => (
                      <div key={i} className="border border-blue-500/10"></div>
                    ))}
                  </div>
                </div>
              </div>

              {/* Face recognition overlay */}
              {currentCustomer && (
                <div className="absolute top-20 left-1/2 transform -translate-x-1/2 w-32 h-40 border-2 border-success rounded-lg">
                  <div className="absolute -top-8 left-0 bg-success text-black px-3 py-1 rounded text-sm font-semibold">
                    {currentCustomer.person_name} (96%)
                  </div>
                </div>
              )}

              <div className="absolute top-4 left-4 bg-black/70 px-3 py-1 rounded text-xs text-primary">
                BILLING-CAM-01 | FACE
              </div>
              
              <div className="absolute bottom-4 left-4 bg-black/70 px-3 py-2 rounded">
                <div className="text-xs text-muted-foreground mb-1">CUSTOMER</div>
                <div className="text-sm font-semibold text-success">Recognized</div>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Item Detection Camera */}
        <Card className="bg-card border-primary/30 shadow-xl">
          <CardHeader className="pb-2">
            <CardTitle className="flex items-center justify-between">
              <div className="flex items-center space-x-2">
                <Package className="h-5 w-5 text-warning" />
                <span className="text-foreground">ITEM DETECTION CAM</span>
              </div>
              <div className="flex items-center space-x-3">
                <div className="flex items-center space-x-1">
                  <div className="w-2 h-2 bg-destructive rounded-full live-indicator"></div>
                  <span className="text-xs text-destructive">LIVE</span>
                </div>
                <Badge className="bg-success/20 text-success border-success/30">
                  1920x1080
                </Badge>
              </div>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="relative bg-black rounded-lg overflow-hidden aspect-video cctv-border live">
              <div className="absolute inset-0 bg-gradient-to-br from-gray-900 via-black to-gray-800">
                <div className="absolute inset-0 opacity-20">
                  <div className="grid grid-cols-6 grid-rows-4 h-full">
                    {Array.from({ length: 24 }).map((_, i) => (
                      <div key={i} className="border border-yellow-500/10"></div>
                    ))}
                  </div>
                </div>
              </div>

              {/* Item detection overlays */}
              <div className="absolute top-16 left-20 w-20 h-16 border-2 border-warning rounded-lg">
                <div className="absolute -top-6 left-0 bg-warning text-black px-2 py-1 rounded text-xs">
                  Bottle - $2.50
                </div>
              </div>
              
              <div className="absolute bottom-20 right-24 w-16 h-12 border-2 border-success rounded-lg">
                <div className="absolute -top-6 left-0 bg-success text-black px-2 py-1 rounded text-xs">
                  Apple - $1.50
                </div>
              </div>

              <div className="absolute top-4 left-4 bg-black/70 px-3 py-1 rounded text-xs text-warning">
                BILLING-CAM-02 | ITEMS
              </div>
              
              <div className="absolute bottom-4 left-4 bg-black/70 px-3 py-2 rounded">
                <div className="text-xs text-muted-foreground mb-1">ITEMS</div>
                <div className="text-sm font-semibold text-warning">2 Detected</div>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Billing Interface */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Scanned Items */}
        <Card className="lg:col-span-2 bg-card border-primary/30 shadow-xl">
          <CardHeader className="pb-3">
            <CardTitle className="flex items-center space-x-2">
              <Package className="h-5 w-5 text-warning" />
              <span>Scanned Items</span>
              <Badge className="bg-warning/20 text-warning border-warning/30">
                {scannedItems.length}
              </Badge>
            </CardTitle>
          </CardHeader>
          <CardContent>
            {scannedItems.length === 0 ? (
              <div className="text-center py-8">
                <Package className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
                <p className="text-muted-foreground">Show items to the item detection camera</p>
                <Button 
                  onClick={handleItemScan}
                  disabled={isProcessing}
                  className="mt-4"
                >
                  {isProcessing ? 'Scanning...' : 'Manual Scan'}
                </Button>
              </div>
            ) : (
              <div className="space-y-3">
                {scannedItems.map((item) => (
                  <div key={item.id} className="flex items-center justify-between p-3 bg-muted/50 rounded-lg">
                    <div className="flex items-center space-x-3">
                      <CheckCircle className="h-5 w-5 text-success" />
                      <div>
                        <div className="font-medium text-foreground">{item.name}</div>
                        <div className="text-xs text-muted-foreground">Verified</div>
                      </div>
                    </div>
                    <div className="text-lg font-semibold text-success">
                      ${item.price.toFixed(2)}
                    </div>
                  </div>
                ))}
                <div className="border-t pt-3 mt-3">
                  <div className="flex justify-between items-center text-lg font-bold">
                    <span>Total:</span>
                    <span className="text-success">
                      ${scannedItems.reduce((sum, item) => sum + item.price, 0).toFixed(2)}
                    </span>
                  </div>
                </div>
              </div>
            )}
          </CardContent>
        </Card>

        {/* Customer & Actions */}
        <Card className="bg-card border-primary/30 shadow-xl">
          <CardHeader className="pb-3">
            <CardTitle className="flex items-center space-x-2">
              <CreditCard className="h-5 w-5 text-primary" />
              <span>Billing Actions</span>
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            {/* Customer Info */}
            <div className="p-3 bg-muted/50 rounded-lg">
              <div className="text-sm text-muted-foreground mb-1">Current Customer</div>
              {currentCustomer ? (
                <>
                  <div className="font-medium text-foreground">{currentCustomer.person_name}</div>
                  <div className="text-xs text-success">Face Recognized (96%)</div>
                  <div className="text-xs text-muted-foreground">ID: {currentCustomer.person_id}</div>
                </>
              ) : (
                <div className="text-sm text-muted-foreground">No customer detected</div>
              )}
            </div>

            {/* Action Buttons */}
            <div className="space-y-2">
              <Button 
                onClick={handleGenerateBill}
                disabled={scannedItems.length === 0 || !currentCustomer || isGeneratingBill}
                className="w-full bg-primary hover:bg-primary/90"
              >
                <CreditCard className="h-4 w-4 mr-2" />
                {isGeneratingBill ? 'Generating...' : 'Generate Bill'}
              </Button>
              
              <Button 
                onClick={handleProcessPayment}
                variant="outline"
                className="w-full"
                disabled={!currentBill}
              >
                <CheckCircle className="h-4 w-4 mr-2" />
                Process Payment
              </Button>
            </div>

            {/* Error Display */}
            {error && (
              <div className="p-3 bg-destructive/20 border border-destructive/30 rounded-lg">
                <div className="text-sm text-destructive">{error}</div>
              </div>
            )}

            {/* Billing Status */}
            {billingStatus && (
              <div className="p-3 bg-success/20 border border-success/30 rounded-lg">
                <div className="text-sm text-success">
                  Billing Status: {billingStatus.status || 'Ready'}
                </div>
              </div>
            )}

            {/* Current Bill */}
            {currentBill && (
              <div className="p-3 bg-primary/20 border border-primary/30 rounded-lg">
                <div className="text-sm text-primary font-medium">Bill Generated</div>
                <div className="text-xs text-muted-foreground">Bill ID: {currentBill.id}</div>
                <div className="text-xs text-muted-foreground">Total: ${currentBill.total_amount?.toFixed(2) || '0.00'}</div>
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Controls */}
      <Card className="bg-muted/20 border-muted/50">
        <CardContent className="py-3">
          <div className="flex items-center justify-center space-x-6 text-sm text-muted-foreground">
            <kbd className="px-2 py-1 bg-muted rounded text-xs">B</kbd>
            <span>Generate Bill</span>
            <span className="text-border">|</span>
            <kbd className="px-2 py-1 bg-muted rounded text-xs">P</kbd>
            <span>Process Payment</span>
            <span className="text-border">|</span>
            <kbd className="px-2 py-1 bg-muted rounded text-xs">2</kbd>
            <span>Shopping Zone</span>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default CCTVBillingZone;