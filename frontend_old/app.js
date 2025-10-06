class RetailAIApp {
    constructor() {
        this.baseURL = 'http://127.0.0.1:8001';
        this.currentSection = 'dashboard';
        this.currentZone = 'entrance';
        this.activityFeed = [];
        this.customers = [];
        this.bills = [];
        
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.checkSystemStatus();
        this.loadInitialData();
        this.startDataPolling();
    }

    setupEventListeners() {
        // Navigation
        document.querySelectorAll('.nav-item').forEach(item => {
            item.addEventListener('click', (e) => {
                e.preventDefault();
                const section = item.dataset.section;
                this.showSection(section);
            });
        });

        // Zone tabs
        document.querySelectorAll('.zone-tab').forEach(tab => {
            tab.addEventListener('click', () => {
                const zone = tab.dataset.zone;
                this.switchZone(zone);
            });
        });

        // Buttons
        document.getElementById('refreshBtn').addEventListener('click', () => {
            this.loadInitialData();
            this.addActivity('System refreshed', 'info');
        });

        document.getElementById('clearActivityBtn').addEventListener('click', () => {
            this.clearActivityFeed();
        });

        document.getElementById('registerCustomerBtn').addEventListener('click', () => {
            this.showCustomerRegistrationModal();
        });

        document.getElementById('addCustomerBtn').addEventListener('click', () => {
            this.showCustomerRegistrationModal();
        });

        document.getElementById('generateBillBtn').addEventListener('click', () => {
            this.generateBill();
        });

        document.getElementById('processPaymentBtn').addEventListener('click', () => {
            this.processPayment();
        });

        // Customer search
        document.getElementById('customerSearch').addEventListener('input', (e) => {
            this.filterCustomers(e.target.value);
        });

        // Customer registration modal
        document.getElementById('customerRegistrationForm').addEventListener('submit', (e) => {
            e.preventDefault();
            this.registerCustomer();
        });

        document.getElementById('cancelRegistrationBtn').addEventListener('click', () => {
            this.hideCustomerRegistrationModal();
        });

        document.querySelector('.modal-close').addEventListener('click', () => {
            this.hideCustomerRegistrationModal();
        });

        // Bill selection
        document.getElementById('billSelect').addEventListener('change', (e) => {
            this.updatePaymentSummary(e.target.value);
        });

        // Camera layout
        document.getElementById('cameraLayout').addEventListener('change', (e) => {
            this.changeCameraLayout(e.target.value);
        });

        // Analytics timeframe
        document.getElementById('analyticsTimeframe').addEventListener('change', (e) => {
            this.updateAnalytics(e.target.value);
        });
    }

    async checkSystemStatus() {
        try {
            const response = await fetch(`${this.baseURL}/health`);
            if (response.ok) {
                this.updateSystemStatus('online', 'System Online');
                this.addActivity('Connected to backend system', 'success');
            } else {
                throw new Error('System not responding');
            }
        } catch (error) {
            this.updateSystemStatus('offline', 'System Offline');
            this.addActivity('Failed to connect to backend system', 'error');
            console.error('System status check failed:', error);
        }
    }

    updateSystemStatus(status, text) {
        const statusDot = document.getElementById('systemStatus');
        const statusText = document.getElementById('systemStatusText');
        
        statusDot.className = `status-dot ${status}`;
        statusText.textContent = text;
    }

    async loadInitialData() {
        try {
            await Promise.all([
                this.loadCustomers(),
                this.loadStats(),
                this.loadBills(),
                this.startCameraFeeds()
            ]);
            this.addActivity('Data loaded successfully', 'info');
        } catch (error) {
            this.addActivity('Failed to load data', 'error');
            console.error('Data loading failed:', error);
        }
    }

    async loadCustomers() {
        try {
            const response = await fetch(`${this.baseURL}/customers`);
            if (response.ok) {
                this.customers = await response.json();
                this.updateCustomersTable();
                this.updateStats();
            }
        } catch (error) {
            console.error('Failed to load customers:', error);
        }
    }

    async loadStats() {
        try {
            // Load various statistics
            const [customersRes, salesRes, itemsRes] = await Promise.all([
                fetch(`${this.baseURL}/customers`),
                fetch(`${this.baseURL}/sales/today`),
                fetch(`${this.baseURL}/items/tracked`)
            ]);

            if (customersRes.ok) {
                const customers = await customersRes.json();
                document.getElementById('totalCustomers').textContent = customers.length;
            }

            if (salesRes.ok) {
                const sales = await salesRes.json();
                document.getElementById('totalSales').textContent = `$${sales.total || 0}`;
            }

            if (itemsRes.ok) {
                const items = await itemsRes.json();
                document.getElementById('totalItems').textContent = items.count || 0;
            }

            // Update camera status
            document.getElementById('activeCameras').textContent = '7/7';
        } catch (error) {
            console.error('Failed to load stats:', error);
            // Set default values
            document.getElementById('totalCustomers').textContent = '0';
            document.getElementById('totalSales').textContent = '$0';
            document.getElementById('totalItems').textContent = '0';
            document.getElementById('activeCameras').textContent = '0/7';
        }
    }

    async loadBills() {
        try {
            const response = await fetch(`${this.baseURL}/bills/current`);
            if (response.ok) {
                this.bills = await response.json();
                this.updateBillsDisplay();
                this.updateBillSelect();
            }
        } catch (error) {
            console.error('Failed to load bills:', error);
            this.bills = [];
        }
    }

    startCameraFeeds() {
        // Start camera feed polling
        this.pollCameraFeeds();
        setInterval(() => {
            this.pollCameraFeeds();
        }, 500); // Update every 500ms for smoother video
    }

    async pollCameraFeeds() {
        try {
            // Poll for camera frames based on current zone
            if (this.currentSection === 'cameras') {
                await this.updateZoneCameraFeeds();
            } else {
                // Update main camera feeds for dashboard
                await this.updateMainCameraFeeds();
            }
        } catch (error) {
            console.error('Camera feed polling failed:', error);
        }
    }

    async updateZoneCameraFeeds() {
        try {
            if (this.currentZone === 'entrance') {
                const response = await fetch(`${this.baseURL}/camera/entrance/frame`);
                if (response.ok) {
                    const blob = await response.blob();
                    const imageUrl = URL.createObjectURL(blob);
                    const img = document.getElementById('entranceCameraFeed');
                    if (img) {
                        img.src = imageUrl;
                    }
                }
            } else if (this.currentZone === 'shopping') {
                // Update all shopping cameras
                for (let i = 1; i <= 4; i++) {
                    const response = await fetch(`${this.baseURL}/camera/shopping/frame`);
                    if (response.ok) {
                        const blob = await response.blob();
                        const imageUrl = URL.createObjectURL(blob);
                        const cameras = document.querySelectorAll('#shoppingCameraGrid .camera-video img');
                        if (cameras[i-1]) {
                            cameras[i-1].src = imageUrl;
                        }
                    }
                }
            } else if (this.currentZone === 'billing') {
                // Update billing cameras
                const faceResponse = await fetch(`${this.baseURL}/camera/billing/frame`);
                if (faceResponse.ok) {
                    const blob = await faceResponse.blob();
                    const imageUrl = URL.createObjectURL(blob);
                    const faceImg = document.getElementById('billingFaceCameraFeed');
                    if (faceImg) {
                        faceImg.src = imageUrl;
                    }
                }
                
                const itemResponse = await fetch(`${this.baseURL}/camera/billing/frame`);
                if (itemResponse.ok) {
                    const blob = await itemResponse.blob();
                    const imageUrl = URL.createObjectURL(blob);
                    const itemImg = document.getElementById('billingItemCameraFeed');
                    if (itemImg) {
                        itemImg.src = imageUrl;
                    }
                }
            }
        } catch (error) {
            console.error('Zone camera feed update failed:', error);
        }
    }

    async updateMainCameraFeeds() {
        try {
            // Update main camera feeds for other sections
            const zones = ['entrance', 'shopping', 'billing'];
            
            for (const zone of zones) {
                const response = await fetch(`${this.baseURL}/camera/${zone}/frame`);
                if (response.ok) {
                    const blob = await response.blob();
                    const imageUrl = URL.createObjectURL(blob);
                    // Store for use in dashboard or other sections
                    this.latestFrames = this.latestFrames || {};
                    this.latestFrames[zone] = imageUrl;
                }
            }
        } catch (error) {
            console.error('Main camera feed update failed:', error);
        }
    }

    updateCameraFeed(zone, imageUrl) {
        if (zone === 'entrance') {
            const img = document.getElementById('entranceCameraFeed');
            if (img) {
                img.src = imageUrl;
            }
        } else if (zone === 'billing') {
            const faceImg = document.getElementById('billingFaceCameraFeed');
            const itemImg = document.getElementById('billingItemCameraFeed');
            if (faceImg && itemImg) {
                // Alternate between face and item camera feeds or use different endpoints
                faceImg.src = imageUrl;
                itemImg.src = imageUrl;
            }
        }
    }

    startDataPolling() {
        // Poll for real-time updates every 5 seconds
        setInterval(() => {
            this.loadStats();
            this.loadCustomers();
            this.loadBills();
        }, 5000);

        // Poll for activity updates more frequently
        setInterval(() => {
            this.checkForNewActivities();
        }, 2000);
    }

    async checkForNewActivities() {
        try {
            const response = await fetch(`${this.baseURL}/activity/recent`);
            if (response.ok) {
                const activities = await response.json();
                activities.forEach(activity => {
                    this.addActivity(activity.message, activity.type, false);
                });
            }
        } catch (error) {
            console.error('Failed to check for new activities:', error);
        }
    }

    showSection(section) {
        // Hide all sections
        document.querySelectorAll('.section').forEach(s => {
            s.classList.remove('active');
        });

        // Show selected section
        document.getElementById(section).classList.add('active');

        // Update navigation
        document.querySelectorAll('.nav-item').forEach(item => {
            item.classList.remove('active');
            if (item.dataset.section === section) {
                item.classList.add('active');
            }
        });

        this.currentSection = section;
    }

    switchZone(zone) {
        // Hide all zone contents
        document.querySelectorAll('.zone-content').forEach(content => {
            content.classList.remove('active');
        });

        // Show selected zone
        document.getElementById(`${zone}Zone`).classList.add('active');

        // Update zone tabs
        document.querySelectorAll('.zone-tab').forEach(tab => {
            tab.classList.remove('active');
            if (tab.dataset.zone === zone) {
                tab.classList.add('active');
            }
        });

        this.currentZone = zone;
        this.addActivity(`Switched to ${zone} zone`, 'info');
    }

    changeCameraLayout(layout) {
        const cameraGrid = document.getElementById('shoppingCameraGrid');
        cameraGrid.className = `camera-grid ${layout}`;
        this.addActivity(`Changed camera layout to ${layout}`, 'info');
    }

    addActivity(message, type = 'info', persist = true) {
        const activity = {
            message,
            type,
            timestamp: new Date()
        };

        if (persist) {
            this.activityFeed.unshift(activity);
            
            // Keep only last 50 activities
            if (this.activityFeed.length > 50) {
                this.activityFeed = this.activityFeed.slice(0, 50);
            }
        }

        this.updateActivityFeed();
    }

    updateActivityFeed() {
        const feedElement = document.getElementById('activityFeed');
        
        feedElement.innerHTML = this.activityFeed.map(activity => {
            const iconClass = {
                'info': 'fas fa-info-circle',
                'success': 'fas fa-check-circle',
                'error': 'fas fa-exclamation-triangle',
                'warning': 'fas fa-exclamation-circle'
            }[activity.type] || 'fas fa-info-circle';

            return `
                <div class="activity-item">
                    <div class="activity-icon">
                        <i class="${iconClass}"></i>
                    </div>
                    <div class="activity-content">
                        <div class="activity-text">${activity.message}</div>
                        <div class="activity-time">${this.formatTime(activity.timestamp)}</div>
                    </div>
                </div>
            `;
        }).join('');
    }

    clearActivityFeed() {
        this.activityFeed = [];
        this.updateActivityFeed();
    }

    formatTime(date) {
        const now = new Date();
        const diff = now - date;
        
        if (diff < 60000) {
            return 'Just now';
        } else if (diff < 3600000) {
            return `${Math.floor(diff / 60000)}m ago`;
        } else if (diff < 86400000) {
            return `${Math.floor(diff / 3600000)}h ago`;
        } else {
            return date.toLocaleDateString();
        }
    }

    showCustomerRegistrationModal() {
        document.getElementById('customerRegistrationModal').classList.add('active');
    }

    hideCustomerRegistrationModal() {
        document.getElementById('customerRegistrationModal').classList.remove('active');
        document.getElementById('customerRegistrationForm').reset();
    }

    async registerCustomer() {
        const name = document.getElementById('customerName').value.trim();
        const email = document.getElementById('customerEmail').value.trim();
        const phone = document.getElementById('customerPhone').value.trim();

        if (!name) {
            alert('Customer name is required');
            return;
        }

        try {
            const response = await fetch(`${this.baseURL}/customers`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    person_name: name,
                    email: email || null,
                    phone: phone || null
                })
            });

            if (response.ok) {
                const customer = await response.json();
                this.addActivity(`Customer ${name} registered successfully`, 'success');
                this.hideCustomerRegistrationModal();
                this.loadCustomers();
            } else {
                const error = await response.json();
                alert(`Registration failed: ${error.detail || 'Unknown error'}`);
            }
        } catch (error) {
            console.error('Customer registration failed:', error);
            alert('Registration failed. Please try again.');
        }
    }

    updateCustomersTable() {
        const tbody = document.querySelector('#customersTable tbody');
        
        if (this.customers.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" class="no-data">No customers found</td></tr>';
            return;
        }

        tbody.innerHTML = this.customers.map(customer => {
            const cartItems = customer.cart_items || 0;
            const totalAmount = customer.total_amount || 0;
            const status = customer.in_store ? 'In Store' : 'Exited';
            
            return `
                <tr>
                    <td>${customer.person_id}</td>
                    <td>${customer.person_name}</td>
                    <td>
                        <span class="status ${customer.in_store ? 'in-store' : 'exited'}">
                            ${status}
                        </span>
                    </td>
                    <td>${cartItems}</td>
                    <td>$${totalAmount.toFixed(2)}</td>
                    <td>
                        <button class="btn btn-secondary btn-sm" onclick="app.viewCustomerDetails(${customer.person_id})">
                            View
                        </button>
                    </td>
                </tr>
            `;
        }).join('');
    }

    filterCustomers(query) {
        const filteredCustomers = this.customers.filter(customer => 
            customer.person_name.toLowerCase().includes(query.toLowerCase())
        );
        
        const tbody = document.querySelector('#customersTable tbody');
        
        if (filteredCustomers.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" class="no-data">No customers found</td></tr>';
            return;
        }

        tbody.innerHTML = filteredCustomers.map(customer => {
            const cartItems = customer.cart_items || 0;
            const totalAmount = customer.total_amount || 0;
            const status = customer.in_store ? 'In Store' : 'Exited';
            
            return `
                <tr>
                    <td>${customer.person_id}</td>
                    <td>${customer.person_name}</td>
                    <td>
                        <span class="status ${customer.in_store ? 'in-store' : 'exited'}">
                            ${status}
                        </span>
                    </td>
                    <td>${cartItems}</td>
                    <td>$${totalAmount.toFixed(2)}</td>
                    <td>
                        <button class="btn btn-secondary btn-sm" onclick="app.viewCustomerDetails(${customer.person_id})">
                            View
                        </button>
                    </td>
                </tr>
            `;
        }).join('');
    }

    async viewCustomerDetails(customerId) {
        try {
            const response = await fetch(`${this.baseURL}/customers/${customerId}`);
            if (response.ok) {
                const customer = await response.json();
                // Show customer details modal or navigate to customer page
                alert(`Customer: ${customer.person_name}\nItems: ${customer.cart_items || 0}\nTotal: $${(customer.total_amount || 0).toFixed(2)}`);
            }
        } catch (error) {
            console.error('Failed to load customer details:', error);
            alert('Failed to load customer details');
        }
    }

    async generateBill() {
        try {
            const response = await fetch(`${this.baseURL}/bill/generate`, {
                method: 'POST'
            });
            
            if (response.ok) {
                const bill = await response.json();
                this.addActivity(`Bill generated for ${bill.person_name || 'customer'}`, 'success');
                this.loadBills();
            } else {
                const error = await response.json();
                alert(`Failed to generate bill: ${error.detail || 'Unknown error'}`);
            }
        } catch (error) {
            console.error('Bill generation failed:', error);
            alert('Failed to generate bill');
        }
    }

    updateBillsDisplay() {
        const billsList = document.getElementById('currentBillsList');
        
        if (this.bills.length === 0) {
            billsList.innerHTML = '<div class="no-data">No active bills</div>';
            return;
        }

        billsList.innerHTML = this.bills.map(bill => `
            <div class="bill-item">
                <div class="bill-header">
                    <strong>Bill #${bill.bill_id}</strong>
                    <span class="bill-amount">$${bill.total_amount.toFixed(2)}</span>
                </div>
                <div class="bill-details">
                    <div>Customer: ${bill.person_name || `Person ${bill.person_id}`}</div>
                    <div>Items: ${bill.items.length}</div>
                    <div>Status: ${bill.status}</div>
                </div>
            </div>
        `).join('');
    }

    updateBillSelect() {
        const billSelect = document.getElementById('billSelect');
        
        if (this.bills.length === 0) {
            billSelect.innerHTML = '<option value="">No bills available</option>';
            document.getElementById('processPaymentBtn').disabled = true;
            return;
        }

        billSelect.innerHTML = [
            '<option value="">Select a bill</option>',
            ...this.bills.map(bill => 
                `<option value="${bill.bill_id}">Bill #${bill.bill_id} - ${bill.person_name || `Person ${bill.person_id}`} ($${bill.total_amount.toFixed(2)})</option>`
            )
        ].join('');
    }

    updatePaymentSummary(billId) {
        if (!billId) {
            document.getElementById('subtotal').textContent = '$0.00';
            document.getElementById('tax').textContent = '$0.00';
            document.getElementById('total').textContent = '$0.00';
            document.getElementById('processPaymentBtn').disabled = true;
            return;
        }

        const bill = this.bills.find(b => b.bill_id == billId);
        if (bill) {
            const subtotal = bill.total_amount;
            const tax = subtotal * 0.08; // 8% tax
            const total = subtotal + tax;

            document.getElementById('subtotal').textContent = `$${subtotal.toFixed(2)}`;
            document.getElementById('tax').textContent = `$${tax.toFixed(2)}`;
            document.getElementById('total').textContent = `$${total.toFixed(2)}`;
            document.getElementById('processPaymentBtn').disabled = false;
        }
    }

    async processPayment() {
        const billId = document.getElementById('billSelect').value;
        
        if (!billId) {
            alert('Please select a bill to process');
            return;
        }

        try {
            const response = await fetch(`${this.baseURL}/bill/${billId}/pay`, {
                method: 'POST'
            });

            if (response.ok) {
                const result = await response.json();
                this.addActivity(`Payment processed for bill #${billId}`, 'success');
                
                // Reset form
                document.getElementById('billSelect').value = '';
                this.updatePaymentSummary('');
                
                // Reload bills
                this.loadBills();
            } else {
                const error = await response.json();
                alert(`Payment failed: ${error.detail || 'Unknown error'}`);
            }
        } catch (error) {
            console.error('Payment processing failed:', error);
            alert('Payment processing failed');
        }
    }

    updateAnalytics(timeframe) {
        this.addActivity(`Analytics updated for ${timeframe}`, 'info');
        // Here you would typically fetch and update analytics data
        // For now, we'll just show a placeholder
    }

    updateStats() {
        // Update customer count from loaded data
        document.getElementById('totalCustomers').textContent = this.customers.length;
        
        // Calculate total sales from bills
        const totalSales = this.bills.reduce((sum, bill) => sum + bill.total_amount, 0);
        document.getElementById('totalSales').textContent = `$${totalSales.toFixed(2)}`;
    }
}

// Initialize the app
const app = new RetailAIApp();

// Add some CSS for status indicators
const style = document.createElement('style');
style.textContent = `
    .status.in-store {
        background: #d1fae5;
        color: #065f46;
        padding: 0.25rem 0.75rem;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 500;
    }
    
    .status.exited {
        background: #fee2e2;
        color: #991b1b;
        padding: 0.25rem 0.75rem;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 500;
    }
    
    .bill-item {
        border: 1px solid var(--border-color);
        border-radius: var(--border-radius);
        padding: 1rem;
        margin-bottom: 1rem;
    }
    
    .bill-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 0.5rem;
    }
    
    .bill-amount {
        font-weight: 600;
        color: var(--success-color);
    }
    
    .bill-details {
        font-size: 0.875rem;
        color: var(--text-secondary);
    }
    
    .bill-details div {
        margin-bottom: 0.25rem;
    }
    
    .btn-sm {
        padding: 0.5rem 1rem;
        font-size: 0.75rem;
    }
`;
document.head.appendChild(style);