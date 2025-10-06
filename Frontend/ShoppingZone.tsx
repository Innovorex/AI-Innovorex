import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { Badge } from './ui/badge';
import { Camera, Users, ShoppingCart, Package, Plus, Minus, Eye, ChevronDown, ChevronUp } from 'lucide-react';

const ShoppingZone = () => {
  const [expandedCarts, setExpandedCarts] = useState({});
  const [realtimeMessages, setRealtimeMessages] = useState([]);

  const activeCustomers = [
    {
      id: 1,
      name: 'John Doe',
      status: 'shopping',
      itemsPicked: 5,
      itemsPutBack: 1,
      netItems: 4,
      cart: [
        { item: 'Apple', quantity: 3, price: 1.50 },
        { item: 'Bread', quantity: 1, price: 2.99 },
        { item: 'Milk', quantity: 2, price: 3.49 },
      ]
    },
    {
      id: 2,
      name: 'Sarah Johnson',
      status: 'shopping',
      itemsPicked: 8,
      itemsPutBack: 2,
      netItems: 6,
      cart: [
        { item: 'Banana', quantity: 6, price: 0.99 },
        { item: 'Yogurt', quantity: 4, price: 4.99 },
        { item: 'Cereal', quantity: 1, price: 5.49 },
        { item: 'Orange Juice', quantity: 1, price: 3.99 },
      ]
    },
    {
      id: 3,
      name: 'Mike Chen',
      status: 'shopping',
      itemsPicked: 3,
      itemsPutBack: 0,
      netItems: 3,
      cart: [
        { item: 'Chicken Breast', quantity: 2, price: 8.99 },
        { item: 'Rice', quantity: 1, price: 4.49 },
      ]
    },
  ];

  const recentMessages = [
    { time: '14:35:22', customer: 'John Doe', action: 'picked', item: 'Apple 🍎', net: 4 },
    { time: '14:35:18', customer: 'Sarah Johnson', action: 'picked', item: 'Banana 🍌', net: 6 },
    { time: '14:35:12', customer: 'Mike Chen', action: 'picked', item: 'Chicken Breast 🍗', net: 3 },
    { time: '14:35:08', customer: 'John Doe', action: 'put back', item: 'Orange 🍊', net: 3 },
    { time: '14:35:02', customer: 'Sarah Johnson', action: 'picked', item: 'Yogurt 🥛', net: 5 },
  ];

  useEffect(() => {
    setRealtimeMessages(recentMessages);
    
    // Simulate real-time updates
    const interval = setInterval(() => {
      const actions = ['picked', 'put back'];
      const items = ['Apple 🍎', 'Banana 🍌', 'Milk 🥛', 'Bread 🍞', 'Cheese 🧀'];
      const customers = ['John Doe', 'Sarah Johnson', 'Mike Chen'];
      
      const newMessage = {
        time: new Date().toLocaleTimeString(),
        customer: customers[Math.floor(Math.random() * customers.length)],
        action: actions[Math.floor(Math.random() * actions.length)],
        item: items[Math.floor(Math.random() * items.length)],
        net: Math.floor(Math.random() * 10) + 1,
      };
      
      setRealtimeMessages(prev => [newMessage, ...prev.slice(0, 9)]);
    }, 5000);

    return () => clearInterval(interval);
  }, []);

  const toggleCartExpansion = (customerId) => {
    setExpandedCarts(prev => ({
      ...prev,
      [customerId]: !prev[customerId]
    }));
  };

  const calculateCartTotal = (cart) => {
    return cart.reduce((total, item) => total + (item.quantity * item.price), 0);
  };

  return (
    <div className="space-y-6">
      <div className="text-center">
        <h2 className="text-2xl font-semibold text-gray-900">Shopping Zone - Object Detection</h2>
        <p className="text-gray-600 mt-2">Real-time customer tracking and item detection</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Live Camera Feed */}
        <div className="lg:col-span-2">
          <Card className="rounded-xl shadow-sm">
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <Camera className="h-5 w-5 text-blue-600" />
                <span>Live Object Detection Feed</span>
                <Badge className="bg-green-100 text-green-800">AI Active</Badge>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="relative bg-gray-900 rounded-lg overflow-hidden aspect-video">
                {/* Simulated store camera feed */}
                <div className="absolute inset-0 bg-gradient-to-br from-gray-800 to-gray-900 flex items-center justify-center">
                  <div className="text-center text-white">
                    <Camera className="h-20 w-20 mx-auto mb-4 opacity-50" />
                    <p className="text-xl">Store Camera Feed</p>
                    <p className="text-sm opacity-75">YOLO Object Detection Active</p>
                  </div>
                </div>

                {/* Object detection overlays */}
                <div className="absolute inset-0">
                  {/* Person detection */}
                  <div className="absolute top-12 left-16 w-20 h-32 border-2 border-blue-400 rounded">
                    <div className="absolute -top-6 left-0 bg-blue-400 text-black px-2 py-1 rounded text-xs">
                      John Doe
                    </div>
                  </div>

                  <div className="absolute top-20 right-24 w-18 h-28 border-2 border-green-400 rounded">
                    <div className="absolute -top-6 left-0 bg-green-400 text-black px-2 py-1 rounded text-xs">
                      Sarah
                    </div>
                  </div>

                  {/* Item detection */}
                  <div className="absolute bottom-24 left-32 w-12 h-8 border-2 border-yellow-400 rounded">
                    <div className="absolute -top-6 left-0 bg-yellow-400 text-black px-2 py-1 rounded text-xs">
                      Apple
                    </div>
                  </div>

                  <div className="absolute bottom-32 right-32 w-16 h-10 border-2 border-orange-400 rounded">
                    <div className="absolute -top-6 left-0 bg-orange-400 text-black px-2 py-1 rounded text-xs">
                      Bread
                    </div>
                  </div>
                </div>

                {/* Live indicator */}
                <div className="absolute top-4 right-4 flex items-center space-x-2 bg-red-600 text-white px-3 py-1 rounded-full">
                  <div className="w-2 h-2 bg-white rounded-full animate-pulse"></div>
                  <span className="text-sm">LIVE</span>
                </div>
              </div>

              <div className="mt-4 grid grid-cols-3 gap-4 text-center">
                <div className="bg-blue-50 p-3 rounded-lg">
                  <p className="text-sm text-blue-600">Persons Detected</p>
                  <p className="text-2xl font-semibold text-blue-800">3</p>
                </div>
                <div className="bg-yellow-50 p-3 rounded-lg">
                  <p className="text-sm text-yellow-600">Items Detected</p>
                  <p className="text-2xl font-semibold text-yellow-800">12</p>
                </div>
                <div className="bg-green-50 p-3 rounded-lg">
                  <p className="text-sm text-green-600">Actions/Min</p>
                  <p className="text-2xl font-semibold text-green-800">8</p>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Action Feedback */}
        <Card className="rounded-xl shadow-sm">
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <Package className="h-5 w-5 text-orange-600" />
              <span>Real-time Actions</span>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3 max-h-96 overflow-y-auto">
              {realtimeMessages.map((message, index) => (
                <div key={index} className="p-3 bg-gray-50 rounded-lg text-sm">
                  <div className="flex justify-between items-start mb-1">
                    <span className="font-medium text-gray-900">{message.customer}</span>
                    <span className="text-xs text-gray-500">{message.time}</span>
                  </div>
                  <p className="text-gray-700">
                    <span className={message.action === 'picked' ? 'text-green-600' : 'text-orange-600'}>
                      {message.action}
                    </span> {message.item}
                  </p>
                  <p className="text-xs text-blue-600 mt-1">Net items: {message.net}</p>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Active Customers & Carts */}
      <Card className="rounded-xl shadow-sm">
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <Users className="h-5 w-5 text-green-600" />
            <span>Active Customers & Carts</span>
            <Badge className="bg-blue-100 text-blue-800">{activeCustomers.length} Active</Badge>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {activeCustomers.map((customer) => (
              <div key={customer.id} className="border border-gray-200 rounded-lg p-4 bg-white">
                <div className="flex items-center justify-between mb-3">
                  <h4 className="font-medium text-gray-900">{customer.name}</h4>
                  <Badge className="bg-green-100 text-green-800">{customer.status}</Badge>
                </div>

                <div className="grid grid-cols-3 gap-2 mb-4 text-center">
                  <div className="bg-blue-50 p-2 rounded">
                    <div className="flex items-center justify-center space-x-1">
                      <Plus className="h-3 w-3 text-blue-600" />
                      <span className="text-xs text-blue-600">Picked</span>
                    </div>
                    <p className="font-semibold text-blue-800">{customer.itemsPicked}</p>
                  </div>
                  <div className="bg-orange-50 p-2 rounded">
                    <div className="flex items-center justify-center space-x-1">
                      <Minus className="h-3 w-3 text-orange-600" />
                      <span className="text-xs text-orange-600">Put Back</span>
                    </div>
                    <p className="font-semibold text-orange-800">{customer.itemsPutBack}</p>
                  </div>
                  <div className="bg-green-50 p-2 rounded">
                    <div className="flex items-center justify-center space-x-1">
                      <ShoppingCart className="h-3 w-3 text-green-600" />
                      <span className="text-xs text-green-600">Net</span>
                    </div>
                    <p className="font-semibold text-green-800">{customer.netItems}</p>
                  </div>
                </div>

                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => toggleCartExpansion(customer.id)}
                  className="w-full flex items-center justify-between"
                >
                  <span>View Cart ({customer.cart.length} items)</span>
                  {expandedCarts[customer.id] ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />}
                </Button>

                {expandedCarts[customer.id] && (
                  <div className="mt-3 space-y-2">
                    {customer.cart.map((item, index) => (
                      <div key={index} className="flex justify-between items-center p-2 bg-gray-50 rounded text-sm">
                        <span>{item.item} x{item.quantity}</span>
                        <span className="font-medium">${(item.quantity * item.price).toFixed(2)}</span>
                      </div>
                    ))}
                    <div className="border-t pt-2 flex justify-between items-center font-semibold">
                      <span>Total:</span>
                      <span className="text-green-600">${calculateCartTotal(customer.cart).toFixed(2)}</span>
                    </div>
                  </div>
                )}
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default ShoppingZone;