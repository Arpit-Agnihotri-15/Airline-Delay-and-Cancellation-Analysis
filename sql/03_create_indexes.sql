-- ============================================================================
-- 03_create_indexes.sql
-- Analytical & Foreign Key Indexes for Star Schema Query Performance
-- ============================================================================

CREATE INDEX IDX_FACT_DATE_KEY
    ON FACT_FLIGHTS (Date_Key);

CREATE INDEX IDX_FACT_AIRLINE_KEY
    ON FACT_FLIGHTS (Airline_Key);

CREATE INDEX IDX_FACT_ORIGIN_KEY
    ON FACT_FLIGHTS (Origin_Airport_Key);

CREATE INDEX IDX_FACT_DEST_KEY
    ON FACT_FLIGHTS (Destination_Airport_Key);

CREATE INDEX IDX_FACT_ROUTE
    ON FACT_FLIGHTS (Origin_Airport_Key, Destination_Airport_Key);

CREATE INDEX IDX_FACT_CANCELLED
    ON FACT_FLIGHTS (Cancelled);

CREATE INDEX IDX_DIM_DATE_YEAR_MONTH
    ON DIM_DATE (Year, Month);
