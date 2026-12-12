# Dataset Selection & Inspection Report (Phase 1)

## 1. Selected Dataset & Source Verification
- **Dataset:** Reporting Carrier On-Time Performance (1987–present) — Full Calendar Year 2024 (Months 1–12)
- **Publisher:** US Department of Transportation — Bureau of Transportation Statistics (BTS)
- **Official Portal:** https://www.transtats.bts.gov/ONTIME/
- **Pre-zipped Download Source:** `https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2024_<M>.zip` (`M = 1..12`)
- **Airport Reference Enrichment:** OurAirports Public Domain CSV (`https://davidmegginson.github.io/ourairports-data/airports.csv`)
- **Download Automation:** `python/download_data.py`

## 2. Dataset Size & Monthly Coverage
- **Total Records:** 7,079,061 scheduled domestic US flights
- **Raw Columns:** 110 columns in BTS CSV; 24 analytical columns selected for processing
- **Compressed Raw Size:** 337.92 MB across 12 monthly ZIP archives (stored locally in `data/raw/`, excluded from Git)
- **Airlines Covered:** 15 US DOT reporting carriers (`9E`, `AA`, `AS`, `B6`, `DL`, `F9`, `G4`, `HA`, `MQ`, `NK`, `OH`, `OO`, `UA`, `WN`, `YX`)
- **Airports Covered:** 348 origin airports and 348 destination airports

| Month | Archive File | ZIP Size (MB) | Total Flights | Cancelled Flights | Cancellation Rate (%) | Diverted Flights |
|---:|---|---:|---:|---:|---:|---:|
| 1 | `..._2024_1.zip` | 26.30 | 547,271 | 20,389 | 3.73% | 1,512 |
| 2 | `..._2024_2.zip` | 23.92 | 519,221 | 3,002 | 0.58% | 950 |
| 3 | `..._2024_3.zip` | 27.96 | 591,767 | 5,120 | 0.87% | 1,234 |
| 4 | `..._2024_4.zip` | 27.22 | 582,185 | 4,035 | 0.69% | 1,235 |
| 5 | `..._2024_5.zip` | 29.70 | 609,743 | 8,244 | 1.35% | 2,273 |
| 6 | `..._2024_6.zip` | 29.78 | 611,132 | 7,876 | 1.29% | 1,984 |
| 7 | `..._2024_7.zip` | 32.83 | 634,613 | 18,372 | 2.89% | 2,303 |
| 8 | `..._2024_8.zip` | 29.43 | 619,025 | 12,714 | 2.05% | 2,008 |
| 9 | `..._2024_9.zip` | 27.12 | 582,622 | 3,499 | 0.60% | 861 |
| 10 | `..._2024_10.zip` | 28.06 | 615,497 | 6,284 | 1.02% | 699 |
| 11 | `..._2024_11.zip` | 26.85 | 575,404 | 2,629 | 0.46% | 842 |
| 12 | `..._2024_12.zip` | 28.75 | 590,581 | 4,151 | 0.70% | 1,598 |
| **Total** | **12 Archives** | **337.92** | **7,079,061** | **96,315** | **1.361%** | **17,499** |

## 3. Required Field Mapping & Availability

| Required Field | BTS Raw Column | Null Count (Raw) | Status |
|---|---|---:|---|
| Flight date | `FlightDate` | 0 | Present |
| Airline code | `Reporting_Airline` | 0 | Present |
| Airline name | *(Enriched via DOT carrier mapping)* | — | Derived |
| Flight number | `Flight_Number_Reporting_Airline` | 1 | Present (1 missing row to flag/handle) |
| Origin airport | `Origin`, `OriginCityName`, `OriginState` | 0 | Present |
| Destination airport | `Dest`, `DestCityName`, `DestState` | 0 | Present |
| Scheduled departure time | `CRSDepTime` | 0 | Present (`HHMM` local) |
| Actual departure time | `DepTime` | 92,659 | Present (NULL mainly on cancelled flights) |
| Departure delay | `DepDelay` | 92,970 | Present (4,076,900 negative = early) |
| Scheduled arrival time | `CRSArrTime` | 0 | Present (`HHMM` local) |
| Actual arrival time | `ArrTime` | 97,854 | Present (NULL on cancelled + some diverted) |
| Arrival delay | `ArrDelay` | 113,814 | Present (4,318,552 negative = early) |
| Cancellation indicator | `Cancelled` | 0 | Present (`0` or `1`) |
| Cancellation reason | `CancellationCode` | 6,982,746 | Present (`A`=30,926, `B`=53,605, `C`=11,780, `D`=4) |
| Distance | `Distance` | 0 | Present (statute miles) |

## 4. Key Edge Cases & Limitations Identified
1. **Cancelled Flights with Gate Return (`DepTime` populated, `ArrTime` NULL):** Out of 96,315 cancelled flights, 92,659 have NULL `DepTime`, meaning 3,656 cancelled flights departed the gate (pushed back) before returning and cancelling.
2. **Diverted Flights (`17,499` rows):** Diverted flights have `Cancelled = 0` but `ArrDelay = NULL` (since they did not complete scheduled arrival at the original destination: `96,315 + 17,499 = 113,814` NULL `ArrDelay` rows). Thus, `ArrDelay` averages must use `COUNT(ArrDelay)` (valid non-NULL observations) rather than completed flight count.
3. **Negative Delays:** Over 4.07M departures and 4.31M arrivals are negative (early). These are genuine operational values and must be preserved.
4. **Overnight Schedules:** `238,818` scheduled flights have `CRSArrTime < CRSDepTime` (crossing midnight local time).
5. **Local Clock Representation & `2400`:** BTS encodes times in `HHMM` local airport time (`0001`–`2400`) without explicit UTC offsets; elapsed duration + delay computation must account for midnight rollover and `2400` (`00:00` next day).
6. **Missing Airline & Airport Full Names in Flight CSV:** BTS flight CSVs provide carrier codes (`Reporting_Airline`) and airport codes + city/state (`Origin`, `OriginCityName`, `OriginState`), while full airline names and airport names are enriched from DOT reporting carrier definitions and OurAirports metadata.
7. **Dataset Processing Decision:** We process the **full 12-month 2024 dataset (7,079,061 rows)** locally into `data/processed/` (gitignored due to file size) and generate a **reproducible stratified 60,000-flight sample** (5,000 flights/month) in `data/sample/` for repository reproducibility and lightweight testing.
