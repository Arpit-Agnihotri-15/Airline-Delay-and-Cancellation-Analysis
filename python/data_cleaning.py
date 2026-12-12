"""Reusable Python data cleaning pipeline for US BTS On-Time Performance data."""

from __future__ import annotations

import argparse
import io
import json
from pathlib import Path
import re
import zipfile
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
SAMPLE_DIR = PROJECT_ROOT / "data" / "sample"
REPORTS_DIR = PROJECT_ROOT / "reports"

CARRIER_NAMES: dict[str, str] = {
    "9E": "Endeavor Air Inc.",
    "AA": "American Airlines Inc.",
    "AS": "Alaska Airlines Inc.",
    "B6": "JetBlue Airways",
    "DL": "Delta Air Lines Inc.",
    "F9": "Frontier Airlines Inc.",
    "G4": "Allegiant Air",
    "HA": "Hawaiian Airlines Inc.",
    "MQ": "Envoy Air",
    "NK": "Spirit Air Lines",
    "OH": "PSA Airlines Inc.",
    "OO": "SkyWest Airlines Inc.",
    "UA": "United Air Lines Inc.",
    "WN": "Southwest Airlines Co.",
    "YX": "Republic Airline",
}

CANCELLATION_REASON_MAP: dict[str, str] = {
    "A": "Carrier",
    "B": "Weather",
    "C": "National Air System",
    "D": "Security",
}

RAW_USECOLS = [
    "FlightDate",
    "Reporting_Airline",
    "Flight_Number_Reporting_Airline",
    "Origin",
    "OriginCityName",
    "OriginState",
    "Dest",
    "DestCityName",
    "DestState",
    "CRSDepTime",
    "DepTime",
    "DepDelay",
    "CRSArrTime",
    "ArrTime",
    "ArrDelay",
    "CRSElapsedTime",
    "Cancelled",
    "CancellationCode",
    "Diverted",
    "Distance",
]

AIRLINE_RE = re.compile(r"^[A-Z0-9]{2,3}$")
AIRPORT_RE = re.compile(r"^[A-Z]{3}$")

MIN_PLAUSIBLE_DELAY = -180.0
MAX_PLAUSIBLE_DELAY = 4320.0


