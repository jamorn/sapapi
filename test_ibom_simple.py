"""
Simple IBOM API Test - เมื่อ server พร้อม
"""

import requests
import time
from datetime import datetime, timedelta

API_BASE_URL = "http://127.0.0.1:8000"

def test_ibom_simple():
    """ทดสอบ IBOM API อย่างง่าย"""
    try:
        print("🧪 Testing IBOM API (simple)...")
        
        # Test with yesterday default
        print("1. Testing default yesterday:")
        response = requests.get(f"{API_BASE_URL}/api/Ibom/getIbom")
        print(f"   Status: {response.status_code}")
        print(f"   Records: {len(response.json()) if response.status_code == 200 else 0}")
        
        # Test with specific date
        print("\n2. Testing specific date (20250808):")
        response = requests.get(f"{API_BASE_URL}/api/Ibom/getIbom?date=20250808")
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Records: {len(data)}")
            if data:
                # แสดงตัวอย่าง record ที่มี remark
                records_with_remarks = [r for r in data[:10] if r.get('Remark') != '-']
                if records_with_remarks:
                    print(f"   Found {len(records_with_remarks)} records with remarks")
                    example = records_with_remarks[0]
                    print(f"   Example: Item {example['Item']}, Material: {example['Matnr']}")
                    print(f"   Remark: '{example['Remark']}'")
                else:
                    print("   No records with remarks in first 10 items")
        else:
            print(f"   Error: {response.text}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

def wait_and_test():
    """รอและทดสอบ"""
    print("⏳ Waiting for server to be ready...")
    print("💡 You can run this script again in 5 minutes")
    
    # สำหรับทดสอบตอนนี้
    test_ibom_simple()

if __name__ == "__main__":
    wait_and_test()
