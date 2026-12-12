-- ============================================================================
-- 06_analytical_queries.sql
-- Comprehensive Oracle SQL Analytical Queries for Airline Delays & Cancellations
-- ============================================================================

-- ----------------------------------------------------------------------------
-- 0. EXECUTIVE OVERALL KPI SUMMARY
-- ----------------------------------------------------------------------------
SELECT
    COUNT(*)                                                                                   AS Total_Flights,
    SUM(CASE WHEN Cancelled = 0 THEN 1 ELSE 0 END)                                             AS Completed_Flights,
    SUM(Cancelled)                                                                             AS Cancelled_Flights,
    ROUND(SUM(Cancelled) * 100.0 / NULLIF(COUNT(*), 0), 3)                                     AS Cancellation_Rate_Pct,
    ROUND(AVG(CASE WHEN Cancelled = 0 THEN Departure_Delay END), 2)                            AS Avg_Departure_Delay_Min,
    ROUND(AVG(CASE WHEN Cancelled = 0 THEN Arrival_Delay END), 2)                              AS Avg_Arrival_Delay_Min,
    ROUND(
        SUM(CASE WHEN Cancelled = 0 AND Arrival_Delay < 15 THEN 1 ELSE 0 END) * 100.0 /
        NULLIF(COUNT(CASE WHEN Cancelled = 0 THEN Arrival_Delay END), 0),
        2
    )                                                                                          AS On_Time_Performance_Pct,
    ROUND(
        SUM(CASE WHEN Cancelled = 0 AND Arrival_Delay < 0 THEN 1 ELSE 0 END) * 100.0 /
        NULLIF(COUNT(CASE WHEN Cancelled = 0 THEN Arrival_Delay END), 0),
        2
    )                                                                                          AS Early_Arrival_Pct
FROM FACT_FLIGHTS;

-- ----------------------------------------------------------------------------
-- 1. AIRLINE PERFORMANCE & RANKING
-- ----------------------------------------------------------------------------
SELECT
    a.Airline_Code,
    a.Airline_Name,
    COUNT(*)                                                                                   AS Total_Flights,
    SUM(CASE WHEN f.Cancelled = 0 THEN 1 ELSE 0 END)                                           AS Completed_Flights,
    SUM(f.Cancelled)                                                                           AS Cancelled_Flights,
    ROUND(SUM(f.Cancelled) * 100.0 / NULLIF(COUNT(*), 0), 2)                                   AS Cancellation_Rate_Pct,
    ROUND(AVG(CASE WHEN f.Cancelled = 0 THEN f.Departure_Delay END), 2)                        AS Avg_Departure_Delay_Min,
    ROUND(AVG(CASE WHEN f.Cancelled = 0 THEN f.Arrival_Delay END), 2)                          AS Avg_Arrival_Delay_Min,
    ROUND(
        SUM(CASE WHEN f.Cancelled = 0 AND f.Arrival_Delay < 15 THEN 1 ELSE 0 END) * 100.0 /
        NULLIF(COUNT(CASE WHEN f.Cancelled = 0 THEN f.Arrival_Delay END), 0),
        2
    )                                                                                          AS On_Time_Performance_Pct,
    RANK() OVER (ORDER BY AVG(CASE WHEN f.Cancelled = 0 THEN f.Arrival_Delay END) DESC)        AS Delay_Worst_Rank
FROM FACT_FLIGHTS f
JOIN DIM_AIRLINE a ON f.Airline_Key = a.Airline_Key
GROUP BY a.Airline_Code, a.Airline_Name
ORDER BY Avg_Arrival_Delay_Min DESC;

-- ----------------------------------------------------------------------------
-- 2A. ORIGIN AIRPORT DELAY & CANCELLATION PERFORMANCE (Minimum 1,000 Flights)
-- ----------------------------------------------------------------------------
SELECT
    ap.Airport_Code,
    ap.Airport_Name,
    ap.City,
    ap.State,
    COUNT(*)                                                                                   AS Total_Departures,
    SUM(f.Cancelled)                                                                           AS Cancelled_Departures,
    ROUND(SUM(f.Cancelled) * 100.0 / NULLIF(COUNT(*), 0), 2)                                   AS Cancellation_Rate_Pct,
    ROUND(AVG(CASE WHEN f.Cancelled = 0 THEN f.Departure_Delay END), 2)                        AS Avg_Departure_Delay_Min,
    RANK() OVER (ORDER BY AVG(CASE WHEN f.Cancelled = 0 THEN f.Departure_Delay END) DESC)      AS Worst_Origin_Rank
FROM FACT_FLIGHTS f
JOIN DIM_AIRPORT ap ON f.Origin_Airport_Key = ap.Airport_Key
GROUP BY ap.Airport_Code, ap.Airport_Name, ap.City, ap.State
HAVING COUNT(*) >= 1000
ORDER BY Avg_Departure_Delay_Min DESC
FETCH FIRST 15 ROWS ONLY;

