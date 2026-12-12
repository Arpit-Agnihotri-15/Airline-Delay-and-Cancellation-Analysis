-- ============================================================================
-- 07_create_views.sql
-- Reusable Power BI & Reporting Views (Oracle SQL)
-- ============================================================================

CREATE OR REPLACE VIEW VW_EXECUTIVE_KPI_SUMMARY AS
SELECT
    COUNT(*)                                                                                   AS Total_Flights,
    SUM(CASE WHEN Cancelled = 0 THEN 1 ELSE 0 END)                                             AS Completed_Flights,
    SUM(Cancelled)                                                                             AS Cancelled_Flights,
    ROUND(SUM(Cancelled) * 100.0 / NULLIF(COUNT(*), 0), 2)                                     AS Cancellation_Rate_Pct,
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

CREATE OR REPLACE VIEW VW_AIRLINE_PERFORMANCE AS
SELECT
    a.Airline_Key,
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
    ROUND(
        SUM(CASE WHEN f.Cancelled = 0 AND f.Arrival_Delay < 0 THEN 1 ELSE 0 END) * 100.0 /
        NULLIF(COUNT(CASE WHEN f.Cancelled = 0 THEN f.Arrival_Delay END), 0),
        2
    )                                                                                          AS Early_Arrival_Pct
FROM FACT_FLIGHTS f
JOIN DIM_AIRLINE a ON f.Airline_Key = a.Airline_Key
GROUP BY a.Airline_Key, a.Airline_Code, a.Airline_Name;

CREATE OR REPLACE VIEW VW_ORIGIN_AIRPORT_PERFORMANCE AS
SELECT
    ap.Airport_Key,
    ap.Airport_Code,
    ap.Airport_Name,
    ap.City,
    ap.State,
    COUNT(*)                                                                                   AS Total_Departures,
    SUM(CASE WHEN f.Cancelled = 0 THEN 1 ELSE 0 END)                                           AS Completed_Departures,
    SUM(f.Cancelled)                                                                           AS Cancelled_Departures,
    ROUND(SUM(f.Cancelled) * 100.0 / NULLIF(COUNT(*), 0), 2)                                   AS Cancellation_Rate_Pct,
    ROUND(AVG(CASE WHEN f.Cancelled = 0 THEN f.Departure_Delay END), 2)                        AS Avg_Departure_Delay_Min
FROM FACT_FLIGHTS f
JOIN DIM_AIRPORT ap ON f.Origin_Airport_Key = ap.Airport_Key
GROUP BY ap.Airport_Key, ap.Airport_Code, ap.Airport_Name, ap.City, ap.State;

CREATE OR REPLACE VIEW VW_DEST_AIRPORT_PERFORMANCE AS
SELECT
    ap.Airport_Key,
    ap.Airport_Code,
    ap.Airport_Name,
    ap.City,
    ap.State,
    COUNT(*)                                                                                   AS Total_Arrivals,
    SUM(CASE WHEN f.Cancelled = 0 THEN 1 ELSE 0 END)                                           AS Completed_Arrivals,
    SUM(f.Cancelled)                                                                           AS Cancelled_Arrivals,
    ROUND(SUM(f.Cancelled) * 100.0 / NULLIF(COUNT(*), 0), 2)                                   AS Cancellation_Rate_Pct,
    ROUND(AVG(CASE WHEN f.Cancelled = 0 THEN f.Arrival_Delay END), 2)                          AS Avg_Arrival_Delay_Min
FROM FACT_FLIGHTS f
JOIN DIM_AIRPORT ap ON f.Destination_Airport_Key = ap.Airport_Key
GROUP BY ap.Airport_Key, ap.Airport_Code, ap.Airport_Name, ap.City, ap.State;

CREATE OR REPLACE VIEW VW_ROUTE_PERFORMANCE AS
SELECT
    orig.Airport_Code || '-' || dest.Airport_Code                                              AS Route_Code,
    orig.Airport_Code                                                                          AS Origin_Airport_Code,
    orig.City || ', ' || orig.State                                                            AS Origin_City,
    dest.Airport_Code                                                                          AS Dest_Airport_Code,
    dest.City || ', ' || dest.State                                                            AS Dest_City,
    COUNT(*)                                                                                   AS Total_Flights,
    SUM(CASE WHEN f.Cancelled = 0 THEN 1 ELSE 0 END)                                           AS Completed_Flights,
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
    dest.Airport_Code, dest.City, dest.State;

CREATE OR REPLACE VIEW VW_MONTHLY_TRENDS AS
SELECT
    d.Year,
    d.Month,
    d.Month_Name,
    d.Quarter,
    CASE
        WHEN d.Month IN (12, 1, 2) THEN 'Winter'
        WHEN d.Month IN (3, 4, 5)  THEN 'Spring'
        WHEN d.Month IN (6, 7, 8)  THEN 'Summer'
        ELSE 'Fall'
    END                                                                                        AS Season,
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
GROUP BY
    d.Year,
    d.Month,
    d.Month_Name,
    d.Quarter,
    CASE
        WHEN d.Month IN (12, 1, 2) THEN 'Winter'
        WHEN d.Month IN (3, 4, 5)  THEN 'Spring'
        WHEN d.Month IN (6, 7, 8)  THEN 'Summer'
        ELSE 'Fall'
    END;

CREATE OR REPLACE VIEW VW_CANCELLATION_REASONS AS
SELECT
    NVL(Cancellation_Reason, 'Unspecified')                                                    AS Cancellation_Reason,
    COUNT(*)                                                                                   AS Cancelled_Count,
    ROUND(COUNT(*) * 100.0 / NULLIF(SUM(COUNT(*)) OVER (), 0), 2)                              AS Share_Of_Cancellations_Pct
FROM FACT_FLIGHTS
WHERE Cancelled = 1
GROUP BY NVL(Cancellation_Reason, 'Unspecified');

CREATE OR REPLACE VIEW VW_DISTANCE_BAND_PERFORMANCE AS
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
    END;
