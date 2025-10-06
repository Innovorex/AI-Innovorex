import React, { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { Badge } from './ui/badge';
import { Users, ShoppingCart, CreditCard, Activity, MapPin, CheckCircle, AlertCircle } from 'lucide-react';

const Dashboard = () => {
  const [currentZone, setCurrentZone] = useState('entrance');

  const zones = [
    { id: 'entrance', label: 'Entrance', color: 'bg-blue-100 text-blue-800' },
    { id: 'shopping', label: 'Shopping', color: 'bg-green-100 text-green-800' },
    { id: 'billing', label: 'Billing', color: 'bg-purple-100 text-purple-800' },
  ];

  const stats = [
    {
      title: 'Total Active Customers',
      value: '24',
      icon: Users,
      color: 'text-blue-600',
      bgColor: 'bg-blue-100',
    },
    {
      title: 'Active Carts Count',
      value: '18',
      icon: ShoppingCart,
      color: 'text-green-600',
      bgColor: 'bg-green-100',
    },
    {
      title: 'Current Shopping Sessions',
      value: '12',
      icon: Activity,
      color: 'text-orange-600',
      bgColor: 'bg-orange-100',
    },
    {
      title: 'Current Billing Sessions',
      value: '6',
      icon: CreditCard,
      color: 'text-purple-600',
      bgColor: 'bg-purple-100',
    },
  ];

  const systemComponents = [
    { name: 'Face Recognition API', status: 'online', lastCheck: '2 mins ago' },
    { name: 'Object Detection (YOLO)', status: 'online', lastCheck: '1 min ago' },
    { name: 'Database Connection', status: 'online', lastCheck: '30 secs ago' },
    { name: 'Payment Gateway', status: 'online', lastCheck: '1 min ago' },
    { name: 'Camera Feed #1 (Entrance)', status: 'online', lastCheck: '10 secs ago' },
    { name: 'Camera Feed #2 (Shopping)', status: 'online', lastCheck: '5 secs ago' },
    { name: 'Camera Feed #3 (Billing)', status: 'online', lastCheck: '15 secs ago' },
  ];

  const recentActivity = [
    { time: '14:32', message: 'Customer "John Doe" entered store', type: 'info' },
    { time: '14:31', message: 'Item "Apple" added to cart (Customer: Sarah)', type: 'success' },
    { time: '14:30', message: 'Checkout completed for "Mike Johnson" - $45.67', type: 'success' },
    { time: '14:29', message: 'Customer "Lisa Chen" registered new face', type: 'info' },
    { time: '14:28', message: 'Item "Bread" removed from cart (Customer: David)', type: 'warning' },
  ];

  return (
    <div className="space-y-6">
      {/* Zone Status Panel */}
      <Card className="rounded-xl shadow-sm">
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <MapPin className="h-5 w-5 text-blue-600" />
            <span>Current Zone Control</span>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex space-x-3">
            {zones.map((zone) => (
              <Button
                key={zone.id}
                variant={currentZone === zone.id ? "default" : "outline"}
                className={`${currentZone === zone.id ? 'bg-blue-600 text-white' : ''}`}
                onClick={() => setCurrentZone(zone.id)}
              >
                {zone.label}
              </Button>
            ))}
          </div>
          <div className="mt-4">
            <Badge className="bg-blue-100 text-blue-800">
              Active Zone: {zones.find(z => z.id === currentZone)?.label}
            </Badge>
          </div>
        </CardContent>
      </Card>

      {/* Quick Stats */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {stats.map((stat, index) => {
          const Icon = stat.icon;
          return (
            <Card key={index} className="rounded-xl shadow-sm">
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-gray-600">{stat.title}</p>
                    <p className="text-3xl font-semibold text-gray-900 mt-1">{stat.value}</p>
                  </div>
                  <div className={`p-3 rounded-lg ${stat.bgColor}`}>
                    <Icon className={`h-6 w-6 ${stat.color}`} />
                  </div>
                </div>
              </CardContent>
            </Card>
          );
        })}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* System Status */}
        <Card className="rounded-xl shadow-sm">
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <Activity className="h-5 w-5 text-green-600" />
              <span>System Status</span>
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            {systemComponents.map((component, index) => (
              <div key={index} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <div className="flex items-center space-x-3">
                  {component.status === 'online' ? (
                    <CheckCircle className="h-5 w-5 text-green-500" />
                  ) : (
                    <AlertCircle className="h-5 w-5 text-red-500" />
                  )}
                  <span>{component.name}</span>
                </div>
                <div className="text-right">
                  <Badge className={component.status === 'online' ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}>
                    {component.status}
                  </Badge>
                  <p className="text-xs text-gray-500 mt-1">{component.lastCheck}</p>
                </div>
              </div>
            ))}
          </CardContent>
        </Card>

        {/* Recent Activity */}
        <Card className="rounded-xl shadow-sm">
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <Activity className="h-5 w-5 text-blue-600" />
              <span>Recent Activity</span>
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            {recentActivity.map((activity, index) => (
              <div key={index} className="flex items-start space-x-3 p-3 bg-gray-50 rounded-lg">
                <div className="flex-shrink-0">
                  <span className="text-xs text-gray-500 bg-white px-2 py-1 rounded">
                    {activity.time}
                  </span>
                </div>
                <div className="flex-1">
                  <p className="text-sm text-gray-800">{activity.message}</p>
                </div>
                <div className="flex-shrink-0">
                  <Badge 
                    className={
                      activity.type === 'success' ? 'bg-green-100 text-green-800' :
                      activity.type === 'warning' ? 'bg-yellow-100 text-yellow-800' :
                      'bg-blue-100 text-blue-800'
                    }
                  >
                    {activity.type}
                  </Badge>
                </div>
              </div>
            ))}
          </CardContent>
        </Card>
      </div>
    </div>
  );
};

export default Dashboard;