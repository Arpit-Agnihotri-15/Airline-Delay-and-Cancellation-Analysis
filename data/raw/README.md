# Raw Data Directory

Raw datasets in this directory are excluded from Git tracking via `.gitignore` due to file size limits.

## Primary Dataset Source
- **Publisher:** US Department of Transportation — Bureau of Transportation Statistics (BTS)
- **Table:** Reporting Carrier On-Time Performance (1987–present)
- **Portal:** https://www.transtats.bts.gov/ONTIME/
- **Pre-zipped Archive Directory:** https://transtats.bts.gov/PREZIP/
- **Selected Period:** Full Calendar Year 2024 (January 2024 – December 2024, 12 monthly ZIP archives)
- **License / Terms:** US Government Public Domain data

## Airport Metadata Reference
- **Source:** OurAirports Open Data (`https://davidmegginson.github.io/ourairports-data/airports.csv`)
- **License:** Public Domain (CC0)
- **Purpose:** Enriches IATA airport codes with full airport names while keeping BTS `OriginCityName` / `OriginState` / `DestCityName` / `DestState` as primary location metadata.

## Reproducible Download Command
From the project root:
```bash
python python/download_data.py --year 2024 --workers 4
```
To download specific months only (e.g., January):
```bash
python python/download_data.py --year 2024 --months 1
```
