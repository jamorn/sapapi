"""
SAP API Testing Script
ทดสอบ API endpoints ทั้งหมดเพื่อให้แน่ใจว่าระบบทำงานได้ปกติ
"""

import requests
import json
from datetime import datetime, timedelta
import time

# Configuration
API_BASE_URL = "http://127.0.0.1:8000"

def test_health_endpoint():
    """ทดสอบ Health Check endpoint"""
    try:
        response = requests.get(f"{API_BASE_URL}/health")
        print(f"✅ Health Check: {response.status_code} - {response.json()}")
        return True
    except Exception as e:
        print(f"❌ Health Check failed: {e}")
        return False

def test_log_status():
    """ทดสอบ Log Status endpoint"""
    try:
        response = requests.get(f"{API_BASE_URL}/logs/status")
        print(f"✅ Log Status: {response.status_code} - {response.json()}")
        return True
    except Exception as e:
        print(f"❌ Log Status failed: {e}")
        return False

def test_check_ut_qty():
    """ทดสอบ CheckUtQty endpoint"""
    try:
        response = requests.get(f"{API_BASE_URL}/api/CheckUtQty/")
        print(f"✅ CheckUtQty: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Response: Found {len(data)} records")
            if data:
                print(f"   First record: {data[0]}")
        else:
            print(f"   Error: {response.text}")
        return True
    except Exception as e:
        print(f"❌ CheckUtQty failed: {e}")
        return False

def test_wip_endpoint():
    """ทดสอบ WIP endpoint"""
    try:
        params = {
            "material": "MAT001",
            "plant": "1000"
        }
        
        response = requests.get(
            f"{API_BASE_URL}/api/Wip/getWip",
            params=params
        )
        print(f"✅ WIP: {response.status_code}")
        if response.status_code == 200:
            print(f"   Response: {response.json()}")
        else:
            print(f"   Error: {response.text}")
        return True
    except Exception as e:
        print(f"❌ WIP failed: {e}")
        return False

def test_process_order_shutdown():
    """ทดสอบ ProcessOrderShutdown endpoint"""
    try:
        params = {
            "ordernumber": "1000001"
        }
        
        response = requests.get(
            f"{API_BASE_URL}/api/ProcessOrderShutdown/getShutdown",
            params=params
        )
        print(f"✅ ProcessOrderShutdown: {response.status_code}")
        if response.status_code == 200:
            print(f"   Response: {response.json()}")
        else:
            print(f"   Error: {response.text}")
        return True
    except Exception as e:
        print(f"❌ ProcessOrderShutdown failed: {e}")
        return False

def test_zibtrans_endpoint():
    """ทดสอบ Zibtrans endpoint"""
    try:
        response = requests.get(f"{API_BASE_URL}/api/Zibtrans/")
        print(f"✅ Zibtrans: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Response: Found {len(data)} records")
            if data:
                print(f"   First record: {data[0]}")
        else:
            print(f"   Error: {response.text}")
        return True
    except Exception as e:
        print(f"❌ Zibtrans failed: {e}")
        return False

def test_ibom_endpoint():
    """ทดสอบ IBOM endpoint"""
    try:
        print("\n--- Testing IBOM endpoint ---")
        
        # Test 1: ไม่ใส่ date parameter (ควรใช้ yesterday เป็น default)
        print("1. Testing without date parameter (should use yesterday):")
        response = requests.get(f"{API_BASE_URL}/api/Ibom/getIbom")
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Found {len(data)} records for yesterday")
            if data:
                print(f"   First record: {data[0]}")
        
        # Test 2: ใส่ date เป็น yesterday ดู
        yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y%m%d")
        print(f"\n2. Testing with yesterday date ({yesterday}):")
        response = requests.get(f"{API_BASE_URL}/api/Ibom/getIbom?date={yesterday}")
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Found {len(data)} records")
            if data:
                print(f"   Sample record with actual fields: {data[0]}")
                # Check remark fields ใช้ field names ตัวใหญ่ตาม JSON response
                if data[0].get('Remark') != '-':
                    print(f"   Found non-empty remark: {data[0]['Remark']}")
                if data[0].get('Remark2') != '-':
                    print(f"   Found non-empty remark2: {data[0]['Remark2']}")
                if data[0].get('Remark3') != '-':
                    print(f"   Found non-empty remark3: {data[0]['Remark3']}")
        
        # Test 3: ทดสอบกับ date ที่มีข้อมูล (วันที่ในอดีตที่น่าจะมีข้อมูล)
        test_dates = ["20240808", "20230808", "20220808"]
        for test_date in test_dates:
            print(f"\n3. Testing with date {test_date}:")
            response = requests.get(f"{API_BASE_URL}/api/Ibom/getIbom?date={test_date}")
            print(f"   Status: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"   Found {len(data)} records")
                if data:
                    print(f"   First record: {data[0]}")
                    # ตรวจสอบว่า remark fields มีข้อมูลไหม ใช้ field names ตัวใหญ่
                    records_with_remarks = [r for r in data[:5] if r.get('Remark') != '-' or r.get('Remark2') != '-' or r.get('Remark3') != '-']
                    if records_with_remarks:
                        print(f"   Found {len(records_with_remarks)} records with non-empty remarks")
                        example = records_with_remarks[0]
                        print(f"   Example with remarks:")
                        print(f"     Remark: '{example['Remark']}'")
                        if example['Remark2'] != '-':
                            print(f"     Remark2: '{example['Remark2']}'")
                        if example['Remark3'] != '-':
                            print(f"     Remark3: '{example['Remark3']}'")
                    else:
                        print("   Sample records have empty remarks (-)")
                    break  # หยุดเมื่อเจอข้อมูลแล้ว
            else:
                print(f"   Error: {response.text}")
        
        return True
    except Exception as e:
        print(f"❌ IBOM failed: {e}")
        return False

def run_all_tests():
    """รันทดสอบทุก endpoint"""
    print("🧪 Starting SAP API Tests...")
    print("=" * 50)
    
    # รอ server startup
    print("⏳ Waiting for server to be ready...")
    time.sleep(2)
    
    # Basic endpoints
    test_health_endpoint()
    test_log_status()
    
    print("\n📡 Testing SAP API Endpoints...")
    print("-" * 30)
    
    # SAP endpoints
    test_check_ut_qty()
    test_wip_endpoint()
    test_process_order_shutdown()
    test_zibtrans_endpoint()
    test_ibom_endpoint()
    
    print("\n" + "=" * 50)
    print("✅ All tests completed!")
    print("\n📖 Full API Documentation: http://127.0.0.1:8000/docs")
    print("🔍 Interactive testing available in Swagger UI")

if __name__ == "__main__":
    run_all_tests()
