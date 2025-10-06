import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { Badge } from './ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './ui/tabs';
import { 
  Monitor, 
  Activity, 
  AlertTriangle, 
  CheckCircle, 
  Cpu, 
  HardDrive,
  Camera,
  Network,
  Eye,
  RefreshCw,
  Settings,
  Zap
} from 'lucide-react';
import retailAPI from '../api/retailApi';

const CCTVSystemMonitoring = () => {
  const [systemStats, setSystemStats] = useState({
    cpu_usage: 0,
    memory_usage: 0,
    disk_usage: 0,
    camera_status: {},
    ai_models: {},
    network_status: 'connected'
  });
  const [debugLogs, setDebugLogs] = useState([]);
  const [systemHealth, setSystemHealth] = useState('healthy');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [realTimeData, setRealTimeData] = useState({
    active_detections: 0,
    processed_frames: 0,
    queue_size: 0
  });

  useEffect(() => {
    loadSystemData();
    loadDebugLogs();
    
    // Set up real-time monitoring
    const interval = setInterval(() => {
      loadSystemData();
      loadDebugLogs();
    }, 3000);
    
    return () => clearInterval(interval);
  }, []);

  const loadSystemData = async () => {
    try {
      setLoading(true);
      
      // Load system statistics
      const stats = await retailAPI.getDebugStats();
      setSystemStats(stats);
      
      // Load real-time data
      const realtimeData = await retailAPI.getDebugRealtime();
      setRealTimeData(realtimeData);
      
      // Determine system health
      const health = determineSystemHealth(stats);
      setSystemHealth(health);
      
      setError(null);
    } catch (err) {
      console.error('Failed to load system data:', err);
      setError(err.message);
      setSystemHealth('error');
    } finally {
      setLoading(false);
    }
  };

  const loadDebugLogs = async () => {
    try {
      const logs = await retailAPI.getDebugLogs();
      
      // Transform logs to expected format
      const transformedLogs = logs.map(log => ({
        id: log.id || Date.now() + Math.random(),
        timestamp: log.timestamp || new Date().toISOString(),
        level: log.level || 'info',
        component: log.component || log.source || 'system',
        message: log.message || log.text || 'No message',
        details: log.details || log.extra
      }));
      
      setDebugLogs(transformedLogs.slice(0, 50)); // Keep only latest 50 logs
    } catch (err) {
      console.error('Failed to load debug logs:', err);
      // Don't set error for logs, as they're secondary
    }
  };

  const determineSystemHealth = (stats) => {
    if (stats.cpu_usage > 90 || stats.memory_usage > 90) return 'critical';
    if (stats.cpu_usage > 70 || stats.memory_usage > 70) return 'warning';
    return 'healthy';
  };

  const handleClearLogs = async () => {
    try {
      await retailAPI.clearDebugLogs();
      setDebugLogs([]);
    } catch (err) {
      console.error('Failed to clear logs:', err);
      setError(`Failed to clear logs: ${err.message}`);
    }
  };

  const handleRestartSystem = async () => {
    try {
      await retailAPI.restartSystem();
      // Show notification or handle restart confirmation
      console.log('System restart initiated');
    } catch (err) {
      console.error('Failed to restart system:', err);
      setError(`Failed to restart system: ${err.message}`);
    }
  };

  const getHealthColor = (health) => {
    switch (health) {
      case 'healthy': return 'text-success';
      case 'warning': return 'text-warning';
      case 'critical': return 'text-destructive';
      case 'error': return 'text-destructive';
      default: return 'text-muted-foreground';
    }
  };

  const getLogLevelColor = (level) => {
    switch (level.toLowerCase()) {
      case 'error': return 'text-destructive bg-destructive/20 border-destructive/30';
      case 'warning': return 'text-warning bg-warning/20 border-warning/30';
      case 'info': return 'text-primary bg-primary/20 border-primary/30';
      case 'debug': return 'text-muted-foreground bg-muted/20 border-muted/30';
      default: return 'text-foreground bg-card border-border';
    }
  };

  if (loading && debugLogs.length === 0) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="flex items-center space-x-2">
          <div className="w-6 h-6 border-2 border-primary border-t-transparent rounded-full animate-spin"></div>
          <span>Loading system monitoring data...</span>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* System Overview */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card className={`bg-card border shadow-xl ${ 
          systemHealth === 'healthy' ? 'border-success/30' : 
          systemHealth === 'warning' ? 'border-warning/30' : 'border-destructive/30'
        }`}>
          <CardContent className="py-4">
            <div className="flex items-center space-x-3">
              <Activity className={`h-8 w-8 ${getHealthColor(systemHealth)}`} />
              <div>
                <div className={`text-2xl font-bold ${getHealthColor(systemHealth)}`}>
                  {systemHealth.charAt(0).toUpperCase() + systemHealth.slice(1)}
                </div>
                <div className="text-xs text-muted-foreground">System Health</div>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card className="bg-card border-primary/30 shadow-xl">
          <CardContent className="py-4">
            <div className="flex items-center space-x-3">
              <Cpu className="h-8 w-8 text-primary" />
              <div>
                <div className="text-2xl font-bold text-foreground">{systemStats.cpu_usage}%</div>
                <div className="text-xs text-muted-foreground">CPU Usage</div>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card className="bg-card border-warning/30 shadow-xl">
          <CardContent className="py-4">
            <div className="flex items-center space-x-3">
              <HardDrive className="h-8 w-8 text-warning" />
              <div>
                <div className="text-2xl font-bold text-foreground">{systemStats.memory_usage}%</div>
                <div className="text-xs text-muted-foreground">Memory Usage</div>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card className="bg-card border-success/30 shadow-xl">
          <CardContent className="py-4">
            <div className="flex items-center space-x-3">
              <Camera className="h-8 w-8 text-success" />
              <div>
                <div className="text-2xl font-bold text-foreground">{realTimeData.active_detections}</div>
                <div className="text-xs text-muted-foreground">Active Detections</div>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      <Tabs defaultValue="realtime" className="space-y-6">
        <TabsList className="grid grid-cols-4 bg-muted/30 border border-primary/20">
          <TabsTrigger value="realtime" className="flex items-center space-x-2">
            <Activity className="h-4 w-4" />
            <span>Real-time</span>
          </TabsTrigger>
          <TabsTrigger value="logs" className="flex items-center space-x-2">
            <Monitor className="h-4 w-4" />
            <span>Debug Logs</span>
            <Badge className="bg-primary/20 text-primary">{debugLogs.length}</Badge>
          </TabsTrigger>
          <TabsTrigger value="cameras" className="flex items-center space-x-2">
            <Camera className="h-4 w-4" />
            <span>Cameras</span>
          </TabsTrigger>
          <TabsTrigger value="system" className="flex items-center space-x-2">
            <Settings className="h-4 w-4" />
            <span>System</span>
          </TabsTrigger>
        </TabsList>

        {/* Error Display */}
        {error && (
          <Card className="bg-destructive/10 border-destructive/30">
            <CardContent className="py-3">
              <div className="flex items-center justify-between text-destructive">
                <span className="text-sm">{error}</span>
                <Button 
                  variant="outline" 
                  size="sm" 
                  onClick={loadSystemData}
                >
                  Retry
                </Button>
              </div>
            </CardContent>
          </Card>
        )}

        <TabsContent value="realtime" className="space-y-6">
          {/* Real-time Metrics */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <Card className="bg-card border-primary/30 shadow-xl">
              <CardHeader>
                <CardTitle className="flex items-center space-x-2">
                  <Zap className="h-5 w-5 text-primary" />
                  <span>Performance Metrics</span>
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-3">
                  <div className="flex justify-between items-center">
                    <span className="text-sm text-muted-foreground">Processed Frames</span>
                    <span className="font-medium">{realTimeData.processed_frames}</span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-sm text-muted-foreground">Queue Size</span>
                    <Badge className={realTimeData.queue_size > 10 ? 'bg-warning/20 text-warning' : 'bg-success/20 text-success'}>
                      {realTimeData.queue_size}
                    </Badge>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-sm text-muted-foreground">Network Status</span>
                    <Badge className={systemStats.network_status === 'connected' ? 'bg-success/20 text-success' : 'bg-destructive/20 text-destructive'}>
                      {systemStats.network_status}
                    </Badge>
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card className="bg-card border-primary/30 shadow-xl">
              <CardHeader>
                <CardTitle className="flex items-center space-x-2">
                  <Monitor className="h-5 w-5 text-warning" />
                  <span>AI Models Status</span>
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                {Object.keys(systemStats.ai_models).length > 0 ? (
                  <div className="space-y-3">
                    {Object.entries(systemStats.ai_models).map(([model, status]) => (
                      <div key={model} className="flex justify-between items-center">
                        <span className="text-sm text-muted-foreground">{model}</span>
                        <Badge className={status === 'active' ? 'bg-success/20 text-success' : 'bg-destructive/20 text-destructive'}>
                          {status}
                        </Badge>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="text-center py-4">
                    <span className="text-sm text-muted-foreground">No AI model status available</span>
                  </div>
                )}
              </CardContent>
            </Card>
          </div>
        </TabsContent>

        <TabsContent value="logs" className="space-y-6">
          {/* Debug Logs */}
          <Card className="bg-card border-primary/30 shadow-xl">
            <CardHeader className="pb-3">
              <div className="flex items-center justify-between">
                <CardTitle className="flex items-center space-x-2">
                  <Monitor className="h-5 w-5 text-primary" />
                  <span>System Debug Logs</span>
                </CardTitle>
                <div className="flex items-center space-x-2">
                  <Button onClick={loadDebugLogs} variant="outline" size="sm">
                    <RefreshCw className="h-4 w-4 mr-1" />
                    Refresh
                  </Button>
                  <Button onClick={handleClearLogs} variant="outline" size="sm">
                    Clear Logs
                  </Button>
                </div>
              </div>
            </CardHeader>
            <CardContent>
              {debugLogs.length === 0 ? (
                <div className="text-center py-8">
                  <Monitor className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
                  <h3 className="text-lg font-medium text-foreground mb-2">No Debug Logs</h3>
                  <p className="text-muted-foreground">No system logs available at the moment.</p>
                </div>
              ) : (
                <div className="space-y-2 max-h-96 overflow-y-auto">
                  {debugLogs.map((log) => (
                    <div key={log.id} className={`p-3 rounded-lg border ${getLogLevelColor(log.level)}`}>
                      <div className="flex items-start justify-between">
                        <div className="flex-1">
                          <div className="flex items-center space-x-2 mb-1">
                            <Badge variant="outline" className="text-xs">
                              {log.level.toUpperCase()}
                            </Badge>
                            <span className="text-xs text-muted-foreground">
                              {log.component}
                            </span>
                            <span className="text-xs text-muted-foreground">
                              {new Date(log.timestamp).toLocaleTimeString()}
                            </span>
                          </div>
                          <div className="text-sm font-medium">
                            {log.message}
                          </div>
                          {log.details && (
                            <div className="text-xs text-muted-foreground mt-1">
                              {JSON.stringify(log.details)}
                            </div>
                          )}
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="cameras" className="space-y-6">
          {/* Camera Status */}
          <Card className="bg-card border-primary/30 shadow-xl">
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <Camera className="h-5 w-5 text-success" />
                <span>Camera System Status</span>
              </CardTitle>
            </CardHeader>
            <CardContent>
              {Object.keys(systemStats.camera_status).length > 0 ? (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                  {Object.entries(systemStats.camera_status).map(([camera, status]) => (
                    <div key={camera} className="p-4 bg-muted/50 rounded-lg border border-border">
                      <div className="flex items-center justify-between mb-2">
                        <span className="font-medium">{camera}</span>
                        <Badge className={status === 'online' ? 'bg-success/20 text-success' : 'bg-destructive/20 text-destructive'}>
                          {status}
                        </Badge>
                      </div>
                      <div className="flex items-center space-x-2 text-sm text-muted-foreground">
                        <Eye className="h-4 w-4" />
                        <span>1920x1080 • 30fps</span>
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="text-center py-8">
                  <Camera className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
                  <h3 className="text-lg font-medium text-foreground mb-2">No Camera Data</h3>
                  <p className="text-muted-foreground">Camera status information is not available.</p>
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="system" className="space-y-6">
          {/* System Controls */}
          <Card className="bg-card border-warning/30 shadow-xl">
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <Settings className="h-5 w-5 text-warning" />
                <span>System Controls</span>
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <h4 className="font-medium mb-2">System Information</h4>
                  <div className="space-y-2 text-sm">
                    <div className="flex justify-between">
                      <span className="text-muted-foreground">Disk Usage:</span>
                      <span>{systemStats.disk_usage}%</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-muted-foreground">Uptime:</span>
                      <span>2h 34m</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-muted-foreground">Version:</span>
                      <span>v1.0.0</span>
                    </div>
                  </div>
                </div>
                
                <div>
                  <h4 className="font-medium mb-2">System Actions</h4>
                  <div className="space-y-2">
                    <Button 
                      onClick={handleRestartSystem}
                      variant="outline" 
                      className="w-full"
                    >
                      <RefreshCw className="h-4 w-4 mr-2" />
                      Restart System
                    </Button>
                    <Button 
                      onClick={loadSystemData}
                      variant="outline" 
                      className="w-full"
                    >
                      <Activity className="h-4 w-4 mr-2" />
                      Refresh Data
                    </Button>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
};

export default CCTVSystemMonitoring;