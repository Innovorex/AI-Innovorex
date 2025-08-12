#!/usr/bin/env python3
"""
Test script for real-time notification system
"""

import asyncio
import aiohttp
import json
from datetime import datetime
import sys

# Configuration
BASE_URL = "http://localhost:6005"
HR_USERNAME = "hr_user"  # Replace with actual HR user
HR_PASSWORD = "password"  # Replace with actual password

class NotificationTester:
    def __init__(self):
        self.session = None
        self.access_token = None
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def login(self):
        """Login and get access token"""
        try:
            login_data = {
                "username": HR_USERNAME,
                "password": HR_PASSWORD
            }
            
            async with self.session.post(f"{BASE_URL}/users/login", data=login_data) as response:
                if response.status == 200:
                    result = await response.json()
                    self.access_token = result.get("access_token")
                    print("✅ Login successful!")
                    return True
                else:
                    print(f"❌ Login failed: {response.status}")
                    text = await response.text()
                    print(f"Response: {text}")
                    return False
        except Exception as e:
            print(f"❌ Login error: {e}")
            return False
    
    async def test_create_notification(self):
        """Test creating a notification manually"""
        if not self.access_token:
            print("❌ Not authenticated")
            return False
        
        headers = {"Authorization": f"Bearer {self.access_token}"}
        
        notification_data = {
            "type": "unknown_face",
            "title": "Test Unknown Face Alert",
            "message": f"Test unknown face detected at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "camera_id": "test_camera_01",
            "image_path": "/test/path/image.jpg"
        }
        
        try:
            async with self.session.post(
                f"{BASE_URL}/notifications/",
                json=notification_data,
                headers=headers
            ) as response:
                if response.status == 200:
                    result = await response.json()
                    print("✅ Notification created successfully!")
                    print(f"Alert ID: {result.get('alert_id')}")
                    return True
                else:
                    print(f"❌ Failed to create notification: {response.status}")
                    text = await response.text()
                    print(f"Response: {text}")
                    return False
        except Exception as e:
            print(f"❌ Create notification error: {e}")
            return False
    
    async def test_get_notifications(self):
        """Test getting notifications list"""
        if not self.access_token:
            print("❌ Not authenticated")
            return False
        
        headers = {"Authorization": f"Bearer {self.access_token}"}
        
        try:
            async with self.session.get(
                f"{BASE_URL}/notifications/",
                headers=headers
            ) as response:
                if response.status == 200:
                    notifications = await response.json()
                    print(f"✅ Retrieved {len(notifications)} notifications")
                    for notif in notifications[:3]:  # Show first 3
                        print(f"  - {notif['title']} ({notif['type']}) - {'Read' if notif['is_read'] else 'Unread'}")
                    return True
                else:
                    print(f"❌ Failed to get notifications: {response.status}")
                    return False
        except Exception as e:
            print(f"❌ Get notifications error: {e}")
            return False
    
    async def test_unread_count(self):
        """Test getting unread count"""
        if not self.access_token:
            print("❌ Not authenticated")
            return False
        
        headers = {"Authorization": f"Bearer {self.access_token}"}
        
        try:
            async with self.session.get(
                f"{BASE_URL}/notifications/unread-count",
                headers=headers
            ) as response:
                if response.status == 200:
                    result = await response.json()
                    count = result.get('unread_count', 0)
                    print(f"✅ Unread notifications: {count}")
                    return True
                else:
                    print(f"❌ Failed to get unread count: {response.status}")
                    return False
        except Exception as e:
            print(f"❌ Get unread count error: {e}")
            return False
    
    async def test_sse_stream(self, duration=10):
        """Test SSE stream for real-time notifications"""
        if not self.access_token:
            print("❌ Not authenticated")
            return False
        
        headers = {"Authorization": f"Bearer {self.access_token}"}
        
        print(f"🔄 Testing SSE stream for {duration} seconds...")
        
        try:
            timeout = aiohttp.ClientTimeout(total=duration + 5)
            async with self.session.get(
                f"{BASE_URL}/notifications/stream",
                headers=headers,
                timeout=timeout
            ) as response:
                if response.status == 200:
                    print("✅ Connected to SSE stream")
                    
                    start_time = asyncio.get_event_loop().time()
                    message_count = 0
                    
                    async for line in response.content:
                        current_time = asyncio.get_event_loop().time()
                        if current_time - start_time > duration:
                            break
                        
                        line = line.decode('utf-8').strip()
                        if line.startswith('data: '):
                            try:
                                data = json.loads(line[6:])  # Remove 'data: ' prefix
                                message_count += 1
                                
                                if data.get('type') == 'connection':
                                    print(f"📡 {data['message']}")
                                elif data.get('type') == 'heartbeat':
                                    print("💓 Heartbeat received")
                                else:
                                    print(f"🔔 Notification: {data.get('title', 'Unknown')} - {data.get('message', '')}")
                            except json.JSONDecodeError:
                                print(f"📄 Raw message: {line}")
                    
                    print(f"✅ SSE test completed. Received {message_count} messages in {duration} seconds")
                    return True
                else:
                    print(f"❌ SSE connection failed: {response.status}")
                    return False
        except asyncio.TimeoutError:
            print("✅ SSE test completed (timeout reached)")
            return True
        except Exception as e:
            print(f"❌ SSE stream error: {e}")
            return False

async def main():
    print("🧪 Testing Real-time Notification System")
    print("=" * 50)
    
    async with NotificationTester() as tester:
        # Step 1: Login
        print("\n1. Testing Authentication...")
        if not await tester.login():
            print("❌ Cannot proceed without authentication")
            return
        
        # Step 2: Test basic notification operations
        print("\n2. Testing Notification Creation...")
        await tester.test_create_notification()
        
        print("\n3. Testing Notification Retrieval...")
        await tester.test_get_notifications()
        
        print("\n4. Testing Unread Count...")
        await tester.test_unread_count()
        
        # Step 5: Test SSE stream
        print("\n5. Testing SSE Stream...")
        print("   (This will listen for real-time notifications)")
        print("   (Try creating notifications in another terminal to see real-time updates)")
        await tester.test_sse_stream(duration=15)
        
        print("\n✅ All tests completed!")
        print("\nTo test real-time notifications:")
        print("1. Start the SSE stream test in one terminal")
        print("2. Trigger unknown face detection or create notifications in another")
        print("3. Watch notifications appear in real-time!")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Test interrupted by user")
    except Exception as e:
        print(f"❌ Test failed: {e}")