def hhmm_to_minutes(series: pd.Series) -> pd.Series:
    """Convert HHMM strings/numbers (0000-2400) to minutes since midnight; invalid values become NaN."""
    num = pd.to_numeric(series, errors="coerce")
    valid = num.notna() & (num >= 0) & (num <= 2400) & ((num % 1) == 0)
    hh = np.where(valid, (num // 100), np.nan)
    mm = np.where(valid, (num % 100), np.nan)
    valid = valid & (hh >= 0) & (hh <= 24) & (mm >= 0) & (mm <= 59) & ~((hh == 24) & (mm > 0))
    result = pd.Series(np.where(valid, hh * 60.0 + mm, np.nan), index=series.index, dtype="float64")
    return result


def resolve_scheduled_timestamps(
    flight_dates: pd.Series,
    crs_dep_min: pd.Series,
    crs_arr_min: pd.Series,
    crs_elapsed_min: pd.Series | None = None,
) -> tuple[pd.Series, pd.Series]:
    """Compute Scheduled_Departure and Scheduled_Arrival timestamps handling overnight & timezone rollovers."""
    base_date = pd.to_datetime(flight_dates, errors="coerce").dt.normalize()
    sched_dep = base_date + pd.to_timedelta(crs_dep_min, unit="m")

    raw_diff = crs_arr_min - crs_dep_min
    if crs_elapsed_min is not None and crs_elapsed_min.notna().any():
        elap = crs_elapsed_min.fillna(raw_diff)
        best_k = np.zeros(len(flight_dates), dtype=np.int64)
        best_err = np.abs(raw_diff - elap)
        for k in (1, 2):
            err = np.abs((raw_diff + 1440.0 * k) - elap)
            mask = err < best_err
            best_k = np.where(mask, k, best_k)
            best_err = np.where(mask, err, best_err)
        # Fallback if elapsed was missing for specific rows
        missing_elap = crs_elapsed_min.isna().to_numpy()
        best_k = np.where(missing_elap & (crs_arr_min < crs_dep_min).to_numpy(), 1, best_k)
    else:
        best_k = np.where((crs_arr_min < crs_dep_min).fillna(False).to_numpy(), 1, 0)

    sched_arr = base_date + pd.to_timedelta(crs_arr_min + 1440.0 * best_k, unit="m")
    return sched_dep, sched_arr


def resolve_actual_timestamps(
    sched_ts: pd.Series,
    actual_hhmm_min: pd.Series,
    delay_min: pd.Series,
) -> pd.Series:
    """Resolve Actual_Departure or Actual_Arrival using exact delay when present, else nearest midnight rollover."""
    from_delay = sched_ts + pd.to_timedelta(delay_min, unit="m")

    # Fallback when delay_min is NaN but actual HHMM clock time exists
    need_fallback = delay_min.isna() & actual_hhmm_min.notna() & sched_ts.notna()
    result = from_delay.copy()
    if need_fallback.any():
        base = sched_ts.loc[need_fallback].dt.normalize()
        cand_same = base + pd.to_timedelta(actual_hhmm_min.loc[need_fallback], unit="m")
        cand_prev = cand_same - pd.Timedelta(days=1)
        cand_next = cand_same + pd.Timedelta(days=1)
        ref = sched_ts.loc[need_fallback]
        d_same = (cand_same - ref).abs()
        d_prev = (cand_prev - ref).abs()
        d_next = (cand_next - ref).abs()
        chosen = cand_same.where(d_same <= d_next, cand_next)
        chosen = chosen.where((chosen - ref).abs() <= d_prev, cand_prev)
        result.loc[need_fallback] = chosen

    return result


def compute_delay_minutes(scheduled_ts: pd.Series, actual_ts: pd.Series) -> pd.Series:
    """Calculate delay in minutes between two timestamps, preserving negatives and NaNs."""
    diff = (actual_ts - scheduled_ts).dt.total_seconds() / 60.0
    return diff


def split_city_state(city_name_series: pd.Series, state_series: pd.Series) -> tuple[pd.Series, pd.Series]:
    """Extract clean city name and 2-letter state code."""
    cities = city_name_series.fillna("").astype(str).str.strip()
    cities = cities.str.replace(r",\s*[A-Z]{2}$", "", regex=True).str.strip()
    states = state_series.fillna("").astype(str).str.strip().str.upper()
    cities = cities.where(cities != "", "Unknown")
    states = states.where(states != "", "UNK")
    return cities, states


def clean_flights_dataframe(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """
    Validate and clean a BTS flights DataFrame while preserving cancelled flights,
    legitimate negative delays, overnight timestamps, and NULL missing delays.
    """
    work = df.copy()
    raw_rows = len(work)
    stats: dict[str, int] = {
        "raw_rows": raw_rows,
        "missing_flight_number_flagged": int(work["Flight_Number_Reporting_Airline"].isna().sum()),
        "invalid_date_removed": 0,
        "invalid_airline_removed": 0,
        "invalid_airport_removed": 0,
        "invalid_scheduled_time_removed": 0,
        "invalid_actual_time_nullified": 0,
        "invalid_cancelled_flag_removed": 0,
        "invalid_distance_removed": 0,
        "implausible_delay_nullified": 0,
        "duplicates_removed": 0,
    }

    # Normalize string codes
    work["Airline_Code"] = work["Reporting_Airline"].astype("string").str.strip().str.upper()
    work["Origin_Airport_Code"] = work["Origin"].astype("string").str.strip().str.upper()
    work["Dest_Airport_Code"] = work["Dest"].astype("string").str.strip().str.upper()
    work["Flight_Number"] = (
        work["Flight_Number_Reporting_Airline"]
        .astype("string")
        .str.strip()
        .str.replace(r"\.0$", "", regex=True)
        .replace({"": pd.NA, "nan": pd.NA, "None": pd.NA, "<NA>": pd.NA})
    )

    # Parse and validate Flight_Date
    parsed_date = pd.to_datetime(work["FlightDate"], errors="coerce")
    bad_date = parsed_date.isna()
    stats["invalid_date_removed"] = int(bad_date.sum())

    # Validate Airline and Airport codes
    bad_airline = ~work["Airline_Code"].fillna("").str.match(AIRLINE_RE)
    stats["invalid_airline_removed"] = int(bad_airline.sum())

    bad_origin = ~work["Origin_Airport_Code"].fillna("").str.match(AIRPORT_RE)
    bad_dest = ~work["Dest_Airport_Code"].fillna("").str.match(AIRPORT_RE)
    bad_airport = bad_origin | bad_dest | (work["Origin_Airport_Code"] == work["Dest_Airport_Code"])
    stats["invalid_airport_removed"] = int(bad_airport.sum())

    # Validate scheduled HHMM times
    crs_dep_min = hhmm_to_minutes(work["CRSDepTime"])
    crs_arr_min = hhmm_to_minutes(work["CRSArrTime"])
    bad_sched_time = crs_dep_min.isna() | crs_arr_min.isna()
    stats["invalid_scheduled_time_removed"] = int(bad_sched_time.sum())

    # Validate Cancelled and Diverted flags
    cancelled_num = pd.to_numeric(work["Cancelled"], errors="coerce")
    bad_cancelled = ~cancelled_num.isin([0, 1])
    stats["invalid_cancelled_flag_removed"] = int(bad_cancelled.sum())

    diverted_num = pd.to_numeric(work.get("Diverted", 0), errors="coerce").fillna(0)
    diverted_num = diverted_num.where(diverted_num.isin([0, 1]), 0)

    # Validate Distance > 0
    dist_num = pd.to_numeric(work["Distance"], errors="coerce")
    bad_distance = dist_num.isna() | (dist_num <= 0)
    stats["invalid_distance_removed"] = int(bad_distance.sum())

    # Filter out structurally invalid rows
    keep_mask = ~(bad_date | bad_airline | bad_airport | bad_sched_time | bad_cancelled | bad_distance)
    work = work.loc[keep_mask].copy()
    parsed_date = parsed_date.loc[keep_mask]
    crs_dep_min = crs_dep_min.loc[keep_mask]
    crs_arr_min = crs_arr_min.loc[keep_mask]
    cancelled_num = cancelled_num.loc[keep_mask].astype("int8")
    diverted_num = diverted_num.loc[keep_mask].astype("int8")
    dist_num = dist_num.loc[keep_mask].astype("float64")

    # Validate actual HHMM times (nullify impossible clock values without dropping cancelled flights)
    dep_min = hhmm_to_minutes(work["DepTime"])
    arr_min = hhmm_to_minutes(work["ArrTime"])
    invalid_actual = (work["DepTime"].notna() & dep_min.isna()) | (work["ArrTime"].notna() & arr_min.isna())
    stats["invalid_actual_time_nullified"] = int(invalid_actual.sum())

    # Resolve Scheduled_Departure and Scheduled_Arrival with overnight & timezone handling
    crs_elapsed = pd.to_numeric(work.get("CRSElapsedTime"), errors="coerce")
    sched_dep, sched_arr = resolve_scheduled_timestamps(parsed_date, crs_dep_min, crs_arr_min, crs_elapsed)

    # Preserve legitimate negative delays; keep missing delays as NaN; nullify implausible outliers
    dep_delay = pd.to_numeric(work["DepDelay"], errors="coerce")
    arr_delay = pd.to_numeric(work["ArrDelay"], errors="coerce")

    implausible_dep = dep_delay.notna() & ((dep_delay < MIN_PLAUSIBLE_DELAY) | (dep_delay > MAX_PLAUSIBLE_DELAY))
    implausible_arr = arr_delay.notna() & ((arr_delay < MIN_PLAUSIBLE_DELAY) | (arr_delay > MAX_PLAUSIBLE_DELAY))
    stats["implausible_delay_nullified"] = int((implausible_dep | implausible_arr).sum())
    dep_delay = dep_delay.mask(implausible_dep)
    arr_delay = arr_delay.mask(implausible_arr)

    # Resolve Actual_Departure & Actual_Arrival
    actual_dep = resolve_actual_timestamps(sched_dep, dep_min, dep_delay)
    actual_arr = resolve_actual_timestamps(sched_arr, arr_min, arr_delay)

    # Cancellation reason mapping (only valid when Cancelled == 1)
    raw_reason = work["CancellationCode"].astype("string").str.strip().str.upper()
    cancel_reason = raw_reason.map(CANCELLATION_REASON_MAP)
    cancel_reason = cancel_reason.where(cancelled_num == 1, pd.NA)

    origin_city, origin_state = split_city_state(work["OriginCityName"], work["OriginState"])
    dest_city, dest_state = split_city_state(work["DestCityName"], work["DestState"])

    cleaned = pd.DataFrame(
        {
            "Flight_Date": parsed_date.dt.strftime("%Y-%m-%d"),
            "Date_Key": parsed_date.dt.strftime("%Y%m%d").astype("int32"),
            "Airline_Code": work["Airline_Code"],
            "Origin_Airport_Code": work["Origin_Airport_Code"],
            "Origin_City": origin_city,
            "Origin_State": origin_state,
            "Dest_Airport_Code": work["Dest_Airport_Code"],
            "Dest_City": dest_city,
            "Dest_State": dest_state,
            "Flight_Number": work["Flight_Number"],
            "Scheduled_Departure": sched_dep,
            "Actual_Departure": actual_dep,
            "Scheduled_Arrival": sched_arr,
            "Actual_Arrival": actual_arr,
            "Departure_Delay": dep_delay,
            "Arrival_Delay": arr_delay,
            "Cancelled": cancelled_num,
            "Cancellation_Reason": cancel_reason,
            "Diverted": diverted_num,
            "Distance": dist_num.round(2),
        },
        index=work.index,
    )

    # Remove genuine duplicates on natural flight key
    dedup_cols = [
        "Flight_Date",
        "Airline_Code",
        "Flight_Number",
        "Origin_Airport_Code",
        "Dest_Airport_Code",
        "Scheduled_Departure",
    ]
    before_dedup = len(cleaned)
    cleaned = cleaned.drop_duplicates(subset=dedup_cols, keep="first").reset_index(drop=True)
    stats["duplicates_removed"] = int(before_dedup - len(cleaned))
    stats["cleaned_rows"] = len(cleaned)
    stats["cancelled_rows_retained"] = int((cleaned["Cancelled"] == 1).sum())
    stats["negative_dep_delay_preserved"] = int((cleaned["Departure_Delay"] < 0).sum())
    stats["negative_arr_delay_preserved"] = int((cleaned["Arrival_Delay"] < 0).sum())
    stats["overnight_scheduled_rows"] = int(
        (cleaned["Scheduled_Arrival"].dt.normalize() > cleaned["Scheduled_Departure"].dt.normalize()).sum()
    )
    return cleaned, stats


def load_airport_name_lookup(airport_ref_path: Path | None) -> dict[str, str]:
    """Load IATA -> Airport Name mapping from OurAirports CSV if available."""
    if airport_ref_path is None or not airport_ref_path.exists():
        return {}
    ref = pd.read_csv(airport_ref_path, usecols=["iata_code", "name", "type"], low_memory=False)
    ref = ref[ref["iata_code"].notna() & ref["name"].notna()].copy()
    ref["iata_code"] = ref["iata_code"].astype(str).str.strip().str.upper()
    # Prefer large_airport / medium_airport if duplicate IATA exists
    priority = {"large_airport": 0, "medium_airport": 1, "small_airport": 2}
    ref["prio"] = ref["type"].map(priority).fillna(9)
    ref = ref.sort_values("prio").drop_duplicates(subset=["iata_code"], keep="first")
    return dict(zip(ref["iata_code"], ref["name"].astype(str).str.strip()))


def build_dimensions(
    airline_codes: set[str],
    airport_meta: dict[str, tuple[str, str]],
    date_values: set[str],
    airport_name_lookup: dict[str, str],
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Construct DIM_AIRLINE, DIM_AIRPORT, and DIM_DATE DataFrames."""
    sorted_airlines = sorted(airline_codes)
    dim_airline = pd.DataFrame(
        {
            "Airline_Key": range(1, len(sorted_airlines) + 1),
            "Airline_Code": sorted_airlines,
            "Airline_Name": [CARRIER_NAMES.get(c, f"Carrier {c}") for c in sorted_airlines],
        }
    )

    sorted_airports = sorted(airport_meta.keys())
    dim_airport = pd.DataFrame(
        {
            "Airport_Key": range(1, len(sorted_airports) + 1),
            "Airport_Code": sorted_airports,
            "Airport_Name": [
                airport_name_lookup.get(c, f"{airport_meta[c][0]} ({c}) Airport")
                for c in sorted_airports
            ],
            "City": [airport_meta[c][0] for c in sorted_airports],
            "State": [airport_meta[c][1] for c in sorted_airports],
        }
    )

    dt_series = pd.to_datetime(sorted(date_values))
    dim_date = pd.DataFrame(
        {
            "Date_Key": dt_series.strftime("%Y%m%d").astype(int),
            "Full_Date": dt_series.strftime("%Y-%m-%d"),
            "Day": dt_series.day,
            "Month": dt_series.month,
            "Month_Name": dt_series.strftime("%B"),
            "Quarter": dt_series.quarter,
            "Year": dt_series.year,
            "Day_Of_Week": dt_series.strftime("%A"),
        }
    )
    return dim_airline, dim_airport, dim_date


def map_fact_keys(
    cleaned_df: pd.DataFrame,
    airline_map: dict[str, int],
    airport_map: dict[str, int],
    start_flight_id: int,
) -> pd.DataFrame:
    """Convert cleaned flights DataFrame into FACT_FLIGHTS Star Schema format."""
    fact = pd.DataFrame(
        {
            "Flight_ID": np.arange(start_flight_id, start_flight_id + len(cleaned_df), dtype=np.int64),
            "Date_Key": cleaned_df["Date_Key"].to_numpy(),
            "Airline_Key": cleaned_df["Airline_Code"].map(airline_map).to_numpy(dtype=np.int32),
            "Origin_Airport_Key": cleaned_df["Origin_Airport_Code"].map(airport_map).to_numpy(dtype=np.int32),
            "Destination_Airport_Key": cleaned_df["Dest_Airport_Code"].map(airport_map).to_numpy(dtype=np.int32),
            "Flight_Number": cleaned_df["Flight_Number"].to_numpy(),
            "Scheduled_Departure": cleaned_df["Scheduled_Departure"].dt.strftime("%Y-%m-%d %H:%M:%S"),
            "Actual_Departure": cleaned_df["Actual_Departure"].dt.strftime("%Y-%m-%d %H:%M:%S"),
            "Scheduled_Arrival": cleaned_df["Scheduled_Arrival"].dt.strftime("%Y-%m-%d %H:%M:%S"),
            "Actual_Arrival": cleaned_df["Actual_Arrival"].dt.strftime("%Y-%m-%d %H:%M:%S"),
            "Departure_Delay": cleaned_df["Departure_Delay"].round(2),
            "Arrival_Delay": cleaned_df["Arrival_Delay"].round(2),
            "Cancelled": cleaned_df["Cancelled"].to_numpy(),
            "Cancellation_Reason": cleaned_df["Cancellation_Reason"].to_numpy(),
            "Diverted": cleaned_df["Diverted"].to_numpy(),
            "Distance": cleaned_df["Distance"].to_numpy(),
        }
    )
    return fact


def run_pipeline(year: int = 2024, sample_per_month: int = 5000) -> dict:
    """Execute full two-pass streaming cleaning pipeline over all monthly BTS ZIP files."""
    zip_files = sorted(
        RAW_DIR.glob(f"On_Time_Reporting_Carrier_On_Time_Performance_1987_present_{year}_*.zip"),
        key=lambda p: int(p.stem.rsplit("_", 1)[-1]),
    )
    if not zip_files:
        raise FileNotFoundError(f"No raw BTS ZIP files found in {RAW_DIR} for year {year}")

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    SAMPLE_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    airport_name_lookup = load_airport_name_lookup(RAW_DIR / "ourairports_airports.csv")

    # Pass 1: Collect unique dimension entities and clean each month into temporary parquet/csv?
    # Better: process each month once, save monthly cleaned staging, collect dimensions, then write Star Schema!
    staging_dir = PROCESSED_DIR / "_staging"
    staging_dir.mkdir(parents=True, exist_ok=True)

    airline_codes: set[str] = set()
    airport_meta: dict[str, tuple[str, str]] = {}
    date_values: set[str] = set()
    aggregate_stats: dict[str, int] = {}
    monthly_stats: list[dict] = []

    for idx, zpath in enumerate(zip_files, start=1):
        with zipfile.ZipFile(zpath, "r") as zf:
            csv_name = [n for n in zf.namelist() if n.endswith(".csv")][0]
            raw_bytes = zf.read(csv_name)

        raw_df = pd.read_csv(
            io.BytesIO(raw_bytes),
            usecols=RAW_USECOLS,
            dtype={
                "FlightDate": "string",
                "Reporting_Airline": "string",
                "Flight_Number_Reporting_Airline": "string",
                "Origin": "string",
                "OriginCityName": "string",
                "OriginState": "string",
                "Dest": "string",
                "DestCityName": "string",
                "DestState": "string",
                "CRSDepTime": "string",
                "DepTime": "string",
                "CRSArrTime": "string",
                "ArrTime": "string",
                "CancellationCode": "string",
            },
            low_memory=False,
        )
        cleaned, stats = clean_flights_dataframe(raw_df)
        stats["month"] = idx
        monthly_stats.append(stats)

        for k, v in stats.items():
            if k != "month":
                aggregate_stats[k] = aggregate_stats.get(k, 0) + int(v)

        airline_codes.update(cleaned["Airline_Code"].unique())
        date_values.update(cleaned["Flight_Date"].unique())

        orig_pairs = cleaned[["Origin_Airport_Code", "Origin_City", "Origin_State"]].drop_duplicates("Origin_Airport_Code")
        for code, city, state in orig_pairs.itertuples(index=False):
            airport_meta.setdefault(str(code), (str(city), str(state)))
        dest_pairs = cleaned[["Dest_Airport_Code", "Dest_City", "Dest_State"]].drop_duplicates("Dest_Airport_Code")
        for code, city, state in dest_pairs.itertuples(index=False):
            airport_meta.setdefault(str(code), (str(city), str(state)))

        cleaned.to_pickle(staging_dir / f"month_{idx:02d}.pkl")
        print(
            f"[Pass 1] Month {idx:02d}: {stats['raw_rows']:,} -> {stats['cleaned_rows']:,} rows "
            f"(cancelled={stats['cancelled_rows_retained']:,}, dups_removed={stats['duplicates_removed']})",
            flush=True,
        )

    dim_airline, dim_airport, dim_date = build_dimensions(
        airline_codes, airport_meta, date_values, airport_name_lookup
    )
    dim_airline.to_csv(PROCESSED_DIR / "dim_airline.csv", index=False)
    dim_airport.to_csv(PROCESSED_DIR / "dim_airport.csv", index=False)
    dim_date.to_csv(PROCESSED_DIR / "dim_date.csv", index=False)

    # Also write dimension CSVs to data/sample/
    dim_airline.to_csv(SAMPLE_DIR / "dim_airline.csv", index=False)
    dim_airport.to_csv(SAMPLE_DIR / "dim_airport.csv", index=False)
    dim_date.to_csv(SAMPLE_DIR / "dim_date.csv", index=False)

    airline_map = dict(zip(dim_airline["Airline_Code"], dim_airline["Airline_Key"]))
    airport_map = dict(zip(dim_airport["Airport_Code"], dim_airport["Airport_Key"]))

    fact_out = PROCESSED_DIR / "fact_flights.csv"
    sample_frames: list[pd.DataFrame] = []
    next_flight_id = 1

    for idx in range(1, len(zip_files) + 1):
        pkl_path = staging_dir / f"month_{idx:02d}.pkl"
        cleaned = pd.read_pickle(pkl_path)
        fact_chunk = map_fact_keys(cleaned, airline_map, airport_map, next_flight_id)
        next_flight_id += len(fact_chunk)

        fact_chunk.to_csv(
            fact_out,
            mode="w" if idx == 1 else "a",
            header=(idx == 1),
            index=False,
        )

        n_sample = min(sample_per_month, len(fact_chunk))
        sample_frames.append(fact_chunk.sample(n=n_sample, random_state=42 + idx))
        pkl_path.unlink()
        print(f"[Pass 2] Month {idx:02d}: wrote {len(fact_chunk):,} rows to fact_flights.csv", flush=True)

    staging_dir.rmdir()

    sample_fact = pd.concat(sample_frames, ignore_index=True).sort_values("Flight_ID").reset_index(drop=True)
    sample_fact.to_csv(SAMPLE_DIR / "fact_flights_sample.csv", index=False)

    summary = {
        "year": year,
        "dimensions": {
            "dim_airline_rows": len(dim_airline),
            "dim_airport_rows": len(dim_airport),
            "dim_date_rows": len(dim_date),
        },
        "aggregate_stats": aggregate_stats,
        "sample_rows": len(sample_fact),
        "monthly_stats": monthly_stats,
    }
    (REPORTS_DIR / "cleaning_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Cleaning pipeline complete. Total FACT_FLIGHTS rows: {aggregate_stats['cleaned_rows']:,}", flush=True)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Clean BTS 2024 data and build Star Schema CSVs.")
    parser.add_argument("--year", type=int, default=2024)
    parser.add_argument("--sample-per-month", type=int, default=5000)
    args = parser.parse_args()
    run_pipeline(year=args.year, sample_per_month=args.sample_per_month)


if __name__ == "__main__":
    main()
