"""Automated pytest edge-case and data-quality validation suite."""

from __future__ import annotations

from pathlib import Path
import sys
import numpy as np
import pandas as pd
import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "python"))

from data_cleaning import clean_flights_dataframe, compute_delay_minutes
from data_validation import validate_star_schema


def _base_row(**overrides) -> dict:
    row = {
        "FlightDate": "2024-01-15",
        "Reporting_Airline": "DL",
        "Flight_Number_Reporting_Airline": "101",
        "Origin": "ATL",
        "OriginCityName": "Atlanta, GA",
        "OriginState": "GA",
        "Dest": "ORD",
        "DestCityName": "Chicago, IL",
        "DestState": "IL",
        "CRSDepTime": "0830",
        "DepTime": "0830",
        "DepDelay": 0.0,
        "CRSArrTime": "0945",
        "ArrTime": "0945",
        "ArrDelay": 0.0,
        "CRSElapsedTime": 135.0,
        "Cancelled": 0.0,
        "CancellationCode": None,
        "Diverted": 0.0,
        "Distance": 606.0,
    }
    row.update(overrides)
    return row


def test_cancelled_flight_with_missing_actual_times_retained():
    df = pd.DataFrame([
        _base_row(
            DepTime=None,
            DepDelay=None,
            ArrTime=None,
            ArrDelay=None,
            Cancelled=1.0,
            CancellationCode="B",
        )
    ])
    cleaned, stats = clean_flights_dataframe(df)
    assert len(cleaned) == 1
    assert cleaned.loc[0, "Cancelled"] == 1
    assert cleaned.loc[0, "Cancellation_Reason"] == "Weather"
    assert pd.isna(cleaned.loc[0, "Actual_Departure"])
    assert pd.isna(cleaned.loc[0, "Actual_Arrival"])
    assert pd.isna(cleaned.loc[0, "Departure_Delay"])
    assert pd.isna(cleaned.loc[0, "Arrival_Delay"])
    assert stats["cancelled_rows_retained"] == 1


def test_negative_departure_delay_preserved():
    df = pd.DataFrame([_base_row(CRSDepTime="0830", DepTime="0818", DepDelay=-12.0)])
    cleaned, _ = clean_flights_dataframe(df)
    assert cleaned.loc[0, "Departure_Delay"] == -12.0


def test_negative_arrival_delay_preserved():
    df = pd.DataFrame([_base_row(CRSArrTime="0945", ArrTime="0920", ArrDelay=-25.0)])
    cleaned, _ = clean_flights_dataframe(df)
    assert cleaned.loc[0, "Arrival_Delay"] == -25.0


def test_overnight_flight_timestamps_and_delay():
    # Scheduled 23:30 Jan 15 -> 07:50 Jan 16; delayed 20 min -> 23:50 Jan 15 -> 08:10 Jan 16
    df = pd.DataFrame([
        _base_row(
            FlightDate="2024-01-15",
            CRSDepTime="2330",
            DepTime="2350",
            DepDelay=20.0,
            CRSArrTime="0750",
            ArrTime="0810",
            ArrDelay=20.0,
            CRSElapsedTime=320.0,
        ),
        # Also test departure delayed past midnight: scheduled 23:55 Jan 15, actual 00:15 Jan 16
        _base_row(
            FlightDate="2024-01-15",
            Flight_Number_Reporting_Airline="202",
            CRSDepTime="2355",
            DepTime="0015",
            DepDelay=20.0,
            CRSArrTime="0115",
            ArrTime="0135",
            ArrDelay=20.0,
            CRSElapsedTime=80.0,
        ),
    ])
    cleaned, _ = clean_flights_dataframe(df)
    assert cleaned.loc[0, "Scheduled_Departure"] == pd.Timestamp("2024-01-15 23:30:00")
    assert cleaned.loc[0, "Scheduled_Arrival"] == pd.Timestamp("2024-01-16 07:50:00")
    assert cleaned.loc[0, "Actual_Arrival"] == pd.Timestamp("2024-01-16 08:10:00")
    assert compute_delay_minutes(cleaned["Scheduled_Arrival"], cleaned["Actual_Arrival"]).iloc[0] == 20.0

    assert cleaned.loc[1, "Scheduled_Departure"] == pd.Timestamp("2024-01-15 23:55:00")
    assert cleaned.loc[1, "Actual_Departure"] == pd.Timestamp("2024-01-16 00:15:00")
    assert compute_delay_minutes(cleaned["Scheduled_Departure"], cleaned["Actual_Departure"]).iloc[1] == 20.0


