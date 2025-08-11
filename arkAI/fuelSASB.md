DECLARE @start_date NVARCHAR(8) = '20250101';
DECLARE @end_date NVARCHAR(8) = '20250730';

WITH FuelDataSASB AS (
    SELECT
        (
            CASE
                WHEN TRIM(a.WEMPF) LIKE '%SPARE%' THEN 'SPARE-BG02'
                WHEN TRIM(a.WEMPF) LIKE '%18%' THEN 'PLBG-18'
                WHEN TRIM(a.WEMPF) LIKE '%17%' THEN 'PLBG-17'
                WHEN TRIM(a.WEMPF) LIKE '%16%' THEN 'PLBG-16'
                WHEN TRIM(a.WEMPF) LIKE '%15%' THEN 'PLBG-15'
                WHEN TRIM(a.WEMPF) LIKE '%14%' THEN 'PLBG-14'
                WHEN TRIM(a.WEMPF) LIKE '%ถังอะไหล่%' THEN 'SASBถังSPARE'
                ELSE UPPER(TRIM(a.WEMPF))
            END
        ) AS flnoName,
        YEAR(CONVERT(DATETIME, a.CPUDT_MKPF, 112)) AS [year],
        MONTH(CONVERT(DATETIME, a.CPUDT_MKPF, 112)) AS [month],
        FORMAT(CONVERT(DATE, a.CPUDT_MKPF, 112), 'MMM') AS [MonthName],
        CAST(a.ERFMG AS float) AS Litre,
        CAST(a.DMBTR AS float) AS THB
    FROM
        [getdwuv_sap].[uv_mseg] AS a
    WHERE
        a.bwart IN ('933')
        AND a.matnr = 'HSD (B7)A'
        AND a.werks = '1102'
        AND a.kostl IN ('0010126300')
        AND a.cpudt_mkpf BETWEEN @start_date AND @end_date
)
SELECT
    [year],
    [MonthName],
    flnoName,
    SUM(Litre) AS Litre,
    SUM(THB) AS THB
FROM FuelDataSASB
GROUP BY
    [year],
    [month],
    [MonthName],
    flnoName
ORDER BY
    [year],
    [month],
    flnoName;

-- Updated Summary and Implementation Instructions
-- Summary:
-- This SQL query calculates the total fuel usage (Litre) and cost (THB) grouped by year, month, and flnoName.
-- It uses a Common Table Expression (CTE) named FuelDataSASB to preprocess data from the [getdwuv_sap].[uv_mseg] table.
-- The query applies filters for specific conditions such as bwart, matnr, werks, kostl, and a date range.

-- Implementation Instructions:
-- 1. Create a method `get_fuel_sasb()` in `data_access.py`:
--    - Use this SQL query as the core logic.
--    - Accept `start_date` and `end_date` as parameters.
--    - Log the query execution using `DatabaseLoggingMiddleware`.
-- 2. Add a method in the service layer (e.g., `fuel_service.py`):
--    - Call `get_fuel_sasb()` from `data_access.py`.
--    - Handle any additional business logic if needed.
-- 3. Define a new API endpoint in the router (e.g., `fuel.py`):
--    - Create an endpoint `/api/fuel/sasb`.
--    - Call the service layer method and return the data as JSON.
-- 4. Ensure proper logging and error handling in all layers.
-- 5. Test the endpoint to validate functionality and data accuracy.

-- Additional Context:
-- Dependencies Installed:
-- 1. ODBC Driver: ODBC Driver 17 for SQL Server is used for database connectivity.
-- 2. Python Packages:
--    - `pyodbc`: For executing SQL queries.
--    - `fastapi`: For building the API framework.
--    - `uvicorn`: For running the FastAPI application.
--    - `pydantic`: For data validation and parsing.
--    - `sqlalchemy`: For ORM and database interactions.
-- 3. Middleware:
--    - `DatabaseLoggingMiddleware`: Used for logging SQL query execution and debugging.

-- Ensure these dependencies are installed and configured properly before implementing the new functionality.