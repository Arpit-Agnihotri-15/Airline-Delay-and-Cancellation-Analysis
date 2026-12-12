# Data Quality & Validation Report

**Validated Dataset:** `fact_flights.csv`  
**Overall Validation Status:** **PASSED**

## 1. Record Volume & Star Schema Summary

| Table / Metric | Value |
|---|---:|
| `FACT_FLIGHTS` Total Rows | 7,079,061 |
| Completed / Non-Cancelled Flights (`Cancelled = 0`) | 6,982,746 |
| Cancelled Flights Retained (`Cancelled = 1`) | 96,315 |
| Diverted Flights (`Diverted = 1`) | 17,499 |
| `DIM_AIRLINE` Rows | 15 |
| `DIM_AIRPORT` Rows | 348 |
| `DIM_DATE` Rows | 366 |

## 2. Cleaning & Anomaly Handling Summary

| Rule / Anomaly Check | Observed Count | Handling Policy |
|---|---:|---|
| Raw Records Ingested | 7,079,061 | Loaded across 12 monthly BTS 2024 archives |
| Genuine Duplicate Flights Removed | 0 | Deduplicated on natural flight key (keep first) |
| Invalid Date / Airline / Airport / Scheduled Time Removed | 0 | Filtered structurally invalid records |
| Missing `Flight_Number` Flagged | 1 | Retained as `NULL` (non-blocking attribute) |
| Negative Departure Delays Preserved | 4,076,900 | Retained as legitimate early departures |
| Negative Arrival Delays Preserved | 4,318,552 | Retained as legitimate early arrivals |
| Overnight Scheduled Rollover Flights | 232,075 | Next-day arrival date resolved using elapsed-time + midnight check |
| Cancelled Flights with `NULL` Arrival Delay | 96,315 | Never imputed with `0`; excluded from delay averages |
| Diverted Flights with `NULL` Arrival Delay | 17,499 | `ArrDelay` remains `NULL` (never landed at scheduled dest) |

## 3. Automated Validation Assertions

| Validation Check | Status |
|---|---|
| `dim_airline_pk_unique` | **PASS** |
| `dim_airline_code_unique` | **PASS** |
| `dim_airport_pk_unique` | **PASS** |
| `dim_airport_code_unique` | **PASS** |
| `dim_date_pk_unique` | **PASS** |
| `fact_pk_unique_and_monotonic` | **PASS** |
| `fk_date_integrity` | **PASS** |
| `fk_airline_integrity` | **PASS** |
| `fk_origin_airport_integrity` | **PASS** |
| `fk_dest_airport_integrity` | **PASS** |
| `cancelled_flights_retained` | **PASS** |
| `cancelled_missing_arr_delay_preserved_null` | **PASS** |
| `negative_dep_delays_preserved` | **PASS** |
| `negative_arr_delays_preserved` | **PASS** |
| `overnight_flights_resolved` | **PASS** |
| `valid_cancelled_flags` | **PASS** |
| `valid_positive_distance` | **PASS** |
