#!/usr/bin/env python3
"""
Test ERPNext Integration
Run this to test your ERPNext connection and invoice creation
"""

from erpnext_integration import ERPNextConfig, ERPNextIntegration
import json

def test_erpnext_setup():
    """Test ERPNext configuration and connection"""
    print("🏪 Testing ERPNext POS Integration")
    print("=" * 50)
    
    # Load configuration
    config = ERPNextConfig()
    
    if not config.config.get('erpnext', {}).get('enabled', False):
        print("❌ ERPNext integration is disabled")
        print("💡 Edit erpnext_config.json and set 'enabled': true")
        return False
    
    # Get integration instance
    erpnext = config.get_integration()
    if not erpnext:
        print("❌ Could not create ERPNext integration")
        return False
    
    # Test connection
    print("🔗 Testing ERPNext connection...")
    if not erpnext.test_connection():
        print("❌ ERPNext connection failed")
        print("💡 Check your server URL, API key, and API secret in erpnext_config.json")
        return False
    
    print("✅ ERPNext connection successful!")
    
    # Test customer creation
    print("\n👤 Testing customer management...")
    customer_id = erpnext.get_customer("Test Customer", "test_001")
    if customer_id:
        print(f"✅ Customer ready: {customer_id}")
    else:
        print("❌ Customer creation failed")
        return False
    
    # Test item creation
    print("\n📦 Testing item management...")
    item_code = erpnext.get_or_create_item("Test Item", 5.99, "TEST123")
    if item_code:
        print(f"✅ Item ready: {item_code}")
    else:
        print("❌ Item creation failed")
        return False
    
    # Test invoice creation
    print("\n🧾 Testing POS invoice creation...")
    test_items = [
        {"name": "Test Item", "quantity": 2, "price": 5.99, "barcode": "TEST123"},
        {"name": "Sample Product", "quantity": 1, "price": 12.50}
    ]
    
    invoice_result = erpnext.create_pos_invoice(
        customer_name="Test Customer",
        person_id="test_001",
        items=test_items
    )
    
    if invoice_result:
        print(f"✅ POS Invoice created successfully!")
        print(f"   Invoice ID: {invoice_result['invoice_id']}")
        print(f"   Customer: {invoice_result['customer']}")
        print(f"   Total: ${invoice_result['total_amount']:.2f}")
        print(f"   Items: {invoice_result['items_count']}")
        
        # Test PDF generation
        print("\n📄 Testing PDF generation...")
        pdf_bytes = erpnext.get_invoice_pdf(invoice_result['invoice_id'])
        if pdf_bytes:
            with open(f"test_invoice_{invoice_result['invoice_id']}.pdf", "wb") as f:
                f.write(pdf_bytes)
            print(f"✅ PDF saved: test_invoice_{invoice_result['invoice_id']}.pdf")
        
        return True
    else:
        print("❌ POS Invoice creation failed")
        return False

def setup_erpnext_config():
    """Interactive setup for ERPNext configuration"""
    print("🔧 ERPNext Configuration Setup")
    print("=" * 40)
    
    server_url = input("Enter your ERPNext server URL (e.g., https://yourcompany.erpnext.com): ").strip()
    api_key = input("Enter your ERPNext API Key: ").strip()
    api_secret = input("Enter your ERPNext API Secret: ").strip()
    
    if not all([server_url, api_key, api_secret]):
        print("❌ All fields are required")
        return False
    
    # Update configuration
    config = {
        "erpnext": {
            "server_url": server_url,
            "api_key": api_key,
            "api_secret": api_secret,
            "enabled": True
        },
        "pos_settings": {
            "default_payment_method": "Cash",
            "auto_submit_invoice": True,
            "update_stock": True,
            "default_customer_group": "Retail",
            "default_territory": "All Territories"
        },
        "item_settings": {
            "default_item_group": "Products",
            "default_uom": "Nos",
            "auto_create_items": True
        }
    }
    
    with open("erpnext_config.json", "w") as f:
        json.dump(config, f, indent=2)
    
    print("✅ Configuration saved to erpnext_config.json")
    return True

def main():
    """Main function"""
    print("🎯 ERPNext POS Integration Tester")
    print("==================================")
    
    while True:
        print("\nChoose an option:")
        print("1. Setup ERPNext configuration")
        print("2. Test ERPNext connection and invoice creation")
        print("3. Show current configuration")
        print("4. Exit")
        
        choice = input("\nEnter your choice (1-4): ").strip()
        
        if choice == "1":
            setup_erpnext_config()
            
        elif choice == "2":
            success = test_erpnext_setup()
            if success:
                print("\n🎉 ERPNext integration is working perfectly!")
                print("💡 Your billing system will now automatically create POS invoices")
            else:
                print("\n❌ ERPNext integration needs configuration")
                
        elif choice == "3":
            try:
                with open("erpnext_config.json", "r") as f:
                    config = json.load(f)
                print("\n📋 Current Configuration:")
                print(f"Server URL: {config.get('erpnext', {}).get('server_url', 'Not set')}")
                print(f"API Key: {'Set' if config.get('erpnext', {}).get('api_key') else 'Not set'}")
                print(f"Enabled: {config.get('erpnext', {}).get('enabled', False)}")
            except FileNotFoundError:
                print("❌ No configuration file found")
                
        elif choice == "4":
            print("👋 Goodbye!")
            break
            
        else:
            print("❌ Invalid choice")

if __name__ == "__main__":
    main()