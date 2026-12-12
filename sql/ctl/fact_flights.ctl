OPTIONS (SKIP=1, DIRECT=TRUE, ERRORS=50)
LOAD DATA
INFILE 'data/processed/fact_flights.csv'
TRUNCATE INTO TABLE FACT_FLIGHTS
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    Flight_ID                INTEGER EXTERNAL,
    Date_Key                 INTEGER EXTERNAL,
    Airline_Key              INTEGER EXTERNAL,
    Origin_Airport_Key       INTEGER EXTERNAL,
    Destination_Airport_Key  INTEGER EXTERNAL,
    Flight_Number            CHAR(10) NULLIF Flight_Number=BLANKS,
    Scheduled_Departure      TIMESTAMP "YYYY-MM-DD HH24:MI:SS",
    Actual_Departure         TIMESTAMP "YYYY-MM-DD HH24:MI:SS" NULLIF Actual_Departure=BLANKS,
    Scheduled_Arrival        TIMESTAMP "YYYY-MM-DD HH24:MI:SS",
    Actual_Arrival           TIMESTAMP "YYYY-MM-DD HH24:MI:SS" NULLIF Actual_Arrival=BLANKS,
    Departure_Delay          DECIMAL EXTERNAL NULLIF Departure_Delay=BLANKS,
    Arrival_Delay            DECIMAL EXTERNAL NULLIF Arrival_Delay=BLANKS,
    Cancelled                INTEGER EXTERNAL,
    Cancellation_Reason      CHAR(30) NULLIF Cancellation_Reason=BLANKS,
    Diverted                 INTEGER EXTERNAL,
    Distance                 DECIMAL EXTERNAL
)
