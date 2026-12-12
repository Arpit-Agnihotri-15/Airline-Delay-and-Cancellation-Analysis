# Airline Delay and Cancellation Analysis

An end-to-end data engineering and analytics project examining **7,079,061** genuine US domestic commercial flights from calendar year **2024** using **Python (Pandas, NumPy, pytest)**, **Oracle Database (Star Schema & Analytical SQL)**, and **Microsoft Power BI Desktop**.

**GitHub Repository:** [https://github.com/Arpit-Agnihotri-15/Airline-Delay-and-Cancellation-Analysis](https://github.com/Arpit-Agnihotri-15/Airline-Delay-and-Cancellation-Analysis)

---

## 1. Project Overview
This project builds a reproducible analytics pipeline from raw US Department of Transportation (DOT) Bureau of Transportation Statistics (BTS) monthly flight records through validated Star Schema tables, Oracle SQL analytical views, cross-platform KPI verification, and a five-page Power BI reporting blueprint.

## 2. Problem Statement
Commercial flight delays and cancellations disrupt airline schedules, strain hub airport capacity, and create cascading passenger missed connections. Identifying which carriers, origin/destination airports, routes, and months drive disruptions enables targeted schedule buffering and operational planning. See [docs/problem_statement.md](docs/problem_statement.md).

## 3. Objectives
- Quantify departure delays, arrival delays, on-time performance (`< 15 min`), early arrivals (`< 0 min`), and cancellation rates across all US reporting carriers.
- Identify the worst-performing airlines, origin/destination airports, and origin–destination routes.
- Analyze monthly and seasonal delay/cancellation trends across all 12 months of 2024.
- Enforce strict data-quality rules (retaining cancelled flights, preserving negative delays, resolving overnight midnight rollovers without misclassifying cross-timezone same-day flights, and never imputing missing delays with zero).
- Model an Oracle SQL Star Schema (`FACT_FLIGHTS`, `DIM_AIRLINE`, `DIM_AIRPORT`, `DIM_DATE`) with Power BI-ready views and DAX measures.

## 4. Technology Stack

| Component | Technology |
|---|---|
| Data Ingestion & Cleaning | Python 3.14, Pandas, NumPy, Requests |
| Automated Testing | `pytest` (12 edge-case & integrity tests) |
| Interactive Exploration | Jupyter Notebook (`notebooks/airline_data_cleaning.ipynb`) |
| Database Modeling & SQL | Oracle SQL, SQL*Loader (`.ctl`), `python-oracledb` |
| Visualization | Microsoft Power BI Desktop (DAX, Power Query M, 5-Page Blueprint + Previews) |
| Version Control | Git & GitHub |

## 5. Dataset Source
- **Publisher:** US Department of Transportation — Bureau of Transportation Statistics (BTS)
- **Table:** *Reporting Carrier On-Time Performance (1987–present)*
- **Portal:** https://www.transtats.bts.gov/ONTIME/
- **Pre-Zipped Monthly Archives:** `https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2024_<1..12>.zip`
- **Airport Name Enrichment:** OurAirports Public Domain Dataset (`https://davidmegginson.github.io/ourairports-data/airports.csv`)
- **Automated Downloader:** `python/download_data.py`

## 6. Dataset Description
- **Time Span:** Full Calendar Year 2024 (January–December 2024, 12 monthly ZIP archives = 337.92 MB compressed)
- **Volume:** **7,079,061** scheduled flights (`6,982,746` completed/non-cancelled, `96,315` cancelled, `17,499` diverted)
- **Coverage:** **15** US DOT reporting carriers, **348** origin & destination airports, **366** calendar dates (2024 leap year)
- **Sample Dataset:** A reproducible stratified 60,000-row sample (`5,000` flights/month) is committed in `data/sample/` for immediate testing without downloading the raw archives. Full raw and processed files (`~901 MB` `fact_flights.csv`) live locally in `data/raw/` and `data/processed/` and are excluded via `.gitignore`.
- See [docs/dataset_inspection.md](docs/dataset_inspection.md) and [docs/data_dictionary.md](docs/data_dictionary.md).

## 7. Project Architecture
See [docs/architecture.md](docs/architecture.md) for the end-to-end Mermaid pipeline diagram from BTS ingestion to Python validation, Oracle Star Schema, and Power BI reporting.

## 8. Star Schema Explanation
![Star Schema Diagram](diagrams/star_schema.png)

- **`FACT_FLIGHTS`**: Flight-level granularity (`Flight_ID` PK, `Date_Key`, `Airline_Key`, `Origin_Airport_Key`, `Destination_Airport_Key`, timestamps, delays, `Cancelled`, `Cancellation_Reason`, `Diverted`, `Distance`).
- **`DIM_AIRLINE`**: 15 reporting carriers (`Airline_Key` PK, `Airline_Code`, `Airline_Name`).
- **`DIM_AIRPORT`**: 348 US airports acting as a **role-playing dimension** joined to both `Origin_Airport_Key` and `Destination_Airport_Key`.
- **`DIM_DATE`**: 366 calendar rows (`Date_Key` `YYYYMMDD` PK, `Full_Date`, `Day`, `Month`, `Month_Name`, `Quarter`, `Year`, `Day_Of_Week`).

## 9. Setup Instructions
```bash
git clone https://github.com/Arpit-Agnihotri-15/Airline-Delay-and-Cancellation-Analysis.git
cd Airline-Delay-and-Cancellation-Analysis
pip install -r requirements.txt
```

## 10. Python Execution Commands
```bash
# 1. Download all 12 months of 2024 BTS data + airport reference (~350 MB)
python python/download_data.py --year 2024 --workers 4

# 2. Inspect raw ZIP archives
python python/inspect_data.py --year 2024 --out-json reports/raw_dataset_profile.json

# 3. Clean full dataset & build Star Schema CSVs + 60k stratified sample
python python/data_cleaning.py --year 2024 --sample-per-month 5000

# 4. Run automated edge-case unit tests & full-dataset integrity validation
python -m pytest -v tests/test_data_quality.py
python python/data_validation.py --data-dir data/processed --out-md reports/data_quality_report.md

# 5. Compute full analytical KPIs & three-airline verification report
python python/airline_analysis.py --data-dir data/processed --out-json reports/analysis_results.json
python python/verification.py --data-dir data/processed --out-md reports/verification_report.md
```
*(To test quickly on the repository sample without downloading raw files, pass `--data-dir data/sample` to `data_validation.py`, `airline_analysis.py`, and `verification.py`.)*

## 11. Oracle Setup Instructions
1. Provision an Oracle Database instance (e.g., Oracle 19c/21c/23ai Free or Autonomous DB).
2. Set environment variables (never commit credentials):
   - `ORACLE_USER`
   - `ORACLE_PASSWORD`
   - `ORACLE_DSN` (e.g., `localhost:1521/FREEPDB1`)
3. Load either via **SQL*Loader** (`sql/ctl/*.ctl`) or the thin-client Python loader (`python python/load_oracle.py --data-dir data/processed`), which requires no Instant Client.

## 12. SQL Execution Order
1. `sql/01_create_tables.sql` — Create Star Schema tables
2. Load CSVs via `sql/ctl/*.ctl` (`sqlldr`) or `python/load_oracle.py`
3. `sql/02_create_constraints.sql` — Add PK, UK, FK, and CHECK constraints
4. `sql/03_create_indexes.sql` — Create analytical and FK indexes
5. `sql/04_load_data.sql` — Gather `DBMS_STATS` statistics
6. `sql/05_validation.sql` — Post-load integrity validation
7. `sql/06_analytical_queries.sql` — Execute all airline, airport, monthly, route, and haul queries
8. `sql/07_create_views.sql` — Create reusable `VW_*` views for Power BI

## 13. Power BI Setup Instructions
Complete step-by-step instructions, relationship configuration (`USERELATIONSHIP` for role-playing `DIM_AIRPORT`), M import queries, and DAX formulas are provided in:
- [powerbi/README.md](powerbi/README.md)
- [powerbi/dax_measures.md](powerbi/dax_measures.md)
- [powerbi/power_query_m_scripts.m](powerbi/power_query_m_scripts.m)

## 14. KPI Definitions
All 12 KPIs use identical numerators, denominators, and `NULL` handling across Python, Oracle SQL, and DAX (documented in [reports/kpi_definitions.md](reports/kpi_definitions.md)):
- **Cancellation Rate:** `Cancelled Flights / Total Scheduled Flights * 100`
- **Average Departure Delay:** `SUM(valid Departure_Delay where Cancelled=0) / COUNT(valid Departure_Delay where Cancelled=0)`
- **Average Arrival Delay:** `SUM(valid Arrival_Delay where Cancelled=0) / COUNT(valid Arrival_Delay where Cancelled=0)`
- **On-Time Performance:** `COUNT(Cancelled=0 AND Arrival_Delay < 15) / COUNT(valid Arrival_Delay where Cancelled=0) * 100` (verified against BTS `ArrDel15`)
- **Early Arrival Percentage:** `COUNT(Cancelled=0 AND Arrival_Delay < 0) / COUNT(valid Arrival_Delay where Cancelled=0) * 100`

## 15. Dashboard Features
Designed across five interactive pages with synced Airline, Airport, Year, Month, and Flight Status slicers, Year-to-Month date drill-down, Airline and Airport drill-throughs, and custom KPI tooltips:
1. **Page 1 – Executive Overview**
2. **Page 2 – Airline Performance**
3. **Page 3 – Airport Performance**
4. **Page 4 – Route Analysis**
5. **Page 5 – Monthly and Seasonal Trends**

## 16. Analytical Findings
From the 7,079,061-flight 2024 dataset ([reports/insights_summary.md](reports/insights_summary.md)):
- **Overall Operations:** `1.361%` cancellation rate (`96,315` cancelled), `12.65 min` avg departure delay, `7.10 min` avg arrival delay, `79.18%` On-Time Performance, `62.00%` early arrivals (of valid arrival observations).
- **Worst Airlines (Avg Arrival Delay):** `AA` (`15.31 min`), `F9` (`15.25 min`, highest cancellation rate at `2.32%`), and `B6` (`10.74 min`).
- **Worst Airports (`>=1,000` flights):** Origin departure delay led by `ASE` (`26.23 min`, `6.54%` cancel rate), `STX` (`25.73 min`), and `EGE` (`21.99 min`); Destination arrival delay led by `PVU` (`21.01 min`), `AVP` (`18.05 min`), and `SFB` (`17.07 min`). Among major hubs (`>100k` flights), `DFW` (`18.89 min` dep / `13.91 min` arr) and `MIA` (`19.55 min` dep) experienced the highest congestion.
- **Top 5 Worst Routes (`>=500` flights):** `JAC-DFW` (`56.27 min`), `EYW-DFW` (`53.85 min`), `STX-MIA` (`38.93 min`), `DFW-CAE` (`36.29 min`), and `DFW-GEG` (`34.76 min`).
- **Peak Disruption Months:** **July 2024** recorded the worst delays (`18.09 min` avg arrival delay, `22.30 min` avg departure delay, `70.38%` OTP) and **January 2024** recorded the highest cancellation rate (`3.73%`). **October** (`86.80%` OTP) and **November** (`0.46%` cancellation rate) were the best-performing months.
- **Cancellation Drivers:** Weather (`55.66%`) and Carrier (`32.11%`) accounted for `87.77%` of all cancellations.

## 17. Data Quality Considerations
- **Cancelled & Diverted Flights:** All `96,315` cancelled flights and `17,499` diverted flights remain in `FACT_FLIGHTS` with `Arrival_Delay = NULL` (`113,814` total `NULL` arrival delays), never imputed as `0`.
- **Negative Delays:** `4,076,900` negative departure delays and `4,318,552` negative arrival delays are preserved.
- **Overnight vs Cross-Timezone Flights:** Using `CRSElapsedTime` alongside `CRSDepTime`/`CRSArrTime` distinguishes true overnight `+1 day` flights (`232,075` flights) from same-day westward cross-timezone flights (e.g., `ATL` ET to `HSV` CT).
- **Automated Verification:** `12/12` `pytest` cases passed (`reports/test_results.md`) and `17/17` full-dataset Star Schema checks passed (`reports/data_quality_report.md`).

## 18. Dashboard Previews
*(Data-driven visual previews rendered from 2024 full-dataset outputs; see Section 19 regarding `.pbix` status.)*

![Page 1 Executive Overview](powerbi/dashboard_preview/page1_executive_overview.png)
![Page 2 Airline Performance](powerbi/dashboard_preview/page2_airline_performance.png)
![Page 3 Airport Performance](powerbi/dashboard_preview/page3_airport_performance.png)
![Page 4 Route Analysis](powerbi/dashboard_preview/page4_route_analysis.png)
![Page 5 Monthly and Seasonal Trends](powerbi/dashboard_preview/page5_monthly_seasonal_trends.png)

## 19. Limitations & Environment Blockers
1. **Oracle Database Execution — BLOCKED:** No local Oracle Database server, `sqlplus`, or `sqlldr` installation is available on the build workstation. All Oracle DDL, constraint, index, SQL*Loader `.ctl`, analytical query, view, and thin-client loader scripts are complete, and Python baselines for `AA`, `DL`, and `UA` are computed (`reports/verification_report.md`), while live Oracle execution and SQL-vs-Python reconciliation remain `BLOCKED` until an Oracle DSN is connected.
2. **Power BI `.pbix` Binary Creation — BLOCKED:** Microsoft Power BI Desktop is not installed on the workstation, so `airline_delay_dashboard.pbix` could not be authored interactively. Complete DAX measures, Power Query M scripts, manual build instructions, and 5 data-driven visual previews are provided in `powerbi/`.
3. **BTS Local Time Encoding:** BTS encodes departure and arrival times in local airport `HHMM` without explicit UTC offsets; elapsed-time-aware rollover prevents false overnight classification on same-day westward timezone crossings.

## 20. GitHub Repository & Acceptance Checklist
- **Repository:** [Arpit-Agnihotri-15/Airline-Delay-and-Cancellation-Analysis](https://github.com/Arpit-Agnihotri-15/Airline-Delay-and-Cancellation-Analysis)
- **Branch:** `main`
- **Acceptance Checklist:** [docs/acceptance_checklist.md](docs/acceptance_checklist.md)
- **Demo Plan:** [docs/demo_recording_plan.md](docs/demo_recording_plan.md)
