# Data Dictionary (Oracle Star Schema & Cleaned Dataset)

## 1. Star Schema Overview

### `FACT_FLIGHTS` (Fact Table — Flight Granularity)
Each row represents one scheduled US domestic commercial flight in 2024.

| Column Name | Oracle Data Type | Nullable | Constraint / Key | Description |
|---|---|---|---|---|
| `Flight_ID` | `NUMBER(12)` | NOT NULL | `PK_FACT_FLIGHTS` | Surrogate primary key generated during ETL |
| `Date_Key` | `NUMBER(8)` | NOT NULL | `FK_FACT_DATE` -> `DIM_DATE(Date_Key)` | Scheduled flight date integer key (`YYYYMMDD`) |
| `Airline_Key` | `NUMBER(6)` | NOT NULL | `FK_FACT_AIRLINE` -> `DIM_AIRLINE(Airline_Key)` | Surrogate airline key |
| `Origin_Airport_Key` | `NUMBER(6)` | NOT NULL | `FK_FACT_ORIGIN_AIRPORT` -> `DIM_AIRPORT(Airport_Key)` | Surrogate origin airport key |
| `Destination_Airport_Key` | `NUMBER(6)` | NOT NULL | `FK_FACT_DEST_AIRPORT` -> `DIM_AIRPORT(Airport_Key)` | Surrogate destination airport key |
| `Flight_Number` | `VARCHAR2(10)` | NULL | — | Operating carrier flight number (1 raw NULL retained/flagged) |
| `Scheduled_Departure` | `TIMESTAMP` | NOT NULL | — | Full scheduled departure timestamp (`YYYY-MM-DD HH24:MI:SS`) |
| `Actual_Departure` | `TIMESTAMP` | NULL | — | Full actual departure timestamp; NULL if flight did not depart |
| `Scheduled_Arrival` | `TIMESTAMP` | NOT NULL | — | Full scheduled arrival timestamp (midnight rollover adjusted +1 day) |
| `Actual_Arrival` | `TIMESTAMP` | NULL | — | Full actual arrival timestamp (overnight rollover adjusted); NULL if cancelled/diverted |
| `Departure_Delay` | `NUMBER(6,2)` | NULL | — | Difference in minutes (`Actual - Scheduled`); negative = early departure; NULL if unavailable |
| `Arrival_Delay` | `NUMBER(6,2)` | NULL | — | Difference in minutes (`Actual - Scheduled`); negative = early arrival; NULL if cancelled/diverted |
| `Cancelled` | `NUMBER(1)` | NOT NULL | `CHECK (Cancelled IN (0, 1))` | `1` = Cancelled, `0` = Not cancelled |
| `Cancellation_Reason` | `VARCHAR2(30)` | NULL | — | Mapped reason: `Carrier`, `Weather`, `National Air System`, `Security`, or NULL |
| `Diverted` | `NUMBER(1)` | NOT NULL | `CHECK (Diverted IN (0, 1))` | `1` = Diverted flight, `0` = Not diverted |
| `Distance` | `NUMBER(7,2)` | NOT NULL | `CHECK (Distance > 0)` | Great-circle distance between airports in statute miles |

---

### `DIM_AIRLINE` (Dimension Table)

| Column Name | Oracle Data Type | Nullable | Constraint / Key | Description |
|---|---|---|---|---|
| `Airline_Key` | `NUMBER(6)` | NOT NULL | `PK_DIM_AIRLINE` | Surrogate primary key |
| `Airline_Code` | `VARCHAR2(10)` | NOT NULL | `UQ_DIM_AIRLINE_CODE` | Unique DOT/IATA carrier code (e.g., `AA`, `DL`, `UA`, `WN`) |
| `Airline_Name` | `VARCHAR2(120)` | NOT NULL | — | Official US DOT carrier name |

---

### `DIM_AIRPORT` (Role-Playing Dimension Table)

| Column Name | Oracle Data Type | Nullable | Constraint / Key | Description |
|---|---|---|---|---|
| `Airport_Key` | `NUMBER(6)` | NOT NULL | `PK_DIM_AIRPORT` | Surrogate primary key |
| `Airport_Code` | `VARCHAR2(5)` | NOT NULL | `UQ_DIM_AIRPORT_CODE` | 3-letter IATA airport code (e.g., `ATL`, `ORD`, `DFW`) |
| `Airport_Name` | `VARCHAR2(150)` | NOT NULL | — | Official airport name (OurAirports enrichment + fallback) |
| `City` | `VARCHAR2(100)` | NOT NULL | — | City name parsed from BTS `OriginCityName` / `DestCityName` |
| `State` | `VARCHAR2(10)` | NOT NULL | — | 2-letter US state/territory abbreviation |

---

### `DIM_DATE` (Dimension Table)

| Column Name | Oracle Data Type | Nullable | Constraint / Key | Description |
|---|---|---|---|---|
| `Date_Key` | `NUMBER(8)` | NOT NULL | `PK_DIM_DATE` | Smart key in `YYYYMMDD` format (e.g., `20240108`) |
| `Full_Date` | `DATE` | NOT NULL | `UQ_DIM_DATE_FULL` | Calendar date |
| `Day` | `NUMBER(2)` | NOT NULL | — | Day of month (`1`–`31`) |
| `Month` | `NUMBER(2)` | NOT NULL | — | Month number (`1`–`12`) |
| `Month_Name` | `VARCHAR2(15)` | NOT NULL | — | Full English month name (`January`–`December`) |
| `Quarter` | `NUMBER(1)` | NOT NULL | — | Calendar quarter (`1`–`4`) |
| `Year` | `NUMBER(4)` | NOT NULL | — | Calendar year (`2024`) |
| `Day_Of_Week` | `VARCHAR2(15)` | NOT NULL | — | Day name (`Monday`–`Sunday`) |

## 2. Cancellation Code Mapping
| BTS Code | Mapped `Cancellation_Reason` | Meaning |
|---|---|---|
| `A` | `Carrier` | Air carrier responsibility (maintenance, crew, aircraft cleaning, fueling) |
| `B` | `Weather` | Significant meteorological conditions |
| `C` | `National Air System` | Airspace traffic control, airport operations, heavy traffic volume |
| `D` | `Security` | Evacuation, security breach, screening equipment failure |
