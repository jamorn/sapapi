-- Define the complete list of all possible flnoName values
DECLARE @start_date NVARCHAR(8);
DECLARE @end_date NVARCHAR(8);

-- Set default values for start_date and end_date if not provided
SET @start_date = ISNULL(@start_date, FORMAT(DATEADD(MONTH, -1, DATEFROMPARTS(YEAR(GETDATE()), MONTH(GETDATE()), 1)), 'yyyyMMdd'));
SET @end_date = ISNULL(@end_date, FORMAT(DATEADD(DAY, -1, GETDATE()), 'yyyyMMdd'));

SET @start_date = '20250101';
SET @end_date = '20250730';
-- Define the complete list of all possible flnoName values
-- สร้าง Common Table Expression (CTE) ชื่อ AllFlnoNames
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
-- Create a list of all months from the original data
-- สร้าง CTE ชื่อ AllMonths ที่ดึงรายการเดือนที่ไม่ซ้ำกันจากข้อมูลดิบในช่วงวันที่ที่กำหนด จาก BETWEEN @start_date AND @end_date
AllMonths AS (
    SELECT DISTINCT
        FORMAT(TRY_CAST(cpudt_mkpf AS date), 'MMM') AS [Month],
        CAST(FORMAT(TRY_CAST(cpudt_mkpf AS date), 'MM') AS INT) AS MonthNumber
    FROM [getdwuv_sap].[uv_mseg]
    WHERE cpudt_mkpf BETWEEN @start_date AND @end_date
),
-- Create a complete grid of all possible Month and flnoName combinations
MonthFlnoNameGrid AS (
    SELECT
        m.[Month],
        m.MonthNumber,
        f.flnoName
    FROM AllMonths m
    CROSS JOIN AllFlnoNames f
),
-- Your original query to process the raw data
ProcessedData AS (
    SELECT
        (CASE
            WHEN TRIM(a.WEMPF) LIKE '%SPARE%' AND TRIM(a.WEMPF) LIKE '%3%' THEN 'PLBG-SPARE03'
            WHEN TRIM(a.WEMPF) LIKE '%PLBG%' AND TRIM(a.WEMPF) LIKE '%18%' THEN 'PLBG-18'
            WHEN TRIM(a.WEMPF) LIKE '%PLBG%' AND TRIM(a.WEMPF) LIKE '%17%' THEN 'PLBG-17'
            WHEN TRIM(a.WEMPF) LIKE '%PLBG%' AND TRIM(a.WEMPF) LIKE '%16%' THEN 'PLBG-16'
            WHEN TRIM(a.WEMPF) LIKE '%PLBG%' AND TRIM(a.WEMPF) LIKE '%15%' THEN 'PLBG-15'
            WHEN TRIM(a.WEMPF) LIKE '%PLBG%' AND TRIM(a.WEMPF) LIKE '%14%' THEN 'PLBG-14'
            WHEN TRIM(a.WEMPF) LIKE '%PLBG%' AND TRIM(a.WEMPF) LIKE '%13%' THEN 'PLBG-13'
            WHEN TRIM(a.WEMPF) LIKE '%PLBG%' AND TRIM(a.WEMPF) LIKE '%12%' THEN 'PLBG-12'
            WHEN TRIM(a.WEMPF) LIKE '%PLBG%' AND TRIM(a.WEMPF) LIKE '%11%' THEN 'PLBG-11'
            WHEN TRIM(a.WEMPF) LIKE '%PLBG%' AND TRIM(a.WEMPF) LIKE '%10%' THEN 'PLBG-10'
            WHEN TRIM(a.WEMPF) LIKE '%PLBG%' AND TRIM(a.WEMPF) LIKE '%9%' THEN 'PLBG-09'
            WHEN TRIM(a.WEMPF) LIKE '%PLBG%' AND TRIM(a.WEMPF) LIKE '%8%' THEN 'PLBG-08'
            WHEN TRIM(a.WEMPF) LIKE '%PLBG%' AND TRIM(a.WEMPF) LIKE '%7%' THEN 'PLBG-07'
            WHEN TRIM(a.WEMPF) LIKE '%PLBG%' AND TRIM(a.WEMPF) LIKE '%6%' THEN 'PLBG-06'
            WHEN TRIM(a.WEMPF) LIKE '%PLBG%' AND TRIM(a.WEMPF) LIKE '%5%' THEN 'PLBG-05'
            WHEN TRIM(a.WEMPF) LIKE '%PLBG%' AND TRIM(a.WEMPF) LIKE '%4%' THEN 'PLBG-04'
            WHEN TRIM(a.WEMPF) LIKE '%PLGB%' AND TRIM(a.WEMPF) LIKE '%5%' THEN 'PLBG-05'
            WHEN TRIM(a.WEMPF) LIKE '%PLGB%' AND TRIM(a.WEMPF) LIKE '%4%' THEN 'PLBG-04'
            WHEN TRIM(a.WEMPF) LIKE '%PLBG%' AND TRIM(a.WEMPF) LIKE '%2%' THEN 'PLBG-02'
            WHEN TRIM(a.WEMPF) LIKE '%PLBG%' AND TRIM(a.WEMPF) LIKE '%1%' THEN 'PLBG-01'
            WHEN TRIM(a.WEMPF) LIKE '%ถังSPARE%' THEN 'PLBGถังSPARE'
            WHEN TRIM(a.WEMPF) LIKE '%PLBG SPARE%' THEN 'PLBGถังSPARE'
            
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
        AND a.cpudt_mkpf BETWEEN @start_date AND @end_date
)
-- Left join the complete grid with your processed data and aggregate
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
    g.flnoName;

	/*

หัวใจสำคัญอยู่ที่ขั้นตอนนี้โค้ดจะใช้ CROSS JOIN ระหว่าง AllMonths กับ AllFlnoNames เพื่อสร้าง MonthFlnoNameGrid ซึ่งเป็นตาราง "ตะแกรง" (grid) ที่มีทุกๆ การจับคู่ที่เป็นไปได้ของทุกเดือนและทุก flnoName

ตัวอย่าง:

ถ้ามี 3 เดือน (ม.ค., ก.พ., มี.ค.)

ถ้ามี 10 flnoName (PLBG-01, PLBG-02, ...)

CROSS JOIN จะสร้าง 3 x 10 = 30 แถว ที่มีครบทุกคู่ เช่น (ม.ค., PLBG-01), (ม.ค., PLBG-02), ..., (มี.ค., PLBG-10)

# การรวมข้อมูลเข้ากับตารางที่ครบถ้วน

สุดท้าย โค้ดจะใช้ `LEFT JOIN` เพื่อนำข้อมูลจาก `ProcessedData` (ข้อมูลที่มีอยู่จริง) มาเชื่อมกับ `MonthFlnoNameGrid` ที่สร้างไว้

  * สำหรับทุกๆ แถวใน `MonthFlnoNameGrid` ที่มีข้อมูลตรงกันใน `ProcessedData` (เช่น `Month` และ `flnoName` ตรงกัน) ข้อมูล `TotalLitre` และ `TotalTHB` ก็จะถูกดึงมาตามปกติ
  * สำหรับแถวใน `MonthFlnoNameGrid` ที่ไม่มีข้อมูลตรงกันใน `ProcessedData` (เช่น เดือน 5 กับ `PLBG-10`) `LEFT JOIN` จะใส่ค่า `NULL` ให้กับคอลัมน์ `TotalLitre` และ `TotalTHB`

##  การแสดงผลลัพธ์สุดท้าย

หลังจาก `LEFT JOIN` แล้ว โค้ดจะใช้ `ISNULL(SUM(p.Litre), 0)` และ `ISNULL(SUM(p.THB), 0)` เพื่อเปลี่ยนค่า `NULL` ที่เกิดขึ้นจากแถวที่ไม่มีข้อมูลให้กลายเป็น `0` ก่อนที่จะแสดงผลลัพธ์สุดท้าย ทำให้คุณได้รายงานที่มี `flnoName` ครบทุกตัวในทุกเดือน โดยมีค่าเป็น `0` ในรายการที่ไม่มีข้อมูลจริงๆ

สรุปสุดท้าย คือ ในทุกๆเดือนจะต้องมี patturn แบบนี้
PLBG-01
PLBG-02
PLBG-04
PLBG-05
PLBG-06
PLBG-07
PLBG-08
PLBG-09
PLBG-10
PLBG-11
PLBG-12
PLBG-13
PLBG-SPARE03
PLBGถังSPARE


# แต่บางเดือนทีหายไป ไม่ครบตาม patturn ที่กำหนดไว้ จึงเขียนแก้ปัญหาเพื่อปิดช่องว่างค่าที่หายไป
*/