import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { Badge } from './ui/badge';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from './ui/table';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './ui/tabs';
import { Input } from './ui/input';
import { Users, ShoppingCart, Search, Trash2, Eye, Clock, AlertCircle } from 'lucide-react';
import retailAPI from '../api/retailApi';

const CartsManagement = () => {
  const [searchTerm, setSearchTerm] = useState('');
  const [cartsData, setCartsData] = useState([]);
  const [customersData, setCustomersData] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [selectedCart, setSelectedCart] = useState(null);

  // Load carts and customers data
  useEffect(() => {
    loadData();
    
    // Set up polling for real-time updates
    const interval = setInterval(loadData, 5000);
    return () => clearInterval(interval);
  }, []);

  const loadData = async () => {
    try {
      setLoading(true);
      const [carts, customers] = await Promise.all([
        retailAPI.getCarts(),
        retailAPI.getCustomers()
      ]);

      // Transform carts data to show only item counts
      const transformedCarts = carts.map((cart, index) => ({
        id: cart.person_id || index + 1,
        customerName: cart.person_name || `Customer ${cart.person_id}`,
        personId: cart.person_id,
        items: [], // Don't show specific items
        total: 0, // Don't calculate totals since we don't track specific items
        lastUpdated: new Date().toLocaleTimeString(),
        status: 'active',
        itemCount: cart.items?.total_items || 0 // Only show total item count
      }));

      setCartsData(transformedCarts);
      setCustomersData(customers);
      setError(null);
    } catch (err) {
      console.error('Failed to load data:', err);
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleClearCart = async (personId) => {
    try {
      await retailAPI.clearCart(personId);
      await loadData(); // Refresh data
    } catch (err) {
      console.error('Failed to clear cart:', err);
      setError(err.message);
    }
  };

  const handleViewCart = async (personId) => {
    try {
      const cartDetails = await retailAPI.getCart(personId);
      setSelectedCart(cartDetails);
    } catch (err) {
      console.error('Failed to get cart details:', err);
      setError(err.message);
    }
  };

  const filteredCarts = cartsData.filter(cart =>
    cart.customerName.toLowerCase().includes(searchTerm.toLowerCase()) ||
    cart.personId.toString().includes(searchTerm)
  );

  if (loading && cartsData.length === 0) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="flex items-center space-x-2">
          <div className="w-6 h-6 border-2 border-primary border-t-transparent rounded-full animate-spin"></div>
          <span>Loading cart data...</span>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <Tabs defaultValue="carts" className="space-y-6">
        <TabsList className="grid grid-cols-2 bg-muted/30 border border-primary/20">
          <TabsTrigger value="carts" className="flex items-center space-x-2">
            <ShoppingCart className="h-4 w-4" />
            <span>Active Carts</span>
            <Badge className="bg-primary/20 text-primary">{cartsData.length}</Badge>
          </TabsTrigger>
          <TabsTrigger value="customers" className="flex items-center space-x-2">
            <Users className="h-4 w-4" />
            <span>All Customers</span>
            <Badge className="bg-secondary/20 text-secondary-foreground">{customersData.length}</Badge>
          </TabsTrigger>
        </TabsList>

        {/* Error Display */}
        {error && (
          <Card className="bg-destructive/10 border-destructive/30">
            <CardContent className="py-3">
              <div className="flex items-center space-x-2 text-destructive">
                <AlertCircle className="h-4 w-4" />
                <span className="text-sm">{error}</span>
                <Button 
                  variant="outline" 
                  size="sm" 
                  onClick={loadData}
                  className="ml-auto"
                >
                  Retry
                </Button>
              </div>
            </CardContent>
          </Card>
        )}

        <TabsContent value="carts" className="space-y-6">
          {/* Search and Actions */}
          <Card className="bg-card border-primary/30 shadow-xl">
            <CardHeader className="pb-3">
              <div className="flex items-center justify-between">
                <CardTitle className="flex items-center space-x-2">
                  <ShoppingCart className="h-5 w-5 text-primary" />
                  <span>Active Shopping Carts</span>
                </CardTitle>
                <div className="flex items-center space-x-4">
                  <div className="relative">
                    <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-muted-foreground" />
                    <Input
                      type="text"
                      placeholder="Search customers or IDs..."
                      value={searchTerm}
                      onChange={(e) => setSearchTerm(e.target.value)}
                      className="pl-10 w-64 bg-input-background"
                    />
                  </div>
                  <Button onClick={loadData} variant="outline" size="sm">
                    <Clock className="h-4 w-4 mr-1" />
                    Refresh
                  </Button>
                </div>
              </div>
            </CardHeader>
            <CardContent>
              {filteredCarts.length === 0 ? (
                <div className="text-center py-8">
                  <ShoppingCart className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
                  <h3 className="text-lg font-medium text-foreground mb-2">No Active Carts</h3>
                  <p className="text-muted-foreground">
                    {searchTerm ? 'No carts match your search criteria.' : 'Customers haven\'t started shopping yet.'}
                  </p>
                </div>
              ) : (
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>Customer</TableHead>
                      <TableHead>Person ID</TableHead>
                      <TableHead>Items</TableHead>
                      <TableHead>Total Amount</TableHead>
                      <TableHead>Last Updated</TableHead>
                      <TableHead>Status</TableHead>
                      <TableHead>Actions</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {filteredCarts.map((cart) => (
                      <TableRow key={cart.id}>
                        <TableCell className="font-medium">{cart.customerName}</TableCell>
                        <TableCell>
                          <Badge variant="outline">{cart.personId}</Badge>
                        </TableCell>
                        <TableCell>
                          <div className="flex flex-col">
                            <span className="font-medium">{cart.itemCount} items</span>
                            <span className="text-xs text-muted-foreground">
                              Total items in cart (specific items not tracked)
                            </span>
                          </div>
                        </TableCell>
                        <TableCell>
                          <span className="text-muted-foreground">
                            N/A (items not priced)
                          </span>
                        </TableCell>
                        <TableCell className="text-muted-foreground">
                          {cart.lastUpdated}
                        </TableCell>
                        <TableCell>
                          <Badge className={
                            cart.status === 'active' 
                              ? 'bg-success/20 text-success border-success/30'
                              : 'bg-muted/20 text-muted-foreground border-muted/30'
                          }>
                            {cart.status}
                          </Badge>
                        </TableCell>
                        <TableCell>
                          <div className="flex items-center space-x-2">
                            <Button
                              variant="ghost"
                              size="sm"
                              onClick={() => handleViewCart(cart.personId)}
                              className="h-8 w-8 p-0"
                            >
                              <Eye className="h-4 w-4" />
                            </Button>
                            <Button
                              variant="ghost"
                              size="sm"
                              onClick={() => handleClearCart(cart.personId)}
                              className="h-8 w-8 p-0 text-destructive hover:text-destructive"
                            >
                              <Trash2 className="h-4 w-4" />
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

          {/* Cart Details Modal/Panel */}
          {selectedCart && (
            <Card className="bg-card border-primary/30 shadow-xl">
              <CardHeader>
                <CardTitle className="flex items-center justify-between">
                  <span>Cart Details - {selectedCart.person_name || `Person ${selectedCart.person_id}`}</span>
                  <Button 
                    variant="ghost" 
                    size="sm" 
                    onClick={() => setSelectedCart(null)}
                  >
                    ×
                  </Button>
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <span className="text-sm text-muted-foreground">Person ID:</span>
                      <p className="font-medium">{selectedCart.person_id}</p>
                    </div>
                    <div>
                      <span className="text-sm text-muted-foreground">Total Items:</span>
                      <p className="font-medium">{selectedCart.cart_items?.length || 0}</p>
                    </div>
                  </div>
                  
                  <div className="mt-4">
                    <h4 className="font-medium mb-2">Cart Summary:</h4>
                    <div className="p-4 bg-muted/50 rounded-lg text-center">
                      <div className="text-2xl font-bold text-primary">{selectedCart.itemCount || 0}</div>
                      <div className="text-sm text-muted-foreground">Total Items</div>
                      <div className="text-xs text-muted-foreground mt-2">
                        Only item quantity is tracked, not specific item details
                      </div>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          )}
        </TabsContent>

        <TabsContent value="customers" className="space-y-6">
          <Card className="bg-card border-primary/30 shadow-xl">
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <Users className="h-5 w-5 text-secondary" />
                <span>All Registered Customers</span>
              </CardTitle>
            </CardHeader>
            <CardContent>
              {customersData.length === 0 ? (
                <div className="text-center py-8">
                  <Users className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
                  <h3 className="text-lg font-medium text-foreground mb-2">No Customers</h3>
                  <p className="text-muted-foreground">No customers have been registered yet.</p>
                </div>
              ) : (
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>Person ID</TableHead>
                      <TableHead>Name</TableHead>
                      <TableHead>Last Seen</TableHead>
                      <TableHead>Status</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {customersData.map((customer) => (
                      <TableRow key={customer.person_id}>
                        <TableCell>
                          <Badge variant="outline">{customer.person_id}</Badge>
                        </TableCell>
                        <TableCell className="font-medium">{customer.person_name}</TableCell>
                        <TableCell className="text-muted-foreground">
                          {customer.last_seen ? new Date(customer.last_seen).toLocaleString() : 'Never'}
                        </TableCell>
                        <TableCell>
                          <Badge className="bg-primary/20 text-primary border-primary/30">
                            Registered
                          </Badge>
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              )}
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
};

export default CartsManagement;