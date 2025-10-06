import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { Badge } from './ui/badge';
import { Camera, ShoppingCart, Users, Package, AlertTriangle } from 'lucide-react';
import retailAPI from '../api/retailApi';

const CCTVShoppingZone = () => {
  const [cameraFeeds, setCameraFeeds] = useState({});
  const [activityLog, setActivityLog] = useState([]);
  const [detectedItems, setDetectedItems] = useState([]);
  const [trackedPersons, setTrackedPersons] = useState([]);

  useEffect(() => {
    // Load shopping zone camera feeds
    const loadCameraFeeds = async () => {
      try {
        const frames = await retailAPI.getAllZoneFrames('shopping');
        setCameraFeeds(frames);
      } catch (error) {
        console.error('Failed to load camera feeds:', error);
      }
    };

    const interval = setInterval(loadCameraFeeds, 1000);
    return () => clearInterval(interval);
  }, []);

  // Mock activity for demonstration
  useEffect(() => {
    const mockActivity = [
      { id: 1, time: '14:35:22', person: 'John Doe', action: 'picked up', item: 'Apple', camera: 'CAM-02' },
      { id: 2, time: '14:34:15', person: 'Sarah Johnson', action: 'picked up', item: 'Bread', camera: 'CAM-03' },
      { id: 3, time: '14:33:08', person: 'Mike Chen', action: 'put back', item: 'Milk', camera: 'CAM-02' },
      { id: 4, time: '14:32:45', person: 'Unknown Person', action: 'picked up', item: 'Banana', camera: 'CAM-04' },
    ];
    setActivityLog(mockActivity);

    const mockItems = [
      { id: 1, name: 'Apple', location: 'Aisle 1', count: 24, camera: 'CAM-02' },
      { id: 2, name: 'Bread', location: 'Aisle 2', count: 12, camera: 'CAM-03' },
      { id: 3, name: 'Milk', location: 'Dairy Section', count: 18, camera: 'CAM-02' },
      { id: 4, name: 'Banana', location: 'Produce', count: 36, camera: 'CAM-04' },
    ];
    setDetectedItems(mockItems);

    const mockPersons = [
      { id: 1, name: 'John Doe', location: 'Aisle 1', items: 3, camera: 'CAM-02' },
      { id: 2, name: 'Sarah Johnson', location: 'Checkout Area', items: 4, camera: 'CAM-03' },
      { id: 3, name: 'Unknown Person', location: 'Produce', items: 1, camera: 'CAM-04' },
    ];
    setTrackedPersons(mockPersons);
  }, []);

  const handleManualItemEvent = async (person, item, action) => {
    try {
      await retailAPI.manualItemEvent({
        person_id: person.id,
        person_name: person.name,
        item_name: item,
        action: action
      });
      
      // Add to activity log
      const newActivity = {
        id: Date.now(),
        time: new Date().toLocaleTimeString(),
        person: person.name,
        action: action,
        item: item,
        camera: person.camera
      };
      setActivityLog(prev => [newActivity, ...prev.slice(0, 9)]);
    } catch (error) {
      console.error('Failed to send manual item event:', error);
    }
  };

  return (
    <div className="space-y-6">
      {/* Camera Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {[1, 2, 3, 4].map(camNum => (
          <Card key={camNum} className="bg-card border-primary/30 shadow-xl">
            <CardHeader className="pb-2">
              <CardTitle className="flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <Camera className="h-5 w-5 text-primary" />
                  <span className="text-foreground">CCTV CAM-0{camNum}</span>
                </div>
                <div className="flex items-center space-x-3">
                  <div className="flex items-center space-x-1">
                    <div className="w-2 h-2 bg-destructive rounded-full live-indicator"></div>
                    <span className="text-xs text-destructive">LIVE</span>
                  </div>
                  <Badge className="bg-success/20 text-success border-success/30">
                    1080p • 30fps
                  </Badge>
                </div>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="relative bg-black rounded-lg overflow-hidden aspect-video cctv-border live">
                {/* Camera Feed */}
                <div className="absolute inset-0 bg-gradient-to-br from-gray-900 via-black to-gray-800">
                  <div className="absolute inset-0 opacity-20">
                    <div className="grid grid-cols-6 grid-rows-4 h-full">
                      {Array.from({ length: 24 }).map((_, i) => (
                        <div key={i} className="border border-green-500/10"></div>
                      ))}
                    </div>
                  </div>
                </div>

                {/* Detection overlays based on camera */}
                <div className="absolute inset-0">
                  {camNum === 1 && (
                    <>
                      <div className="absolute top-12 left-16 w-16 h-24 border-2 border-primary rounded-lg">
                        <div className="absolute -top-6 left-0 bg-primary text-black px-2 py-1 rounded text-xs">
                          John (94%)
                        </div>
                      </div>
                      <div className="absolute bottom-16 right-20 w-12 h-16 border-2 border-warning rounded-lg">
                        <div className="absolute -top-6 left-0 bg-warning text-black px-2 py-1 rounded text-xs">
                          Apple
                        </div>
                      </div>
                    </>
                  )}
                  {camNum === 2 && (
                    <>
                      <div className="absolute top-20 right-24 w-18 h-26 border-2 border-success rounded-lg">
                        <div className="absolute -top-6 left-0 bg-success text-black px-2 py-1 rounded text-xs">
                          Sarah (89%)
                        </div>
                      </div>
                      <div className="absolute bottom-12 left-16 w-10 h-14 border-2 border-destructive rounded-lg">
                        <div className="absolute -top-6 left-0 bg-destructive text-white px-2 py-1 rounded text-xs">
                          Milk
                        </div>
                      </div>
                    </>
                  )}
                  {camNum === 3 && (
                    <div className="absolute top-16 left-20 w-14 h-20 border-2 border-warning rounded-lg animate-pulse">
                      <div className="absolute -top-6 left-0 bg-warning text-black px-2 py-1 rounded text-xs">
                        Unknown (76%)
                      </div>
                    </div>
                  )}
                  {camNum === 4 && (
                    <div className="absolute bottom-20 right-16 w-16 h-24 border-2 border-primary rounded-lg">
                      <div className="absolute -top-6 left-0 bg-primary text-black px-2 py-1 rounded text-xs">
                        Mike (92%)
                      </div>
                    </div>
                  )}
                </div>

                {/* Camera info overlay */}
                <div className="absolute top-4 left-4 bg-black/70 px-3 py-1 rounded text-xs text-primary">
                  CAM-0{camNum} | SHOPPING
                </div>
                <div className="absolute top-4 right-4 bg-black/70 px-3 py-1 rounded text-xs text-foreground">
                  {new Date().toLocaleTimeString()}
                </div>
                
                {/* Detection counter */}
                <div className="absolute bottom-4 left-4 bg-black/70 px-3 py-2 rounded">
                  <div className="text-xs text-muted-foreground mb-1">DETECTIONS</div>
                  <div className="text-lg font-semibold text-primary">
                    {camNum === 1 ? '2' : camNum === 2 ? '2' : camNum === 3 ? '1' : '1'}
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Activity Dashboard */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Recent Activity */}
        <Card className="bg-card border-primary/30 shadow-xl">
          <CardHeader className="pb-3">
            <CardTitle className="flex items-center space-x-2">
              <ShoppingCart className="h-5 w-5 text-success" />
              <span>Recent Activity</span>
              <Badge className="bg-success/20 text-success border-success/30">
                Live
              </Badge>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3 max-h-64 overflow-y-auto">
              {activityLog.map((activity) => (
                <div key={activity.id} className="flex items-start space-x-3 p-3 bg-muted/50 rounded-lg">
                  <div className="flex-1">
                    <div className="text-sm font-medium text-foreground">
                      {activity.person} {activity.action} {activity.item}
                    </div>
                    <div className="text-xs text-muted-foreground">
                      {activity.time} • {activity.camera}
                    </div>
                  </div>
                  <Badge className={
                    activity.action === 'picked up' 
                      ? 'bg-success/20 text-success border-success/30'
                      : 'bg-warning/20 text-warning border-warning/30'
                  }>
                    {activity.action}
                  </Badge>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* Tracked Persons */}
        <Card className="bg-card border-primary/30 shadow-xl">
          <CardHeader className="pb-3">
            <CardTitle className="flex items-center space-x-2">
              <Users className="h-5 w-5 text-primary" />
              <span>Tracked Persons</span>
              <Badge className="bg-primary/20 text-primary border-primary/30">
                {trackedPersons.length}
              </Badge>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {trackedPersons.map((person) => (
                <div key={person.id} className="flex items-center justify-between p-3 bg-muted/50 rounded-lg">
                  <div className="flex-1">
                    <div className="font-medium text-foreground">{person.name}</div>
                    <div className="text-xs text-muted-foreground">
                      {person.location} • {person.camera}
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="text-sm font-medium text-primary">{person.items} items</div>
                    <div className="flex space-x-1 mt-1">
                      <Button
                        size="sm"
                        variant="outline"
                        onClick={() => handleManualItemEvent(person, 'item', 'picked')}
                        className="h-6 text-xs"
                      >
                        +Item
                      </Button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* Detected Items */}
        <Card className="bg-card border-primary/30 shadow-xl">
          <CardHeader className="pb-3">
            <CardTitle className="flex items-center space-x-2">
              <Package className="h-5 w-5 text-warning" />
              <span>Detected Items</span>
              <Badge className="bg-warning/20 text-warning border-warning/30">
                {detectedItems.length}
              </Badge>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {detectedItems.map((item) => (
                <div key={item.id} className="flex items-center justify-between p-3 bg-muted/50 rounded-lg">
                  <div className="flex-1">
                    <div className="font-medium text-foreground">{item.name}</div>
                    <div className="text-xs text-muted-foreground">
                      {item.location} • {item.camera}
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="text-sm font-medium text-warning">Stock: {item.count}</div>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Controls */}
      <Card className="bg-muted/20 border-muted/50">
        <CardContent className="py-3">
          <div className="flex items-center justify-center space-x-6 text-sm text-muted-foreground">
            <kbd className="px-2 py-1 bg-muted rounded text-xs">1</kbd>
            <span>Entrance Zone</span>
            <span className="text-border">|</span>
            <kbd className="px-2 py-1 bg-muted rounded text-xs">3</kbd>
            <span>Billing Zone</span>
            <span className="text-border">|</span>
            <kbd className="px-2 py-1 bg-muted rounded text-xs">4</kbd>
            <span>Management</span>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default CCTVShoppingZone;