OPTIONS (SKIP=1, DIRECT=FALSE)
LOAD DATA
INFILE 'data/processed/dim_airport.csv'
TRUNCATE INTO TABLE DIM_AIRPORT
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    Airport_Key   INTEGER EXTERNAL,
    Airport_Code  CHAR(5),
    Airport_Name  CHAR(150),
    City          CHAR(100),
    State         CHAR(10)
)
