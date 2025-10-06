import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { Badge } from './ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './ui/tabs';
import { ScrollArea } from './ui/scroll-area';
import { Switch } from './ui/switch';
import { Monitor, Database, Cpu, Activity, Camera, Brain, Settings, AlertTriangle, CheckCircle } from 'lucide-react';

const DebugMonitoring = () => {
  const [logs, setLogs] = useState([]);
  const [autoRefresh, setAutoRefresh] = useState(true);

  const validProductClasses = [
    'apple', 'banana', 'orange', 'bread', 'milk', 'cheese', 'yogurt', 'cereal', 
    'chicken_breast', 'rice', 'pasta', 'tomato', 'onion', 'carrot', 'potato',
    'beef', 'pork', 'fish', 'eggs', 'butter', 'juice', 'water_bottle', 'soda',
    'crackers', 'chips', 'candy', 'chocolate', 'coffee', 'tea'
  ];

  const productLookupCache = [
    { item: 'apple', confidence: 0.95, lastSeen: '14:35:22', count: 156 },
    { item: 'banana', confidence: 0.92, lastSeen: '14:35:18', count: 89 },
    { item: 'bread', confidence: 0.98, lastSeen: '14:35:12', count: 67 },
    { item: 'milk', confidence: 0.94, lastSeen: '14:35:08', count: 134 },
    { item: 'cheese', confidence: 0.89, lastSeen: '14:35:02', count: 45 },
    { item: 'yogurt', confidence: 0.91, lastSeen: '14:34:58', count: 78 },
    { item: 'chicken_breast', confidence: 0.87, lastSeen: '14:34:52', count: 23 },
    { item: 'rice', confidence: 0.93, lastSeen: '14:34:45', count: 56 }
  ];

  const systemStatus = {
    yoloModel: {
      status: 'loaded',
      version: 'YOLOv8n',
      confidence_threshold: 0.7,
      classes_detected: 29,
      last_inference: '14:35:22',
      avg_inference_time: '45ms',
      gpu_usage: '78%'
    },
    actionRecognition: {
      status: 'loaded',
      buffer_size: 64,
      sequence_length: 16,
      model_accuracy: '94.2%',
      last_action: 'item_picked',
      processing_fps: 12
    },
    database: {
      status: 'connected',
      connection_pool: 8,
      active_connections: 3,
      query_avg_time: '12ms',
      last_backup: '03:00:00'
    },
    cameras: [
      { id: 'CAM_001', location: 'Entrance', status: 'online', fps: 30, resolution: '1920x1080' },
      { id: 'CAM_002', location: 'Shopping Area', status: 'online', fps: 30, resolution: '1920x1080' },
      { id: 'CAM_003', location: 'Billing Counter', status: 'online', fps: 30, resolution: '1920x1080' }
    ]
  };

  const initialLogs = [
    { time: '14:35:22', level: 'info', component: 'YOLO', message: 'Detected: apple (conf: 0.95)' },
    { time: '14:35:20', level: 'info', component: 'FaceRec', message: 'Person identified: John Doe (P001)' },
    { time: '14:35:18', level: 'info', component: 'Action', message: 'Action detected: item_picked' },
    { time: '14:35:15', level: 'success', component: 'Cart', message: 'Item added to cart: Apple x3' },
    { time: '14:35:12', level: 'info', component: 'YOLO', message: 'Detected: banana (conf: 0.92)' },
    { time: '14:35:10', level: 'warning', component: 'System', message: 'High GPU usage detected: 85%' },
    { time: '14:35:08', level: 'info', component: 'Database', message: 'Cart updated for person P001' },
    { time: '14:35:05', level: 'info', component: 'FaceRec', message: 'Person identified: Sarah Johnson (P002)' },
    { time: '14:35:02', level: 'info', component: 'YOLO', message: 'Detected: bread (conf: 0.98)' },
    { time: '14:35:00', level: 'error', component: 'Camera', message: 'Temporary connection loss CAM_002' },
    { time: '14:34:58', level: 'success', component: 'Camera', message: 'Connection restored CAM_002' },
    { time: '14:34:55', level: 'info', component: 'Action', message: 'Action detected: item_putback' },
    { time: '14:34:52', level: 'info', component: 'Cart', message: 'Item removed from cart: Orange x1' },
    { time: '14:34:50', level: 'info', component: 'YOLO', message: 'Detected: milk (conf: 0.94)' },
    { time: '14:34:48', level: 'info', component: 'Billing', message: 'Checkout initiated for person P003' }
  ];

  useEffect(() => {
    setLogs(initialLogs);

    if (autoRefresh) {
      const interval = setInterval(() => {
        const components = ['YOLO', 'FaceRec', 'Action', 'Cart', 'Database', 'Billing'];
        const levels = ['info', 'success', 'warning'];
        const messages = [
          'Object detection completed',
          'Person identified successfully',
          'Action recognition processed',
          'Cart state updated',
          'Database query executed',
          'System health check passed'
        ];

        const newLog = {
          time: new Date().toLocaleTimeString(),
          level: levels[Math.floor(Math.random() * levels.length)],
          component: components[Math.floor(Math.random() * components.length)],
          message: messages[Math.floor(Math.random() * messages.length)]
        };

        setLogs(prev => [newLog, ...prev.slice(0, 99)]);
      }, 3000);

      return () => clearInterval(interval);
    }
  }, [autoRefresh]);

  const getLevelColor = (level) => {
    switch (level) {
      case 'error':
        return 'bg-red-100 text-red-800';
      case 'warning':
        return 'bg-yellow-100 text-yellow-800';
      case 'success':
        return 'bg-green-100 text-green-800';
      default:
        return 'bg-blue-100 text-blue-800';
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'online':
      case 'loaded':
      case 'connected':
        return <CheckCircle className="h-4 w-4 text-green-500" />;
      default:
        return <AlertTriangle className="h-4 w-4 text-red-500" />;
    }
  };

  return (
    <div className="space-y-6">
      <div className="text-center">
        <h2 className="text-2xl font-semibold text-gray-900">Debug & System Monitoring</h2>
        <p className="text-gray-600 mt-2">Real-time system diagnostics and performance monitoring</p>
      </div>

      <Tabs defaultValue="overview" className="space-y-6">
        <TabsList className="grid w-full grid-cols-5">
          <TabsTrigger value="overview">Overview</TabsTrigger>
          <TabsTrigger value="products">Products</TabsTrigger>
          <TabsTrigger value="models">AI Models</TabsTrigger>
          <TabsTrigger value="cameras">Cameras</TabsTrigger>
          <TabsTrigger value="logs">System Logs</TabsTrigger>
        </TabsList>

        <TabsContent value="overview">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            <Card className="rounded-xl shadow-sm">
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-gray-600">YOLO Model</p>
                    <p className="text-lg font-semibold text-green-600">Active</p>
                    <p className="text-xs text-gray-500">v8n • 45ms avg</p>
                  </div>
                  <div className="p-3 rounded-lg bg-green-100">
                    <Brain className="h-6 w-6 text-green-600" />
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card className="rounded-xl shadow-sm">
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-gray-600">Database</p>
                    <p className="text-lg font-semibold text-blue-600">Connected</p>
                    <p className="text-xs text-gray-500">3/8 connections</p>
                  </div>
                  <div className="p-3 rounded-lg bg-blue-100">
                    <Database className="h-6 w-6 text-blue-600" />
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card className="rounded-xl shadow-sm">
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-gray-600">Cameras</p>
                    <p className="text-lg font-semibold text-purple-600">3 Online</p>
                    <p className="text-xs text-gray-500">1080p • 30fps</p>
                  </div>
                  <div className="p-3 rounded-lg bg-purple-100">
                    <Camera className="h-6 w-6 text-purple-600" />
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card className="rounded-xl shadow-sm">
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-gray-600">GPU Usage</p>
                    <p className="text-lg font-semibold text-orange-600">78%</p>
                    <p className="text-xs text-gray-500">RTX 4080</p>
                  </div>
                  <div className="p-3 rounded-lg bg-orange-100">
                    <Cpu className="h-6 w-6 text-orange-600" />
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>
        </TabsContent>

        <TabsContent value="products">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <Card className="rounded-xl shadow-sm">
              <CardHeader>
                <CardTitle className="flex items-center space-x-2">
                  <Settings className="h-5 w-5 text-blue-600" />
                  <span>Valid Product Classes</span>
                  <Badge className="bg-blue-100 text-blue-800">{validProductClasses.length} classes</Badge>
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-3 gap-2">
                  {validProductClasses.map((product, index) => (
                    <Badge key={index} variant="outline" className="justify-center">
                      {product.replace('_', ' ')}
                    </Badge>
                  ))}
                </div>
              </CardContent>
            </Card>

            <Card className="rounded-xl shadow-sm">
              <CardHeader>
                <CardTitle className="flex items-center space-x-2">
                  <Database className="h-5 w-5 text-green-600" />
                  <span>Cached Product Lookups</span>
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {productLookupCache.map((item, index) => (
                    <div key={index} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                      <div className="flex items-center space-x-3">
                        <span className="font-medium">{item.item.replace('_', ' ')}</span>
                        <Badge className="bg-green-100 text-green-800">
                          {(item.confidence * 100).toFixed(0)}%
                        </Badge>
                      </div>
                      <div className="text-right text-sm text-gray-600">
                        <div>Count: {item.count}</div>
                        <div>{item.lastSeen}</div>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </div>
        </TabsContent>

        <TabsContent value="models">
          <div className="space-y-6">
            <Card className="rounded-xl shadow-sm">
              <CardHeader>
                <CardTitle className="flex items-center space-x-2">
                  <Brain className="h-5 w-5 text-purple-600" />
                  <span>YOLO Object Detection Model</span>
                  {getStatusIcon(systemStatus.yoloModel.status)}
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                  <div className="text-center p-3 bg-gray-50 rounded-lg">
                    <p className="text-sm text-gray-600">Version</p>
                    <p className="font-semibold">{systemStatus.yoloModel.version}</p>
                  </div>
                  <div className="text-center p-3 bg-gray-50 rounded-lg">
                    <p className="text-sm text-gray-600">Confidence</p>
                    <p className="font-semibold">{systemStatus.yoloModel.confidence_threshold}</p>
                  </div>
                  <div className="text-center p-3 bg-gray-50 rounded-lg">
                    <p className="text-sm text-gray-600">Classes</p>
                    <p className="font-semibold">{systemStatus.yoloModel.classes_detected}</p>
                  </div>
                  <div className="text-center p-3 bg-gray-50 rounded-lg">
                    <p className="text-sm text-gray-600">Inference Time</p>
                    <p className="font-semibold">{systemStatus.yoloModel.avg_inference_time}</p>
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card className="rounded-xl shadow-sm">
              <CardHeader>
                <CardTitle className="flex items-center space-x-2">
                  <Activity className="h-5 w-5 text-orange-600" />
                  <span>Action Recognition Model</span>
                  {getStatusIcon(systemStatus.actionRecognition.status)}
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
                  <div className="text-center p-3 bg-gray-50 rounded-lg">
                    <p className="text-sm text-gray-600">Buffer Size</p>
                    <p className="font-semibold">{systemStatus.actionRecognition.buffer_size}</p>
                  </div>
                  <div className="text-center p-3 bg-gray-50 rounded-lg">
                    <p className="text-sm text-gray-600">Accuracy</p>
                    <p className="font-semibold">{systemStatus.actionRecognition.model_accuracy}</p>
                  </div>
                  <div className="text-center p-3 bg-gray-50 rounded-lg">
                    <p className="text-sm text-gray-600">Processing FPS</p>
                    <p className="font-semibold">{systemStatus.actionRecognition.processing_fps}</p>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>
        </TabsContent>

        <TabsContent value="cameras">
          <Card className="rounded-xl shadow-sm">
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <Camera className="h-5 w-5 text-blue-600" />
                <span>Camera System Status</span>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {systemStatus.cameras.map((camera, index) => (
                  <div key={index} className="border rounded-lg p-4">
                    <div className="flex items-center justify-between mb-3">
                      <h4 className="font-medium">{camera.id}</h4>
                      {getStatusIcon(camera.status)}
                    </div>
                    <div className="space-y-2 text-sm">
                      <div className="flex justify-between">
                        <span className="text-gray-600">Location:</span>
                        <span>{camera.location}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-gray-600">Resolution:</span>
                        <span>{camera.resolution}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-gray-600">FPS:</span>
                        <span>{camera.fps}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-gray-600">Status:</span>
                        <Badge className={camera.status === 'online' ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}>
                          {camera.status}
                        </Badge>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="logs">
          <Card className="rounded-xl shadow-sm">
            <CardHeader>
              <CardTitle className="flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <Monitor className="h-5 w-5 text-gray-600" />
                  <span>System Logs</span>
                </div>
                <div className="flex items-center space-x-2">
                  <span className="text-sm text-gray-600">Auto-refresh</span>
                  <Switch
                    checked={autoRefresh}
                    onCheckedChange={setAutoRefresh}
                  />
                </div>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <ScrollArea className="h-96">
                <div className="space-y-2">
                  {logs.map((log, index) => (
                    <div key={index} className="flex items-start space-x-3 p-3 bg-gray-50 rounded-lg">
                      <div className="flex-shrink-0">
                        <Badge className={getLevelColor(log.level)}>
                          {log.level}
                        </Badge>
                      </div>
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center space-x-2">
                          <span className="text-xs text-gray-500">{log.time}</span>
                          <Badge variant="outline" className="text-xs">
                            {log.component}
                          </Badge>
                        </div>
                        <p className="text-sm text-gray-800 mt-1">{log.message}</p>
                      </div>
                    </div>
                  ))}
                </div>
              </ScrollArea>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
};

export default DebugMonitoring;