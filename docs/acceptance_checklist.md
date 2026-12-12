# Final Project Acceptance Checklist

| Requirement | Status | Notes / Evidence |
|---|---|---|
| New project folder created at specified location | [x] **PASS** | `C:\CODING\HCL Trainig\Airline-Delay-and-Cancellation-Analysis` |
| New GitHub repository created | [x] **PASS** | `https://github.com/Arpit-Agnihotri-15/Airline-Delay-and-Cancellation-Analysis` |
| Local Git repository linked to GitHub (`origin`) | [x] **PASS** | `git remote -v` verified |
| Initial commit pushed | [x] **PASS** | Commit `c464ad2` |
| Genuine dataset selected and documented | [x] **PASS** | US DOT BTS 2024 On-Time Performance (`7,079,061` rows, `docs/dataset_inspection.md`) |
| Python cleaning pipeline implemented | [x] **PASS** | `python/data_cleaning.py` + `notebooks/airline_data_cleaning.ipynb` |
| Cancelled flights retained | [x] **PASS** | `96,315` cancelled flights retained with `NULL` arrival delay |
| Negative delays handled correctly | [x] **PASS** | `4,076,900` dep & `4,318,552` arr negative delays preserved |
| Overnight flights handled correctly | [x] **PASS** | `232,075` overnight scheduled + cross-timezone distinction |
| Duplicate records identified | [x] **PASS** | Deduplication on natural flight key implemented & tested |
| Data-quality report generated | [x] **PASS** | `reports/data_quality_report.md` (`17/17` checks PASS) |
| Automated tests pass | [x] **PASS** | `pytest -v tests/test_data_quality.py` (`12/12` PASS, `reports/test_results.md`) |
| Oracle star schema created (DDL scripts) | [x] **PASS** (Scripts Ready) / [ ] **BLOCKED** (Live DB Execution) | `sql/01_create_tables.sql`, `02_create_constraints.sql`, `03_create_indexes.sql`; no local Oracle DB installed |
| Data successfully loaded into Oracle | [ ] **BLOCKED** | `sql/04_load_data.sql`, `sql/ctl/*.ctl`, `python/load_oracle.py` ready; blocked pending Oracle DB connection |
| SQL analytical queries execute successfully | [ ] **BLOCKED** | `sql/06_analytical_queries.sql` ready (10 Oracle queries); blocked pending Oracle DB connection |
| SQL views created | [ ] **BLOCKED** | `sql/07_create_views.sql` ready (8 views); blocked pending Oracle DB connection |
| Python and Oracle results verified for three airlines | [ ] **BLOCKED** | Python baselines computed for `AA`, `DL`, `UA` (`reports/verification_report.md`); Oracle comparison blocked pending Oracle DB |
| Cancellation rates validated | [x] **PASS** | `1.361%` overall (`96,315 / 7,079,061`) validated in Python & test suite |
| Top five worst routes identified | [x] **PASS** | `JAC-DFW`, `EYW-DFW`, `STX-MIA`, `DFW-CAE`, `DFW-GEG` (`>=500` flights) |
| Power BI `.pbix` file created | [ ] **BLOCKED** | Power BI Desktop not installed locally; `dax_measures.md`, `power_query_m_scripts.m`, `powerbi/README.md`, and 5 PNG previews delivered |
| Five dashboard pages completed (design & previews) | [x] **PASS** (Design & Previews) / [ ] **BLOCKED** (`.pbix`) | `powerbi/dashboard_preview/page1_*.png` .. `page5_*.png` |
| Slicers and drill-downs verified | [ ] **BLOCKED** | Documented in `powerbi/README.md`; interactive verification requires Power BI Desktop |
| Business insights documented | [x] **PASS** | `reports/insights_summary.md` |
| README completed | [x] **PASS** | `README.md` |
| GitHub repository updated with phase-wise commits | [x] **PASS** | Clean phase-by-phase commit history on `main` |
| Final Git status is clean | [x] **PASS** | Verified via `git status` |
| Demo video recorded / recording plan documented | [x] **PASS** | `docs/demo_recording_plan.md` |
