import React, { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { Badge } from './ui/badge';
import { Progress } from './ui/progress';
import { Camera, User, Scan, CreditCard, CheckCircle, Package, Receipt } from 'lucide-react';

const BillingZone = () => {
  const [currentCustomer, setCurrentCustomer] = useState({
    id: 1,
    name: 'John Doe',
    expectedItems: [
      { item: 'Apple', quantity: 3, price: 1.50, scanned: true },
      { item: 'Bread', quantity: 1, price: 2.99, scanned: true },
      { item: 'Milk', quantity: 2, price: 3.49, scanned: false },
      { item: 'Cheese', quantity: 1, price: 4.99, scanned: false },
      { item: 'Yogurt', quantity: 2, price: 3.99, scanned: false },
    ]
  });

  const [currentlyScanning, setCurrentlyScanning] = useState('Milk');
  const [showInvoice, setShowInvoice] = useState(false);

  const scannedItems = currentCustomer.expectedItems.filter(item => item.scanned);
  const remainingItems = currentCustomer.expectedItems.filter(item => !item.scanned);
  const progress = (scannedItems.length / currentCustomer.expectedItems.length) * 100;
  const totalAmount = currentCustomer.expectedItems.reduce((sum, item) => sum + (item.quantity * item.price), 0);
  const scannedAmount = scannedItems.reduce((sum, item) => sum + (item.quantity * item.price), 0);

  const handleConfirmItem = () => {
    setCurrentCustomer(prev => ({
      ...prev,
      expectedItems: prev.expectedItems.map(item => 
        item.item === currentlyScanning ? { ...item, scanned: true } : item
      )
    }));

    const nextItem = remainingItems.find(item => item.item !== currentlyScanning);
    if (nextItem) {
      setCurrentlyScanning(nextItem.item);
    } else {
      setCurrentlyScanning(null);
    }
  };

  const handleCompleteCheckout = () => {
    setShowInvoice(true);
  };

  const handlePayment = (method) => {
    alert(`Payment of $${totalAmount.toFixed(2)} processed via ${method}`);
  };

  if (showInvoice) {
    return (
      <div className="max-w-2xl mx-auto space-y-6">
        <div className="text-center">
          <CheckCircle className="h-16 w-16 text-green-600 mx-auto mb-4" />
          <h2 className="text-2xl font-semibold text-gray-900">Checkout Complete!</h2>
          <p className="text-gray-600 mt-2">Transaction processed successfully</p>
        </div>

        <Card className="rounded-xl shadow-sm">
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <Receipt className="h-5 w-5 text-blue-600" />
              <span>Invoice Summary</span>
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex justify-between items-center pb-2 border-b">
              <span className="font-medium">Customer:</span>
              <span>{currentCustomer.name}</span>
            </div>
            <div className="flex justify-between items-center pb-2 border-b">
              <span className="font-medium">Invoice ID:</span>
              <span>#INV-2024-001234</span>
            </div>
            <div className="flex justify-between items-center pb-2 border-b">
              <span className="font-medium">Date:</span>
              <span>{new Date().toLocaleDateString()}</span>
            </div>

            <div className="space-y-2">
              <h4 className="font-medium text-gray-900">Items Purchased:</h4>
              {currentCustomer.expectedItems.map((item, index) => (
                <div key={index} className="flex justify-between items-center p-2 bg-gray-50 rounded">
                  <span>{item.item} x{item.quantity}</span>
                  <span>${(item.quantity * item.price).toFixed(2)}</span>
                </div>
              ))}
            </div>

            <div className="border-t pt-4">
              <div className="flex justify-between items-center text-lg font-semibold">
                <span>Total Amount:</span>
                <span className="text-green-600">${totalAmount.toFixed(2)}</span>
              </div>
              <div className="flex justify-between items-center text-sm text-gray-600 mt-1">
                <span>Payment Status:</span>
                <Badge className="bg-green-100 text-green-800">Paid</Badge>
              </div>
            </div>

            <div className="flex space-x-3 pt-4">
              <Button 
                className="flex-1 bg-blue-600 hover:bg-blue-700"
                onClick={() => alert('Invoice sent to ERPNext system')}
              >
                Send to ERPNext
              </Button>
              <Button 
                variant="outline" 
                className="flex-1"
                onClick={() => setShowInvoice(false)}
              >
                New Transaction
              </Button>
            </div>
          </CardContent>
        </Card>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="text-center">
        <h2 className="text-2xl font-semibold text-gray-900">Billing Zone - Smart Checkout</h2>
        <p className="text-gray-600 mt-2">AI-powered checkout verification and payment processing</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Face Camera */}
        <Card className="rounded-xl shadow-sm">
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <User className="h-5 w-5 text-blue-600" />
              <span>Customer Identification</span>
              <Badge className="bg-green-100 text-green-800">Recognized</Badge>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="relative bg-gray-900 rounded-lg overflow-hidden aspect-video">
              <div className="absolute inset-0 bg-gradient-to-br from-gray-800 to-gray-900 flex items-center justify-center">
                <div className="text-center text-white">
                  <User className="h-16 w-16 mx-auto mb-4 opacity-50" />
                  <p className="text-lg">Face Recognition</p>
                  <p className="text-sm opacity-75">Customer Identification</p>
                </div>
              </div>

              {/* Face detection overlay */}
              <div className="absolute top-8 left-8 w-32 h-40 border-2 border-green-400 rounded">
                <div className="absolute -top-6 left-0 bg-green-400 text-black px-2 py-1 rounded text-xs">
                  {currentCustomer.name}
                </div>
              </div>

              <div className="absolute top-4 right-4 bg-green-600 text-white px-3 py-1 rounded-full text-sm">
                ✓ Verified
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Item Scanner Camera */}
        <Card className="rounded-xl shadow-sm">
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <Scan className="h-5 w-5 text-purple-600" />
              <span>Item Scanner</span>
              <Badge className="bg-purple-100 text-purple-800">YOLO Active</Badge>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="relative bg-gray-900 rounded-lg overflow-hidden aspect-video">
              <div className="absolute inset-0 bg-gradient-to-br from-gray-800 to-gray-900 flex items-center justify-center">
                <div className="text-center text-white">
                  <Package className="h-16 w-16 mx-auto mb-4 opacity-50" />
                  <p className="text-lg">Item Scanner</p>
                  <p className="text-sm opacity-75">YOLO Object Detection</p>
                </div>
              </div>

              {/* Item detection overlay */}
              {currentlyScanning && (
                <div className="absolute bottom-16 left-16 w-24 h-16 border-2 border-yellow-400 rounded">
                  <div className="absolute -top-6 left-0 bg-yellow-400 text-black px-2 py-1 rounded text-xs">
                    {currentlyScanning}
                  </div>
                </div>
              )}

              <div className="absolute top-4 right-4 flex items-center space-x-2 bg-purple-600 text-white px-3 py-1 rounded-full">
                <div className="w-2 h-2 bg-white rounded-full animate-pulse"></div>
                <span className="text-sm">SCAN</span>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Customer Info & Progress */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <Card className="lg:col-span-2 rounded-xl shadow-sm">
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <CreditCard className="h-5 w-5 text-green-600" />
              <span>Checkout Progress</span>
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex justify-between items-center">
              <span className="font-medium">Customer: {currentCustomer.name}</span>
              <Badge className="bg-blue-100 text-blue-800">ID: #{currentCustomer.id}</Badge>
            </div>

            <div>
              <div className="flex justify-between items-center mb-2">
                <span className="text-sm text-gray-600">Scanning Progress</span>
                <span className="text-sm font-medium">{scannedItems.length}/{currentCustomer.expectedItems.length} items</span>
              </div>
              <Progress value={progress} className="h-2" />
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div className="bg-green-50 p-3 rounded-lg">
                <p className="text-sm text-green-600">Amount Scanned</p>
                <p className="text-xl font-semibold text-green-800">${scannedAmount.toFixed(2)}</p>
              </div>
              <div className="bg-blue-50 p-3 rounded-lg">
                <p className="text-sm text-blue-600">Total Expected</p>
                <p className="text-xl font-semibold text-blue-800">${totalAmount.toFixed(2)}</p>
              </div>
            </div>

            <div className="flex space-x-3">
              <Button 
                onClick={handleConfirmItem}
                disabled={!currentlyScanning}
                className="flex-1 bg-green-600 hover:bg-green-700"
              >
                <CheckCircle className="h-4 w-4 mr-2" />
                Confirm Item
              </Button>
              <Button 
                onClick={handleCompleteCheckout}
                disabled={remainingItems.length > 0}
                className="flex-1 bg-blue-600 hover:bg-blue-700"
              >
                <CreditCard className="h-4 w-4 mr-2" />
                Complete Checkout
              </Button>
            </div>
          </CardContent>
        </Card>

        <Card className="rounded-xl shadow-sm">
          <CardHeader>
            <CardTitle className="text-lg">Item Status</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              <div>
                <h4 className="font-medium text-green-600 mb-2">✓ Scanned ({scannedItems.length})</h4>
                <div className="space-y-1">
                  {scannedItems.map((item, index) => (
                    <div key={index} className="flex justify-between text-sm p-2 bg-green-50 rounded">
                      <span>{item.item} x{item.quantity}</span>
                      <span>${(item.quantity * item.price).toFixed(2)}</span>
                    </div>
                  ))}
                </div>
              </div>

              {remainingItems.length > 0 && (
                <div>
                  <h4 className="font-medium text-orange-600 mb-2">⏳ Remaining ({remainingItems.length})</h4>
                  <div className="space-y-1">
                    {remainingItems.map((item, index) => (
                      <div 
                        key={index} 
                        className={`flex justify-between text-sm p-2 rounded ${
                          item.item === currentlyScanning 
                            ? 'bg-yellow-100 border border-yellow-300' 
                            : 'bg-gray-50'
                        }`}
                      >
                        <span>{item.item} x{item.quantity}</span>
                        <span>${(item.quantity * item.price).toFixed(2)}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
};

export default BillingZone;