-- ----------------------------------------------------------------------------
-- 2B. DESTINATION AIRPORT DELAY PERFORMANCE (Minimum 1,000 Flights)
-- ----------------------------------------------------------------------------
SELECT
    ap.Airport_Code,
    ap.Airport_Name,
    ap.City,
    ap.State,
    COUNT(*)                                                                                   AS Total_Arrivals,
    SUM(f.Cancelled)                                                                           AS Cancelled_Arrivals,
    ROUND(SUM(f.Cancelled) * 100.0 / NULLIF(COUNT(*), 0), 2)                                   AS Cancellation_Rate_Pct,
    ROUND(AVG(CASE WHEN f.Cancelled = 0 THEN f.Arrival_Delay END), 2)                          AS Avg_Arrival_Delay_Min,
    RANK() OVER (ORDER BY AVG(CASE WHEN f.Cancelled = 0 THEN f.Arrival_Delay END) DESC)        AS Worst_Dest_Rank
FROM FACT_FLIGHTS f
JOIN DIM_AIRPORT ap ON f.Destination_Airport_Key = ap.Airport_Key
GROUP BY ap.Airport_Code, ap.Airport_Name, ap.City, ap.State
HAVING COUNT(*) >= 1000
ORDER BY Avg_Arrival_Delay_Min DESC
FETCH FIRST 15 ROWS ONLY;

-- ----------------------------------------------------------------------------
-- 3A. MONTHLY FLIGHT VOLUME, DELAYS & CANCELLATION TRENDS
-- ----------------------------------------------------------------------------
SELECT
    d.Year,
    d.Month,
    d.Month_Name,
    COUNT(*)                                                                                   AS Total_Flights,
    SUM(CASE WHEN f.Cancelled = 0 THEN 1 ELSE 0 END)                                           AS Completed_Flights,
    SUM(f.Cancelled)                                                                           AS Cancelled_Flights,
    ROUND(SUM(f.Cancelled) * 100.0 / NULLIF(COUNT(*), 0), 2)                                   AS Cancellation_Rate_Pct,
    ROUND(AVG(CASE WHEN f.Cancelled = 0 THEN f.Departure_Delay END), 2)                        AS Avg_Departure_Delay_Min,
    ROUND(AVG(CASE WHEN f.Cancelled = 0 THEN f.Arrival_Delay END), 2)                          AS Avg_Arrival_Delay_Min,
    ROUND(
        SUM(CASE WHEN f.Cancelled = 0 AND f.Arrival_Delay < 15 THEN 1 ELSE 0 END) * 100.0 /
        NULLIF(COUNT(CASE WHEN f.Cancelled = 0 THEN f.Arrival_Delay END), 0),
        2
    )                                                                                          AS On_Time_Performance_Pct
FROM FACT_FLIGHTS f
JOIN DIM_DATE d ON f.Date_Key = d.Date_Key
GROUP BY d.Year, d.Month, d.Month_Name
ORDER BY d.Year, d.Month;

-- ----------------------------------------------------------------------------
-- 3B. SEASONAL DELAY & CANCELLATION PATTERNS
-- ----------------------------------------------------------------------------
SELECT
    CASE
        WHEN d.Month IN (12, 1, 2) THEN 'Winter'
        WHEN d.Month IN (3, 4, 5)  THEN 'Spring'
        WHEN d.Month IN (6, 7, 8)  THEN 'Summer'
        ELSE 'Fall'
    END                                                                                        AS Season,
    COUNT(*)                                                                                   AS Total_Flights,
    SUM(f.Cancelled)                                                                           AS Cancelled_Flights,
    ROUND(SUM(f.Cancelled) * 100.0 / NULLIF(COUNT(*), 0), 2)                                   AS Cancellation_Rate_Pct,
    ROUND(AVG(CASE WHEN f.Cancelled = 0 THEN f.Departure_Delay END), 2)                        AS Avg_Departure_Delay_Min,
    ROUND(AVG(CASE WHEN f.Cancelled = 0 THEN f.Arrival_Delay END), 2)                          AS Avg_Arrival_Delay_Min
FROM FACT_FLIGHTS f
JOIN DIM_DATE d ON f.Date_Key = d.Date_Key
GROUP BY
    CASE
        WHEN d.Month IN (12, 1, 2) THEN 'Winter'
        WHEN d.Month IN (3, 4, 5)  THEN 'Spring'
        WHEN d.Month IN (6, 7, 8)  THEN 'Summer'
        ELSE 'Fall'
    END
ORDER BY Avg_Arrival_Delay_Min DESC;

