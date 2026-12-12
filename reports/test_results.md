# Automated Test Results (`pytest` & Full-Dataset Validation)

**Execution Command:** `python -m pytest -v tests/test_data_quality.py`  
**Test Suite Result:** **12 passed in 3.90s** (`0` failed, `0` skipped)  
**Full-Dataset Validation:** `python python/data_validation.py --data-dir data/processed` — **17/17 checks PASSED** on 7,079,061 rows.

## 1. Edge-Case Unit & Integration Tests (`tests/test_data_quality.py`)

| # | Test Case | Scenario Tested | Expected Result | Actual Result | Status |
|---:|---|---|---|---|---|
| 1 | `test_cancelled_flight_with_missing_actual_times_retained` | Cancelled flight with NULL actual times/delays | Retained with `Cancelled=1`, `Cancellation_Reason='Weather'`, `NaT`/`NaN` actuals & delays | Retained with `NaT`/`NaN` preserved | **PASS** |
| 2 | `test_negative_departure_delay_preserved` | Early departure (`DepDelay = -12.0`) | Preserved as `-12.0` (not zeroed/clipped) | `-12.0` preserved | **PASS** |
| 3 | `test_negative_arrival_delay_preserved` | Early arrival (`ArrDelay = -25.0`) | Preserved as `-25.0` (not zeroed/clipped) | `-25.0` preserved | **PASS** |
| 4 | `test_overnight_flight_timestamps_and_delay` | Scheduled `23:30->07:50` & delayed dep `23:55->00:15` | Next-day timestamps resolved & `+20.0` min delay computed | Next-day timestamps & `20.0` min matched | **PASS** |
| 5 | `test_cross_timezone_same_day_not_misclassified_as_overnight` | `ATL 08:25 ET -> HSV 08:24 CT` (`CRSElapsedTime=59`) | Same calendar date preserved | Same date preserved | **PASS** |
| 6 | `test_duplicate_flight_identified_and_removed` | Two identical flight records | Reduced to 1 row, `duplicates_removed == 1` | 1 row retained, `duplicates_removed == 1` | **PASS** |
| 7 | `test_missing_scheduled_time_flagged_and_removed` | Missing `CRSDepTime` | Flagged in `invalid_scheduled_time_removed` & removed | Flagged (`1`) and removed | **PASS** |
| 8 | `test_invalid_airport_code_flagged_and_removed` | Bad IATA (`INVALID`, `12`) and `Origin==Dest` | Flagged in `invalid_airport_removed` (3) & removed | Flagged (`3`) and removed | **PASS** |
| 9 | `test_missing_arrival_delay_excluded_from_average_denominator` | 2 valid (`10, 20`), 1 cancelled (`NaN`), 1 diverted (`NaN`) | Average = `(10+20)/2 = 15.0` | `15.0` exact | **PASS** |
| 10 | `test_cancelled_flight_included_in_cancellation_denominator` | 3 completed + 1 cancelled flight | Cancellation rate = `1/4 * 100 = 25.0%` | `25.0%` exact | **PASS** |
| 11 | `test_2400_midnight_time_and_float_flight_number` | `2400` midnight clock & `"4801.0"` flight number | Normalized to `"4801"` & next-day `00:00:00` | Normalized accurately | **PASS** |
| 12 | `test_sample_star_schema_integrity` | 60,000-row sample Star Schema PK/FK & rules | All 17 integrity checks pass | `all_passed=True`, `60,000` rows | **PASS** |
