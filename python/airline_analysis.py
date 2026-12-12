"""Compute comprehensive full-dataset analytical metrics matching Oracle SQL views."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
REPORTS_DIR = PROJECT_ROOT / "reports"


def _agg_update(store: dict, key, dep_sum: float, dep_cnt: int, arr_sum: float, arr_cnt: int,
                total: int, completed: int, cancelled: int, otp_cnt: int, early_cnt: int,
                dist_sum: float = 0.0) -> None:
    rec = store.get(key)
    if rec is None:
        store[key] = [total, completed, cancelled, dep_sum, dep_cnt, arr_sum, arr_cnt, otp_cnt, early_cnt, dist_sum]
    else:
        rec[0] += total
        rec[1] += completed
        rec[2] += cancelled
        rec[3] += dep_sum
        rec[4] += dep_cnt
        rec[5] += arr_sum
        rec[6] += arr_cnt
        rec[7] += otp_cnt
        rec[8] += early_cnt
        rec[9] += dist_sum


def _finalize_records(store: dict, key_cols: list[str]) -> pd.DataFrame:
    rows = []
    for k, v in store.items():
        total, completed, cancelled, dep_s, dep_c, arr_s, arr_c, otp_c, early_c, dist_s = v
        k_tuple = k if isinstance(k, tuple) else (k,)
        row = dict(zip(key_cols, k_tuple))
        row.update(
            {
                "Total_Flights": total,
                "Completed_Flights": completed,
                "Cancelled_Flights": cancelled,
                "Cancellation_Rate_Pct": round(cancelled * 100.0 / total, 2) if total else None,
                "Avg_Departure_Delay_Min": round(dep_s / dep_c, 2) if dep_c else None,
                "Avg_Arrival_Delay_Min": round(arr_s / arr_c, 2) if arr_c else None,
                "On_Time_Performance_Pct": round(otp_c * 100.0 / arr_c, 2) if arr_c else None,
                "Early_Arrival_Pct": round(early_c * 100.0 / arr_c, 2) if arr_c else None,
                "Avg_Distance_Miles": round(dist_s / total, 1) if total else None,
                "Valid_Dep_Count": dep_c,
                "Valid_Arr_Count": arr_c,
            }
        )
        rows.append(row)
    return pd.DataFrame(rows)


def compute_full_analysis(data_dir: Path, chunksize: int = 500_000) -> dict:
    dim_airline = pd.read_csv(data_dir / "dim_airline.csv")
    dim_airport = pd.read_csv(data_dir / "dim_airport.csv")
    dim_date = pd.read_csv(data_dir / "dim_date.csv")

    fact_file = data_dir / "fact_flights.csv"
    if not fact_file.exists():
        fact_file = data_dir / "fact_flights_sample.csv"

    date_month_map = dict(zip(dim_date["Date_Key"], dim_date["Month"]))
    month_name_map = dict(zip(dim_date["Month"], dim_date["Month_Name"]))

    overall = [0, 0, 0, 0.0, 0, 0.0, 0, 0, 0, 0.0]
    airline_store: dict = {}
    origin_store: dict = {}
    dest_store: dict = {}
    month_store: dict = {}
    route_store: dict = {}
    dist_band_store: dict = {}
    cancel_reasons: dict[str, int] = {}
    delay_buckets: dict[str, int] = {}

    usecols = [
        "Date_Key",
        "Airline_Key",
        "Origin_Airport_Key",
        "Destination_Airport_Key",
        "Departure_Delay",
        "Arrival_Delay",
        "Cancelled",
        "Cancellation_Reason",
        "Diverted",
        "Distance",
    ]

    for chunk in pd.read_csv(fact_file, usecols=usecols, dtype={"Cancellation_Reason": "string"}, chunksize=chunksize):
        chunk["Month"] = chunk["Date_Key"].map(date_month_map)
        is_comp = chunk["Cancelled"] == 0
        valid_dep = is_comp & chunk["Departure_Delay"].notna()
        valid_arr = is_comp & chunk["Arrival_Delay"].notna()
        is_otp = valid_arr & (chunk["Arrival_Delay"] < 15)
        is_early = valid_arr & (chunk["Arrival_Delay"] < 0)

        chunk["_comp"] = is_comp.astype(np.int64)
        chunk["_canc"] = chunk["Cancelled"].astype(np.int64)
        chunk["_dep_val"] = np.where(valid_dep, chunk["Departure_Delay"], 0.0)
        chunk["_dep_cnt"] = valid_dep.astype(np.int64)
        chunk["_arr_val"] = np.where(valid_arr, chunk["Arrival_Delay"], 0.0)
        chunk["_arr_cnt"] = valid_arr.astype(np.int64)
        chunk["_otp_cnt"] = is_otp.astype(np.int64)
        chunk["_early_cnt"] = is_early.astype(np.int64)
        chunk["_tot"] = 1

        # Overall
        overall[0] += len(chunk)
        overall[1] += int(chunk["_comp"].sum())
        overall[2] += int(chunk["_canc"].sum())
        overall[3] += float(chunk["_dep_val"].sum())
        overall[4] += int(chunk["_dep_cnt"].sum())
        overall[5] += float(chunk["_arr_val"].sum())
        overall[6] += int(chunk["_arr_cnt"].sum())
        overall[7] += int(chunk["_otp_cnt"].sum())
        overall[8] += int(chunk["_early_cnt"].sum())
        overall[9] += float(chunk["Distance"].sum())

        agg_cols = ["_tot", "_comp", "_canc", "_dep_val", "_dep_cnt", "_arr_val", "_arr_cnt", "_otp_cnt", "_early_cnt", "Distance"]

        for store, grp_cols in [
            (airline_store, ["Airline_Key"]),
            (origin_store, ["Origin_Airport_Key"]),
            (dest_store, ["Destination_Airport_Key"]),
            (month_store, ["Month"]),
            (route_store, ["Origin_Airport_Key", "Destination_Airport_Key"]),
        ]:
            grouped = chunk.groupby(grp_cols, as_index=False)[agg_cols].sum()
            for row in grouped.itertuples(index=False, name=None):
                k = row[0] if len(grp_cols) == 1 else tuple(row[: len(grp_cols)])
                vals = row[len(grp_cols) :]
                _agg_update(store, k, vals[3], int(vals[4]), vals[5], int(vals[6]),
                            int(vals[0]), int(vals[1]), int(vals[2]), int(vals[7]), int(vals[8]), vals[9])

        # Distance bands
        dist_band = np.where(
            chunk["Distance"] < 500,
            "Short-Haul (< 500 mi)",
            np.where(chunk["Distance"] < 1500, "Medium-Haul (500-1,499 mi)", "Long-Haul (1,500+ mi)"),
        )
        chunk["_dist_band"] = dist_band
        for row in chunk.groupby("_dist_band", as_index=False)[agg_cols].sum().itertuples(index=False, name=None):
            _agg_update(dist_band_store, row[0], row[4], int(row[5]), row[6], int(row[7]),
                        int(row[1]), int(row[2]), int(row[3]), int(row[8]), int(row[9]), row[10])

        # Cancellation reasons
        canc_sub = chunk.loc[chunk["Cancelled"] == 1, "Cancellation_Reason"].fillna("Unspecified")
        for r_key, cnt in canc_sub.value_counts().items():
            cancel_reasons[str(r_key)] = cancel_reasons.get(str(r_key), 0) + int(cnt)

        # Delay buckets
        bucket = np.select(
            [
                chunk["Cancelled"] == 1,
                (chunk["Diverted"] == 1) | chunk["Arrival_Delay"].isna(),
                chunk["Arrival_Delay"] < 0,
                chunk["Arrival_Delay"] < 15,
                chunk["Arrival_Delay"] < 60,
                chunk["Arrival_Delay"] < 180,
            ],
            [
                "Cancelled",
                "Diverted / Missing Delay",
                "Early (< 0 min)",
                "On-Time (0-14 min)",
                "Minor Delay (15-59 min)",
                "Moderate Delay (60-179 min)",
            ],
            default="Severe Delay (180+ min)",
        )
        for b_key, cnt in pd.Series(bucket).value_counts().items():
            delay_buckets[str(b_key)] = delay_buckets.get(str(b_key), 0) + int(cnt)

    # Finalize DataFrames with dimension attributes
    exec_kpi = {
        "Total_Flights": overall[0],
        "Completed_Flights": overall[1],
        "Cancelled_Flights": overall[2],
        "Cancellation_Rate_Pct": round(overall[2] * 100.0 / overall[0], 3),
        "Avg_Departure_Delay_Min": round(overall[3] / overall[4], 2),
        "Avg_Arrival_Delay_Min": round(overall[5] / overall[6], 2),
        "On_Time_Performance_Pct": round(overall[7] * 100.0 / overall[6], 2),
        "Early_Arrival_Pct": round(overall[8] * 100.0 / overall[6], 2),
        "Valid_Dep_Observations": overall[4],
        "Valid_Arr_Observations": overall[6],
    }

    df_airline = _finalize_records(airline_store, ["Airline_Key"]).merge(dim_airline, on="Airline_Key")
    df_airline = df_airline.sort_values("Avg_Arrival_Delay_Min", ascending=False).reset_index(drop=True)

    df_origin = _finalize_records(origin_store, ["Airport_Key"]).merge(dim_airport, on="Airport_Key")
    df_origin_1k = df_origin[df_origin["Total_Flights"] >= 1000].sort_values("Avg_Departure_Delay_Min", ascending=False)

    df_dest = _finalize_records(dest_store, ["Airport_Key"]).merge(dim_airport, on="Airport_Key")
    df_dest_1k = df_dest[df_dest["Total_Flights"] >= 1000].sort_values("Avg_Arrival_Delay_Min", ascending=False)

    df_month = _finalize_records(month_store, ["Month"])
    df_month["Month_Name"] = df_month["Month"].map(month_name_map)
    df_month["Season"] = df_month["Month"].map(
        lambda m: "Winter" if m in (12, 1, 2) else ("Spring" if m in (3, 4, 5) else ("Summer" if m in (6, 7, 8) else "Fall"))
    )
    df_month = df_month.sort_values("Month").reset_index(drop=True)

    airport_code_map = dict(zip(dim_airport["Airport_Key"], dim_airport["Airport_Code"]))
    airport_city_map = dict(zip(dim_airport["Airport_Key"], dim_airport["City"] + ", " + dim_airport["State"]))
    df_route = _finalize_records(route_store, ["Origin_Airport_Key", "Destination_Airport_Key"])
    df_route["Origin_Code"] = df_route["Origin_Airport_Key"].map(airport_code_map)
    df_route["Dest_Code"] = df_route["Destination_Airport_Key"].map(airport_code_map)
    df_route["Route_Code"] = df_route["Origin_Code"] + "-" + df_route["Dest_Code"]
    df_route["Origin_City"] = df_route["Origin_Airport_Key"].map(airport_city_map)
    df_route["Dest_City"] = df_route["Destination_Airport_Key"].map(airport_city_map)
    df_route_500 = df_route[df_route["Total_Flights"] >= 500].sort_values("Avg_Arrival_Delay_Min", ascending=False)

    df_dist = _finalize_records(dist_band_store, ["Distance_Band"]).sort_values("Avg_Arrival_Delay_Min", ascending=False)

    total_canc = sum(cancel_reasons.values())
    canc_reason_list = [
        {"Cancellation_Reason": k, "Cancelled_Count": v, "Share_Pct": round(v * 100.0 / total_canc, 2)}
        for k, v in sorted(cancel_reasons.items(), key=lambda x: -x[1])
    ]

    delay_bucket_list = [
        {"Delay_Category": k, "Flight_Count": v, "Share_Pct": round(v * 100.0 / overall[0], 2)}
        for k, v in sorted(delay_buckets.items(), key=lambda x: -x[1])
    ]

    return {
        "executive_kpis": exec_kpi,
        "airlines": df_airline.to_dict(orient="records"),
        "top_15_worst_origin_airports": df_origin_1k.head(15).to_dict(orient="records"),
        "top_15_worst_dest_airports": df_dest_1k.head(15).to_dict(orient="records"),
        "top_15_worst_cancel_origin_airports": df_origin[df_origin["Total_Flights"] >= 1000]
        .sort_values("Cancellation_Rate_Pct", ascending=False)
        .head(15)
        .to_dict(orient="records"),
        "monthly_trends": df_month.to_dict(orient="records"),
        "top_10_worst_routes_min500": df_route_500.head(10).to_dict(orient="records"),
        "distance_bands": df_dist.to_dict(orient="records"),
        "cancellation_reasons": canc_reason_list,
        "delay_distribution": delay_bucket_list,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run full analytical calculations matching Oracle SQL views.")
    parser.add_argument("--data-dir", type=Path, default=PROCESSED_DIR)
    parser.add_argument("--out-json", type=Path, default=REPORTS_DIR / "analysis_results.json")
    args = parser.parse_args()

    results = compute_full_analysis(args.data_dir)
    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print("Executive KPIs:", json.dumps(results["executive_kpis"], indent=2))
    print("Top 5 Worst Routes (min 500 flights):")
    for r in results["top_10_worst_routes_min500"][:5]:
        print(f"  {r['Route_Code']} ({r['Origin_City']} -> {r['Dest_City']}): "
              f"ArrDelay={r['Avg_Arrival_Delay_Min']}m, CancelRate={r['Cancellation_Rate_Pct']}%, Flights={r['Total_Flights']:,}")


if __name__ == "__main__":
    main()
