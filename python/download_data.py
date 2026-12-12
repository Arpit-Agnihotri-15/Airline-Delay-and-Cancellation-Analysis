"""Download genuine US BTS On-Time Performance monthly archives and airport reference data."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import zipfile
import requests

BTS_PREZIP_BASE = "https://transtats.bts.gov/PREZIP"
OURAIRPORTS_URL = "https://davidmegginson.github.io/ourairports-data/airports.csv"

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"


def build_bts_filename(year: int, month: int) -> str:
    return f"On_Time_Reporting_Carrier_On_Time_Performance_1987_present_{year}_{month}.zip"


def is_valid_zip(path: Path) -> bool:
    if not path.exists() or path.stat().st_size == 0:
        return False
    try:
        with zipfile.ZipFile(path, "r") as zf:
            return any(name.endswith(".csv") for name in zf.namelist())
    except zipfile.BadZipFile:
        return False


def download_file(url: str, dest: Path, timeout: int = 180) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = dest.with_suffix(dest.suffix + ".part")
    with requests.get(url, stream=True, timeout=timeout) as resp:
        resp.raise_for_status()
        with open(tmp_path, "wb") as fh:
            for chunk in resp.iter_content(chunk_size=1024 * 256):
                if chunk:
                    fh.write(chunk)
    tmp_path.replace(dest)
    return dest


def download_month(year: int, month: int, raw_dir: Path) -> tuple[int, str, int]:
    filename = build_bts_filename(year, month)
    dest = raw_dir / filename
    if is_valid_zip(dest):
        return month, "cached", dest.stat().st_size
    url = f"{BTS_PREZIP_BASE}/{filename}"
    download_file(url, dest)
    if not is_valid_zip(dest):
        raise ValueError(f"Downloaded zip failed validation: {dest}")
    return month, "downloaded", dest.stat().st_size


def download_airport_reference(raw_dir: Path) -> Path:
    dest = raw_dir / "ourairports_airports.csv"
    if dest.exists() and dest.stat().st_size > 100_000:
        return dest
    return download_file(OURAIRPORTS_URL, dest, timeout=60)


def main() -> None:
    parser = argparse.ArgumentParser(description="Download US BTS On-Time Performance dataset.")
    parser.add_argument("--year", type=int, default=2024, help="Calendar year to download (default: 2024)")
    parser.add_argument("--months", type=int, nargs="+", default=list(range(1, 13)), help="Months 1-12")
    parser.add_argument("--workers", type=int, default=4, help="Parallel download threads (default: 4)")
    args = parser.parse_args()

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Downloading airport reference to {RAW_DIR}...")
    ref_path = download_airport_reference(RAW_DIR)
    print(f"Airport reference ready: {ref_path.name} ({ref_path.stat().st_size:,} bytes)")

    print(f"Downloading BTS {args.year} months {args.months} with {args.workers} workers...")
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {
            pool.submit(download_month, args.year, m, RAW_DIR): m
            for m in args.months
        }
        for fut in as_completed(futures):
            month, status, size = fut.result()
            print(f"  Month {month:02d}: {status} ({size / (1024 * 1024):.2f} MB)")


if __name__ == "__main__":
    main()