def test_cross_timezone_same_day_not_misclassified_as_overnight():
    # ATL (ET) 08:25 -> HSV (CT) 08:24 is 59 min elapsed on the SAME calendar day
    df = pd.DataFrame([
        _base_row(
            Origin="ATL",
            Dest="HSV",
            CRSDepTime="0825",
            DepTime="0825",
            DepDelay=0.0,
            CRSArrTime="0824",
            ArrTime="0824",
            ArrDelay=0.0,
            CRSElapsedTime=59.0,
        )
    ])
    cleaned, _ = clean_flights_dataframe(df)
    assert cleaned.loc[0, "Scheduled_Departure"].date() == cleaned.loc[0, "Scheduled_Arrival"].date()


def test_duplicate_flight_identified_and_removed():
    row1 = _base_row(Flight_Number_Reporting_Airline="555")
    row2 = _base_row(Flight_Number_Reporting_Airline="555")
    df = pd.DataFrame([row1, row2])
    cleaned, stats = clean_flights_dataframe(df)
    assert len(cleaned) == 1
    assert stats["duplicates_removed"] == 1


def test_missing_scheduled_time_flagged_and_removed():
    df = pd.DataFrame([
        _base_row(CRSDepTime=None),
        _base_row(Flight_Number_Reporting_Airline="102"),
    ])
    cleaned, stats = clean_flights_dataframe(df)
    assert len(cleaned) == 1
    assert stats["invalid_scheduled_time_removed"] == 1


def test_invalid_airport_code_flagged_and_removed():
    df = pd.DataFrame([
        _base_row(Origin="INVALID", Flight_Number_Reporting_Airline="101"),
        _base_row(Dest="12", Flight_Number_Reporting_Airline="102"),
        _base_row(Origin="ATL", Dest="ATL", Flight_Number_Reporting_Airline="103"),
        _base_row(Flight_Number_Reporting_Airline="104"),
    ])
    cleaned, stats = clean_flights_dataframe(df)
    assert len(cleaned) == 1
    assert stats["invalid_airport_removed"] == 3


def test_missing_arrival_delay_excluded_from_average_denominator():
    df = pd.DataFrame([
        _base_row(Flight_Number_Reporting_Airline="101", ArrDelay=10.0),
        _base_row(Flight_Number_Reporting_Airline="102", ArrDelay=20.0),
        _base_row(Flight_Number_Reporting_Airline="103", ArrTime=None, ArrDelay=None, Cancelled=1.0, CancellationCode="A"),
        _base_row(Flight_Number_Reporting_Airline="104", ArrTime=None, ArrDelay=None, Diverted=1.0),
    ])
    cleaned, _ = clean_flights_dataframe(df)
    valid_arr = cleaned.loc[cleaned["Cancelled"] == 0, "Arrival_Delay"].dropna()
    assert len(valid_arr) == 2
    assert valid_arr.mean() == pytest.approx(15.0)


def test_cancelled_flight_included_in_cancellation_denominator():
    df = pd.DataFrame([
        _base_row(Flight_Number_Reporting_Airline="101", Cancelled=0.0),
        _base_row(Flight_Number_Reporting_Airline="102", Cancelled=0.0),
        _base_row(Flight_Number_Reporting_Airline="103", Cancelled=0.0),
        _base_row(Flight_Number_Reporting_Airline="104", DepTime=None, DepDelay=None, ArrTime=None, ArrDelay=None, Cancelled=1.0, CancellationCode="C"),
    ])
    cleaned, _ = clean_flights_dataframe(df)
    cancel_rate = (cleaned["Cancelled"] == 1).sum() / len(cleaned) * 100.0
    assert len(cleaned) == 4
    assert cancel_rate == pytest.approx(25.0)


def test_2400_midnight_time_and_float_flight_number():
    df = pd.DataFrame([
        _base_row(
            FlightDate="2024-01-15",
            Flight_Number_Reporting_Airline="4801.0",
            CRSDepTime="2300",
            DepTime="2400",
            DepDelay=60.0,
            CRSArrTime="2400",
            ArrTime="0100",
            ArrDelay=60.0,
            CRSElapsedTime=60.0,
        )
    ])
    cleaned, _ = clean_flights_dataframe(df)
    assert cleaned.loc[0, "Flight_Number"] == "4801"
    assert cleaned.loc[0, "Scheduled_Arrival"] == pd.Timestamp("2024-01-16 00:00:00")
    assert cleaned.loc[0, "Actual_Departure"] == pd.Timestamp("2024-01-16 00:00:00")


def test_sample_star_schema_integrity():
    sample_dir = PROJECT_ROOT / "data" / "sample"
    res = validate_star_schema(sample_dir)
    assert res["all_passed"] is True
    assert res["total_rows"] == 60000
