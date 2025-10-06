# Zone-Based Retail AI System

A comprehensive retail tracking system with **non-live recognition** workflow, designed around three distinct operational zones: Entrance, Shopping, and Billing.

## 🎯 System Overview

### **NEW Workflow (Your Requirements)**
1. **Entrance Zone**: Customer face registration when entering shop
2. **Shopping Zone**: Item pickup detection and tracking per registered customer  
3. **Billing Zone**: Item verification and bill generation with payment processing

### **Key Differences from Original System**
- ❌ **No Live Recognition**: Eliminates continuous real-time processing
- ✅ **Zone-Based Operation**: Clear workflow stages
- ✅ **Customer Registration**: Face capture at entrance
- ✅ **Item Verification**: Manual verification at billing counter
- ✅ **Bill Generation**: Complete billing system with payment processing

## 🏗️ System Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  ENTRANCE ZONE  │ => │  SHOPPING ZONE  │ => │  BILLING ZONE   │
│                 │    │                 │    │                 │
│ • Face          │    │ • Item Pickup   │    │ • Item          │
│   Registration  │    │   Detection     │    │   Verification  │
│ • Customer      │    │ • Person        │    │ • Bill          │
│   Check-in      │    │   Tracking      │    │   Generation    │
│                 │    │ • Cart Updates  │    │ • Payment       │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Start the System
```bash
# Simple startup - starts backend and retail system automatically
python start_retail_system.py

# Or manually start components:
# Terminal 1: Start backend
python backend.py

# Terminal 2: Start retail system  
python zone_based_retail_system.py
```

### 3. System Ready
- Backend API: `http://127.0.0.1:8001`
- Camera interface opens automatically
- System starts in **Entrance Zone**

## 🎮 System Controls

### **General Controls (All Zones)**
- `1` - Switch to Entrance Zone
- `2` - Switch to Shopping Zone  
- `3` - Switch to Billing Zone
- `i` - Toggle instruction display
- `q` - Quit system

### **Zone-Specific Controls**

#### **Entrance Zone**
- `r` - Register new customer
- `ENTER` - Confirm face registration

#### **Shopping Zone**
- Automatic item pickup detection
- Real-time customer and item tracking
- Cart updates sent to backend

#### **Billing Zone**  
- `b` - Generate bill for recognized customer
- `p` - Process payment and finalize bill
- Show items to camera for verification

## 📋 Detailed Workflow

### **Step 1: Entrance Zone - Customer Registration**

**Purpose**: Register new customers entering the shop

**Process**:
1. Switch to Entrance Zone (Press `1`)
2. Customer stands in front of camera
3. Operator presses `r` to start registration
4. Enter customer name in terminal
5. Position customer's face in camera view
6. Press `ENTER` to capture and register face
7. Customer is now registered and can shop

**Features**:
- Face detection and encoding
- Customer database storage
- Visual feedback on registration status

### **Step 2: Shopping Zone - Item Pickup Tracking**

**Purpose**: Track what items customers pick up while shopping

**Process**:
1. Switch to Shopping Zone (Press `2`)
2. System automatically detects:
   - Registered customers via face recognition
   - Items in the environment (bottles, cups, fruits, etc.)
   - Pickup actions (with action recognition model)
3. When customer picks item near items:
   - Action detected automatically
   - Item added to customer's virtual cart
   - Backend updated in real-time

**Features**:
- Real-time person and item tracking with YOLO
- Face recognition for customer identification  
- Action recognition for pickup detection
- Virtual shopping cart management
- Automatic backend synchronization

### **Step 3: Billing Zone - Item Verification & Payment**

**Purpose**: Verify customer's items and generate final bill

**Process**:
1. Switch to Billing Zone (Press `3`)
2. Customer brings items to billing counter
3. **Item Verification**:
   - Customer shows each item to camera
   - System detects and verifies items
   - Visual confirmation displayed
4. **Bill Generation**:
   - Press `b` to generate bill for recognized customer
   - System retrieves cart from database
   - Bill displayed on screen with itemized details
5. **Payment Processing**:
   - Press `p` to finalize payment
   - Customer's cart cleared
   - Transaction recorded

**Features**:
- Item detection and verification
- Automatic bill generation with prices
- Customer cart retrieval from database
- Payment processing and cart clearing
- Visual bill display on screen

## 💾 Database Schema

### **Tables Created**

#### **customers**
- `person_id` (Primary Key)
- `person_name` 
- `last_seen` (Timestamp)

#### **carts** 
- `person_id` (Foreign Key)
- `item_name`
- `quantity`
- `person_name`
- `timestamp`

#### **bills**
- `bill_id` (Primary Key)
- `person_id` (Foreign Key)
- `person_name`
- `bill_date`
- `total_amount`
- `status` (pending/paid)

#### **bill_items**
- `bill_item_id` (Primary Key)
- `bill_id` (Foreign Key)
- `item_name`
- `quantity` 
- `unit_price`
- `total_price`

