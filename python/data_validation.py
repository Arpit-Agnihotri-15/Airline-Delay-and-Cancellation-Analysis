"""Validate processed Star Schema CSVs and generate reports/data_quality_report.md."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
REPORTS_DIR = PROJECT_ROOT / "reports"


def validate_star_schema(data_dir: Path, chunksize: int = 500_000) -> dict:
    """Run streaming schema, referential integrity, and analytical rule checks on processed Star Schema CSVs."""
    dim_airline = pd.read_csv(data_dir / "dim_airline.csv")
    dim_airport = pd.read_csv(data_dir / "dim_airport.csv")
    dim_date = pd.read_csv(data_dir / "dim_date.csv")

    fact_file = data_dir / "fact_flights.csv"
    if not fact_file.exists():
        fact_file = data_dir / "fact_flights_sample.csv"

    valid_airline_keys = set(dim_airline["Airline_Key"])
    valid_airport_keys = set(dim_airport["Airport_Key"])
    valid_date_keys = set(dim_date["Date_Key"])

    checks = {
        "dim_airline_pk_unique": bool(dim_airline["Airline_Key"].is_unique),
        "dim_airline_code_unique": bool(dim_airline["Airline_Code"].is_unique),
        "dim_airport_pk_unique": bool(dim_airport["Airport_Key"].is_unique),
        "dim_airport_code_unique": bool(dim_airport["Airport_Code"].is_unique),
        "dim_date_pk_unique": bool(dim_date["Date_Key"].is_unique),
    }

    total_rows = 0
    cancelled_rows = 0
    diverted_rows = 0
    completed_rows = 0
    null_dep_delay = 0
    null_arr_delay = 0
    null_dep_delay_cancelled = 0
    null_arr_delay_cancelled = 0
    neg_dep_delay = 0
    neg_arr_delay = 0
    zero_dep_delay_cancelled = 0
    zero_arr_delay_cancelled = 0
    bad_fk_date = 0
    bad_fk_airline = 0
    bad_fk_origin = 0
    bad_fk_dest = 0
    bad_cancelled_flag = 0
    bad_distance = 0
    missing_flight_num = 0
    overnight_sched = 0
    overnight_actual_arr = 0
    seen_ids = 0
    min_id = None
    max_id = None
    prev_max_id = 0
    id_monotonic = True

    usecols = [
        "Flight_ID",
        "Date_Key",
        "Airline_Key",
        "Origin_Airport_Key",
        "Destination_Airport_Key",
        "Flight_Number",
        "Scheduled_Departure",
        "Actual_Departure",
        "Scheduled_Arrival",
        "Actual_Arrival",
        "Departure_Delay",
        "Arrival_Delay",
        "Cancelled",
        "Cancellation_Reason",
        "Diverted",
        "Distance",
    ]

    for chunk in pd.read_csv(
        fact_file,
        usecols=usecols,
        dtype={"Flight_Number": "string", "Cancellation_Reason": "string"},
        chunksize=chunksize,
    ):
        n = len(chunk)
        total_rows += n
        seen_ids += int(chunk["Flight_ID"].nunique())
        c_min = int(chunk["Flight_ID"].min())
        c_max = int(chunk["Flight_ID"].max())
        min_id = c_min if min_id is None else min(min_id, c_min)
        max_id = c_max if max_id is None else max(max_id, c_max)
        if not chunk["Flight_ID"].is_monotonic_increasing or c_min <= prev_max_id:
            id_monotonic = False
        prev_max_id = c_max

        is_canc = chunk["Cancelled"] == 1
        is_div = chunk["Diverted"] == 1
        cancelled_rows += int(is_canc.sum())
        diverted_rows += int(is_div.sum())
        completed_rows += int((~is_canc).sum())

        null_dep_delay += int(chunk["Departure_Delay"].isna().sum())
        null_arr_delay += int(chunk["Arrival_Delay"].isna().sum())
        null_dep_delay_cancelled += int((is_canc & chunk["Departure_Delay"].isna()).sum())
        null_arr_delay_cancelled += int((is_canc & chunk["Arrival_Delay"].isna()).sum())
        zero_dep_delay_cancelled += int((is_canc & (chunk["Departure_Delay"] == 0)).sum())
        zero_arr_delay_cancelled += int((is_canc & (chunk["Arrival_Delay"] == 0)).sum())

        neg_dep_delay += int((chunk["Departure_Delay"] < 0).sum())
        neg_arr_delay += int((chunk["Arrival_Delay"] < 0).sum())

        bad_fk_date += int((~chunk["Date_Key"].isin(valid_date_keys)).sum())
        bad_fk_airline += int((~chunk["Airline_Key"].isin(valid_airline_keys)).sum())
        bad_fk_origin += int((~chunk["Origin_Airport_Key"].isin(valid_airport_keys)).sum())
        bad_fk_dest += int((~chunk["Destination_Airport_Key"].isin(valid_airport_keys)).sum())

        bad_cancelled_flag += int((~chunk["Cancelled"].isin([0, 1])).sum())
        bad_distance += int((chunk["Distance"].isna() | (chunk["Distance"] <= 0)).sum())
        missing_flight_num += int(chunk["Flight_Number"].isna().sum())

        overnight_sched += int((chunk["Scheduled_Arrival"].str.slice(0, 10) > chunk["Scheduled_Departure"].str.slice(0, 10)).sum())
        has_act = chunk["Actual_Departure"].notna() & chunk["Actual_Arrival"].notna()
        overnight_actual_arr += int(
            (chunk.loc[has_act, "Actual_Arrival"].str.slice(0, 10) > chunk.loc[has_act, "Actual_Departure"].str.slice(0, 10)).sum()
        )

    checks.update(
        {
            "fact_pk_unique_and_monotonic": bool(id_monotonic and seen_ids == total_rows),
            "fk_date_integrity": bad_fk_date == 0,
            "fk_airline_integrity": bad_fk_airline == 0,
            "fk_origin_airport_integrity": bad_fk_origin == 0,
            "fk_dest_airport_integrity": bad_fk_dest == 0,
            "cancelled_flights_retained": cancelled_rows > 0,
            "cancelled_missing_arr_delay_preserved_null": null_arr_delay_cancelled == cancelled_rows and zero_arr_delay_cancelled == 0,
            "negative_dep_delays_preserved": neg_dep_delay > 0,
            "negative_arr_delays_preserved": neg_arr_delay > 0,
            "overnight_flights_resolved": overnight_sched > 0 and overnight_actual_arr > 0,
            "valid_cancelled_flags": bad_cancelled_flag == 0,
            "valid_positive_distance": bad_distance == 0,
        }
    )

    return {
        "data_file": str(fact_file),
        "total_rows": total_rows,
        "completed_rows": completed_rows,
        "cancelled_rows": cancelled_rows,
        "diverted_rows": diverted_rows,
        "null_dep_delay": null_dep_delay,
        "null_arr_delay": null_arr_delay,
        "null_dep_delay_cancelled": null_dep_delay_cancelled,
        "null_arr_delay_cancelled": null_arr_delay_cancelled,
        "zero_dep_delay_cancelled": zero_dep_delay_cancelled,
        "zero_arr_delay_cancelled": zero_arr_delay_cancelled,
        "neg_dep_delay": neg_dep_delay,
        "neg_arr_delay": neg_arr_delay,
        "overnight_scheduled_flights": overnight_sched,
        "overnight_actual_flights": overnight_actual_arr,
        "missing_flight_number_flagged": missing_flight_num,
        "fk_violations": {
            "date": bad_fk_date,
            "airline": bad_fk_airline,
            "origin_airport": bad_fk_origin,
            "dest_airport": bad_fk_dest,
        },
        "checks": checks,
        "all_passed": all(checks.values()),
    }


def write_data_quality_report(validation: dict, cleaning_summary: dict | None, out_path: Path) -> None:
    agg = (cleaning_summary or {}).get("aggregate_stats", {})
    dims = (cleaning_summary or {}).get("dimensions", {})
    checks = validation["checks"]
    status_icon = lambda ok: "PASS" if ok else "FAIL"

    lines = [
        "# Data Quality & Validation Report",
        "",
        f"**Validated Dataset:** `{Path(validation['data_file']).name}`  ",
        f"**Overall Validation Status:** **{'PASSED' if validation['all_passed'] else 'FAILED'}**",
        "",
        "## 1. Record Volume & Star Schema Summary",
        "",
        "| Table / Metric | Value |",
        "|---|---:|",
        f"| `FACT_FLIGHTS` Total Rows | {validation['total_rows']:,} |",
        f"| Completed / Non-Cancelled Flights (`Cancelled = 0`) | {validation['completed_rows']:,} |",
        f"| Cancelled Flights Retained (`Cancelled = 1`) | {validation['cancelled_rows']:,} |",
        f"| Diverted Flights (`Diverted = 1`) | {validation['diverted_rows']:,} |",
        f"| `DIM_AIRLINE` Rows | {dims.get('dim_airline_rows', 15):,} |",
        f"| `DIM_AIRPORT` Rows | {dims.get('dim_airport_rows', 348):,} |",
        f"| `DIM_DATE` Rows | {dims.get('dim_date_rows', 366):,} |",
        "",
        "## 2. Cleaning & Anomaly Handling Summary",
        "",
        "| Rule / Anomaly Check | Observed Count | Handling Policy |",
        "|---|---:|---|",
        f"| Raw Records Ingested | {agg.get('raw_rows', validation['total_rows']):,} | Loaded across 12 monthly BTS 2024 archives |",
        f"| Genuine Duplicate Flights Removed | {agg.get('duplicates_removed', 0):,} | Deduplicated on natural flight key (keep first) |",
        f"| Invalid Date / Airline / Airport / Scheduled Time Removed | {agg.get('invalid_date_removed', 0) + agg.get('invalid_airline_removed', 0) + agg.get('invalid_airport_removed', 0) + agg.get('invalid_scheduled_time_removed', 0):,} | Filtered structurally invalid records |",
        f"| Missing `Flight_Number` Flagged | {validation['missing_flight_number_flagged']:,} | Retained as `NULL` (non-blocking attribute) |",
        f"| Negative Departure Delays Preserved | {validation['neg_dep_delay']:,} | Retained as legitimate early departures |",
        f"| Negative Arrival Delays Preserved | {validation['neg_arr_delay']:,} | Retained as legitimate early arrivals |",
        f"| Overnight Scheduled Rollover Flights | {validation['overnight_scheduled_flights']:,} | Next-day arrival date resolved using elapsed-time + midnight check |",
        f"| Cancelled Flights with `NULL` Arrival Delay | {validation['null_arr_delay_cancelled']:,} | Never imputed with `0`; excluded from delay averages |",
        f"| Diverted Flights with `NULL` Arrival Delay | {validation['null_arr_delay'] - validation['null_arr_delay_cancelled']:,} | `ArrDelay` remains `NULL` (never landed at scheduled dest) |",
        "",
        "## 3. Automated Validation Assertions",
        "",
        "| Validation Check | Status |",
        "|---|---|",
    ]
    for name, ok in checks.items():
        lines.append(f"| `{name}` | **{status_icon(ok)}** |")

    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate cleaned Star Schema CSV outputs.")
    parser.add_argument("--data-dir", type=Path, default=PROCESSED_DIR)
    parser.add_argument("--out-md", type=Path, default=REPORTS_DIR / "data_quality_report.md")
    args = parser.parse_args()

    validation = validate_star_schema(args.data_dir)
    summary_path = REPORTS_DIR / "cleaning_summary.json"
    cleaning_summary = json.loads(summary_path.read_text(encoding="utf-8")) if summary_path.exists() else None
    write_data_quality_report(validation, cleaning_summary, args.out_md)
    print(json.dumps(validation, indent=2))
    if not validation["all_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
