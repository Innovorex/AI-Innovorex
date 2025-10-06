import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { Badge } from './ui/badge';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from './ui/table';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './ui/tabs';
import { Input } from './ui/input';
import { Receipt, Search, Eye, Download, Calendar, DollarSign, User, TrendingUp } from 'lucide-react';
import retailAPI from '../api/retailApi';

const BillsHistory = () => {
  const [bills, setBills] = useState([]);
  const [selectedBill, setSelectedBill] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [stats, setStats] = useState({
    totalBills: 0,
    totalRevenue: 0,
    averageOrder: 0,
    todaysBills: 0
  });

  useEffect(() => {
    loadBillsData();
    
    // Set up polling for real-time updates
    const interval = setInterval(loadBillsData, 10000);
    return () => clearInterval(interval);
  }, []);

  const loadBillsData = async () => {
    try {
      setLoading(true);
      const billsData = await retailAPI.getAllBills();
      
      // Transform bills data to match UI expectations
      const transformedBills = billsData.map(bill => ({
        id: bill.id || bill.bill_id,
        billNumber: bill.bill_number || `BILL-${bill.id}`,
        customerName: bill.customer_name || bill.person_name || 'Unknown Customer',
        personId: bill.person_id,
        items: bill.items || bill.bill_items || [],
        totalAmount: bill.total_amount || 0,
        date: bill.created_at || bill.timestamp || new Date().toISOString(),
        status: bill.status || 'completed',
        paymentMethod: bill.payment_method || 'cash'
      }));

      setBills(transformedBills);
      
      // Calculate stats
      const today = new Date().toDateString();
      const todaysBills = transformedBills.filter(bill => 
        new Date(bill.date).toDateString() === today
      );
      
      const totalRevenue = transformedBills.reduce((sum, bill) => sum + bill.totalAmount, 0);
      
      setStats({
        totalBills: transformedBills.length,
        totalRevenue: totalRevenue,
        averageOrder: transformedBills.length > 0 ? totalRevenue / transformedBills.length : 0,
        todaysBills: todaysBills.length
      });

      setError(null);
    } catch (err) {
      console.error('Failed to load bills:', err);
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleViewBill = async (billId) => {
    try {
      const billDetails = await retailAPI.getBill(billId);
      setSelectedBill(billDetails);
    } catch (err) {
      console.error('Failed to get bill details:', err);
      setError(`Failed to load bill details: ${err.message}`);
    }
  };

  const handleDownloadBill = async (billId) => {
    try {
      // This would typically generate a PDF or receipt
      console.log('Downloading bill:', billId);
      // await retailAPI.downloadBill(billId);
    } catch (err) {
      console.error('Failed to download bill:', err);
      setError(`Download failed: ${err.message}`);
    }
  };

  const filteredBills = bills.filter(bill =>
    bill.customerName.toLowerCase().includes(searchTerm.toLowerCase()) ||
    bill.billNumber.toLowerCase().includes(searchTerm.toLowerCase()) ||
    bill.personId?.toString().includes(searchTerm)
  );

  if (loading && bills.length === 0) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="flex items-center space-x-2">
          <div className="w-6 h-6 border-2 border-primary border-t-transparent rounded-full animate-spin"></div>
          <span>Loading bills history...</span>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Statistics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card className="bg-card border-primary/30 shadow-xl">
          <CardContent className="py-4">
            <div className="flex items-center space-x-3">
              <Receipt className="h-8 w-8 text-primary" />
              <div>
                <div className="text-2xl font-bold text-foreground">{stats.totalBills}</div>
                <div className="text-xs text-muted-foreground">Total Bills</div>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card className="bg-card border-success/30 shadow-xl">
          <CardContent className="py-4">
            <div className="flex items-center space-x-3">
              <DollarSign className="h-8 w-8 text-success" />
              <div>
                <div className="text-2xl font-bold text-foreground">${stats.totalRevenue.toFixed(2)}</div>
                <div className="text-xs text-muted-foreground">Total Revenue</div>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card className="bg-card border-warning/30 shadow-xl">
          <CardContent className="py-4">
            <div className="flex items-center space-x-3">
              <TrendingUp className="h-8 w-8 text-warning" />
              <div>
                <div className="text-2xl font-bold text-foreground">${stats.averageOrder.toFixed(2)}</div>
                <div className="text-xs text-muted-foreground">Average Order</div>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card className="bg-card border-chart-3/30 shadow-xl">
          <CardContent className="py-4">
            <div className="flex items-center space-x-3">
              <Calendar className="h-8 w-8 text-chart-3" />
              <div>
                <div className="text-2xl font-bold text-foreground">{stats.todaysBills}</div>
                <div className="text-xs text-muted-foreground">Today's Bills</div>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      <Tabs defaultValue="recent" className="space-y-6">
        <TabsList className="grid grid-cols-2 bg-muted/30 border border-primary/20">
          <TabsTrigger value="recent" className="flex items-center space-x-2">
            <Receipt className="h-4 w-4" />
            <span>Recent Bills</span>
            <Badge className="bg-primary/20 text-primary">{bills.length}</Badge>
          </TabsTrigger>
          <TabsTrigger value="analytics" className="flex items-center space-x-2">
            <TrendingUp className="h-4 w-4" />
            <span>Analytics</span>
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
                  onClick={loadBillsData}
                >
                  Retry
                </Button>
              </div>
            </CardContent>
          </Card>
        )}

        <TabsContent value="recent" className="space-y-6">
          {/* Bills Table */}
          <Card className="bg-card border-primary/30 shadow-xl">
            <CardHeader className="pb-3">
              <div className="flex items-center justify-between">
                <CardTitle className="flex items-center space-x-2">
                  <Receipt className="h-5 w-5 text-primary" />
                  <span>Transaction History</span>
                </CardTitle>
                <div className="flex items-center space-x-4">
                  <div className="relative">
                    <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-muted-foreground" />
                    <Input
                      type="text"
                      placeholder="Search bills..."
                      value={searchTerm}
                      onChange={(e) => setSearchTerm(e.target.value)}
                      className="pl-10 w-64 bg-input-background"
                    />
                  </div>
                  <Button onClick={loadBillsData} variant="outline" size="sm">
                    Refresh
                  </Button>
                </div>
              </div>
            </CardHeader>
            <CardContent>
              {filteredBills.length === 0 ? (
                <div className="text-center py-8">
                  <Receipt className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
                  <h3 className="text-lg font-medium text-foreground mb-2">No Bills Found</h3>
                  <p className="text-muted-foreground">
                    {searchTerm ? 'No bills match your search criteria.' : 'No transactions have been processed yet.'}
                  </p>
                </div>
              ) : (
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>Bill Number</TableHead>
                      <TableHead>Customer</TableHead>
                      <TableHead>Date</TableHead>
                      <TableHead>Items</TableHead>
                      <TableHead>Total</TableHead>
                      <TableHead>Status</TableHead>
                      <TableHead>Actions</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {filteredBills.map((bill) => (
                      <TableRow key={bill.id}>
                        <TableCell className="font-medium">{bill.billNumber}</TableCell>
                        <TableCell>
                          <div className="flex flex-col">
                            <span className="font-medium">{bill.customerName}</span>
                            <span className="text-xs text-muted-foreground">ID: {bill.personId}</span>
                          </div>
                        </TableCell>
                        <TableCell className="text-muted-foreground">
                          {new Date(bill.date).toLocaleDateString()} {new Date(bill.date).toLocaleTimeString()}
                        </TableCell>
                        <TableCell>
                          <div className="flex flex-col">
                            <span className="font-medium">{bill.items.length} items</span>
                            {bill.items.slice(0, 2).map((item, idx) => (
                              <span key={idx} className="text-xs text-muted-foreground">
                                {item.name || item.item_name} x{item.quantity}
                              </span>
                            ))}
                            {bill.items.length > 2 && (
                              <span className="text-xs text-muted-foreground">
                                +{bill.items.length - 2} more...
                              </span>
                            )}
                          </div>
                        </TableCell>
                        <TableCell>
                          <span className="font-semibold text-success">
                            ${bill.totalAmount.toFixed(2)}
                          </span>
                        </TableCell>
                        <TableCell>
                          <Badge className={
                            bill.status === 'completed' 
                              ? 'bg-success/20 text-success border-success/30'
                              : bill.status === 'pending'
                              ? 'bg-warning/20 text-warning border-warning/30'
                              : 'bg-muted/20 text-muted-foreground border-muted/30'
                          }>
                            {bill.status}
                          </Badge>
                        </TableCell>
                        <TableCell>
                          <div className="flex items-center space-x-2">
                            <Button
                              variant="ghost"
                              size="sm"
                              onClick={() => handleViewBill(bill.id)}
                              className="h-8 w-8 p-0"
                            >
                              <Eye className="h-4 w-4" />
                            </Button>
                            <Button
                              variant="ghost"
                              size="sm"
                              onClick={() => handleDownloadBill(bill.id)}
                              className="h-8 w-8 p-0"
                            >
                              <Download className="h-4 w-4" />
                            </Button>
                          </div>
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              )}
            </CardContent>
          </Card>

          {/* Bill Details */}
          {selectedBill && (
            <Card className="bg-card border-primary/30 shadow-xl">
              <CardHeader>
                <CardTitle className="flex items-center justify-between">
                  <span>Bill Details - {selectedBill.bill_number || `BILL-${selectedBill.id}`}</span>
                  <Button 
                    variant="ghost" 
                    size="sm" 
                    onClick={() => setSelectedBill(null)}
                  >
                    ×
                  </Button>
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div className="space-y-4">
                    <div>
                      <h4 className="font-medium mb-2">Customer Information</h4>
                      <div className="space-y-1 text-sm">
                        <div><span className="text-muted-foreground">Name:</span> {selectedBill.customer_name || selectedBill.person_name}</div>
                        <div><span className="text-muted-foreground">Person ID:</span> {selectedBill.person_id}</div>
                        <div><span className="text-muted-foreground">Date:</span> {new Date(selectedBill.created_at || selectedBill.timestamp).toLocaleString()}</div>
                      </div>
                    </div>
                  </div>
                  
                  <div className="space-y-4">
                    <div>
                      <h4 className="font-medium mb-2">Bill Summary</h4>
                      <div className="space-y-1 text-sm">
                        <div><span className="text-muted-foreground">Total Items:</span> {selectedBill.items?.length || selectedBill.bill_items?.length || 0}</div>
                        <div><span className="text-muted-foreground">Total Amount:</span> ${selectedBill.total_amount?.toFixed(2) || '0.00'}</div>
                        <div><span className="text-muted-foreground">Payment:</span> {selectedBill.payment_method || 'Cash'}</div>
                      </div>
                    </div>
                  </div>
                </div>

                {(selectedBill.items || selectedBill.bill_items) && (
                  <div className="mt-6">
                    <h4 className="font-medium mb-3">Items</h4>
                    <div className="space-y-2">
                      {(selectedBill.items || selectedBill.bill_items).map((item, idx) => (
                        <div key={idx} className="flex justify-between items-center p-2 bg-muted/50 rounded">
                          <span>{item.name || item.item_name}</span>
                          <div className="flex items-center space-x-2">
                            <span className="text-sm text-muted-foreground">Qty: {item.quantity}</span>
                            <span className="font-medium">${((item.price || 0) * (item.quantity || 1)).toFixed(2)}</span>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </CardContent>
            </Card>
          )}
        </TabsContent>

        <TabsContent value="analytics" className="space-y-6">
          <Card className="bg-card border-primary/30 shadow-xl">
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <TrendingUp className="h-5 w-5 text-warning" />
                <span>Sales Analytics</span>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-center py-8">
                <TrendingUp className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
                <h3 className="text-lg font-medium text-foreground mb-2">Analytics Dashboard</h3>
                <p className="text-muted-foreground">
                  Detailed analytics and reporting features coming soon.
                </p>
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
};

export default BillsHistory;