#### **item_prices**
- `item_name` (Primary Key)
- `price`
- `last_updated`

## 🔧 API Endpoints

### **Customer Management**
- `GET /customers` - List all customers
- `GET /cart/{person_id}` - Get customer's cart
- `DELETE /cart/{person_id}` - Clear customer's cart

### **Item Events**
- `POST /event/item` - Record pickup/putback event
- `GET /carts` - Get all customer carts

### **Billing System**
- `GET /bills` - List all bills
- `GET /bills/{bill_id}` - Get specific bill details

## 🎛️ Configuration

### **Item Prices** (Configurable in database)
```python
default_prices = {
    "bottle": 2.50,
    "cup": 1.99, 
    "bowl": 3.99,
    "banana": 0.99,
    "apple": 1.50,
    "orange": 1.25,
    "item": 1.00  # default
}
```

### **Detection Parameters**
- **Action Recognition**: Optional (fallback to basic tracking)
- **Face Recognition Tolerance**: 0.6
- **Item Detection Confidence**: 0.5
- **Proximity Threshold**: 100 pixels
- **Action Cooldown**: 2 seconds per person

## 🔍 Trackable Items

Current supported items:
- `bottle` - Water bottles, drinks
- `cup` - Coffee cups, mugs  
- `bowl` - Food containers
- `banana` - Bananas
- `apple` - Apples
- `orange` - Oranges

*Items can be expanded by modifying the detection lists in the code*

## 🛠️ System Components

### **Core Files**
- `zone_based_retail_system.py` - Main zone-based system
- `start_retail_system.py` - Automatic startup script
- `backend.py` - FastAPI backend with billing support
- `face_recognition_system.py` - Face recognition components
- `action_recognition_model.py` - Action recognition models

### **Optional Components**
- Action recognition model (`models/best_action_model.pth`)
- Known faces directory (`known_faces/`)
- Database (`retail_tracking.db`)

## 🎪 Features Comparison

| Feature | Original System | New Zone System |
|---------|----------------|-----------------|
| **Recognition Mode** | Live/Continuous | Zone-Based |
| **Customer Entry** | Automatic tracking | Manual registration |
| **Item Detection** | Real-time pickup | Zone-specific detection |
| **Billing** | Basic cart display | Full billing system |
| **Payment** | None | Complete payment flow |
| **Workflow** | Single continuous flow | Three distinct zones |
| **User Control** | Limited | Full zone switching |

## 🚨 Troubleshooting

### **Common Issues**

**Backend Not Starting**
```bash
# Check if port 8001 is available
netstat -tlnp | grep 8001

# Start backend manually
python backend.py
```

**Camera Not Detected**
```bash
# Test camera access
python -c "import cv2; print(cv2.VideoCapture(0).isOpened())"
```

**Face Recognition Not Working**
- Ensure proper lighting
- Position face clearly in camera view
- Check `known_faces/` directory exists
- Verify face registration completed successfully

**Action Recognition Model Missing**
- System runs without action recognition (falls back to basic tracking)
- Train model using existing training scripts if needed

**Database Issues**
```bash
# Reset database (removes all data)
rm retail_tracking.db
python backend.py  # Will recreate tables
```

## 🎯 Usage Tips

### **For Best Results**
1. **Lighting**: Ensure good lighting for face recognition
2. **Camera Position**: Mount camera at appropriate height  
3. **Registration**: Take time to register faces clearly
4. **Item Presentation**: Show items clearly to camera in billing zone
5. **Zone Workflow**: Follow the three-zone workflow for best accuracy

### **Operational Flow**
1. **Morning Setup**: Start system, test camera and backend
2. **Customer Entry**: Register new customers at entrance
3. **Shopping Monitoring**: Monitor shopping zone for item tracking
4. **Billing Processing**: Handle checkout at billing counter
5. **End of Day**: Review bills and transaction data

## 🔄 System Maintenance

### **Daily Tasks**
- Check system startup and camera feed
- Verify backend API connectivity
- Test face recognition accuracy

### **Weekly Tasks** 
- Review customer database and cleanup old entries
- Check bill generation and payment records
- Update item prices if needed

### **Monthly Tasks**
- Backup customer face database
- Review system performance metrics
- Update action recognition model if available

## 📈 Future Enhancements

### **Potential Improvements**
- Mobile app for staff to manage zones
- Barcode scanning integration
- Multiple camera support
- Advanced analytics and reporting
- Cloud database integration
- Receipt printing functionality

---

## 🎉 Congratulations!

You now have a complete zone-based retail AI system that provides:
- ✅ **Customer registration at entrance**
- ✅ **Item pickup tracking during shopping** 
- ✅ **Item verification and billing at checkout**
- ✅ **Complete payment processing workflow**
- ✅ **Database storage for all transactions**

The system is designed to be **non-live** and **zone-based** exactly as you requested, providing clear workflow stages and comprehensive tracking capabilities.