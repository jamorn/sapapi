from typing import List, Optional
from app.database import execute_query
from app.services.resource_service import resource_service
from app.services.bagging_unit_service import bagging_unit_service
from app.services.process_order_type_service import process_order_type_service
from app.logging_config import main_logger
from app.middleware.logging_middleware import DatabaseLoggingMiddleware
from datetime import datetime, timedelta

class DataAccess:
    def get_check_ut_qty_from_view(self) -> List[dict]:
        sql = """
        SELECT 
            [WERKS], 
            CASE 
                WHEN LEN([BUDAT]) = 8 AND ISNUMERIC([BUDAT]) = 1 
                THEN TRY_CONVERT(datetime, SUBSTRING([BUDAT], 1, 4) + '-' + SUBSTRING([BUDAT], 5, 2) + '-' + SUBSTRING([BUDAT], 7, 2)) 
                ELSE NULL 
            END AS [BUDAT],
            RIGHT([AUFNR], 9) AS [AUFNR], 
            [MATNR], 
            [ARBPL], 
            [BWART], 
            [ZIBUTE002_QTY], 
            CASE 
                WHEN LEN([Electric_Day]) = 8 AND ISNUMERIC([Electric_Day]) = 1 
                THEN TRY_CONVERT(datetime, SUBSTRING([Electric_Day], 1, 4) + '-' + SUBSTRING([Electric_Day], 5, 2) + '-' + SUBSTRING([Electric_Day], 7, 2)) 
                ELSE NULL 
            END AS [Electric_Day],
            [ZIBMBE002_QTY], 
            [im_balance] 
        FROM [getdwuv_sap].[uv_checkUtQty] WITH(NOLOCK)
        """
        
        with DatabaseLoggingMiddleware("get_check_ut_qty_from_view", sql):
            main_logger.info("Fetching CheckUtQty data from SAP view")
            result = execute_query(sql)
            main_logger.info(f"Retrieved {len(result)} CheckUtQty records")
            return result
    
    def get_wip_from_view(self, date: Optional[str] = None) -> List[dict]:
        date_filter = ("FORMAT(DATEADD(day, -1, GETDATE()), 'yyyyMMdd')" 
                      if not date else f"'{date}'")
        
        values_clause = resource_service.generate_values_clause()
        
        sql = f"""
        SELECT
          ROW_NUMBER() OVER (ORDER BY right(a.AUFNR, 9)) AS Item,
          a.BUDAT,
          a.ARBPL,
          b.LineDescription AS LineDescr,
          right(a.AUFNR, 9) AS PO,
          'PO นี้เป็น WIP ข้ามเดือน' AS WIP
        FROM [getdwuv_sap].[uv_zibtrans] AS a WITH(NOLOCK)
        INNER JOIN (VALUES {values_clause}) AS b (ARBPL, LineDescription)
          ON a.ARBPL = b.ARBPL
        WHERE
          a.BUDAT = {date_filter}
          and  a.ARBPL !='130590G1'
          AND a.WERKS IN ('1311', '1312', '1324', '1301', '1305')
          AND a.BWART = '531'
          AND len(a.matnr) != 18
          AND trim(a.MATNR) NOT LIKE 'LD%'
          AND trim(a.MATNR) NOT LIKE '1600W%'
        GROUP BY
          a.BUDAT,
          a.ARBPL,
          b.LineDescription,
          right(a.AUFNR, 9)
        HAVING
          COUNT(*) = 1
        ORDER BY
          PO
        """
        
        with DatabaseLoggingMiddleware("get_wip_from_view", sql):
            main_logger.info(f"Fetching WIP data for date: {date or 'yesterday'}")
            result = execute_query(sql)
            main_logger.info(f"Retrieved {len(result)} WIP records")
            return result
    
    def get_process_order_shutdown(self, from_date: Optional[str] = None, 
                                  to_date: Optional[str] = None) -> List[dict]:
        date_from_filter = ("FORMAT(DATEADD(month, -1, DATEFROMPARTS(YEAR(GETDATE()), MONTH(GETDATE()), 1)), 'yyyyMMdd')" 
                           if not from_date else f"'{from_date}'")
        
        date_to_filter = ("FORMAT(GETDATE(), 'yyyyMMdd')" 
                         if not to_date else f"'{to_date}'")
        
        bagging_case_when = bagging_unit_service.generate_case_when()
        process_order_type_values = process_order_type_service.generate_values_clause()
        
        sql = f"""
        SELECT ROW_NUMBER() OVER (ORDER BY right(a.AUFNR, 9)) AS Item,
               convert(date, a.ERDAT, 112) as YYYYMMDD,
               FORMAT(convert(date,a.ERDAT, 112),'MMM') as Month,
               SUBSTRING(a.AUFNR,4,11) as PO,
               a.AUART as Order_Type,
               COALESCE(pot.Description, TRIM(a.KTEXT)) as Description,
               a.WERKS as Plant,
               {bagging_case_when} as Bagging,
               a.ERNAM as SAP_User,
               CONCAT(TRIM(b.NAME_FIRST),'  ',TRIM(b.NAME_LAST)) as Issue_Name
        FROM [getdwuv_sap].[uv_aufk] a WITH(NOLOCK)
        JOIN [getdwuv_sap].[uv_user_addr] b WITH(NOLOCK) 
            on a.ERNAM = b.BNAME
        LEFT JOIN (VALUES {process_order_type_values}) AS pot (OrderType, Description)
            ON a.AUART = pot.OrderType
        WHERE a.AUART like 'SD%'
          AND a.ERDAT >= {date_from_filter}
          AND a.ERDAT <= {date_to_filter}
          AND b.DEPARTMENT='PLBG บรรจุผลิตภัณฑ์โพลีโอเลฟินส์และสไตร'
        ORDER BY a.ERDAT desc
        """
        
        with DatabaseLoggingMiddleware("get_process_order_shutdown", sql):
            main_logger.info(f"Fetching Process Order Shutdown data from {from_date or 'last month'} to {to_date or 'today'}")
            result = execute_query(sql)
            main_logger.info(f"Retrieved {len(result)} Process Order records")
            return result
    
    def get_zibtrans_from_view(self) -> List[dict]:
        sql = """
        SELECT a.budat,
               CASE WHEN RIGHT(a.MATNR, 10) LIKE '13%' THEN RIGHT(a.MATNR, 10) ELSE a.matnr END AS matnr,
               CASE WHEN LEN(a.charg) = 0 THEN '-' ELSE a.charg END AS batch,
               a.bwart AS mvt,
               RIGHT(a.aufnr, 9) AS po,
               c.line_descr AS LineDescr,
               a.werks,
               a.lgort,
               CASE WHEN CAST(a.MASS_1 AS DECIMAL(18, 2)) = 0 THEN CAST(a.ERFMG_1 AS DECIMAL(18, 2)) ELSE CAST(a.MASS_1 AS DECIMAL(18, 2)) END AS mass,
               CASE WHEN a.FOLLOW_BWART = '' THEN '-' ELSE a.FOLLOW_BWART END AS FollowOn,
               CASE
                   WHEN BWART = '261' AND TRIM(MATNR) LIKE 'LD%' THEN 'ใช้ flim lot ' + RIGHT(CHARG, 3) + '=' + CONVERT(NVARCHAR(MAX), ROUND(CAST(MASS_1 AS DECIMAL(18,2)) , 3, 1)) + ' kg'
                   WHEN BWART = '261' AND TRIM(MATNR) LIKE '%PEL' AND CAST(MASS_1 AS DECIMAL(18,2)) > 1000 THEN 'ยอดการผลิต261 = ' + CONVERT(NVARCHAR(MAX),TRIM(FORMAT(ROUND((CAST(MASS_1 AS DECIMAL(18,2)) / 1000), 3), '0.000'))) + ' ตัน'
                   WHEN BWART = '101' THEN 'ยอดการผลิต101 = ' + CONVERT(NVARCHAR(MAX),TRIM(FORMAT(ROUND((CAST(MASS_1 AS DECIMAL(18,2)) / 1000), 3), '0.000'))) + ' ตัน'
                   ELSE '-'
               END AS remark,
               CASE
                   WHEN FOLLOW_BWART = '979' THEN 'BIC บอก plant ว่าคำนวณ give awayได้ ' + CONVERT(NVARCHAR(MAX), MASS_1) + ' kg '
                   WHEN FOLLOW_BWART = '301' THEN 'เม็ดจำนวน' + CONVERT(NVARCHAR(MAX), MASS_1) + ' kg (แยก qc 15 kg จะถูกส่งไป repack ที่ sealroom ท้าย lot ส่งเข้า WH) '
                   ELSE '-'
               END AS remark2,
               CASE
                   WHEN FOLLOW_BWART = '979' THEN 'Give away allowance'
                   WHEN FOLLOW_BWART = '301' THEN CONVERT(NVARCHAR(MAX), MASS_1) + ' • kg for QC (repack) • Remainder to WH'
                   ELSE '-'
               END AS remark3
        FROM [getdwuv_sap].[uv_zibtrans] AS a WITH(NOLOCK)
        INNER JOIN (VALUES ('130520G1', 'HD/25kg'), ('130530G1', 'HD/Jumbo/AB'), ('130590G1', 'HD/Seabulk')) AS c (ARBPL, line_descr) ON c.ARBPL = a.ARBPL
        WHERE a.WERKS IN ('1301', '1311', '1312', '1324', '1305')
          AND (a.AUFNR LIKE '000120%' OR a.AUFNR LIKE '000121%' OR a.AUFNR LIKE '000124%' OR a.AUFNR LIKE '000128%')
          AND a.BUDAT >= '20250701'
          AND a.AUFNR LIKE '000121%'
        ORDER BY a.aufnr ASC
        """
        
        with DatabaseLoggingMiddleware("get_zibtrans_from_view", sql):
            main_logger.info("Fetching Zibtrans data from SAP view")
            result = execute_query(sql)
            main_logger.info(f"Retrieved {len(result)} Zibtrans records")
            return result
    
    def get_ibom_data(self, date: str) -> List[dict]:
        values_clause = resource_service.generate_values_clause()
        
        sql = f"""
        SELECT ROW_NUMBER() OVER (ORDER BY right(AUFNR, 9)) AS Item,
               a.budat AS Budat,
               CASE WHEN RIGHT(a.MATNR, 10) LIKE '13%' THEN RIGHT(a.MATNR, 10) ELSE TRIM(a.matnr) END AS Matnr,
               CASE WHEN LEN(a.charg) = 0 THEN '-' ELSE a.charg END AS Batch,
               a.bwart AS Mvt,
               RIGHT(a.aufnr, 9) AS Po,
               c.line_descr AS LineDescr,
               a.werks AS Werks,
               a.lgort AS Lgort,
               a.ARBPL,
               CASE WHEN CAST(a.MASS_1 AS DECIMAL(18, 2)) = 0 THEN CAST(a.ERFMG_1 AS DECIMAL(18, 2)) ELSE CAST(a.MASS_1 AS DECIMAL(18, 2)) END AS Mass,
               CASE WHEN a.FOLLOW_BWART = '' THEN '-' ELSE a.FOLLOW_BWART END AS FollowOn,
               CASE
                   WHEN BWART = '261' AND TRIM(MATNR) LIKE 'LD%' THEN 'ใช้ flim lot ' + RIGHT(CHARG, 3) + '=' + CONVERT(NVARCHAR(MAX), ROUND(CAST(MASS_1 AS DECIMAL(18,2)) , 3, 1)) + ' kg'
                   WHEN BWART = '261' AND TRIM(MATNR) LIKE '%PEL' AND CAST(MASS_1 AS DECIMAL(18,2)) > 1000 THEN 'ยอดการผลิต261 = ' + CONVERT(NVARCHAR(MAX),TRIM(FORMAT(ROUND((CAST(MASS_1 AS DECIMAL(18,2)) / 1000), 3), '0.000'))) + ' ตัน'
                   WHEN BWART = '261' AND TRIM(MATNR) LIKE '%PEL' AND CAST(MASS_1 AS DECIMAL(18,2)) < 1000 THEN 'Plant give away ' + CONVERT(NVARCHAR(MAX), MASS_1) + ' kg'
                   WHEN WERKS = '1312' AND BWART = '101' THEN 'Pagekage บรรจุในหีบห่อสำเร็จแล้ว'
                   WHEN FOLLOW_BWART = '979' THEN 'BIC give away' + CONVERT(NVARCHAR(MAX), MASS_1) + ' kg'
                   WHEN BWART = '531' AND TRIM(MATNR) LIKE '%PEL' AND FOLLOW_BWART = '' AND lgort = 'PP80' THEN 'PPEไม่ได้ทำ Follow-on'
                   WHEN BWART = '531' AND TRIM(MATNR) LIKE '%PEL' AND FOLLOW_BWART = '' AND lgort = 'PP49' THEN 'PPCไม่ได้ทำ Follow-on'
                   WHEN BWART = '531' AND TRIM(MATNR) LIKE '%PEL' AND FOLLOW_BWART = '' AND lgort = 'PP79' THEN 'PP3ไม่ได้ทำ Follow-on'
                   WHEN BWART = '531' AND TRIM(MATNR) LIKE '%PEL' AND FOLLOW_BWART = '' AND lgort = 'PP69' THEN 'PP12ไม่ได้ทำ Follow-on'
                   WHEN BWART = '531' AND TRIM(MATNR) LIKE '%PEL' AND FOLLOW_BWART = '' AND lgort = 'HD33' THEN 'HDไม่ได้ทำ Follow-on'
                   WHEN BWART = '531' AND TRIM(MATNR) LIKE 'OG%' THEN 'QC+ท้ายLot=' + CONVERT(NVARCHAR(MAX), (CAST(MASS_1 AS DECIMAL(18,2)))) + 'kg'
                   WHEN RIGHT(TRIM(MATNR), 10) = '1300000003' THEN 'ใช้ถุงจัมโบ้ ' + CONVERT(NVARCHAR(MAX), (CAST(ERFMG_1 AS DECIMAL(18,2)))) + 'ใบ'
                   WHEN RIGHT(TRIM(MATNR), 10) = '1300000452' THEN 'ใช้ถุงจัมโบ้ ' + CONVERT(NVARCHAR(MAX), (CAST(ERFMG_1 AS DECIMAL(18,2)))) + 'ใบ'
                   WHEN RIGHT(TRIM(MATNR), 10) = '1300000510' THEN 'ใช้ถุงจัมโบ้ ' + CONVERT(NVARCHAR(MAX), (CAST(ERFMG_1 AS DECIMAL(18,2)))) + 'ใบ'
                   WHEN RIGHT(TRIM(MATNR), 10) = '1300000595' THEN 'ใช้Tagเล็ก ' + CONVERT(NVARCHAR(MAX), (CAST(ERFMG_1 AS DECIMAL(18,2)))) + 'ใบ'
                   WHEN RIGHT(TRIM(MATNR), 10) = '1300000594' THEN 'ใช้Tagใหญ่ ' + CONVERT(NVARCHAR(MAX), (CAST(ERFMG_1 AS DECIMAL(18,2)))) + 'ใบ'
		   WHEN RIGHT(TRIM(MATNR), 10) = '1300000624' THEN 'ใช้ถุง seabulk 3 รู ' + CONVERT(NVARCHAR(MAX), (CAST(ERFMG_1 AS DECIMAL(18,2)))) + 'Set'
                   WHEN RIGHT(TRIM(MATNR), 10) = '1300000507' THEN 'ใช้ film hood ' + CONVERT(NVARCHAR(MAX), (CAST(MASS_1 AS DECIMAL(18,2)))) + ' kg'
                   WHEN RIGHT(TRIM(MATNR), 10) = '1300000371' THEN 'ใช้เหล็ก ' + CONVERT(NVARCHAR(MAX), (CAST(ERFMG_1 AS DECIMAL(18,2)) * 2.4)) + ' ท่อน(1ท่อน=2.4m)'
                   WHEN RIGHT(TRIM(MATNR), 10) = '1300000503' THEN 'ใช้จั้มโบ้503 = ' + CONVERT(NVARCHAR(MAX), (CAST(ERFMG_1 AS DECIMAL(18,2)))) + ' ใบ'
                   WHEN BWART = '101' THEN 'ยอดการผลิต101 = ' + CONVERT(NVARCHAR(MAX),TRIM(FORMAT(ROUND((CAST(MASS_1 AS DECIMAL(18,2)) / 1000), 3), '0.000'))) + ' ตัน'
                   WHEN LEFT(TRIM(MATNR), 10) LIKE '1600W%' THEN 'เม็ดสกปรก' + RIGHT(TRIM(MATNR), 4) + '= ' + CONVERT(NVARCHAR(MAX), (CAST(MASS_1 AS DECIMAL(18,2)))) + ' kg'
                   ELSE '-'
               END AS Remark,
               CASE
                   WHEN FOLLOW_BWART = '979' THEN 'BIC บอก plant ว่าคำนวณ give awayได้ ' + CONVERT(NVARCHAR(MAX), MASS_1) + ' kg '
                   WHEN FOLLOW_BWART = '301' THEN 'เม็ดจำนวน' + CONVERT(NVARCHAR(MAX), MASS_1) + ' kg (แยก qc 15 kg จะถูกส่งไป repack ที่ sealroom ท้าย lot ส่งเข้า WH) '
                   WHEN BWART = '261' AND TRIM(MATNR) LIKE '%PEL' AND CAST(MASS_1 AS DECIMAL(18,2)) < 1000 THEN 'Plant รับทราบค่า give away จำนวน' + CONVERT(NVARCHAR(MAX), MASS_1) + ' kg ตามที่ BIC คำนวณมา'
                   ELSE '-'
               END AS Remark2,
               CASE
                   WHEN FOLLOW_BWART = '979' THEN 'Give away allowance'
                   WHEN FOLLOW_BWART = '301' THEN CONVERT(NVARCHAR(MAX), MASS_1) + ' • kg for QC (repack) • Remainder to WH'
                   WHEN BWART = '261' AND TRIM(MATNR) LIKE '%PEL' AND CAST(MASS_1 AS DECIMAL(18,2)) < 1000 THEN 'Give away accepted by Plant'
                   ELSE '-'
               END AS Remark3
        FROM [getdwuv_sap].[uv_zibtrans] AS a WITH(NOLOCK)
        INNER JOIN (VALUES {values_clause}) AS c (ARBPL, line_descr) ON c.ARBPL = a.ARBPL
        WHERE a.WERKS IN ('1301', '1311', '1312', '1324', '1305')
          AND (a.AUFNR LIKE '000120%' OR a.AUFNR LIKE '000121%' OR a.AUFNR LIKE '000124%' OR a.AUFNR LIKE '000128%')
          AND a.BUDAT >= ?
        ORDER BY a.aufnr ASC
        """
        
        with DatabaseLoggingMiddleware("get_ibom_data", sql):
            main_logger.info(f"Fetching IBOM data for date: {date}")
            result = execute_query(sql, (date,))
            main_logger.info(f"Retrieved {len(result)} IBOM records")
            return result
    
    def get_fuel_bagging_data(self, start_date: Optional[str] = None, end_date: Optional[str] = None) -> List[dict]:
        # Calculate default dates if not provided
        if not start_date:
            first_day_last_month = (datetime.now().replace(day=1) - timedelta(days=1)).replace(day=1)
            start_date = first_day_last_month.strftime('%Y%m%d')
        if not end_date:
            end_date = (datetime.now() - timedelta(days=1)).strftime('%Y%m%d')

        main_logger.debug(f"Start date: {start_date}, End date: {end_date}")

        sql = f"""
        -- Define the complete list of all possible flnoName values
        WITH AllFlnoNames AS (
            SELECT 'PLBG-01' AS flnoName
            UNION ALL SELECT 'PLBG-02'
            UNION ALL SELECT 'PLBG-04'
            UNION ALL SELECT 'PLBG-05'
            UNION ALL SELECT 'PLBG-06'
            UNION ALL SELECT 'PLBG-07'
            UNION ALL SELECT 'PLBG-08'
            UNION ALL SELECT 'PLBG-09'
            UNION ALL SELECT 'PLBG-10'
            UNION ALL SELECT 'PLBG-11'
            UNION ALL SELECT 'PLBG-12'
            UNION ALL SELECT 'PLBG-13'
            UNION ALL SELECT 'PLBG-SPARE03'
            UNION ALL SELECT 'PLBGถังSPARE'
        ),
        AllMonths AS (
            SELECT DISTINCT
                FORMAT(TRY_CAST(cpudt_mkpf AS date), 'MMM') AS [Month],
                CAST(FORMAT(TRY_CAST(cpudt_mkpf AS date), 'MM') AS INT) AS MonthNumber
            FROM [getdwuv_sap].[uv_mseg]
            WHERE cpudt_mkpf BETWEEN '{start_date}' AND '{end_date}'
        ),
        MonthFlnoNameGrid AS (
            SELECT
                m.[Month],
                m.MonthNumber,
                f.flnoName
            FROM AllMonths m
            CROSS JOIN AllFlnoNames f
        ),
        ProcessedData AS (
            SELECT
                (CASE
                    WHEN TRIM(a.WEMPF) LIKE '%SPARE%' AND TRIM(a.WEMPF) LIKE '%3%' THEN 'PLBG-SPARE03'
                    WHEN TRIM(a.WEMPF) LIKE '%PLBG%' AND TRIM(a.WEMPF) LIKE '%18%' THEN 'PLBG-18'
                    -- ...existing case conditions...
                    ELSE TRIM(a.WEMPF)
                END) AS flnoName,
                FORMAT(TRY_CAST(a.cpudt_mkpf AS date), 'MMM') AS [Month],
                CAST(FORMAT(TRY_CAST(a.cpudt_mkpf AS date), 'MM') AS INT) AS MonthNumber,
                CAST(a.ERFMG AS float) AS Litre,
                CAST(a.[DMBTR] AS float) AS THB
            FROM [getdwuv_sap].[uv_mseg] AS a
            WHERE
                bwart IN ('933')
                AND a.matnr = 'HSD (B7)A'
                AND a.werks = '1102'
                AND a.kostl IN ('0010111202', '0010111203', '0010111204', '0010111205', '0010111201', '0010111206')
                AND a.cpudt_mkpf BETWEEN '{start_date}' AND '{end_date}'
        )
        SELECT
            g.[Month],
            g.flnoName,
            ISNULL(SUM(p.Litre), 0) AS TotalLitre,
            ISNULL(SUM(p.THB), 0) AS TotalTHB
        FROM MonthFlnoNameGrid g
        LEFT JOIN ProcessedData p ON g.[Month] = p.[Month] AND g.flnoName = p.flnoName
        GROUP BY
            g.[Month],
            g.MonthNumber,
            g.flnoName
        ORDER BY
            g.MonthNumber,
            g.flnoName
        """

        main_logger.debug(f"Executing SQL query: {sql}")

        with DatabaseLoggingMiddleware("get_fuel_bagging_data", sql):
            main_logger.info(f"Fetching fuel bagging data from {start_date} to {end_date}")
            result = execute_query(sql)
            main_logger.info(f"Retrieved {len(result)} fuel bagging records")
            main_logger.debug(f"Query result: {result}")
            return result
    
    def get_fuel_sasb(self, start_date: str, end_date: str) -> List[dict]:
        sql = f"""
        WITH FuelDataSASB AS (
            SELECT
                CASE
                    WHEN TRIM(a.WEMPF) LIKE '%SPARE%' THEN 'SPARE-BG02'
                    WHEN TRIM(a.WEMPF) LIKE '%18%' THEN 'PLBG-18'
                    -- ...existing case conditions...
                    ELSE UPPER(TRIM(a.WEMPF))
                END AS flnoName,
                YEAR(CONVERT(DATETIME, a.CPUDT_MKPF, 112)) AS [year],
                MONTH(CONVERT(DATETIME, a.CPUDT_MKPF, 112)) AS [month],
                FORMAT(CONVERT(DATE, a.CPUDT_MKPF, 112), 'MMM') AS [MonthName],
                CAST(a.ERFMG AS float) AS Litre,
                CAST(a.DMBTR AS float) AS THB
            FROM [getdwuv_sap].[uv_mseg] AS a
            WHERE a.bwart IN ('933')
              AND a.matnr = 'HSD (B7)A'
              AND a.werks = '1102'
              AND a.kostl IN ('0010126300')
              AND a.cpudt_mkpf BETWEEN '{start_date}' AND '{end_date}'
        )
        SELECT
            [year], [MonthName], flnoName,
            SUM(Litre) AS Litre, SUM(THB) AS THB
        FROM FuelDataSASB
        GROUP BY [year], [month], [MonthName], flnoName
        ORDER BY [year], [month], flnoName
        """
        with DatabaseLoggingMiddleware("get_fuel_sasb", sql):
            result = execute_query(sql)
            return result
# Global instance
data_access = DataAccess()
