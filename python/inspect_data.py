"""Inspect raw BTS On-Time Performance ZIP archives and summarize schema, completeness, and edge cases."""

from __future__ import annotations

import argparse
import io
import json
from pathlib import Path
import zipfile
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"

INSPECT_COLS = [
    "Year",
    "Quarter",
    "Month",
    "DayofMonth",
    "DayOfWeek",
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
    "Cancelled",
    "CancellationCode",
    "Diverted",
    "Distance",
]

RAW_DTYPES = {
    "Year": "Int16",
    "Quarter": "Int8",
    "Month": "Int8",
    "DayofMonth": "Int8",
    "DayOfWeek": "Int8",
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
    "DepDelay": "float64",
    "CRSArrTime": "string",
    "ArrTime": "string",
    "ArrDelay": "float64",
    "Cancelled": "float64",
    "CancellationCode": "string",
    "Diverted": "float64",
    "Distance": "float64",
}

KEY_COLS = [
    "FlightDate",
    "Reporting_Airline",
    "Flight_Number_Reporting_Airline",
    "Origin",
    "Dest",
    "CRSDepTime",
]


def inspect_archives(raw_dir: Path, year: int) -> dict:
    zip_files = sorted(
        raw_dir.glob(f"On_Time_Reporting_Carrier_On_Time_Performance_1987_present_{year}_*.zip"),
        key=lambda p: int(p.stem.rsplit("_", 1)[-1]),
    )
    if not zip_files:
        raise FileNotFoundError(f"No BTS ZIP archives found in {raw_dir} for year {year}")

    total_rows = 0
    total_cancelled = 0
    total_diverted = 0
    neg_dep = 0
    neg_arr = 0
    overnight_sched = 0
    null_totals = {c: 0 for c in INSPECT_COLS}
    cancel_codes: dict[str, int] = {}
    airlines: set[str] = set()
    origin_airports: set[str] = set()
    dest_airports: set[str] = set()
    monthly_summary = []
    exact_dups = 0
    key_dups = 0
    all_columns: list[str] = []

    for zpath in zip_files:
        with zipfile.ZipFile(zpath, "r") as zf:
            csv_name = [n for n in zf.namelist() if n.endswith(".csv")][0]
            raw_bytes = zf.read(csv_name)
        if not all_columns:
            all_columns = list(pd.read_csv(io.BytesIO(raw_bytes), nrows=0).columns)
        df = pd.read_csv(
            io.BytesIO(raw_bytes),
            usecols=INSPECT_COLS,
            dtype=RAW_DTYPES,
            low_memory=False,
        )

        rows = len(df)
        cancelled = int((df["Cancelled"] == 1).sum())
        diverted = int((df["Diverted"] == 1).sum())
        total_rows += rows
        total_cancelled += cancelled
        total_diverted += diverted
        neg_dep += int((df["DepDelay"] < 0).sum())
        neg_arr += int((df["ArrDelay"] < 0).sum())

        crs_dep_num = pd.to_numeric(df["CRSDepTime"], errors="coerce")
        crs_arr_num = pd.to_numeric(df["CRSArrTime"], errors="coerce")
        overnight_sched += int((crs_arr_num < crs_dep_num).sum())

        exact_dups += int(df.duplicated().sum())
        key_dups += int(df.duplicated(subset=KEY_COLS).sum())

        for col in INSPECT_COLS:
            null_totals[col] += int(df[col].isna().sum())

        for code, cnt in df["CancellationCode"].dropna().value_counts().items():
            cancel_codes[str(code)] = cancel_codes.get(str(code), 0) + int(cnt)

        airlines.update(df["Reporting_Airline"].dropna().astype(str).unique())
        origin_airports.update(df["Origin"].dropna().astype(str).unique())
        dest_airports.update(df["Dest"].dropna().astype(str).unique())

        month_num = int(df["Month"].iloc[0])
        monthly_summary.append({
            "month": month_num,
            "file": zpath.name,
            "zip_mb": round(zpath.stat().st_size / (1024 * 1024), 2),
            "rows": rows,
            "cancelled": cancelled,
            "cancel_rate_pct": round(cancelled / rows * 100, 2),
            "diverted": diverted,
        })
        print(f"Inspected month {month_num:02d}: {rows:,} rows, {cancelled:,} cancelled", flush=True)

    return {
        "year": year,
        "files_count": len(zip_files),
        "raw_column_count": len(all_columns),
        "selected_columns": INSPECT_COLS,
        "total_rows": total_rows,
        "total_cancelled": total_cancelled,
        "overall_cancel_rate_pct": round(total_cancelled / total_rows * 100, 3),
        "total_diverted": total_diverted,
        "negative_dep_delay_rows": neg_dep,
        "negative_arr_delay_rows": neg_arr,
        "overnight_scheduled_rows": overnight_sched,
        "exact_duplicate_rows": exact_dups,
        "key_duplicate_rows": key_dups,
        "unique_airlines_count": len(airlines),
        "unique_airlines": sorted(airlines),
        "unique_origin_airports": len(origin_airports),
        "unique_dest_airports": len(dest_airports),
        "cancellation_codes": cancel_codes,
        "null_counts": null_totals,
        "monthly_summary": monthly_summary,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect raw BTS ZIP archives.")
    parser.add_argument("--year", type=int, default=2024)
    parser.add_argument("--out-json", type=Path, default=None)
    args = parser.parse_args()

    summary = inspect_archives(RAW_DIR, args.year)
    text = json.dumps(summary, indent=2)
    print(text)
    if args.out_json:
        args.out_json.parent.mkdir(parents=True, exist_ok=True)
        args.out_json.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
