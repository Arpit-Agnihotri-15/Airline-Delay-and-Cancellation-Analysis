"""Thin-client Oracle Database loader using python-oracledb (no Instant Client required)."""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import pandas as pd
import oracledb

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SQL_DIR = PROJECT_ROOT / "sql"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"


def split_sql_statements(sql_text: str) -> list[str]:
    """Split Oracle SQL script into individual statements, preserving PL/SQL blocks."""
    statements: list[str] = []
    buffer: list[str] = []
    in_plsql = False
    for line in sql_text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("--"):
            continue
        if stripped.upper().startswith(("BEGIN", "DECLARE")):
            in_plsql = True
        if in_plsql:
            if stripped == "/":
                statements.append("\n".join(buffer))
                buffer = []
                in_plsql = False
            else:
                buffer.append(line)
        else:
            buffer.append(line)
            if stripped.endswith(";"):
                stmt = "\n".join(buffer).rstrip().rstrip(";")
                statements.append(stmt)
                buffer = []
    if buffer:
        statements.append("\n".join(buffer).rstrip().rstrip(";"))
    return [s for s in statements if s.strip()]


def execute_sql_file(cursor: oracledb.Cursor, path: Path) -> None:
    sql_text = path.read_text(encoding="utf-8")
    for stmt in split_sql_statements(sql_text):
        cursor.execute(stmt)


def load_csv_batches(
    conn: oracledb.Connection,
    csv_path: Path,
    insert_sql: str,
    date_cols: set[str] | None = None,
    batch_size: int = 50_000,
) -> int:
    date_cols = date_cols or set()
    total = 0
    with conn.cursor() as cur:
        for chunk in pd.read_csv(csv_path, chunksize=batch_size, dtype={"Flight_Number": "string", "Cancellation_Reason": "string"}):
            for col in date_cols:
                if col in chunk.columns:
                    chunk[col] = pd.to_datetime(chunk[col], errors="coerce")
            records = []
            for row in chunk.itertuples(index=False, name=None):
                clean_row = tuple(None if pd.isna(v) else (v.to_pydatetime() if hasattr(v, "to_pydatetime") else v) for v in row)
                records.append(clean_row)
            cur.executemany(insert_sql, records)
            conn.commit()
            total += len(records)
            print(f"  Loaded {total:,} rows into {csv_path.stem}...", flush=True)
    return total


def main() -> None:
    parser = argparse.ArgumentParser(description="Load Star Schema CSVs into Oracle Database.")
    parser.add_argument("--data-dir", type=Path, default=PROCESSED_DIR)
    args = parser.parse_args()

    user = os.environ.get("ORACLE_USER")
    password = os.environ.get("ORACLE_PASSWORD")
    dsn = os.environ.get("ORACLE_DSN")
    if not all([user, password, dsn]):
        raise EnvironmentError(
            "Missing Oracle credentials. Set ORACLE_USER, ORACLE_PASSWORD, and ORACLE_DSN environment variables."
        )

    fact_csv = args.data_dir / "fact_flights.csv"
    if not fact_csv.exists():
        fact_csv = args.data_dir / "fact_flights_sample.csv"

    with oracledb.connect(user=user, password=password, dsn=dsn) as conn:
        with conn.cursor() as cur:
            print("Executing 01_create_tables.sql...")
            execute_sql_file(cur, SQL_DIR / "01_create_tables.sql")
            conn.commit()

        print("Loading dimension tables...")
        load_csv_batches(conn, args.data_dir / "dim_airline.csv", "INSERT INTO DIM_AIRLINE VALUES (:1, :2, :3)")
        load_csv_batches(conn, args.data_dir / "dim_airport.csv", "INSERT INTO DIM_AIRPORT VALUES (:1, :2, :3, :4, :5)")
        load_csv_batches(
            conn,
            args.data_dir / "dim_date.csv",
            "INSERT INTO DIM_DATE VALUES (:1, :2, :3, :4, :5, :6, :7, :8)",
            date_cols={"Full_Date"},
        )

        print("Loading FACT_FLIGHTS...")
        load_csv_batches(
            conn,
            fact_csv,
            "INSERT INTO FACT_FLIGHTS VALUES (:1, :2, :3, :4, :5, :6, :7, :8, :9, :10, :11, :12, :13, :14, :15, :16)",
            date_cols={"Scheduled_Departure", "Actual_Departure", "Scheduled_Arrival", "Actual_Arrival"},
        )

        with conn.cursor() as cur:
            print("Executing 02_create_constraints.sql...")
            execute_sql_file(cur, SQL_DIR / "02_create_constraints.sql")
            print("Executing 03_create_indexes.sql...")
            execute_sql_file(cur, SQL_DIR / "03_create_indexes.sql")
            conn.commit()

    print("Oracle load complete.")


if __name__ == "__main__":
    main()
