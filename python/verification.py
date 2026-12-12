"""Three-airline KPI cross-validation between Python Pandas and Oracle SQL."""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import pandas as pd
import oracledb

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
REPORTS_DIR = PROJECT_ROOT / "reports"

TARGET_AIRLINES = ["AA", "DL", "UA"]
TOLERANCE_MIN = 0.01

ORACLE_VERIFICATION_SQL = """
SELECT
    a.Airline_Code,
    a.Airline_Name,
    SUM(CASE WHEN f.Cancelled = 0 THEN 1 ELSE 0 END)                  AS Completed_Flights,
    ROUND(AVG(CASE WHEN f.Cancelled = 0 THEN f.Departure_Delay END), 4) AS Avg_Departure_Delay,
    ROUND(AVG(CASE WHEN f.Cancelled = 0 THEN f.Arrival_Delay END), 4)   AS Avg_Arrival_Delay
FROM FACT_FLIGHTS f
JOIN DIM_AIRLINE a ON f.Airline_Key = a.Airline_Key
WHERE a.Airline_Code IN ('AA', 'DL', 'UA')
GROUP BY a.Airline_Code, a.Airline_Name
ORDER BY a.Airline_Code
""".strip()


def compute_python_three_airlines(data_dir: Path, airlines: list[str], chunksize: int = 500_000) -> pd.DataFrame:
    dim_airline = pd.read_csv(data_dir / "dim_airline.csv")
    target_dim = dim_airline[dim_airline["Airline_Code"].isin(airlines)].copy()
    key_to_code = dict(zip(target_dim["Airline_Key"], target_dim["Airline_Code"]))
    code_to_name = dict(zip(target_dim["Airline_Code"], target_dim["Airline_Name"]))

    fact_file = data_dir / "fact_flights.csv"
    if not fact_file.exists():
        fact_file = data_dir / "fact_flights_sample.csv"

    acc = {c: {"completed": 0, "dep_sum": 0.0, "dep_cnt": 0, "arr_sum": 0.0, "arr_cnt": 0} for c in airlines}

    for chunk in pd.read_csv(
        fact_file,
        usecols=["Airline_Key", "Departure_Delay", "Arrival_Delay", "Cancelled"],
        chunksize=chunksize,
    ):
        sub = chunk[chunk["Airline_Key"].isin(key_to_code)].copy()
        if sub.empty:
            continue
        sub["Airline_Code"] = sub["Airline_Key"].map(key_to_code)
        sub_comp = sub[sub["Cancelled"] == 0]
        for code, grp in sub_comp.groupby("Airline_Code"):
            acc[code]["completed"] += len(grp)
            valid_dep = grp["Departure_Delay"].dropna()
            valid_arr = grp["Arrival_Delay"].dropna()
            acc[code]["dep_sum"] += float(valid_dep.sum())
            acc[code]["dep_cnt"] += int(len(valid_dep))
            acc[code]["arr_sum"] += float(valid_arr.sum())
            acc[code]["arr_cnt"] += int(len(valid_arr))

    rows = []
    for code in airlines:
        d = acc[code]
        rows.append(
            {
                "Airline_Code": code,
                "Airline_Name": code_to_name[code],
                "Completed_Flights": d["completed"],
                "Python_Avg_Dep_Delay": round(d["dep_sum"] / d["dep_cnt"], 4) if d["dep_cnt"] else None,
                "Python_Avg_Arr_Delay": round(d["arr_sum"] / d["arr_cnt"], 4) if d["arr_cnt"] else None,
            }
        )
    return pd.DataFrame(rows)


def query_oracle_three_airlines() -> tuple[pd.DataFrame | None, str]:
    user = os.environ.get("ORACLE_USER")
    password = os.environ.get("ORACLE_PASSWORD")
    dsn = os.environ.get("ORACLE_DSN")
    if not all([user, password, dsn]):
        return None, "BLOCKED: ORACLE_USER / ORACLE_PASSWORD / ORACLE_DSN not configured and no local Oracle Database instance is running."
    try:
        with oracledb.connect(user=user, password=password, dsn=dsn) as conn:
            with conn.cursor() as cur:
                cur.execute(ORACLE_VERIFICATION_SQL)
                cols = [d[0] for d in cur.description]
                rows = cur.fetchall()
        df = pd.DataFrame(rows, columns=cols)
        df.columns = [c.title() if c.isupper() else c for c in df.columns]
        return df, "EXECUTED"
    except Exception as exc:
        return None, f"BLOCKED: Oracle connection failed ({exc})"


