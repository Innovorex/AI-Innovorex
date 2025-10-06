// API client for retail AI system
class RetailAPI {
  constructor(baseURL = 'http://127.0.0.1:8001') {
    this.baseURL = baseURL;
  }

  async makeRequest(endpoint, options = {}) {
    try {
      const response = await fetch(`${this.baseURL}${endpoint}`, {
        headers: {
          'Content-Type': 'application/json',
          ...options.headers,
        },
        ...options,
      });

      if (!response.ok) {
        throw new Error(`API Error: ${response.status} ${response.statusText}`);
      }

      return await response.json();
    } catch (error) {
      console.error('API Request failed:', error);
      throw error;
    }
  }

  // Health and System
  async checkHealth() {
    return this.makeRequest('/health');
  }

  async getSystemStatus() {
    return this.makeRequest('/debug/detection_status');
  }

  async getModelStatus() {
    return this.makeRequest('/debug/model_status');
  }

  // Face Recognition / Entrance Zone
  async registerFace(formData) {
    return this.makeRequest('/register_face', {
      method: 'POST',
      body: formData,
      headers: {}, // Remove Content-Type to let browser set it for FormData
    });
  }

  async recognizeFace(imageData) {
    return this.makeRequest('/billing/face_recognition', {
      method: 'POST',
      body: JSON.stringify({ image_data: imageData }),
    });
  }

  // Customer Management
  async getCustomers() {
    return this.makeRequest('/customers');
  }

  async getCustomer(customerId) {
    return this.makeRequest(`/customers/${customerId}`);
  }

  async createCustomer(customerData) {
    return this.makeRequest('/customers', {
      method: 'POST',
      body: JSON.stringify(customerData),
    });
  }

  // Cart Management
  async getCarts() {
    return this.makeRequest('/carts');
  }

  async getCart(personId) {
    return this.makeRequest(`/cart/${personId}`);
  }

  async clearCart(personId) {
    return this.makeRequest(`/cart/${personId}`, {
      method: 'DELETE',
    });
  }

  // Item Events / Shopping Zone
  async sendItemEvent(eventData) {
    return this.makeRequest('/event/item', {
      method: 'POST',
      body: JSON.stringify(eventData),
    });
  }

  async manualItemEvent(eventData) {
    return this.makeRequest('/manual_item_event', {
      method: 'POST',
      body: JSON.stringify(eventData),
    });
  }

  // Billing Zone
  async getBillingStatus() {
    return this.makeRequest('/billing/status');
  }

  async scanItem(imageData) {
    return this.makeRequest('/billing/item_scan', {
      method: 'POST',
      body: JSON.stringify({ image_data: imageData }),
    });
  }

  async confirmItem(itemData) {
    return this.makeRequest('/billing/confirm_item', {
      method: 'POST',
      body: JSON.stringify(itemData),
    });
  }

  async startBillingSession(customerData) {
    return this.makeRequest('/shopping/session/start', {
      method: 'POST',
      body: JSON.stringify(customerData),
    });
  }

  async completeBilling(billingId) {
    return this.makeRequest(`/billing/complete/${billingId}`);
  }

  // Bills Management
  async getBills() {
    return this.makeRequest('/bills');
  }

  async getCurrentBills() {
    return this.makeRequest('/bills/current');
  }

  async getBill(billId) {
    return this.makeRequest(`/bills/${billId}`);
  }

  async generateBill(personId) {
    return this.makeRequest(`/bills/generate/${personId}`, {
      method: 'POST',
    });
  }

  async processPayment(billId) {
    return this.makeRequest(`/bill/${billId}/pay`, {
      method: 'POST',
    });
  }

  // Camera Feeds
  async getCameraFrame(zone) {
    const response = await fetch(`${this.baseURL}/camera/${zone}/frame`);
    if (response.ok) {
      return response.blob();
    }
    throw new Error('Failed to get camera frame');
  }

  async getAllZoneFrames(zone) {
    return this.makeRequest(`/camera/${zone}/all_frames`);
  }

  // Statistics
  async getTodaySales() {
    return this.makeRequest('/sales/today');
  }

  async getTrackedItems() {
    return this.makeRequest('/items/tracked');
  }

  async getRecentActivity() {
    return this.makeRequest('/activity/recent');
  }

  // Debug Endpoints
  async getDebugCache() {
    return this.makeRequest('/debug/cache');
  }

  async getValidClasses() {
    return this.makeRequest('/debug/valid_classes');
  }

  async clearDebugCache() {
    return this.makeRequest('/debug/cache/clear', {
      method: 'POST',
    });
  }
}

export default new RetailAPI();