-- ----------------------------------------------------------------------------
-- 4. ROUTE ANALYSIS & TOP FIVE WORST ROUTES (Minimum 500 Scheduled Flights)
-- ----------------------------------------------------------------------------
SELECT
    orig.Airport_Code || '-' || dest.Airport_Code                                              AS Route_Code,
    orig.City || ', ' || orig.State                                                            AS Origin_City,
    dest.City || ', ' || dest.State                                                            AS Dest_City,
    COUNT(*)                                                                                   AS Total_Flights,
    SUM(f.Cancelled)                                                                           AS Cancelled_Flights,
    ROUND(SUM(f.Cancelled) * 100.0 / NULLIF(COUNT(*), 0), 2)                                   AS Cancellation_Rate_Pct,
    ROUND(AVG(CASE WHEN f.Cancelled = 0 THEN f.Departure_Delay END), 2)                        AS Avg_Departure_Delay_Min,
    ROUND(AVG(CASE WHEN f.Cancelled = 0 THEN f.Arrival_Delay END), 2)                          AS Avg_Arrival_Delay_Min,
    ROUND(AVG(f.Distance), 0)                                                                  AS Route_Distance_Miles
FROM FACT_FLIGHTS f
JOIN DIM_AIRPORT orig ON f.Origin_Airport_Key = orig.Airport_Key
JOIN DIM_AIRPORT dest ON f.Destination_Airport_Key = dest.Airport_Key
GROUP BY
    orig.Airport_Code, orig.City, orig.State,
    dest.Airport_Code, dest.City, dest.State
HAVING COUNT(*) >= 500
ORDER BY Avg_Arrival_Delay_Min DESC
FETCH FIRST 5 ROWS ONLY;

-- ----------------------------------------------------------------------------
-- 5A. ARRIVAL DELAY DISTRIBUTION BUCKETS
-- ----------------------------------------------------------------------------
SELECT
    CASE
        WHEN Cancelled = 1                    THEN 'Cancelled'
        WHEN Diverted = 1 OR Arrival_Delay IS NULL THEN 'Diverted / Missing Delay'
        WHEN Arrival_Delay < 0                THEN 'Early (< 0 min)'
        WHEN Arrival_Delay < 15               THEN 'On-Time (0-14 min)'
        WHEN Arrival_Delay < 60               THEN 'Minor Delay (15-59 min)'
        WHEN Arrival_Delay < 180              THEN 'Moderate Delay (60-179 min)'
        ELSE 'Severe Delay (180+ min)'
    END                                                                                        AS Delay_Category,
    COUNT(*)                                                                                   AS Flight_Count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2)                                         AS Share_Pct
FROM FACT_FLIGHTS
GROUP BY
    CASE
        WHEN Cancelled = 1                    THEN 'Cancelled'
        WHEN Diverted = 1 OR Arrival_Delay IS NULL THEN 'Diverted / Missing Delay'
        WHEN Arrival_Delay < 0                THEN 'Early (< 0 min)'
        WHEN Arrival_Delay < 15               THEN 'On-Time (0-14 min)'
        WHEN Arrival_Delay < 60               THEN 'Minor Delay (15-59 min)'
        WHEN Arrival_Delay < 180              THEN 'Moderate Delay (60-179 min)'
        ELSE 'Severe Delay (180+ min)'
    END
ORDER BY Flight_Count DESC;

-- ----------------------------------------------------------------------------
-- 5B. CANCELLATION REASONS BREAKDOWN
-- ----------------------------------------------------------------------------
SELECT
    NVL(Cancellation_Reason, 'Unspecified')                                                    AS Cancellation_Reason,
    COUNT(*)                                                                                   AS Cancelled_Count,
    ROUND(COUNT(*) * 100.0 / NULLIF(SUM(COUNT(*)) OVER (), 0), 2)                              AS Share_Of_Cancellations_Pct
FROM FACT_FLIGHTS
WHERE Cancelled = 1
GROUP BY NVL(Cancellation_Reason, 'Unspecified')
ORDER BY Cancelled_Count DESC;

-- ----------------------------------------------------------------------------
-- 5C. SHORT-DISTANCE VS LONG-DISTANCE DELAY PERFORMANCE
-- ----------------------------------------------------------------------------
SELECT
    CASE
        WHEN Distance < 500   THEN 'Short-Haul (< 500 mi)'
        WHEN Distance < 1500  THEN 'Medium-Haul (500-1,499 mi)'
        ELSE 'Long-Haul (1,500+ mi)'
    END                                                                                        AS Distance_Band,
    COUNT(*)                                                                                   AS Total_Flights,
    SUM(Cancelled)                                                                             AS Cancelled_Flights,
    ROUND(SUM(Cancelled) * 100.0 / NULLIF(COUNT(*), 0), 2)                                     AS Cancellation_Rate_Pct,
    ROUND(AVG(CASE WHEN Cancelled = 0 THEN Departure_Delay END), 2)                            AS Avg_Departure_Delay_Min,
    ROUND(AVG(CASE WHEN Cancelled = 0 THEN Arrival_Delay END), 2)                              AS Avg_Arrival_Delay_Min
FROM FACT_FLIGHTS
GROUP BY
    CASE
        WHEN Distance < 500   THEN 'Short-Haul (< 500 mi)'
        WHEN Distance < 1500  THEN 'Medium-Haul (500-1,499 mi)'
        ELSE 'Long-Haul (1,500+ mi)'
    END
ORDER BY Avg_Arrival_Delay_Min DESC;