def write_verification_report(py_df: pd.DataFrame, ora_df: pd.DataFrame | None, ora_status: str, out_path: Path) -> None:
    lines = [
        "# Three-Airline Python vs Oracle SQL Verification Report",
        "",
        f"**Target Airlines:** `{', '.join(TARGET_AIRLINES)}`  ",
        f"**Numerical Tolerance:** `±{TOLERANCE_MIN:.2f}` minutes  ",
        f"**Oracle Execution Status:** **{ora_status}**",
        "",
        "## 1. Independent Comparison Table",
        "",
        "| Airline | Completed Flights | Python Avg Dep Delay (min) | SQL Avg Dep Delay (min) | Dep Diff | Python Avg Arr Delay (min) | SQL Avg Arr Delay (min) | Arr Diff | Status |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---|",
    ]

    if ora_df is None or ora_df.empty:
        for row in py_df.itertuples(index=False):
            lines.append(
                f"| `{row.Airline_Code}` ({row.Airline_Name}) | {row.Completed_Flights:,} | "
                f"{row.Python_Avg_Dep_Delay:.4f} | N/A (Oracle unavailable) | N/A | "
                f"{row.Python_Avg_Arr_Delay:.4f} | N/A (Oracle unavailable) | N/A | **BLOCKED** |"
            )
    else:
        merged = py_df.merge(ora_df, on="Airline_Code", how="left", suffixes=("", "_ora"))
        for row in merged.itertuples(index=False):
            dep_diff = abs(row.Python_Avg_Dep_Delay - float(row.Avg_Departure_Delay))
            arr_diff = abs(row.Python_Avg_Arr_Delay - float(row.Avg_Arrival_Delay))
            counts_match = int(row.Completed_Flights) == int(row.Completed_Flights_ora)
            passed = counts_match and dep_diff <= TOLERANCE_MIN and arr_diff <= TOLERANCE_MIN
            status = "PASS" if passed else "FAIL"
            lines.append(
                f"| `{row.Airline_Code}` ({row.Airline_Name}) | {row.Completed_Flights:,} | "
                f"{row.Python_Avg_Dep_Delay:.4f} | {float(row.Avg_Departure_Delay):.4f} | {dep_diff:.4f} | "
                f"{row.Python_Avg_Arr_Delay:.4f} | {float(row.Avg_Arrival_Delay):.4f} | {arr_diff:.4f} | **{status}** |"
            )

    lines.extend(
        [
            "",
            "## 2. Oracle SQL Verification Query",
            "",
            "```sql",
            ORACLE_VERIFICATION_SQL,
            "```",
            "",
            "## 3. How to Complete Live Oracle Verification",
            "1. Provision or connect to an Oracle Database instance (e.g., Oracle 19c/21c/23ai Free or Autonomous DB).",
            "2. Set environment variables: `ORACLE_USER`, `ORACLE_PASSWORD`, `ORACLE_DSN`.",
            "3. Run `python python/load_oracle.py --data-dir data/processed`.",
            "4. Re-run `python python/verification.py --data-dir data/processed` to update this report with live Oracle comparison results.",
        ]
    )
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare Python and Oracle SQL KPIs for 3 major airlines.")
    parser.add_argument("--data-dir", type=Path, default=PROCESSED_DIR)
    parser.add_argument("--out-md", type=Path, default=REPORTS_DIR / "verification_report.md")
    args = parser.parse_args()

    py_df = compute_python_three_airlines(args.data_dir, TARGET_AIRLINES)
    ora_df, ora_status = query_oracle_three_airlines()
    write_verification_report(py_df, ora_df, ora_status, args.out_md)
    print(py_df.to_string(index=False))
    print("Oracle Status:", ora_status)


if __name__ == "__main__":
    main()
