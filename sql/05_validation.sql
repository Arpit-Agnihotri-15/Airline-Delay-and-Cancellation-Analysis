-- ============================================================================
-- 05_validation.sql
-- Post-Load Star Schema Integrity & Analytical Rule Validation (Oracle SQL)
-- ============================================================================

-- 1. Row Counts Across Star Schema Tables
SELECT 'DIM_AIRLINE' AS Table_Name, COUNT(*) AS Row_Count FROM DIM_AIRLINE
UNION ALL
SELECT 'DIM_AIRPORT', COUNT(*) FROM DIM_AIRPORT
UNION ALL
SELECT 'DIM_DATE', COUNT(*) FROM DIM_DATE
UNION ALL
SELECT 'FACT_FLIGHTS', COUNT(*) FROM FACT_FLIGHTS;

-- 2. Referential Integrity (Orphan Foreign Key Check - Expect 0 on all)
SELECT
    SUM(CASE WHEN d.Date_Key IS NULL THEN 1 ELSE 0 END)    AS Orphan_Date_Keys,
    SUM(CASE WHEN a.Airline_Key IS NULL THEN 1 ELSE 0 END) AS Orphan_Airline_Keys,
    SUM(CASE WHEN o.Airport_Key IS NULL THEN 1 ELSE 0 END) AS Orphan_Origin_Keys,
    SUM(CASE WHEN t.Airport_Key IS NULL THEN 1 ELSE 0 END) AS Orphan_Dest_Keys
FROM FACT_FLIGHTS f
LEFT JOIN DIM_DATE d    ON f.Date_Key = d.Date_Key
LEFT JOIN DIM_AIRLINE a ON f.Airline_Key = a.Airline_Key
LEFT JOIN DIM_AIRPORT o ON f.Origin_Airport_Key = o.Airport_Key
LEFT JOIN DIM_AIRPORT t ON f.Destination_Airport_Key = t.Airport_Key;

-- 3. Cancelled Flights Retention & NULL Arrival Delay Preservation
SELECT
    COUNT(*)                                                                  AS Total_Scheduled_Flights,
    SUM(CASE WHEN Cancelled = 0 THEN 1 ELSE 0 END)                            AS Completed_Flights,
    SUM(Cancelled)                                                            AS Cancelled_Flights,
    ROUND(SUM(Cancelled) * 100.0 / NULLIF(COUNT(*), 0), 3)                    AS Cancellation_Rate_Pct,
    SUM(CASE WHEN Cancelled = 1 AND Arrival_Delay IS NULL THEN 1 ELSE 0 END)  AS Cancelled_Null_Arr_Delay,
    SUM(CASE WHEN Cancelled = 1 AND Arrival_Delay = 0 THEN 1 ELSE 0 END)      AS Cancelled_Zero_Arr_Delay
FROM FACT_FLIGHTS;

-- 4. Negative Delay Preservation & Overnight Flight Validation
SELECT
    SUM(CASE WHEN Departure_Delay < 0 THEN 1 ELSE 0 END)                                         AS Negative_Dep_Delays,
    SUM(CASE WHEN Arrival_Delay < 0 THEN 1 ELSE 0 END)                                           AS Negative_Arr_Delays,
    SUM(CASE WHEN TRUNC(Scheduled_Arrival) > TRUNC(Scheduled_Departure) THEN 1 ELSE 0 END)       AS Overnight_Scheduled_Flights,
    SUM(CASE WHEN Actual_Arrival IS NOT NULL AND Actual_Departure IS NOT NULL
             AND TRUNC(Actual_Arrival) > TRUNC(Actual_Departure) THEN 1 ELSE 0 END)              AS Overnight_Actual_Flights
FROM FACT_FLIGHTS;

-- 5. Domain Range Sanity Checks
SELECT
    MIN(Departure_Delay) AS Min_Dep_Delay,
    MAX(Departure_Delay) AS Max_Dep_Delay,
    MIN(Arrival_Delay)   AS Min_Arr_Delay,
    MAX(Arrival_Delay)   AS Max_Arr_Delay,
    MIN(Distance)        AS Min_Distance,
    MAX(Distance)        AS Max_Distance
FROM FACT_FLIGHTS;
