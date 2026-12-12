-- ============================================================================
-- 04_load_data.sql
-- Oracle Data Loading Guide & SQL*Loader Control Orchestration
-- ============================================================================
-- Recommended load order:
--   1. Run 01_create_tables.sql
--   2. Run 02_create_constraints.sql (or load first, then enable FK constraints)
--   3. Load dimension tables and fact table via SQL*Loader (sqlldr) OR python/load_oracle.py
--   4. Run 03_create_indexes.sql
--   5. Gather optimizer statistics (below)
--
-- Example SQL*Loader Commands (run from project root, credentials via wallet/prompt):
--   sqlldr userid=USER/PWD@DSN control=sql/ctl/dim_airline.ctl log=dim_airline.log
--   sqlldr userid=USER/PWD@DSN control=sql/ctl/dim_airport.ctl log=dim_airport.log
--   sqlldr userid=USER/PWD@DSN control=sql/ctl/dim_date.ctl    log=dim_date.log
--   sqlldr userid=USER/PWD@DSN control=sql/ctl/fact_flights.ctl log=fact_flights.log direct=true
--
-- Alternative Thin-Client Python Loader (no Instant Client required):
--   python python/load_oracle.py --data-dir data/processed
-- ============================================================================

BEGIN
    DBMS_STATS.GATHER_TABLE_STATS(OWNNAME => USER, TABNAME => 'DIM_AIRLINE');
    DBMS_STATS.GATHER_TABLE_STATS(OWNNAME => USER, TABNAME => 'DIM_AIRPORT');
    DBMS_STATS.GATHER_TABLE_STATS(OWNNAME => USER, TABNAME => 'DIM_DATE');
    DBMS_STATS.GATHER_TABLE_STATS(OWNNAME => USER, TABNAME => 'FACT_FLIGHTS');
END;
/
