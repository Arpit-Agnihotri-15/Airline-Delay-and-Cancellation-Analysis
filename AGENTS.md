# Project Agent & Developer Guidelines

## Project Scope
**Airline Delay and Cancellation Analysis** — End-to-end analytics pipeline using Python (Pandas, NumPy), Oracle SQL (Star Schema), and Microsoft Power BI Desktop.

## Non-Negotiable Analytical Rules
1. **Cancelled Flights**: Always retain cancelled flight records in cleaned datasets and `FACT_FLIGHTS`. Include cancelled flights in `Cancellation Rate` denominators (`Cancelled Flights / Total Scheduled Flights * 100`), and exclude cancelled flights with `NULL` arrival/departure delays from average delay denominators.
2. **Negative Delays**: Preserve legitimate negative delays (early departures and early arrivals). Never clip or zero out negative delays.
3. **Missing Values**: Never impute missing `Departure_Delay` or `Arrival_Delay` with `0`. Keep as `NaN`/`NULL`.
4. **Overnight Flights**: Handle midnight rollovers using full date-time parsing so arrival timestamps crossing midnight resolve to the next calendar day.
5. **Database Parity**: All SQL scripts target Oracle SQL (`NUMBER`, `VARCHAR2`, `DATE`, `TIMESTAMP`, `NVL`, `NULLIF`, `SQL*Loader`). Do not substitute SQLite, MySQL, or PostgreSQL.
6. **Secrets & Data Hygiene**: Never commit database passwords, wallets, `.env` files, or large raw CSVs into Git.
