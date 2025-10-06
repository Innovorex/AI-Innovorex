import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Badge } from './ui/badge';
import { Camera, Users, Package, Activity, Eye, Plus, Minus } from 'lucide-react';

const CCTVShoppingZone = () => {
  const [eventFeed, setEventFeed] = useState([]);

  const cameras = [
    { id: 'CAM-02A', location: 'Aisle 1-3', status: 'online', people: 2, items: 5 },
    { id: 'CAM-02B', location: 'Aisle 4-6', status: 'online', people: 1, items: 3 },
    { id: 'CAM-02C', location: 'Produce Section', status: 'online', people: 3, items: 8 },
    { id: 'CAM-02D', location: 'Electronics', status: 'online', people: 1, items: 2 },
  ];

  const activeCustomers = [
    {
      id: 'P001',
      name: 'John Doe',
      zone: 'Aisle 1',
      itemsPicked: 5,
      itemsPutBack: 1,
      netItems: 4,
      lastAction: '14:35:22',
      cart: ['Apple x3', 'Bread x1', 'Milk x2']
    },
    {
      id: 'P002',
      name: 'Sarah Johnson',
      zone: 'Produce',
      itemsPicked: 7,
      itemsPutBack: 2,
      netItems: 5,
      lastAction: '14:34:45',
      cart: ['Banana x4', 'Orange x2', 'Tomato x3']
    },
    {
      id: 'P003',
      name: 'Mike Chen',
      zone: 'Electronics',
      itemsPicked: 2,
      itemsPutBack: 0,
      netItems: 2,
      lastAction: '14:33:12',
      cart: ['Phone Charger x1', 'Headphones x1']
    },
  ];

  const initialEvents = [
    { time: '14:35:22', customer: 'John Doe', action: 'picked', item: 'Apple 🍎', zone: 'Produce' },
    { time: '14:35:18', customer: 'Sarah Johnson', action: 'picked', item: 'Banana 🍌', zone: 'Produce' },
    { time: '14:35:12', customer: 'Mike Chen', action: 'picked', item: 'Headphones 🎧', zone: 'Electronics' },
    { time: '14:35:08', customer: 'John Doe', action: 'put back', item: 'Orange 🍊', zone: 'Produce' },
    { time: '14:35:02', customer: 'Sarah Johnson', action: 'picked', item: 'Tomato 🍅', zone: 'Produce' },
  ];

  useEffect(() => {
    setEventFeed(initialEvents);
    
    const interval = setInterval(() => {
      const actions = ['picked', 'put back'];
      const items = ['Apple 🍎', 'Banana 🍌', 'Milk 🥛', 'Bread 🍞', 'Cheese 🧀', 'Juice 🧃'];
      const zones = ['Produce', 'Aisle 1', 'Aisle 2', 'Electronics'];
      const customers = ['John Doe', 'Sarah Johnson', 'Mike Chen'];
      
      const newEvent = {
        time: new Date().toLocaleTimeString(),
        customer: customers[Math.floor(Math.random() * customers.length)],
        action: actions[Math.floor(Math.random() * actions.length)],
        item: items[Math.floor(Math.random() * items.length)],
        zone: zones[Math.floor(Math.random() * zones.length)],
      };
      
      setEventFeed(prev => [newEvent, ...prev.slice(0, 19)]);
    }, 4000);

    return () => clearInterval(interval);
  }, []);

  return (
    <div className="space-y-6">
      {/* Camera Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {cameras.map((camera, index) => (
          <Card key={camera.id} className="bg-card border-primary/30 shadow-xl">
            <CardHeader className="pb-2">
              <CardTitle className="flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <Camera className="h-4 w-4 text-primary" />
                  <span className="text-sm text-foreground">{camera.id}</span>
                </div>
                <div className="flex items-center space-x-2">
                  <div className="w-2 h-2 bg-destructive rounded-full live-indicator"></div>
                  <span className="text-xs text-destructive">LIVE</span>
                </div>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="relative bg-black rounded-lg overflow-hidden aspect-video cctv-border live mb-3">
                {/* Simulated camera feed */}
                <div className="absolute inset-0 bg-gradient-to-br from-gray-900 via-black to-gray-800">
                  <div className="absolute inset-0 opacity-10">
                    <div className="grid grid-cols-6 grid-rows-4 h-full">
                      {Array.from({ length: 24 }).map((_, i) => (
                        <div key={i} className="border border-primary/20"></div>
                      ))}
                    </div>
                  </div>
                </div>

                {/* Object detection overlays */}
                <div className="absolute inset-0">
                  {/* Person detection */}
                  {Array.from({ length: camera.people }).map((_, i) => (
                    <div 
                      key={`person-${i}`}
                      className="absolute border-2 border-success rounded-lg"
                      style={{
                        top: `${20 + i * 30}%`,
                        left: `${15 + i * 25}%`,
                        width: '60px',
                        height: '80px'
                      }}
                    >
                      <div className="absolute -top-6 left-0 bg-success text-black px-2 py-1 rounded text-xs">
                        Person
                      </div>
                    </div>
                  ))}

                  {/* Item detection */}
                  {Array.from({ length: camera.items }).map((_, i) => (
                    <div 
                      key={`item-${i}`}
                      className="absolute border-2 border-warning rounded"
                      style={{
                        top: `${40 + i * 15}%`,
                        right: `${10 + i * 20}%`,
                        width: '40px',
                        height: '30px'
                      }}
                    >
                      <div className="absolute -top-6 left-0 bg-warning text-black px-2 py-1 rounded text-xs">
                        Item
                      </div>
                    </div>
                  ))}
                </div>

                {/* Camera overlay info */}
                <div className="absolute top-2 left-2 bg-black/70 px-2 py-1 rounded text-xs text-primary">
                  {camera.location}
                </div>
                <div className="absolute top-2 right-2 bg-black/70 px-2 py-1 rounded text-xs text-foreground">
                  {new Date().toLocaleTimeString()}
                </div>
              </div>

              {/* Camera stats */}
              <div className="grid grid-cols-2 gap-2 text-xs">
                <div className="bg-muted/30 p-2 rounded">
                  <span className="text-muted-foreground">People:</span>
                  <span className="ml-1 text-success font-semibold">{camera.people}</span>
                </div>
                <div className="bg-muted/30 p-2 rounded">
                  <span className="text-muted-foreground">Items:</span>
                  <span className="ml-1 text-warning font-semibold">{camera.items}</span>
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Current Customers */}
        <div className="lg:col-span-2">
          <Card className="bg-card border-primary/30 shadow-xl">
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <Users className="h-5 w-5 text-success" />
                <span>Current Customers</span>
                <Badge className="bg-success/20 text-success border-success/30">
                  {activeCustomers.length} Active
                </Badge>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {activeCustomers.map((customer) => (
                  <div key={customer.id} className="border border-border rounded-lg p-4 bg-muted/20">
                    <div className="flex items-center justify-between mb-3">
                      <div className="flex items-center space-x-3">
                        <div className="w-8 h-8 bg-primary/20 rounded-full flex items-center justify-center">
                          <span className="text-xs text-primary font-semibold">
                            {customer.name.split(' ').map(n => n[0]).join('')}
                          </span>
                        </div>
                        <div>
                          <div className="font-medium text-foreground">{customer.name}</div>
                          <div className="text-xs text-muted-foreground">{customer.id} • {customer.zone}</div>
                        </div>
                      </div>
                      <div className="text-xs text-muted-foreground">
                        Last: {customer.lastAction}
                      </div>
                    </div>

                    <div className="grid grid-cols-3 gap-3 mb-3">
                      <div className="text-center p-2 bg-success/10 rounded">
                        <div className="flex items-center justify-center space-x-1 mb-1">
                          <Plus className="h-3 w-3 text-success" />
                          <span className="text-xs text-success">Picked</span>
                        </div>
                        <div className="text-lg font-semibold text-success">{customer.itemsPicked}</div>
                      </div>
                      <div className="text-center p-2 bg-warning/10 rounded">
                        <div className="flex items-center justify-center space-x-1 mb-1">
                          <Minus className="h-3 w-3 text-warning" />
                          <span className="text-xs text-warning">Put Back</span>
                        </div>
                        <div className="text-lg font-semibold text-warning">{customer.itemsPutBack}</div>
                      </div>
                      <div className="text-center p-2 bg-primary/10 rounded">
                        <div className="flex items-center justify-center space-x-1 mb-1">
                          <Package className="h-3 w-3 text-primary" />
                          <span className="text-xs text-primary">Net</span>
                        </div>
                        <div className="text-lg font-semibold text-primary">{customer.netItems}</div>
                      </div>
                    </div>

                    <div>
                      <div className="text-xs text-muted-foreground mb-2">Current Cart:</div>
                      <div className="flex flex-wrap gap-1">
                        {customer.cart.map((item, index) => (
                          <Badge key={index} variant="outline" className="text-xs">
                            {item}
                          </Badge>
                        ))}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Event Feed & Stats */}
        <div className="space-y-6">
          {/* System Stats */}
          <Card className="bg-card border-primary/30 shadow-xl">
            <CardHeader className="pb-3">
              <CardTitle className="flex items-center space-x-2">
                <Eye className="h-5 w-5 text-primary" />
                <span>System Status</span>
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              <div className="grid grid-cols-2 gap-3 text-center">
                <div className="bg-success/10 p-3 rounded">
                  <div className="text-lg font-semibold text-success">4</div>
                  <div className="text-xs text-muted-foreground">Cameras Online</div>
                </div>
                <div className="bg-primary/10 p-3 rounded">
                  <div className="text-lg font-semibold text-primary">7</div>
                  <div className="text-xs text-muted-foreground">People Tracked</div>
                </div>
                <div className="bg-warning/10 p-3 rounded">
                  <div className="text-lg font-semibold text-warning">18</div>
                  <div className="text-xs text-muted-foreground">Items Detected</div>
                </div>
                <div className="bg-destructive/10 p-3 rounded">
                  <div className="text-lg font-semibold text-destructive">12</div>
                  <div className="text-xs text-muted-foreground">Actions/Min</div>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Item Event Feed */}
          <Card className="bg-card border-primary/30 shadow-xl">
            <CardHeader className="pb-3">
              <CardTitle className="flex items-center space-x-2">
                <Activity className="h-5 w-5 text-warning" />
                <span>Live Event Feed</span>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-2 max-h-64 overflow-y-auto">
                {eventFeed.map((event, index) => (
                  <div key={index} className="text-xs p-2 bg-muted/30 rounded border-l-2 border-primary/50">
                    <div className="flex justify-between items-start mb-1">
                      <span className="font-medium text-foreground">{event.customer}</span>
                      <span className="text-muted-foreground">{event.time}</span>
                    </div>
                    <div className="text-muted-foreground">
                      <span className={event.action === 'picked' ? 'text-success' : 'text-warning'}>
                        {event.action}
                      </span> {event.item} in {event.zone}
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
};

export default CCTVShoppingZone;