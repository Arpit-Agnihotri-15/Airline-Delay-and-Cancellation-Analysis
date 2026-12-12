# KPI Definitions & Cross-Platform Calculation Standards

All 12 KPIs below are defined identically across **Python (Pandas/NumPy)**, **Oracle SQL**, and **Power BI (DAX)** to guarantee exact numerical parity.

## Analytical Conventions
1. **Cancelled Flights (`Cancelled = 1`)**:
   - Retained in `FACT_FLIGHTS` and cleaned CSVs.
   - Included in `Total Flights`, `Cancelled Flights`, and `Cancellation Rate` denominators.
   - Excluded from delay averages (`Average Departure Delay`, `Average Arrival Delay`) and arrival performance percentages (`On-Time Performance`, `Early Arrival Percentage`).
2. **Diverted Flights (`Diverted = 1`, `Cancelled = 0`)**:
   - Have `Cancelled = 0` and valid `Departure_Delay`, but `Arrival_Delay` is `NULL` because the flight did not land at the scheduled destination.
   - Excluded automatically from `Average Arrival Delay` via `COUNT(Arrival_Delay)` / non-null filtering.
3. **Negative Delays**:
   - Early departures (`Departure_Delay < 0`) and early arrivals (`Arrival_Delay < 0`) are **preserved** without clipping or zero-replacement.
4. **Missing Delays**:
   - Missing delay values remain `NaN`/`NULL` and are **never imputed as `0`**.

---

## Core KPI Definitions

| # | KPI Name | Formula | Numerator | Denominator | Oracle SQL Expression | Pandas Expression |
|---:|---|---|---|---|---|---|
| 1 | **Total Flights** | $\text{Count of all scheduled flights}$ | All rows in `FACT_FLIGHTS` | N/A | `COUNT(*)` | `len(df)` |
| 2 | **Completed Flights** | $\text{Flights with } \text{Cancelled} = 0$ | Rows where `Cancelled = 0` | N/A | `SUM(CASE WHEN Cancelled = 0 THEN 1 ELSE 0 END)` | `(df["Cancelled"] == 0).sum()` |
| 3 | **Cancelled Flights** | $\text{Flights with } \text{Cancelled} = 1$ | Rows where `Cancelled = 1` | N/A | `SUM(Cancelled)` | `(df["Cancelled"] == 1).sum()` |
| 4 | **Cancellation Rate (%)** | $\frac{\text{Cancelled Flights}}{\text{Total Scheduled Flights}} \times 100$ | `SUM(Cancelled)` | `COUNT(*)` (all scheduled flights) | `ROUND(SUM(Cancelled) * 100.0 / NULLIF(COUNT(*), 0), 2)` | `(df["Cancelled"] == 1).mean() * 100` |
| 5 | **Average Departure Delay (min)** | $\frac{\sum \text{Valid Departure Delays}}{\text{Count of Valid Departure Delay Obs.}}$ | `SUM(Departure_Delay)` where `Cancelled = 0` and non-NULL | `COUNT(Departure_Delay)` where `Cancelled = 0` and non-NULL | `ROUND(AVG(CASE WHEN Cancelled = 0 THEN Departure_Delay END), 2)` | `df.loc[df["Cancelled"] == 0, "Departure_Delay"].mean()` |
| 6 | **Average Arrival Delay (min)** | $\frac{\sum \text{Valid Arrival Delays}}{\text{Count of Valid Arrival Delay Obs.}}$ | `SUM(Arrival_Delay)` where `Cancelled = 0` and non-NULL | `COUNT(Arrival_Delay)` where `Cancelled = 0` and non-NULL | `ROUND(AVG(CASE WHEN Cancelled = 0 THEN Arrival_Delay END), 2)` | `df.loc[df["Cancelled"] == 0, "Arrival_Delay"].mean()` |
| 7 | **On-Time Performance (%)** | $\frac{\text{Flights arriving } < 15 \text{ min late}}{\text{Valid Arrival Observations}} \times 100$ | Count where `Cancelled = 0 AND Arrival_Delay < 15` | `COUNT(Arrival_Delay)` where `Cancelled = 0` and non-NULL | `ROUND(SUM(CASE WHEN Cancelled = 0 AND Arrival_Delay < 15 THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(CASE WHEN Cancelled = 0 THEN Arrival_Delay END), 0), 2)` | `(valid_arr["Arrival_Delay"] < 15).mean() * 100` |
| 8 | **Early Arrival Percentage (%)** | $\frac{\text{Flights arriving } < 0 \text{ min}}{\text{Valid Arrival Observations}} \times 100$ | Count where `Cancelled = 0 AND Arrival_Delay < 0` | `COUNT(Arrival_Delay)` where `Cancelled = 0` and non-NULL | `ROUND(SUM(CASE WHEN Cancelled = 0 AND Arrival_Delay < 0 THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(CASE WHEN Cancelled = 0 THEN Arrival_Delay END), 0), 2)` | `(valid_arr["Arrival_Delay"] < 0).mean() * 100` |
| 9 | **Average Delay by Airline** | Dep & Arr delay averages grouped by carrier | Sum of valid carrier delays | Count of valid carrier delay obs. | `GROUP BY a.Airline_Code, a.Airline_Name` | `df[df["Cancelled"]==0].groupby("Airline_Code")[["Departure_Delay","Arrival_Delay"]].mean()` |
| 10 | **Average Delay by Airport** | Origin Dep delay & Dest Arr delay by airport | Sum of valid airport delays | Count of valid airport delay obs. | `GROUP BY ap.Airport_Code` (via `Origin_Airport_Key` / `Destination_Airport_Key`) | `groupby("Origin_Airport_Code")["Departure_Delay"].mean()` / `groupby("Dest_Airport_Code")["Arrival_Delay"].mean()` |
| 11 | **Average Delay by Route** | Dep & Arr delay averages by Origin–Dest pair | Sum of valid route delays | Count of valid route delay obs. | `GROUP BY orig.Airport_Code, dest.Airport_Code` *(with `HAVING COUNT(*) >= 500` for ranking reliability)* | `groupby(["Origin_Airport_Code","Dest_Airport_Code"])` |
| 12 | **Monthly Cancellation Rate (%)** | $\frac{\text{Monthly Cancelled Flights}}{\text{Monthly Total Scheduled Flights}} \times 100$ | Monthly `SUM(Cancelled)` | Monthly `COUNT(*)` | `GROUP BY d.Year, d.Month, d.Month_Name` | `groupby("Month")["Cancelled"].mean() * 100` |

## Notes on On-Time Performance Standard
Verified directly against BTS `ArrDel15`: flights with `Arrival_Delay >= 15` minutes are flagged as delayed (`ArrDel15 = 1`), and flights arriving strictly under 15 minutes late (`Arrival_Delay < 15`) are classified as **On-Time**.
