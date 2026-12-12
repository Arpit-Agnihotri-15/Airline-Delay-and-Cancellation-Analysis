# Power BI Dashboard Blueprint & Build Instructions

## Environment Status & Limitation
- **`.pbix` File Generation Status:** **BLOCKED** — Microsoft Power BI Desktop (`PBIDesktop.exe`) is not installed on this workstation, so a binary `.pbix` file could not be generated or verified interactively.
- **Completed Preparation Artifacts:**
  - Complete DAX measure definitions (`powerbi/dax_measures.md`)
  - Power Query M import scripts (`powerbi/power_query_m_scripts.m`)
  - Oracle SQL reporting views (`sql/07_create_views.sql`)
  - Processed Star Schema CSVs (`data/processed/*.csv` and `data/sample/*.csv`)
  - Five data-accurate visual page previews rendered directly from the 2024 BTS full-dataset outputs (`powerbi/dashboard_preview/page1_*.png` .. `page5_*.png`).

---

## Manual Steps to Build `powerbi/airline_delay_dashboard.pbix`

1. **Install & Open Power BI Desktop** (Windows).
2. **Load Star Schema Tables**:
   - Either connect via **Get Data -> Oracle database** (importing `FACT_FLIGHTS`, `DIM_AIRLINE`, `DIM_AIRPORT`, `DIM_DATE`, and `VW_*` views from `sql/07_create_views.sql`), **OR** paste the CSV queries from `powerbi/power_query_m_scripts.m`.
3. **Configure Star Schema Model Relationships**:
   - `FACT_FLIGHTS[Date_Key]` -> `DIM_DATE[Date_Key]` (Many-to-One, Active)
   - `FACT_FLIGHTS[Airline_Key]` -> `DIM_AIRLINE[Airline_Key]` (Many-to-One, Active)
   - `FACT_FLIGHTS[Origin_Airport_Key]` -> `DIM_AIRPORT[Airport_Key]` (Many-to-One, Active)
   - `FACT_FLIGHTS[Destination_Airport_Key]` -> `DIM_AIRPORT[Airport_Key]` (Many-to-One, Inactive — used by `USERELATIONSHIP` measures)
   - Sort `DIM_DATE[Month_Name]` by `DIM_DATE[Month]`.
4. **Create DAX Measures & Calculated Columns**:
   - Copy all measures and columns from `powerbi/dax_measures.md` into a dedicated `_Measures` table or `FACT_FLIGHTS`.
5. **Build the Five Report Pages**:
   - **Page 1 – Executive Overview:** 6 KPI cards (`Total Flights`, `Completed Flights`, `Cancelled Flights`, `Cancellation Rate (%)`, `Avg Departure Delay (min)`, `Avg Arrival Delay (min)`), Monthly Volume & Cancellation Trend combo chart, Avg Delay by Airline bar chart, Top 5 Worst Routes table (`Total Flights >= 500`), and Flight Status donut chart.
   - **Page 2 – Airline Performance:** Clustered bar charts for Avg Departure Delay, Avg Arrival Delay, Cancellation Rate (%), Flight Volume, and Airline Comparison matrix with On-Time Performance (%) and Early Arrival (%).
   - **Page 3 – Airport Performance:** Top 15 Worst Origin Airports (`Avg Departure Delay`), Top 15 Worst Destination Airports (`Dest Avg Arrival Delay` using `USERELATIONSHIP`), Airport Cancellation Rate ranking, and City/State scatter plot (`Total Flights >= 1,000` visual filter).
   - **Page 4 – Route Analysis:** Top 5 Worst Routes (`Total Flights >= 500`), Route Delay vs Cancellation scatter plot, Route Flight Volume table, and Distance Band comparison (`Short/Medium/Long-Haul`).
   - **Page 5 – Monthly and Seasonal Trends:** Monthly Arrival & Departure Delay line chart, Monthly Cancellation Rate (%) area/line chart, Monthly Flight Volume column chart, and Seasonal comparison matrix (`Winter`, `Spring`, `Summer`, `Fall`).
6. **Configure Slicers, Drill-Downs, Drill-Throughs, & Tooltips**:
   - Sync slicers across all 5 pages: `Airline_Name`, `Airport_Code`, `Year`, `Month_Name`, and `Flight Status`.
   - Create a Date hierarchy (`Year -> Quarter -> Month_Name -> Full_Date`) for Year-to-Month drill-down on Page 5.
   - Configure **Airline Drill-Through** (target: Page 2) and **Airport Drill-Through** (target: Page 3).
   - Add custom tooltip page displaying `On-Time Performance (%)`, `Early Arrival (%)`, `Valid Arrival Count`, and `Cancellation Rate (%)`.
7. **Save** as `powerbi/airline_delay_dashboard.pbix`.
