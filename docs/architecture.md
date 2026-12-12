# System Architecture & Star Schema Design

## End-to-End Pipeline Architecture

```mermaid
flowchart LR
    A["US DOT BTS TranStats<br/>(12 Monthly ZIPs, 2024)"] --> B["Python Ingestion & Cleaning<br/>(pandas / numpy)"]
    C["OurAirports & DOT<br/>Carrier Reference"] --> B
    B --> D["Validation & Pytest Suite<br/>(Edge Cases & Quality Report)"]
    B --> E["Processed Star Schema CSVs<br/>(data/processed/)"]
    E --> F["Oracle Database<br/>(SQL*Loader + DDL + Views)"]
    F --> G["Cross-Validation Engine<br/>(Python vs Oracle SQL Parity)"]
    F --> H["Power BI Desktop<br/>(5-Page Star Schema Dashboard)"]
    E --> H
```

## Star Schema Modeling Rationale
- **Fact Table (`FACT_FLIGHTS`)**: Stores atomic flight-level events (timestamps, delays, cancellation indicators, distance) linked via integer surrogate keys.
- **Role-Playing Airport Dimension (`DIM_AIRPORT`)**: Connected twice to `FACT_FLIGHTS` (`Origin_Airport_Key` and `Destination_Airport_Key`) to support independent origin departure delay and destination arrival delay slicing, as well as origin–destination route analysis.
- **Calendar Dimension (`DIM_DATE`)**: Enables year → quarter → month → day drill-downs and seasonal aggregations without runtime date parsing.
- **Carrier Dimension (`DIM_AIRLINE`)**: Normalizes carrier codes and names for fast airline ranking and drill-through filtering.
