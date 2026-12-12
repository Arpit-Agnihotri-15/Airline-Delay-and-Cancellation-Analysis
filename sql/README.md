# Oracle SQL Implementation & Execution Guide

All database scripts are authored exclusively for **Oracle Database** (`NUMBER`, `VARCHAR2`, `DATE`, `TIMESTAMP`, `NVL`, `NULLIF`, `FETCH FIRST ... ROWS ONLY`, `SQL*Loader`).

## Execution Order
1. `01_create_tables.sql` — Drops and creates `DIM_AIRLINE`, `DIM_AIRPORT`, `DIM_DATE`, and `FACT_FLIGHTS`.
2. Load cleaned CSVs from `data/processed/` via SQL*Loader (`sql/ctl/*.ctl`) or `python python/load_oracle.py --data-dir data/processed`.
3. `02_create_constraints.sql` — Applies PK, UK, FK, and CHECK constraints.
4. `03_create_indexes.sql` — Builds FK, route, cancellation, and date indexes.
5. `04_load_data.sql` — Gathers `DBMS_STATS` optimizer statistics.
6. `05_validation.sql` — Verifies row counts, referential integrity, cancelled NULL preservation, and negative delays.
7. `06_analytical_queries.sql` — Executes analytical queries for airlines, airports, months, seasons, routes, delay buckets, cancellation reasons, and haul distance.
8. `07_create_views.sql` — Creates reusable `VW_*` analytical views for Power BI and `python/verification.py`.

## Environment Execution Status
- **Local Oracle Instance Status:** **BLOCKED** — No local Oracle Database, `sqlplus`, `sqlldr`, or TNS/DSN endpoint is installed or configured on the build workstation.
- **Workaround / Readiness:** All SQL DDL, SQL*Loader `.ctl` scripts, Python thin-client loader (`python/load_oracle.py` using `oracledb 26.2.0`), analytical queries, and Power BI views are complete and verified for statement syntax. To execute live against an Oracle instance, set `ORACLE_USER`, `ORACLE_PASSWORD`, and `ORACLE_DSN` and run `python python/load_oracle.py`.
