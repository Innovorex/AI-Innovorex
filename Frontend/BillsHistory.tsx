import React, { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { Badge } from './ui/badge';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from './ui/table';
import { Input } from './ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './ui/select';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from './ui/dialog';
import { Receipt, Search, Filter, Download, Eye, Calendar, CreditCard } from 'lucide-react';

const BillsHistory = () => {
  const [searchTerm, setSearchTerm] = useState('');
  const [statusFilter, setStatusFilter] = useState('all');
  const [selectedBill, setSelectedBill] = useState(null);

  const billsData = [
    {
      id: 'INV-2024-001234',
      customerName: 'John Doe',
      personId: 'P001',
      date: '2024-01-16',
      time: '14:35:22',
      items: [
        { name: 'Apple', quantity: 3, price: 1.50, total: 4.50 },
        { name: 'Bread', quantity: 1, price: 2.99, total: 2.99 },
        { name: 'Milk', quantity: 2, price: 3.49, total: 6.98 },
      ],
      subtotal: 14.47,
      tax: 1.16,
      total: 15.63,
      paymentMethod: 'Credit Card',
      status: 'paid'
    },
    {
      id: 'INV-2024-001233',
      customerName: 'Sarah Johnson',
      personId: 'P002',
      date: '2024-01-16',
      time: '14:28:15',
      items: [
        { name: 'Banana', quantity: 6, price: 0.99, total: 5.94 },
        { name: 'Yogurt', quantity: 4, price: 4.99, total: 19.96 },
        { name: 'Cereal', quantity: 1, price: 5.49, total: 5.49 },
      ],
      subtotal: 31.39,
      tax: 2.51,
      total: 33.90,
      paymentMethod: 'Debit Card',
      status: 'paid'
    },
    {
      id: 'INV-2024-001232',
      customerName: 'Mike Chen',
      personId: 'P003',
      date: '2024-01-16',
      time: '14:22:08',
      items: [
        { name: 'Chicken Breast', quantity: 2, price: 8.99, total: 17.98 },
        { name: 'Rice', quantity: 1, price: 4.49, total: 4.49 },
      ],
      subtotal: 22.47,
      tax: 1.80,
      total: 24.27,
      paymentMethod: 'Cash',
      status: 'paid'
    },
    {
      id: 'INV-2024-001231',
      customerName: 'Lisa Wilson',
      personId: 'P004',
      date: '2024-01-16',
      time: '14:15:42',
      items: [
        { name: 'Cheese', quantity: 2, price: 4.99, total: 9.98 },
        { name: 'Crackers', quantity: 1, price: 3.49, total: 3.49 },
      ],
      subtotal: 13.47,
      tax: 1.08,
      total: 14.55,
      paymentMethod: 'Credit Card',
      status: 'paid'
    },
    {
      id: 'INV-2024-001230',
      customerName: 'David Brown',
      personId: 'P005',
      date: '2024-01-16',
      time: '14:08:20',
      items: [
        { name: 'Orange Juice', quantity: 2, price: 3.99, total: 7.98 },
        { name: 'Eggs', quantity: 1, price: 4.99, total: 4.99 },
      ],
      subtotal: 12.97,
      tax: 1.04,
      total: 14.01,
      paymentMethod: 'Mobile Pay',
      status: 'pending'
    },
  ];

  const filteredBills = billsData.filter(bill => {
    const matchesSearch = bill.customerName.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         bill.id.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         bill.personId.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesStatus = statusFilter === 'all' || bill.status === statusFilter;
    return matchesSearch && matchesStatus;
  });

  const getStatusColor = (status) => {
    switch (status) {
      case 'paid':
        return 'bg-green-100 text-green-800';
      case 'pending':
        return 'bg-yellow-100 text-yellow-800';
      case 'failed':
        return 'bg-red-100 text-red-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  const totalRevenue = billsData.filter(bill => bill.status === 'paid').reduce((sum, bill) => sum + bill.total, 0);
  const totalTransactions = billsData.length;
  const averageTransaction = totalRevenue / billsData.filter(bill => bill.status === 'paid').length;

  const BillDetailDialog = ({ bill }) => (
    <DialogContent className="max-w-2xl">
      <DialogHeader>
        <DialogTitle className="flex items-center space-x-2">
          <Receipt className="h-5 w-5 text-blue-600" />
          <span>Bill Details - {bill.id}</span>
        </DialogTitle>
      </DialogHeader>
      <div className="space-y-6">
        {/* Bill Header */}
        <div className="grid grid-cols-2 gap-4 p-4 bg-gray-50 rounded-lg">
          <div>
            <p className="text-sm text-gray-600">Customer</p>
            <p className="font-medium">{bill.customerName}</p>
          </div>
          <div>
            <p className="text-sm text-gray-600">Person ID</p>
            <p className="font-mono text-sm">{bill.personId}</p>
          </div>
          <div>
            <p className="text-sm text-gray-600">Date & Time</p>
            <p className="font-medium">{bill.date} at {bill.time}</p>
          </div>
          <div>
            <p className="text-sm text-gray-600">Payment Method</p>
            <p className="font-medium">{bill.paymentMethod}</p>
          </div>
        </div>

        {/* Items List */}
        <div>
          <h4 className="font-medium text-gray-900 mb-3">Items Purchased</h4>
          <div className="border rounded-lg overflow-hidden">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Item</TableHead>
                  <TableHead>Quantity</TableHead>
                  <TableHead>Unit Price</TableHead>
                  <TableHead>Total</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {bill.items.map((item, index) => (
                  <TableRow key={index}>
                    <TableCell>{item.name}</TableCell>
                    <TableCell>{item.quantity}</TableCell>
                    <TableCell>${item.price.toFixed(2)}</TableCell>
                    <TableCell>${item.total.toFixed(2)}</TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </div>
        </div>

        {/* Bill Summary */}
        <div className="border-t pt-4">
          <div className="space-y-2">
            <div className="flex justify-between">
              <span>Subtotal:</span>
              <span>${bill.subtotal.toFixed(2)}</span>
            </div>
            <div className="flex justify-between">
              <span>Tax (8%):</span>
              <span>${bill.tax.toFixed(2)}</span>
            </div>
            <div className="flex justify-between font-semibold text-lg border-t pt-2">
              <span>Total:</span>
              <span className="text-green-600">${bill.total.toFixed(2)}</span>
            </div>
          </div>
          
          <div className="flex justify-between items-center mt-4">
            <Badge className={getStatusColor(bill.status)}>
              {bill.status.charAt(0).toUpperCase() + bill.status.slice(1)}
            </Badge>
            <Button onClick={() => alert('Invoice downloaded')}>
              <Download className="h-4 w-4 mr-2" />
              Download PDF
            </Button>
          </div>
        </div>
      </div>
    </DialogContent>
  );

  return (
    <div className="space-y-6">
      <div className="text-center">
        <h2 className="text-2xl font-semibold text-gray-900">Bills & Transaction History</h2>
        <p className="text-gray-600 mt-2">Complete transaction records and invoice management</p>
      </div>

      {/* Revenue Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <Card className="rounded-xl shadow-sm">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Total Revenue</p>
                <p className="text-3xl font-semibold text-green-600">${totalRevenue.toFixed(2)}</p>
              </div>
              <div className="p-3 rounded-lg bg-green-100">
                <CreditCard className="h-6 w-6 text-green-600" />
              </div>
            </div>
          </CardContent>
        </Card>

        <Card className="rounded-xl shadow-sm">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Total Transactions</p>
                <p className="text-3xl font-semibold text-blue-600">{totalTransactions}</p>
              </div>
              <div className="p-3 rounded-lg bg-blue-100">
                <Receipt className="h-6 w-6 text-blue-600" />
              </div>
            </div>
          </CardContent>
        </Card>

        <Card className="rounded-xl shadow-sm">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Average Transaction</p>
                <p className="text-3xl font-semibold text-purple-600">${averageTransaction.toFixed(2)}</p>
              </div>
              <div className="p-3 rounded-lg bg-purple-100">
                <Calendar className="h-6 w-6 text-purple-600" />
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Filters */}
      <Card className="rounded-xl shadow-sm">
        <CardContent className="p-4">
          <div className="flex flex-col sm:flex-row gap-4">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
              <Input
                placeholder="Search by customer name, bill ID, or person ID..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="pl-10 rounded-lg"
              />
            </div>
            <Select value={statusFilter} onValueChange={setStatusFilter}>
              <SelectTrigger className="w-full sm:w-48">
                <div className="flex items-center space-x-2">
                  <Filter className="h-4 w-4" />
                  <SelectValue placeholder="Filter by status" />
                </div>
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All Status</SelectItem>
                <SelectItem value="paid">Paid</SelectItem>
                <SelectItem value="pending">Pending</SelectItem>
                <SelectItem value="failed">Failed</SelectItem>
              </SelectContent>
            </Select>
          </div>
        </CardContent>
      </Card>

      {/* Bills Table */}
      <Card className="rounded-xl shadow-sm">
        <CardHeader>
          <CardTitle className="flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <Receipt className="h-5 w-5 text-blue-600" />
              <span>Transaction History</span>
            </div>
            <Badge className="bg-blue-100 text-blue-800">
              {filteredBills.length} Bills
            </Badge>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Bill ID</TableHead>
                  <TableHead>Customer</TableHead>
                  <TableHead>Date & Time</TableHead>
                  <TableHead>Items</TableHead>
                  <TableHead>Total Amount</TableHead>
                  <TableHead>Payment Method</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Actions</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {filteredBills.map((bill) => (
                  <TableRow key={bill.id}>
                    <TableCell className="font-mono text-sm">{bill.id}</TableCell>
                    <TableCell>
                      <div>
                        <div className="font-medium">{bill.customerName}</div>
                        <div className="text-sm text-gray-500">{bill.personId}</div>
                      </div>
                    </TableCell>
                    <TableCell>
                      <div>
                        <div className="font-medium">{bill.date}</div>
                        <div className="text-sm text-gray-500">{bill.time}</div>
                      </div>
                    </TableCell>
                    <TableCell>
                      <Badge variant="secondary">
                        {bill.items.length} items
                      </Badge>
                    </TableCell>
                    <TableCell className="font-semibold text-green-600">
                      ${bill.total.toFixed(2)}
                    </TableCell>
                    <TableCell>{bill.paymentMethod}</TableCell>
                    <TableCell>
                      <Badge className={getStatusColor(bill.status)}>
                        {bill.status.charAt(0).toUpperCase() + bill.status.slice(1)}
                      </Badge>
                    </TableCell>
                    <TableCell>
                      <Dialog>
                        <DialogTrigger asChild>
                          <Button 
                            size="sm" 
                            variant="outline"
                            onClick={() => setSelectedBill(bill)}
                          >
                            <Eye className="h-3 w-3 mr-1" />
                            View
                          </Button>
                        </DialogTrigger>
                        {selectedBill && <BillDetailDialog bill={selectedBill} />}
                      </Dialog>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </div>

          {filteredBills.length === 0 && (
            <div className="text-center py-8">
              <Receipt className="h-12 w-12 text-gray-400 mx-auto mb-4" />
              <p className="text-gray-500">No bills found matching your criteria</p>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
};

export default BillsHistory;