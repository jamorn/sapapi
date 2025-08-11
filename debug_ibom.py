"""
Debug script เพื่อตรวจสอบข้อมูล IBOM ใน database
"""

import requests
from app.database import execute_query

def test_raw_ibom_data():
    """ตรวจสอบข้อมูลใน zibtrans table โดยตรง"""
    try:
        # ตรวจสอบข้อมูลทั้งหมดใน table
        sql = """
        SELECT TOP 10 
            budat, aufnr, matnr, bwart, werks, arbpl,
            CASE
                WHEN BWART = '261' AND TRIM(MATNR) LIKE 'LD%' THEN 'ใช้ flim lot ' + RIGHT(CHARG, 3) + '=' + CONVERT(NVARCHAR(MAX), ROUND(CAST(MASS_1 AS DECIMAL(18,2)) , 3, 1)) + ' kg'
                WHEN BWART = '101' THEN 'ยอดการผลิต101 = ' + CONVERT(NVARCHAR(MAX),TRIM(FORMAT(ROUND((CAST(MASS_1 AS DECIMAL(18,2)) / 1000), 3), '0.000'))) + ' ตัน'
                ELSE '-'
            END AS computed_remark1,
            CASE
                WHEN FOLLOW_BWART = '979' THEN 'BIC บอก plant ว่าคำนวณ give awayได้ ' + CONVERT(NVARCHAR(MAX), MASS_1) + ' kg '
                ELSE '-'
            END AS computed_remark2
        FROM [getdwuv_sap].[uv_zibtrans] WITH(NOLOCK)
        WHERE werks IN ('1301', '1311', '1312', '1324', '1305')
          AND (aufnr LIKE '000120%' OR aufnr LIKE '000121%' OR aufnr LIKE '000124%' OR aufnr LIKE '000128%')
        ORDER BY budat DESC
        """
        
        print("🔍 Checking raw zibtrans data...")
        result = execute_query(sql)
        print(f"Found {len(result)} records in zibtrans table")
        
        if result:
            print("\nSample records:")
            for i, row in enumerate(result[:3]):
                print(f"  {i+1}. Date: {row.get('budat')}, Order: {row.get('aufnr')}, Material: {row.get('matnr')}")
                print(f"     Movement: {row.get('bwart')}, Plant: {row.get('werks')}, WorkCenter: {row.get('arbpl')}")
                print(f"     Remark1: {row.get('computed_remark1')}")
                print(f"     Remark2: {row.get('computed_remark2')}")
                print()
        
        # ตรวจสอบข้อมูลใน date range ที่เฉพาะเจาะจง
        print("\n🔍 Checking for recent dates...")
        date_sql = """
        SELECT DISTINCT TOP 10 budat, COUNT(*) as record_count
        FROM [getdwuv_sap].[uv_zibtrans] WITH(NOLOCK)
        WHERE werks IN ('1301', '1311', '1312', '1324', '1305')
          AND (aufnr LIKE '000120%' OR aufnr LIKE '000121%' OR aufnr LIKE '000124%' OR aufnr LIKE '000128%')
        GROUP BY budat
        ORDER BY budat DESC
        """
        
        date_result = execute_query(date_sql)
        if date_result:
            print("Available dates with data:")
            for row in date_result:
                print(f"  Date: {row.get('budat')} - {row.get('record_count')} records")
        else:
            print("No data found matching the criteria")
            
    except Exception as e:
        print(f"❌ Error checking database: {e}")

