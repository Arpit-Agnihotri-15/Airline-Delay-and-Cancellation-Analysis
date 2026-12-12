// ============================================================================
// Power Query (M) Data Connection Scripts for Power BI Desktop
// Option A: Load from Processed Star Schema CSVs (data/processed/)
// Option B: Connect directly to Oracle Database Views (sql/07_create_views.sql)
// ============================================================================

// --- OPTION A: CSV Star Schema (Replace <PROJECT_ROOT> with local path) ---
// Query: FACT_FLIGHTS
let
    Source = Csv.Document(File.Contents("C:\CODING\HCL Trainig\Airline-Delay-and-Cancellation-Analysis\data\processed\fact_flights.csv"), [Delimiter=",", Columns=16, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    ChangedTypes = Table.TransformColumnTypes(PromotedHeaders, {
        {"Flight_ID", Int64.Type},
        {"Date_Key", Int64.Type},
        {"Airline_Key", Int64.Type},
        {"Origin_Airport_Key", Int64.Type},
        {"Destination_Airport_Key", Int64.Type},
        {"Flight_Number", type text},
        {"Scheduled_Departure", type datetime},
        {"Actual_Departure", type datetime},
        {"Scheduled_Arrival", type datetime},
        {"Actual_Arrival", type datetime},
        {"Departure_Delay", type number},
        {"Arrival_Delay", type number},
        {"Cancelled", Int64.Type},
        {"Cancellation_Reason", type text},
        {"Diverted", Int64.Type},
        {"Distance", type number}
    })
in
    ChangedTypes

// Query: DIM_AIRLINE
let
    Source = Csv.Document(File.Contents("C:\CODING\HCL Trainig\Airline-Delay-and-Cancellation-Analysis\data\processed\dim_airline.csv"), [Delimiter=",", Columns=3, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    ChangedTypes = Table.TransformColumnTypes(PromotedHeaders, {
        {"Airline_Key", Int64.Type},
        {"Airline_Code", type text},
        {"Airline_Name", type text}
    })
in
    ChangedTypes

// Query: DIM_AIRPORT
let
    Source = Csv.Document(File.Contents("C:\CODING\HCL Trainig\Airline-Delay-and-Cancellation-Analysis\data\processed\dim_airport.csv"), [Delimiter=",", Columns=5, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    ChangedTypes = Table.TransformColumnTypes(PromotedHeaders, {
        {"Airport_Key", Int64.Type},
        {"Airport_Code", type text},
        {"Airport_Name", type text},
        {"City", type text},
        {"State", type text}
    })
in
    ChangedTypes

// Query: DIM_DATE
let
    Source = Csv.Document(File.Contents("C:\CODING\HCL Trainig\Airline-Delay-and-Cancellation-Analysis\data\processed\dim_date.csv"), [Delimiter=",", Columns=8, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    ChangedTypes = Table.TransformColumnTypes(PromotedHeaders, {
        {"Date_Key", Int64.Type},
        {"Full_Date", type date},
        {"Day", Int64.Type},
        {"Month", Int64.Type},
        {"Month_Name", type text},
        {"Quarter", Int64.Type},
        {"Year", Int64.Type},
        {"Day_Of_Week", type text}
    })
in
    ChangedTypes
