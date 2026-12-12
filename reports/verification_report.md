# Three-Airline Python vs Oracle SQL Verification Report

**Target Airlines:** `AA, DL, UA`  
**Numerical Tolerance:** `±0.01` minutes  
**Oracle Execution Status:** **BLOCKED: ORACLE_USER / ORACLE_PASSWORD / ORACLE_DSN not configured and no local Oracle Database instance is running.**

## 1. Independent Comparison Table

| Airline | Completed Flights | Python Avg Dep Delay (min) | SQL Avg Dep Delay (min) | Dep Diff | Python Avg Arr Delay (min) | SQL Avg Arr Delay (min) | Arr Diff | Status |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `AA` (American Airlines Inc.) | 969,054 | 20.6471 | N/A (Oracle unavailable) | N/A | 15.3079 | N/A (Oracle unavailable) | N/A | **BLOCKED** |
| `DL` (Delta Air Lines Inc.) | 1,000,027 | 10.2055 | N/A (Oracle unavailable) | N/A | 3.6568 | N/A (Oracle unavailable) | N/A | **BLOCKED** |
| `UA` (United Air Lines Inc.) | 747,973 | 11.9109 | N/A (Oracle unavailable) | N/A | 5.7429 | N/A (Oracle unavailable) | N/A | **BLOCKED** |

## 2. Oracle SQL Verification Query

```sql
SELECT
    a.Airline_Code,
    a.Airline_Name,
    SUM(CASE WHEN f.Cancelled = 0 THEN 1 ELSE 0 END)                  AS Completed_Flights,
    ROUND(AVG(CASE WHEN f.Cancelled = 0 THEN f.Departure_Delay END), 4) AS Avg_Departure_Delay,
    ROUND(AVG(CASE WHEN f.Cancelled = 0 THEN f.Arrival_Delay END), 4)   AS Avg_Arrival_Delay
FROM FACT_FLIGHTS f
JOIN DIM_AIRLINE a ON f.Airline_Key = a.Airline_Key
WHERE a.Airline_Code IN ('AA', 'DL', 'UA')
GROUP BY a.Airline_Code, a.Airline_Name
ORDER BY a.Airline_Code
```

## 3. How to Complete Live Oracle Verification
1. Provision or connect to an Oracle Database instance (e.g., Oracle 19c/21c/23ai Free or Autonomous DB).
2. Set environment variables: `ORACLE_USER`, `ORACLE_PASSWORD`, `ORACLE_DSN`.
3. Run `python python/load_oracle.py --data-dir data/processed`.
4. Re-run `python python/verification.py --data-dir data/processed` to update this report with live Oracle comparison results.