def test_api_with_found_date():
    """ทดสอบ API กับวันที่ที่มีข้อมูลจริง"""
    try:
        # หาวันที่ล่าสุดที่มีข้อมูล
        sql = """
        SELECT TOP 1 budat
        FROM [getdwuv_sap].[uv_zibtrans] WITH(NOLOCK)
        WHERE werks IN ('1301', '1311', '1312', '1324', '1305')
          AND (aufnr LIKE '000120%' OR aufnr LIKE '000121%' OR aufnr LIKE '000124%' OR aufnr LIKE '000128%')
        ORDER BY budat DESC
        """
        
        result = execute_query(sql)
        if result:
            latest_date = result[0]['budat']
            print(f"\n🧪 Testing API with latest date: {latest_date}")
            
            response = requests.get(f"http://127.0.0.1:8000/api/Ibom/getIbom?date={latest_date}")
            print(f"API Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"API returned {len(data)} records")
                if data:
                    sample = data[0]
                    print(f"Sample record (lowercase fields):")
                    for key, value in sample.items():
                        print(f"  {key}: {value}")
                        
                    # ตรวจสอบ remarks โดยใช้ field names จาก JSON response (ตัวใหญ่)
                    print(f"\n📊 Analyzing remark conditions in {len(data)} total records:")
                    
                    # ดู structure ของ record แรก
                    if data:
                        print(f"Sample record structure: {list(data[0].keys())}")
                    
                    # ใช้ field names ตัวใหญ่ตาม JSON response
                    non_empty_remarks = []
                    bwart_261_ld = []
                    bwart_101 = []
                    follow_979 = []
                    
                    for r in data:
                        # Check non-empty remarks
                        if r.get('Remark') != '-' or r.get('Remark2') != '-' or r.get('Remark3') != '-':
                            non_empty_remarks.append(r)
                        
                        # Check conditions  
                        if r.get('Mvt') == '261' and r.get('Matnr', '').strip().startswith('LD'):
                            bwart_261_ld.append(r)
                        
                        if r.get('Mvt') == '101':
                            bwart_101.append(r)
                            
                        if r.get('FollowOn') == '979':
                            follow_979.append(r)
                    
                    print(f"  - Records with non-empty remarks: {len(non_empty_remarks)}")
                    print(f"  - Records with MVT=261 and MATNR starts with 'LD': {len(bwart_261_ld)}")
                    print(f"  - Records with MVT=101: {len(bwart_101)}")
                    print(f"  - Records with FollowOn=979: {len(follow_979)}")
                    
                    if non_empty_remarks:
                        print(f"\nExamples of non-empty remarks:")
                        for idx, r in enumerate(non_empty_remarks[:3]):
                            print(f"  {idx+1}. MVT:{r['Mvt']}, Material:{r['Matnr']}, Follow:{r['FollowOn']}")
                            print(f"     Remark: '{r['Remark']}'")
                            if r['Remark2'] != '-':
                                print(f"     Remark2: '{r['Remark2']}'")
                            if r['Remark3'] != '-':
                                print(f"     Remark3: '{r['Remark3']}'")
                    
                    if bwart_101:
                        print(f"\nExample MVT=101 record:")
                        r = bwart_101[0]
                        print(f"  MVT:{r['Mvt']}, Material:{r['Matnr']}, Mass:{r['Mass']}")
                        print(f"  Remark: '{r['Remark']}'")
                    
                    # แสดงตัวอย่าง records ที่มี MVT=101 
                    mvt_101_in_all = [r for r in data if r.get('Mvt') == '101']
                    print(f"\nTotal MVT=101 records in dataset: {len(mvt_101_in_all)}")
                    if mvt_101_in_all:
                        for i, r in enumerate(mvt_101_in_all[:2]):
                            print(f"  {i+1}. MVT:{r['Mvt']}, Material:{r['Matnr']}, Mass:{r['Mass']}, Remark:'{r['Remark']}'")
                    
                    # ตรวจสอบ MVT=261 ด้วย
                    mvt_261_in_all = [r for r in data if r.get('Mvt') == '261']
                    print(f"\nTotal MVT=261 records: {len(mvt_261_in_all)}")
                    if mvt_261_in_all:
                        print(f"  Sample MVT=261: MVT:{mvt_261_in_all[0]['Mvt']}, Material:{mvt_261_in_all[0]['Matnr']}, Remark:'{mvt_261_in_all[0]['Remark']}'")
                        
                        # หา MVT=261 ที่มี LD materials
                        ld_materials = [r for r in mvt_261_in_all if r.get('Matnr', '').strip().startswith('LD')]
                        print(f"  MVT=261 with LD materials: {len(ld_materials)}")
                        if ld_materials:
                            print(f"  Example LD material: {ld_materials[0]['Matnr']}, Remark: '{ld_materials[0]['Remark']}'")
                    
                    # ตรวจสอบว่ามี FollowOn = 979 ไหม
                    follow_979_all = [r for r in data if r.get('FollowOn') != '-']
                    print(f"\nRecords with non-empty FollowOn: {len(follow_979_all)}")
                    if follow_979_all:
                        for r in follow_979_all[:3]:
                            print(f"  FollowOn: '{r['FollowOn']}', Remark2: '{r['Remark2']}', Remark3: '{r['Remark3']}'")
        else:
            print("No data found in database")
            
    except Exception as e:
        print(f"❌ Error testing API: {e}")

if __name__ == "__main__":
    test_raw_ibom_data()
    test_api_with_found_date()
