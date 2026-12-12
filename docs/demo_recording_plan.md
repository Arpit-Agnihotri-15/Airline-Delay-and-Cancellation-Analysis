# Demo Video & Presentation Recording Plan

1. **Project Introduction (0:00 – 0:45)**
   - Introduce **Airline Delay and Cancellation Analysis** (2024 US DOT BTS On-Time Performance, 7,079,061 scheduled flights across 15 carriers and 348 airports).
   - Walk through the repository structure and GitHub repo (`Arpit-Agnihotri-15/Airline-Delay-and-Cancellation-Analysis`).
2. **Data Cleaning & Edge-Case Verification (0:45 – 2:00)**
   - Show `python/data_cleaning.py` and `notebooks/airline_data_cleaning.ipynb`.
   - Highlight edge-case handling: retaining 96,315 cancelled flights with `NULL` arrival delays, preserving 4.3M+ negative early-arrival delays, resolving 232,075 overnight scheduled flights vs cross-timezone same-day flights, and running `pytest -v tests/test_data_quality.py` (12/12 passing).
3. **Oracle Star Schema & Analytical SQL (2:00 – 3:15)**
   - Display `diagrams/star_schema.png` (`FACT_FLIGHTS`, `DIM_AIRLINE`, `DIM_AIRPORT` role-playing, `DIM_DATE`).
   - Walk through `sql/01_create_tables.sql` through `sql/07_create_views.sql` and `reports/verification_report.md` (noting local Oracle DB connection setup steps).
4. **Power BI Dashboard Design & Business Insights (3:15 – 4:30)**
   - Present the 5 dashboard page previews in `powerbi/dashboard_preview/` (`Executive Overview`, `Airline Performance`, `Airport Performance`, `Route Analysis`, `Monthly and Seasonal Trends`) and `powerbi/dax_measures.md`.
   - Summarize top operational findings from `reports/insights_summary.md` (July & January peaks, `AA`/`F9`/`B6` delays, `DFW` hub route concentration, Weather vs Carrier cancellations).
