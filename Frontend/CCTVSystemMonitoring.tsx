import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Badge } from './ui/badge';
import { ScrollArea } from './ui/scroll-area';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './ui/tabs';
import { Switch } from './ui/switch';
import { Monitor, Camera, Brain, Database, Activity, CheckCircle, AlertTriangle, Cpu } from 'lucide-react';

const CCTVSystemMonitoring = () => {
  const [logs, setLogs] = useState([]);
  const [autoRefresh, setAutoRefresh] = useState(true);

  const cameraStatus = [
    { id: 'CAM-01', location: 'Entrance', status: 'online', uptime: '99.8%', latency: '15ms' },
    { id: 'CAM-02A', location: 'Shopping Aisle 1-3', status: 'online', uptime: '98.9%', latency: '18ms' },
    { id: 'CAM-02B', location: 'Shopping Aisle 4-6', status: 'online', uptime: '99.2%', latency: '16ms' },
    { id: 'CAM-02C', location: 'Produce Section', status: 'online', uptime: '97.5%', latency: '22ms' },
    { id: 'CAM-02D', location: 'Electronics', status: 'online', uptime: '99.1%', latency: '14ms' },
    { id: 'CAM-03A', location: 'Billing - Face ID', status: 'online', uptime: '99.5%', latency: '12ms' },
    { id: 'CAM-03B', location: 'Billing - Scanner', status: 'online', uptime: '98.7%', latency: '19ms' },
  ];

  const aiModelsStatus = [
    {
      name: 'YOLO Object Detection',
      status: 'loaded',
      confidence: '89.2%',
      model: 'YOLOv8n',
      gpu_usage: '76%',
      inference_time: '42ms'
    },
    {
      name: 'Face Recognition',
      status: 'loaded',
      confidence: '94.7%',
      model: 'FaceNet-512',
      gpu_usage: '23%',
      inference_time: '28ms'
    },
    {
      name: 'Action Recognition',
      status: 'loaded',
      confidence: '91.5%',
      model: 'I3D-ResNet',
      gpu_usage: '45%',
      inference_time: '67ms'
    }
  ];

  const productClasses = [
    'apple', 'banana', 'orange', 'bread', 'milk', 'cheese', 'yogurt', 'cereal',
    'chicken_breast', 'rice', 'pasta', 'tomato', 'onion', 'carrot', 'potato',
    'beef', 'pork', 'fish', 'eggs', 'butter', 'juice', 'water_bottle', 'soda',
    'crackers', 'chips', 'candy', 'chocolate', 'coffee', 'tea', 'detergent',
    'shampoo', 'toothpaste', 'batteries', 'phone_charger', 'headphones'
  ];

  const initialLogs = [
    { time: '14:35:22', level: 'info', component: 'YOLO', message: 'Object detected: apple (confidence: 0.92)', camera: 'CAM-02C' },
    { time: '14:35:20', level: 'success', component: 'FaceRec', message: 'Customer identified: John Doe (P001)', camera: 'CAM-01' },
    { time: '14:35:18', level: 'info', component: 'Action', message: 'Action detected: item_picked (confidence: 0.89)', camera: 'CAM-02A' },
    { time: '14:35:15', level: 'success', component: 'Database', message: 'Cart updated for customer P001', camera: 'N/A' },
    { time: '14:35:12', level: 'info', component: 'YOLO', message: 'Object detected: bread (confidence: 0.96)', camera: 'CAM-02B' },
    { time: '14:35:10', level: 'warning', component: 'System', message: 'High GPU usage detected: 89%', camera: 'N/A' },
    { time: '14:35:08', level: 'info', component: 'Billing', message: 'Item scanned: milk x2', camera: 'CAM-03B' },
    { time: '14:35:05', level: 'success', component: 'Payment', message: 'Transaction completed: $24.57', camera: 'CAM-03A' },
    { time: '14:35:02', level: 'info', component: 'YOLO', message: 'Object detected: cheese (confidence: 0.88)', camera: 'CAM-02A' },
    { time: '14:35:00', level: 'error', component: 'Network', message: 'Temporary latency spike on CAM-02D', camera: 'CAM-02D' },
  ];

  useEffect(() => {
    setLogs(initialLogs);

    if (autoRefresh) {
      const interval = setInterval(() => {
        const components = ['YOLO', 'FaceRec', 'Action', 'Database', 'Billing', 'System'];
        const levels = ['info', 'success', 'warning'];
        const messages = [
          'Object detection completed successfully',
          'Customer tracking updated',
          'Action recognition processed',
          'Database transaction completed',
          'System health check passed',
          'Camera feed synchronized'
        ];
        const cameras = ['CAM-01', 'CAM-02A', 'CAM-02B', 'CAM-02C', 'CAM-03A', 'CAM-03B'];

        const newLog = {
          time: new Date().toLocaleTimeString(),
          level: levels[Math.floor(Math.random() * levels.length)],
          component: components[Math.floor(Math.random() * components.length)],
          message: messages[Math.floor(Math.random() * messages.length)],
          camera: cameras[Math.floor(Math.random() * cameras.length)]
        };

        setLogs(prev => [newLog, ...prev.slice(0, 49)]);
      }, 3000);

      return () => clearInterval(interval);
    }
  }, [autoRefresh]);

  const getLevelColor = (level) => {
    switch (level) {
      case 'error':
        return 'bg-destructive/20 text-destructive border-destructive/30';
      case 'warning':
        return 'bg-warning/20 text-warning border-warning/30';
      case 'success':
        return 'bg-success/20 text-success border-success/30';
      default:
        return 'bg-primary/20 text-primary border-primary/30';
    }
  };

  const getStatusIcon = (status) => {
    return status === 'online' || status === 'loaded' 
      ? <CheckCircle className="h-4 w-4 text-success" />
      : <AlertTriangle className="h-4 w-4 text-destructive" />;
  };

  return (
    <div className="space-y-6">
      <Tabs defaultValue="cameras" className="space-y-6">
        <TabsList className="grid w-full grid-cols-4 bg-muted/30">
          <TabsTrigger value="cameras" className="data-[state=active]:bg-primary data-[state=active]:text-primary-foreground">Cameras</TabsTrigger>
          <TabsTrigger value="ai" className="data-[state=active]:bg-primary data-[state=active]:text-primary-foreground">AI Models</TabsTrigger>
          <TabsTrigger value="products" className="data-[state=active]:bg-primary data-[state=active]:text-primary-foreground">Products</TabsTrigger>
          <TabsTrigger value="logs" className="data-[state=active]:bg-primary data-[state=active]:text-primary-foreground">Live Logs</TabsTrigger>
        </TabsList>

        <TabsContent value="cameras">
          <Card className="bg-card border-primary/30 shadow-xl">
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <Camera className="h-5 w-5 text-primary" />
                <span>Camera Health Status</span>
                <Badge className="bg-success/20 text-success border-success/30">
                  {cameraStatus.filter(cam => cam.status === 'online').length}/{cameraStatus.length} Online
                </Badge>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {cameraStatus.map((camera) => (
                  <div key={camera.id} className="border border-border rounded-lg p-4 bg-muted/20">
                    <div className="flex items-center justify-between mb-3">
                      <h4 className="font-semibold text-foreground">{camera.id}</h4>
                      {getStatusIcon(camera.status)}
                    </div>
                    <div className="space-y-2 text-sm">
                      <div className="flex justify-between">
                        <span className="text-muted-foreground">Location:</span>
                        <span className="text-foreground">{camera.location}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-muted-foreground">Uptime:</span>
                        <span className="text-success">{camera.uptime}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-muted-foreground">Latency:</span>
                        <span className="text-foreground">{camera.latency}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-muted-foreground">Status:</span>
                        <Badge className={camera.status === 'online' ? 'bg-success/20 text-success border-success/30' : 'bg-destructive/20 text-destructive border-destructive/30'}>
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

        <TabsContent value="ai">
          <div className="space-y-6">
            {aiModelsStatus.map((model, index) => (
              <Card key={index} className="bg-card border-primary/30 shadow-xl">
                <CardHeader>
                  <CardTitle className="flex items-center justify-between">
                    <div className="flex items-center space-x-2">
                      <Brain className="h-5 w-5 text-warning" />
                      <span>{model.name}</span>
                    </div>
                    {getStatusIcon(model.status)}
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
                    <div className="text-center p-3 bg-muted/30 rounded">
                      <div className="text-sm text-muted-foreground">Model</div>
                      <div className="font-semibold text-foreground">{model.model}</div>
                    </div>
                    <div className="text-center p-3 bg-muted/30 rounded">
                      <div className="text-sm text-muted-foreground">Confidence</div>
                      <div className="font-semibold text-success">{model.confidence}</div>
                    </div>
                    <div className="text-center p-3 bg-muted/30 rounded">
                      <div className="text-sm text-muted-foreground">GPU Usage</div>
                      <div className="font-semibold text-warning">{model.gpu_usage}</div>
                    </div>
                    <div className="text-center p-3 bg-muted/30 rounded">
                      <div className="text-sm text-muted-foreground">Inference</div>
                      <div className="font-semibold text-primary">{model.inference_time}</div>
                    </div>
                    <div className="text-center p-3 bg-muted/30 rounded">
                      <div className="text-sm text-muted-foreground">Status</div>
                      <Badge className="bg-success/20 text-success border-success/30">
                        {model.status}
                      </Badge>
                    </div>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        </TabsContent>

        <TabsContent value="products">
          <Card className="bg-card border-primary/30 shadow-xl">
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <Database className="h-5 w-5 text-success" />
                <span>Valid Product Classes</span>
                <Badge className="bg-success/20 text-success border-success/30">
                  {productClasses.length} Classes
                </Badge>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-2">
                {productClasses.map((product, index) => (
                  <Badge key={index} variant="outline" className="justify-center py-2 border-border hover:border-primary/50 transition-colors">
                    {product.replace('_', ' ')}
                  </Badge>
                ))}
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="logs">
          <Card className="bg-card border-primary/30 shadow-xl">
            <CardHeader>
              <CardTitle className="flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <Monitor className="h-5 w-5 text-primary" />
                  <span>Live System Logs</span>
                </div>
                <div className="flex items-center space-x-4">
                  <div className="flex items-center space-x-2">
                    <span className="text-sm text-muted-foreground">Auto-refresh</span>
                    <Switch
                      checked={autoRefresh}
                      onCheckedChange={setAutoRefresh}
                    />
                  </div>
                  <Badge className="bg-primary/20 text-primary border-primary/30">
                    {logs.length} entries
                  </Badge>
                </div>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <ScrollArea className="h-96">
                <div className="space-y-2">
                  {logs.map((log, index) => (
                    <div key={index} className="flex items-start space-x-3 p-3 bg-muted/20 rounded-lg border-l-4 border-l-primary/50">
                      <div className="flex-shrink-0">
                        <Badge className={getLevelColor(log.level)}>
                          {log.level}
                        </Badge>
                      </div>
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center space-x-2 mb-1">
                          <span className="text-xs text-muted-foreground">{log.time}</span>
                          <Badge variant="outline" className="text-xs">
                            {log.component}
                          </Badge>
                          <Badge variant="outline" className="text-xs border-warning/30 text-warning">
                            {log.camera}
                          </Badge>
                        </div>
                        <p className="text-sm text-foreground">{log.message}</p>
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

export default CCTVSystemMonitoring;