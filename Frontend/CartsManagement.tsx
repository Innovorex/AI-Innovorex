import React, { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { Badge } from './ui/badge';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from './ui/table';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './ui/tabs';
import { Input } from './ui/input';
import { Users, ShoppingCart, Search, Trash2, Eye, Clock } from 'lucide-react';

const CartsManagement = () => {
  const [searchTerm, setSearchTerm] = useState('');

  const cartsData = [
    {
      id: 1,
      customerName: 'John Doe',
      personId: 'P001',
      items: [
        { name: 'Apple', quantity: 3, price: 1.50 },
        { name: 'Bread', quantity: 1, price: 2.99 },
        { name: 'Milk', quantity: 2, price: 3.49 },
      ],
      total: 11.47,
      lastUpdated: '14:35:22',
      status: 'active'
    },
    {
      id: 2,
      customerName: 'Sarah Johnson',
      personId: 'P002',
      items: [
        { name: 'Banana', quantity: 6, price: 0.99 },
        { name: 'Yogurt', quantity: 4, price: 4.99 },
        { name: 'Cereal', quantity: 1, price: 5.49 },
        { name: 'Orange Juice', quantity: 1, price: 3.99 },
      ],
      total: 30.41,
      lastUpdated: '14:33:15',
      status: 'active'
    },
    {
      id: 3,
      customerName: 'Mike Chen',
      personId: 'P003',
      items: [
        { name: 'Chicken Breast', quantity: 2, price: 8.99 },
        { name: 'Rice', quantity: 1, price: 4.49 },
      ],
      total: 22.47,
      lastUpdated: '14:32:08',
      status: 'checkout'
    },
    {
      id: 4,
      customerName: 'Lisa Wilson',
      personId: 'P004',
      items: [
        { name: 'Cheese', quantity: 2, price: 4.99 },
        { name: 'Crackers', quantity: 1, price: 3.49 },
      ],
      total: 13.47,
      lastUpdated: '14:30:42',
      status: 'active'
    },
    {
      id: 5,
      customerName: 'David Brown',
      personId: 'P005',
      items: [],
      total: 0.00,
      lastUpdated: '14:28:15',
      status: 'empty'
    },
  ];

  const customersData = [
    {
      id: 'P001',
      name: 'John Doe',
      lastSeen: '14:35:22',
      zone: 'Shopping',
      registeredAt: '2024-01-15 09:30:00',
      totalVisits: 12,
      status: 'active'
    },
    {
      id: 'P002',
      name: 'Sarah Johnson',
      lastSeen: '14:33:15',
      zone: 'Shopping',
      registeredAt: '2024-01-10 14:20:00',
      totalVisits: 8,
      status: 'active'
    },
    {
      id: 'P003',
      name: 'Mike Chen',
      lastSeen: '14:32:08',
      zone: 'Billing',
      registeredAt: '2024-01-20 11:45:00',
      totalVisits: 5,
      status: 'checkout'
    },
    {
      id: 'P004',
      name: 'Lisa Wilson',
      lastSeen: '14:30:42',
      zone: 'Shopping',
      registeredAt: '2024-01-12 16:10:00',
      totalVisits: 15,
      status: 'active'
    },
    {
      id: 'P005',
      name: 'David Brown',
      lastSeen: '14:28:15',
      zone: 'Entrance',
      registeredAt: '2024-01-18 13:25:00',
      totalVisits: 3,
      status: 'browsing'
    },
  ];

  const handleClearCart = (cartId, customerName) => {
    if (confirm(`Are you sure you want to clear the cart for ${customerName}?`)) {
      alert(`Cart cleared for ${customerName}`);
    }
  };

  const filteredCarts = cartsData.filter(cart =>
    cart.customerName.toLowerCase().includes(searchTerm.toLowerCase()) ||
    cart.personId.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const filteredCustomers = customersData.filter(customer =>
    customer.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    customer.id.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const getStatusColor = (status) => {
    switch (status) {
      case 'active':
        return 'bg-green-100 text-green-800';
      case 'checkout':
        return 'bg-blue-100 text-blue-800';
      case 'empty':
        return 'bg-gray-100 text-gray-800';
      case 'browsing':
        return 'bg-yellow-100 text-yellow-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  return (
    <div className="space-y-6">
      <div className="text-center">
        <h2 className="text-2xl font-semibold text-gray-900">Carts & Customers Management</h2>
        <p className="text-gray-600 mt-2">Monitor and manage all active shopping sessions and customer data</p>
      </div>

      {/* Search Bar */}
      <Card className="rounded-xl shadow-sm">
        <CardContent className="p-4">
          <div className="relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
            <Input
              placeholder="Search by customer name or ID..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="pl-10 rounded-lg"
            />
          </div>
        </CardContent>
      </Card>

      <Tabs defaultValue="carts" className="space-y-6">
        <TabsList className="grid w-full grid-cols-2">
          <TabsTrigger value="carts" className="flex items-center space-x-2">
            <ShoppingCart className="h-4 w-4" />
            <span>Active Carts</span>
          </TabsTrigger>
          <TabsTrigger value="customers" className="flex items-center space-x-2">
            <Users className="h-4 w-4" />
            <span>All Customers</span>
          </TabsTrigger>
        </TabsList>

        <TabsContent value="carts">
          <Card className="rounded-xl shadow-sm">
            <CardHeader>
              <CardTitle className="flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <ShoppingCart className="h-5 w-5 text-blue-600" />
                  <span>Shopping Carts</span>
                </div>
                <Badge className="bg-blue-100 text-blue-800">
                  {filteredCarts.length} Total
                </Badge>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="overflow-x-auto">
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>Customer</TableHead>
                      <TableHead>Person ID</TableHead>
                      <TableHead>Items</TableHead>
                      <TableHead>Total Value</TableHead>
                      <TableHead>Last Updated</TableHead>
                      <TableHead>Status</TableHead>
                      <TableHead>Actions</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {filteredCarts.map((cart) => (
                      <TableRow key={cart.id}>
                        <TableCell className="font-medium">{cart.customerName}</TableCell>
                        <TableCell>{cart.personId}</TableCell>
                        <TableCell>
                          <div className="space-y-1">
                            {cart.items.length === 0 ? (
                              <span className="text-gray-500 text-sm">Empty cart</span>
                            ) : (
                              cart.items.map((item, index) => (
                                <div key={index} className="text-sm">
                                  {item.name} x{item.quantity}
                                </div>
                              ))
                            )}
                          </div>
                        </TableCell>
                        <TableCell className="font-medium text-green-600">
                          ${cart.total.toFixed(2)}
                        </TableCell>
                        <TableCell>
                          <div className="flex items-center space-x-1 text-sm text-gray-600">
                            <Clock className="h-3 w-3" />
                            <span>{cart.lastUpdated}</span>
                          </div>
                        </TableCell>
                        <TableCell>
                          <Badge className={getStatusColor(cart.status)}>
                            {cart.status}
                          </Badge>
                        </TableCell>
                        <TableCell>
                          <div className="flex items-center space-x-2">
                            <Button size="sm" variant="outline">
                              <Eye className="h-3 w-3" />
                            </Button>
                            <Button 
                              size="sm" 
                              variant="outline"
                              onClick={() => handleClearCart(cart.id, cart.customerName)}
                              className="text-red-600 hover:text-red-700"
                            >
                              <Trash2 className="h-3 w-3" />
                            </Button>
                          </div>
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="customers">
          <Card className="rounded-xl shadow-sm">
            <CardHeader>
              <CardTitle className="flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <Users className="h-5 w-5 text-green-600" />
                  <span>Registered Customers</span>
                </div>
                <Badge className="bg-green-100 text-green-800">
                  {filteredCustomers.length} Total
                </Badge>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="overflow-x-auto">
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>Person ID</TableHead>
                      <TableHead>Name</TableHead>
                      <TableHead>Current Zone</TableHead>
                      <TableHead>Last Seen</TableHead>
                      <TableHead>Registered</TableHead>
                      <TableHead>Total Visits</TableHead>
                      <TableHead>Status</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {filteredCustomers.map((customer) => (
                      <TableRow key={customer.id}>
                        <TableCell className="font-mono text-sm">{customer.id}</TableCell>
                        <TableCell className="font-medium">{customer.name}</TableCell>
                        <TableCell>
                          <Badge className="bg-blue-100 text-blue-800">
                            {customer.zone}
                          </Badge>
                        </TableCell>
                        <TableCell>
                          <div className="flex items-center space-x-1 text-sm text-gray-600">
                            <Clock className="h-3 w-3" />
                            <span>{customer.lastSeen}</span>
                          </div>
                        </TableCell>
                        <TableCell className="text-sm text-gray-600">
                          {customer.registeredAt}
                        </TableCell>
                        <TableCell className="text-center">
                          <Badge variant="secondary">
                            {customer.totalVisits}
                          </Badge>
                        </TableCell>
                        <TableCell>
                          <Badge className={getStatusColor(customer.status)}>
                            {customer.status}
                          </Badge>
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>

      {/* Summary Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card className="rounded-xl shadow-sm">
          <CardContent className="p-4 text-center">
            <div className="text-2xl font-semibold text-blue-600">
              {cartsData.filter(cart => cart.status === 'active').length}
            </div>
            <div className="text-sm text-gray-600">Active Carts</div>
          </CardContent>
        </Card>
        <Card className="rounded-xl shadow-sm">
          <CardContent className="p-4 text-center">
            <div className="text-2xl font-semibold text-green-600">
              ${cartsData.reduce((sum, cart) => sum + cart.total, 0).toFixed(2)}
            </div>
            <div className="text-sm text-gray-600">Total Cart Value</div>
          </CardContent>
        </Card>
        <Card className="rounded-xl shadow-sm">
          <CardContent className="p-4 text-center">
            <div className="text-2xl font-semibold text-purple-600">
              {customersData.filter(customer => customer.status === 'active').length}
            </div>
            <div className="text-sm text-gray-600">Active Customers</div>
          </CardContent>
        </Card>
        <Card className="rounded-xl shadow-sm">
          <CardContent className="p-4 text-center">
            <div className="text-2xl font-semibold text-orange-600">
              {cartsData.reduce((sum, cart) => sum + cart.items.length, 0)}
            </div>
            <div className="text-sm text-gray-600">Total Items</div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
};

export default CartsManagement;