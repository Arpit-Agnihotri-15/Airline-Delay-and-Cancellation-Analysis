# Power BI DAX Measures Documentation

All DAX measures match the exact KPI definitions in `reports/kpi_definitions.md` and the Oracle SQL views in `sql/07_create_views.sql`.

## Model Relationships Required in Power BI
- `FACT_FLIGHTS[Date_Key]` -> `DIM_DATE[Date_Key]` (Many-to-One, **Active**)
- `FACT_FLIGHTS[Airline_Key]` -> `DIM_AIRLINE[Airline_Key]` (Many-to-One, **Active**)
- `FACT_FLIGHTS[Origin_Airport_Key]` -> `DIM_AIRPORT[Airport_Key]` (Many-to-One, **Active**)
- `FACT_FLIGHTS[Destination_Airport_Key]` -> `DIM_AIRPORT[Airport_Key]` (Many-to-One, **Inactive**, activated via `USERELATIONSHIP` for Destination Airport metrics; alternatively create a role-playing `DIM_DEST_AIRPORT` table in Power Query)

---

## Core Flight & Cancellation Measures

```dax
Total Flights =
COUNTROWS ( FACT_FLIGHTS )
```

```dax
Completed Flights =
CALCULATE (
    COUNTROWS ( FACT_FLIGHTS ),
    FACT_FLIGHTS[Cancelled] = 0
)
```

```dax
Cancelled Flights =
CALCULATE (
    COUNTROWS ( FACT_FLIGHTS ),
    FACT_FLIGHTS[Cancelled] = 1
)
```

```dax
Cancellation Rate (%) =
DIVIDE ( [Cancelled Flights], [Total Flights], 0 ) * 100
```

## Delay & On-Time Performance Measures

```dax
Avg Departure Delay (min) =
CALCULATE (
    AVERAGE ( FACT_FLIGHTS[Departure_Delay] ),
    FACT_FLIGHTS[Cancelled] = 0,
    NOT ( ISBLANK ( FACT_FLIGHTS[Departure_Delay] ) )
)
```

```dax
Avg Arrival Delay (min) =
CALCULATE (
    AVERAGE ( FACT_FLIGHTS[Arrival_Delay] ),
    FACT_FLIGHTS[Cancelled] = 0,
    NOT ( ISBLANK ( FACT_FLIGHTS[Arrival_Delay] ) )
)
```

```dax
Valid Arrival Count =
CALCULATE (
    COUNT ( FACT_FLIGHTS[Arrival_Delay] ),
    FACT_FLIGHTS[Cancelled] = 0,
    NOT ( ISBLANK ( FACT_FLIGHTS[Arrival_Delay] ) )
)
```

```dax
On-Time Performance (%) =
VAR OnTimeFlights =
    CALCULATE (
        COUNTROWS ( FACT_FLIGHTS ),
        FACT_FLIGHTS[Cancelled] = 0,
        NOT ( ISBLANK ( FACT_FLIGHTS[Arrival_Delay] ) ),
        FACT_FLIGHTS[Arrival_Delay] < 15
    )
RETURN
    DIVIDE ( OnTimeFlights, [Valid Arrival Count], 0 ) * 100
```

```dax
Early Arrival (%) =
VAR EarlyFlights =
    CALCULATE (
        COUNTROWS ( FACT_FLIGHTS ),
        FACT_FLIGHTS[Cancelled] = 0,
        NOT ( ISBLANK ( FACT_FLIGHTS[Arrival_Delay] ) ),
        FACT_FLIGHTS[Arrival_Delay] < 0
    )
RETURN
    DIVIDE ( EarlyFlights, [Valid Arrival Count], 0 ) * 100
```

## Role-Playing Destination Airport Measures

```dax
Dest Total Arrivals =
CALCULATE (
    [Total Flights],
    USERELATIONSHIP ( FACT_FLIGHTS[Destination_Airport_Key], DIM_AIRPORT[Airport_Key] )
)
```

```dax
Dest Avg Arrival Delay (min) =
CALCULATE (
    [Avg Arrival Delay (min)],
    USERELATIONSHIP ( FACT_FLIGHTS[Destination_Airport_Key], DIM_AIRPORT[Airport_Key] )
)
```

```dax
Dest Cancellation Rate (%) =
CALCULATE (
    [Cancellation Rate (%)],
    USERELATIONSHIP ( FACT_FLIGHTS[Destination_Airport_Key], DIM_AIRPORT[Airport_Key] )
)
```

## Calculated Columns (Optional for Route & Distance Band Slicing)

```dax
Route Code =
RELATED ( DIM_AIRPORT[Airport_Code] )
    & "-"
    & LOOKUPVALUE (
        DIM_AIRPORT[Airport_Code],
        DIM_AIRPORT[Airport_Key],
        FACT_FLIGHTS[Destination_Airport_Key]
    )
```

```dax
Flight Status =
SWITCH (
    TRUE (),
    FACT_FLIGHTS[Cancelled] = 1, "Cancelled",
    FACT_FLIGHTS[Diverted] = 1, "Diverted",
    FACT_FLIGHTS[Arrival_Delay] < 0, "Early (< 0 min)",
    FACT_FLIGHTS[Arrival_Delay] < 15, "On-Time (0-14 min)",
    "Delayed (15+ min)"
)
```

```dax
Distance Band =
SWITCH (
    TRUE (),
    FACT_FLIGHTS[Distance] < 500, "Short-Haul (< 500 mi)",
    FACT_FLIGHTS[Distance] < 1500, "Medium-Haul (500-1,499 mi)",
    "Long-Haul (1,500+ mi)"
)
```

```dax
Season =
SWITCH (
    TRUE (),
    DIM_DATE[Month] IN { 12, 1, 2 }, "Winter",
    DIM_DATE[Month] IN { 3, 4, 5 }, "Spring",
    DIM_DATE[Month] IN { 6, 7, 8 }, "Summer",
    "Fall"
)
```
