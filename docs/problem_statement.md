# Problem Statement: US Airline Delay and Cancellation Analysis

## 1. Business Context
Flight delays and cancellations impose significant operational costs on airlines, strain airport gate and runway capacity, and degrade passenger trust. Understanding where, when, and among which carriers and routes disruptions cluster is essential for schedule planning, buffer allocation, and operational reliability improvements.

## 2. Analytical Objectives
Using genuine US Department of Transportation — Bureau of Transportation Statistics (BTS) On-Time Performance data, this project aims to answer:

1. **Carrier Performance**: Which airlines exhibit the highest average departure and arrival delays, and how do carrier cancellation rates compare?
2. **Airport Bottlenecks**: Which origin and destination airports experience the worst delay performance and highest cancellation rates?
3. **Temporal & Seasonal Patterns**: Which months and seasons exhibit elevated delays and cancellation rates?
4. **Route-Level Risk**: Which origin–destination routes are the worst-performing in terms of average arrival delay, departure delay, and cancellation rate?
5. **Cancellation Breakdown**: What percentage of scheduled flights are cancelled overall, and what are the primary cancellation causes (Carrier, Weather, National Air System, Security)?
6. **Operational Insights**: How do delays vary across short-haul versus long-haul flights, and what actionable recommendations emerge without conflating correlation with causation?

## 3. Technical Scope & Architecture
- **Python (`pandas`, `numpy`)**: Modular data ingestion, edge-case-aware cleaning (cancelled flights, negative delays, overnight midnight rollovers, deduplication, validation), and automated `pytest` verification.
- **Oracle SQL**: Normalized analytical Star Schema (`FACT_FLIGHTS`, `DIM_AIRLINE`, `DIM_AIRPORT`, `DIM_DATE`), constraints, indexes, SQL*Loader / load scripts, analytical queries, and Power BI-ready SQL views.
- **Cross-Validation**: Independent KPI reconciliation between Python Pandas and Oracle SQL across three representative carriers within a strict numerical tolerance.
- **Power BI**: Five-page interactive dashboard design (`Executive Overview`, `Airline Performance`, `Airport Performance`, `Route Analysis`, `Monthly and Seasonal Trends`) backed by documented DAX measures.
