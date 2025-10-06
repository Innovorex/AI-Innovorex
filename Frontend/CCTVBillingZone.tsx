import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { Badge } from './ui/badge';
import { Progress } from './ui/progress';
import { Camera, User, Scan, CreditCard, CheckCircle, Package, Receipt, DollarSign } from 'lucide-react';

const CCTVBillingZone = () => {
  const [currentCustomer] = useState({
    id: 'P001',
    name: 'John Doe',
    billId: 'BIL-2024-001235'
  });

  const [scannedItems, setScannedItems] = useState([
    { item: 'Apple', quantity: 3, price: 1.50, scanned: true, verified: true },
    { item: 'Bread', quantity: 1, price: 2.99, scanned: true, verified: true },
    { item: 'Milk', quantity: 2, price: 3.49, scanned: false, verified: false },
    { item: 'Cheese', quantity: 1, price: 4.99, scanned: false, verified: false },
  ]);

  const [currentScan, setCurrentScan] = useState('Milk');
  const [showBill, setShowBill] = useState(true);

  const handleGenerateBill = () => {
    alert('Bill generated and sent to system');
  };

  const handleProcessPayment = () => {
    alert('Payment processed successfully');
  };

  const handleConfirmItem = () => {
    setScannedItems(prev => 
      prev.map(item => 
        item.item === currentScan 
          ? { ...item, scanned: true, verified: true }
          : item
      )
    );
    
    const nextItem = scannedItems.find(item => !item.scanned && item.item !== currentScan);
    setCurrentScan(nextItem ? nextItem.item : null);
  };

  useEffect(() => {
    const handleKeyPress = (e) => {
      if (e.key === 'b' || e.key === 'B') {
        handleGenerateBill();
      } else if (e.key === 'p' || e.key === 'P') {
        handleProcessPayment();
      }
    };

    window.addEventListener('keydown', handleKeyPress);
    return () => window.removeEventListener('keydown', handleKeyPress);
  }, []);

  const totalItems = scannedItems.length;
  const scannedCount = scannedItems.filter(item => item.scanned).length;
  const progress = (scannedCount / totalItems) * 100;
  const totalAmount = scannedItems.reduce((sum, item) => sum + (item.quantity * item.price), 0);
  const scannedAmount = scannedItems.filter(item => item.scanned).reduce((sum, item) => sum + (item.quantity * item.price), 0);

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Face Camera */}
        <Card className="bg-card border-primary/30 shadow-xl">
          <CardHeader className="pb-2">
            <CardTitle className="flex items-center justify-between">
              <div className="flex items-center space-x-2">
                <User className="h-5 w-5 text-primary" />
                <span>FACE CAM-03A</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="w-2 h-2 bg-destructive rounded-full live-indicator"></div>
                <span className="text-xs text-destructive">LIVE</span>
              </div>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="relative bg-black rounded-lg overflow-hidden aspect-video cctv-border live mb-4">
              <div className="absolute inset-0 bg-gradient-to-br from-gray-900 via-black to-gray-800">
                <div className="absolute inset-0 opacity-10">
                  <div className="grid grid-cols-6 grid-rows-4 h-full">
                    {Array.from({ length: 24 }).map((_, i) => (
                      <div key={i} className="border border-success/20"></div>
                    ))}
                  </div>
                </div>
              </div>

              {/* Face detection overlay */}
              <div className="absolute top-12 left-16 w-32 h-40 border-2 border-success rounded-lg">
                <div className="absolute -top-8 left-0 bg-success text-black px-3 py-1 rounded text-sm font-semibold">
                  {currentCustomer.name} (96%)
                </div>
              </div>

              {/* Camera overlay */}
              <div className="absolute top-2 left-2 bg-black/70 px-2 py-1 rounded text-xs text-primary">
                CHECKOUT - FACE ID
              </div>
              <div className="absolute top-2 right-2 bg-black/70 px-2 py-1 rounded text-xs text-foreground">
                {new Date().toLocaleTimeString()}
              </div>

              {/* Customer verified indicator */}
              <div className="absolute bottom-4 left-4 bg-success/20 border border-success/50 px-3 py-2 rounded">
                <div className="flex items-center space-x-2">
                  <CheckCircle className="h-4 w-4 text-success" />
                  <span className="text-xs text-success">Customer Verified</span>
                </div>
              </div>
            </div>

            {/* Bill Overlay */}
            {showBill && (
              <div className="bg-muted/30 border border-primary/30 rounded-lg p-4 space-y-3">
                <div className="flex items-center justify-between">
                  <div>
                    <div className="text-sm font-medium text-foreground">{currentCustomer.name}</div>
                    <div className="text-xs text-muted-foreground">Bill ID: {currentCustomer.billId}</div>
                  </div>
                  <Badge className="bg-primary/20 text-primary border-primary/30">
                    {scannedCount}/{totalItems} Items
                  </Badge>
                </div>

                <div className="space-y-2 max-h-32 overflow-y-auto">
                  {scannedItems.map((item, index) => (
                    <div key={index} className="flex justify-between items-center text-xs">
                      <span className={item.scanned ? 'text-foreground' : 'text-muted-foreground'}>
                        {item.item} x{item.quantity}
                      </span>
                      <div className="flex items-center space-x-2">
                        <span className={item.scanned ? 'text-success' : 'text-muted-foreground'}>
                          ${(item.quantity * item.price).toFixed(2)}
                        </span>
                        {item.verified && <CheckCircle className="h-3 w-3 text-success" />}
                        {!item.scanned && <div className="w-3 h-3 border border-muted-foreground rounded-full"></div>}
                      </div>
                    </div>
                  ))}
                </div>

                <div className="border-t border-border pt-2">
                  <div className="flex justify-between items-center">
                    <span className="text-sm font-medium text-foreground">Total:</span>
                    <span className="text-lg font-semibold text-success">
                      ${totalAmount.toFixed(2)}
                    </span>
                  </div>
                </div>
              </div>
            )}
          </CardContent>
        </Card>

        {/* Item Scanner Camera */}
        <Card className="bg-card border-primary/30 shadow-xl">
          <CardHeader className="pb-2">
            <CardTitle className="flex items-center justify-between">
              <div className="flex items-center space-x-2">
                <Scan className="h-5 w-5 text-warning" />
                <span>SCANNER CAM-03B</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="w-2 h-2 bg-destructive rounded-full live-indicator"></div>
                <span className="text-xs text-destructive">LIVE</span>
              </div>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="relative bg-black rounded-lg overflow-hidden aspect-video cctv-border live mb-4">
              <div className="absolute inset-0 bg-gradient-to-br from-gray-900 via-black to-gray-800">
                <div className="absolute inset-0 opacity-10">
                  <div className="grid grid-cols-6 grid-rows-4 h-full">
                    {Array.from({ length: 24 }).map((_, i) => (
                      <div key={i} className="border border-warning/20"></div>
                    ))}
                  </div>
                </div>
              </div>

              {/* Item detection overlay */}
              {currentScan && (
                <div className="absolute bottom-16 left-16 w-24 h-16 border-2 border-warning rounded-lg animate-pulse">
                  <div className="absolute -top-8 left-0 bg-warning text-black px-3 py-1 rounded text-sm font-semibold">
                    {currentScan} (Pending)
                  </div>
                </div>
              )}

              {/* Verified items */}
              <div className="absolute top-12 right-12 w-20 h-14 border-2 border-success rounded-lg">
                <div className="absolute -top-8 left-0 bg-success text-black px-2 py-1 rounded text-xs">
                  ✓ Verified
                </div>
              </div>

              {/* Camera overlay */}
              <div className="absolute top-2 left-2 bg-black/70 px-2 py-1 rounded text-xs text-warning">
                SCANNER - YOLO
              </div>
              <div className="absolute top-2 right-2 bg-black/70 px-2 py-1 rounded text-xs text-foreground">
                {new Date().toLocaleTimeString()}
              </div>

              {/* Scan status */}
              <div className="absolute bottom-4 left-4 bg-warning/20 border border-warning/50 px-3 py-2 rounded">
                <div className="text-xs text-warning">
                  {currentScan ? `Scanning: ${currentScan}` : 'All items scanned'}
                </div>
              </div>
            </div>

            {/* Scanning Progress */}
            <div className="space-y-3">
              <div className="flex justify-between text-sm">
                <span className="text-muted-foreground">Scanning Progress</span>
                <span className="text-foreground">{scannedCount}/{totalItems} items</span>
              </div>
              <Progress value={progress} className="h-2" />
              
              <div className="grid grid-cols-2 gap-3">
                <div className="bg-success/10 p-3 rounded text-center">
                  <div className="text-lg font-semibold text-success">${scannedAmount.toFixed(2)}</div>
                  <div className="text-xs text-muted-foreground">Scanned Amount</div>
                </div>
                <div className="bg-primary/10 p-3 rounded text-center">
                  <div className="text-lg font-semibold text-primary">${totalAmount.toFixed(2)}</div>
                  <div className="text-xs text-muted-foreground">Total Expected</div>
                </div>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Control Buttons */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Button 
          onClick={handleConfirmItem}
          disabled={!currentScan}
          className="bg-success hover:bg-success/90 text-white py-6"
        >
          <CheckCircle className="h-5 w-5 mr-2" />
          Confirm Item Scan
        </Button>
        
        <Button 
          onClick={handleGenerateBill}
          disabled={scannedCount !== totalItems}
          className="bg-primary hover:bg-primary/90 text-white py-6"
        >
          <Receipt className="h-5 w-5 mr-2" />
          Generate Bill (B)
        </Button>
        
        <Button 
          onClick={handleProcessPayment}
          disabled={scannedCount !== totalItems}
          className="bg-warning hover:bg-warning/90 text-black py-6"
        >
          <CreditCard className="h-5 w-5 mr-2" />
          Process Payment (P)
        </Button>
      </div>

      {/* Footer Instructions */}
      <Card className="bg-muted/20 border-muted/50">
        <CardContent className="py-3">
          <div className="flex items-center justify-center space-x-6 text-sm text-muted-foreground">
            <div className="flex items-center space-x-2">
              <span>Show items to scanner</span>
              <span className="text-border">→</span>
            </div>
            <div className="flex items-center space-x-2">
              <kbd className="px-2 py-1 bg-muted rounded text-xs">B</kbd>
              <span>Generate Bill</span>
            </div>
            <div className="flex items-center space-x-2">
              <span className="text-border">→</span>
              <kbd className="px-2 py-1 bg-muted rounded text-xs">P</kbd>
              <span>Complete Payment</span>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default CCTVBillingZone;