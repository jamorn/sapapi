"""
Server Health Monitor
ตรวจสอบสถานะ server และ database connectivity
"""

import requests
import time

API_BASE_URL = "http://127.0.0.1:8000"

def check_server_health():
    """ตรวจสอบสถานะ server"""
    try:
        print("🏥 Checking server health...")
        
        # Health check
        response = requests.get(f"{API_BASE_URL}/health", timeout=10)
        if response.status_code == 200:
            print("✅ Server is healthy")
            return True
        else:
            print(f"⚠️ Server health issue: {response.status_code}")
            return False
            
    except requests.exceptions.Timeout:
        print("⏰ Server timeout - still busy")
        return False
    except Exception as e:
        print(f"❌ Connection error: {e}")
        return False

def monitor_until_ready():
    """ตรวจสอบ server จนกว่าจะพร้อม"""
    print("🔍 Monitoring server status...")
    
    for i in range(10):  # ตรวจสอบ 10 ครั้ง
        print(f"\n--- Check #{i+1} ---")
        
        if check_server_health():
            print("🎉 Server is ready!")
            return True
        
        if i < 9:  # ไม่รอในรอบสุดท้าย
            print("⏳ Waiting 30 seconds...")
            time.sleep(30)
    
    print("⚠️ Server still not ready after monitoring")
    return False

if __name__ == "__main__":
    if monitor_until_ready():
        print("\n🧪 You can now run the full test:")
        print("python test_ibom_simple.py")
    else:
        print("\n💡 Please try again later")
