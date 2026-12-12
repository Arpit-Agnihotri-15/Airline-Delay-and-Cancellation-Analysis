-- ============================================================================
-- 01_create_tables.sql
-- Oracle Star Schema Table Definitions for Airline Delay & Cancellation Analysis
-- ============================================================================

-- Safe cleanup for re-runnable execution in Oracle SQL*Plus / SQLcl
BEGIN
    FOR t IN (
        SELECT table_name
        FROM user_tables
        WHERE table_name IN ('FACT_FLIGHTS', 'DIM_DATE', 'DIM_AIRPORT', 'DIM_AIRLINE')
    ) LOOP
        EXECUTE IMMEDIATE 'DROP TABLE ' || t.table_name || ' CASCADE CONSTRAINTS PURGE';
    END LOOP;
END;
/

CREATE TABLE DIM_AIRLINE (
    Airline_Key   NUMBER(6)     NOT NULL,
    Airline_Code  VARCHAR2(10)  NOT NULL,
    Airline_Name  VARCHAR2(120) NOT NULL
);

CREATE TABLE DIM_AIRPORT (
    Airport_Key   NUMBER(6)     NOT NULL,
    Airport_Code  VARCHAR2(5)   NOT NULL,
    Airport_Name  VARCHAR2(150) NOT NULL,
    City          VARCHAR2(100) NOT NULL,
    State         VARCHAR2(10)  NOT NULL
);

CREATE TABLE DIM_DATE (
    Date_Key     NUMBER(8)    NOT NULL,
    Full_Date    DATE         NOT NULL,
    Day          NUMBER(2)    NOT NULL,
    Month        NUMBER(2)    NOT NULL,
    Month_Name   VARCHAR2(15) NOT NULL,
    Quarter      NUMBER(1)    NOT NULL,
    Year         NUMBER(4)    NOT NULL,
    Day_Of_Week  VARCHAR2(15) NOT NULL
);

CREATE TABLE FACT_FLIGHTS (
    Flight_ID                NUMBER(12)    NOT NULL,
    Date_Key                 NUMBER(8)     NOT NULL,
    Airline_Key              NUMBER(6)     NOT NULL,
    Origin_Airport_Key       NUMBER(6)     NOT NULL,
    Destination_Airport_Key  NUMBER(6)     NOT NULL,
    Flight_Number            VARCHAR2(10),
    Scheduled_Departure      TIMESTAMP     NOT NULL,
    Actual_Departure         TIMESTAMP,
    Scheduled_Arrival        TIMESTAMP     NOT NULL,
    Actual_Arrival           TIMESTAMP,
    Departure_Delay          NUMBER(6, 2),
    Arrival_Delay            NUMBER(6, 2),
    Cancelled                NUMBER(1)     NOT NULL,
    Cancellation_Reason      VARCHAR2(30),
    Diverted                 NUMBER(1)     NOT NULL,
    Distance                 NUMBER(7, 2)  NOT NULL
);
