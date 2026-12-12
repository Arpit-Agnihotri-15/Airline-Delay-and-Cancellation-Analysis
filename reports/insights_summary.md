# Business Insights & Operational Findings (2024 US BTS Flight Data)

**Scope:** All **7,079,061** scheduled US domestic flights in calendar year 2024 (`6,982,746` completed/non-cancelled, `96,315` cancelled, `17,499` diverted).  
**Executive Summary KPIs:** Overall Cancellation Rate = **1.361%** | Avg Departure Delay = **12.65 min** | Avg Arrival Delay = **7.10 min** | On-Time Performance (`< 15 min`) = **79.18%** | Early Arrival Rate (`< 0 min`) = **62.00%** (of valid arrival observations).

---

## 1. Three Worst-Performing Airlines (Ranked by Average Arrival Delay)

| Rank | Carrier | Total Flights | Avg Dep Delay (min) | Avg Arr Delay (min) | On-Time Perf. (%) | Cancellation Rate (%) |
|---:|---|---:|---:|---:|---:|---:|
| 1 | **American Airlines Inc. (`AA`)** | 984,306 | 20.65 | 15.31 | 73.87% | 1.55% |
| 2 | **Frontier Airlines Inc. (`F9`)** | 208,624 | 18.95 | 15.25 | 71.26% | 2.32% |
| 3 | **JetBlue Airways (`B6`)** | 240,282 | 17.40 | 10.74 | 74.49% | 1.55% |

**Key Contrasts:**
- **Frontier (`F9`)** recorded both the lowest On-Time Performance (**71.26%**) and highest Cancellation Rate (**2.32%**) across all 15 carriers, closely followed in cancellation rate by **Endeavor Air (`9E`, 2.30%)** and **Alaska Airlines (`AS`, 1.96%)**.
- Among high-volume mainline carriers, **Delta Air Lines (`DL`, 1,009,174 flights)** achieved **3.66 min** average arrival delay, **82.74%** OTP, and a **0.91%** cancellation rate, while **Southwest (`WN`, 1,419,419 flights)** recorded the lowest overall cancellation rate (**0.83%**) and **Republic Airline (`YX`)** achieved **-1.79 min** average arrival delay (**85.93%** OTP).

---

## 2. Three Worst-Performing Airports (Minimum 1,000 Flights)

### Worst Origin Airports (by Average Departure Delay)
1. **Aspen-Pitkin County Airport (`ASE`, Aspen, CO)** — **26.23 min** avg departure delay, **20.62 min** avg arrival delay, and **6.54%** cancellation rate (highest among all `>=1,000`-flight airports; `7,888` departures).
2. **Henry E. Rohlsen Airport (`STX`, Christiansted, VI)** — **25.73 min** avg departure delay (`1,196` departures, `1.17%` cancellation rate).
3. **Eagle County Regional Airport (`EGE`, Eagle, CO)** — **21.99 min** avg departure delay (`3,802` departures, `1.24%` cancellation rate).

### Worst Destination Airports (by Average Arrival Delay)
1. **Provo Municipal Airport (`PVU`, Provo, UT)** — **21.01 min** avg arrival delay (`2,188` arrivals).
2. **Wilkes-Barre/Scranton International Airport (`AVP`, PA)** — **18.05 min** avg arrival delay (`1,593` arrivals).
3. **Orlando Sanford International Airport (`SFB`, FL)** — **17.07 min** avg arrival delay (`9,501` arrivals).

**Major Hub Observation:** Among mega-hubs exceeding 100,000 flights, **Miami (`MIA`, 19.55 min origin dep delay)** and **Dallas/Fort Worth (`DFW`, 18.89 min origin dep delay; 13.91 min dest arr delay; 1.86%–1.93% cancellation rate across ~313.6k flights)** stood out as the most delay-prone large hubs.

---

## 3. Top Five Worst Routes (Minimum 500 Flights)

| Rank | Route | Origin -> Destination | Total Flights | Avg Dep Delay (min) | Avg Arr Delay (min) | Cancellation Rate (%) |
|---:|---|---|---:|---:|---:|---:|
| 1 | **`JAC-DFW`** | Jackson, WY -> Dallas/Fort Worth, TX | 622 | 61.56 | 56.27 | 1.77% |
| 2 | **`EYW-DFW`** | Key West, FL -> Dallas/Fort Worth, TX | 541 | 55.17 | 53.85 | 2.96% |
| 3 | **`STX-MIA`** | Christiansted, VI -> Miami, FL | 626 | 38.86 | 38.93 | 0.64% |
| 4 | **`DFW-CAE`** | Dallas/Fort Worth, TX -> Columbia, SC | 728 | 42.85 | 36.29 | 2.61% |
| 5 | **`DFW-GEG`** | Dallas/Fort Worth, TX -> Spokane, WA | 686 | 40.53 | 34.76 | 0.87% |

Notice that **4 of the top 5 worst routes** (and 6 of the top 10) involve **Dallas/Fort Worth (`DFW`)**, and the top 3 connect constrained regional/island airports (`JAC`, `EYW`, `STX`) into major southern hubs (`DFW`, `MIA`).

---

## 4. Worst-Performing Month & Seasonal Patterns

- **Worst Month by Delays & OTP — July 2024:** Peak annual flight volume (**634,613** flights), worst average departure delay (**22.30 min**), worst average arrival delay (**18.09 min**), lowest OTP (**70.38%**), and second-highest cancellation rate (**2.89%**, `18,372` cancellations).
- **Worst Month by Cancellation Rate — January 2024:** **3.73%** cancellation rate (**20,389** cancelled flights out of `547,271`), alongside **15.62 min** average departure delay and **10.35 min** average arrival delay.
- **Best-Performing Period — Fall (September–November 2024):**
  - **October 2024** achieved the best on-time arrival performance (**86.80%** OTP, **-1.28 min** average arrival delay, **71.00%** early arrivals).
  - **November 2024** achieved the lowest cancellation rate (**0.46%**, only `2,629` cancelled out of `575,404` flights) and **-0.32 min** average arrival delay.
- **Seasonal Contrast:** Summer (June–August) concentrates both the highest travel volume and severe convective/systemic disruption, whereas Fall and February (`0.58%` cancel rate, `0.59 min` avg arrival delay) deliver the smoothest operations.

---

## 5. Cancellation Trends & Delay Distribution Patterns

- **Cancellation Causes (96,315 Cancelled Flights):**
  - **Weather (`B`):** **53,605** flights (**55.66%**)
  - **Carrier (`A`):** **30,926** flights (**32.11%**)
  - **National Air System (`C`):** **11,780** flights (**12.23%**)
  - **Security (`D`):** **4** flights (**< 0.01%**)
- **Schedule Padding / In-Flight Recovery:** Across all 7.08M flights, average arrival delay (**7.10 min**) is **5.55 min lower** than average departure delay (**12.65 min**). Over **61.00%** of all scheduled flights (`4,318,552`) arrived ahead of schedule (`< 0 min`), while **7.23%** (`511,633` flights) suffered delays of `60+` minutes (`100,586` severe delays of `180+` min).
- **Distance Band Patterns (Correlation vs Causation):**
  - **Long-Haul (`1,500+ mi`):** Highest avg departure delay (**13.52 min**) yet lowest avg arrival delay (**5.63 min**) and lowest cancellation rate (**1.18%**).
  - **Medium-Haul (`500–1,499 mi`):** Highest avg arrival delay (**7.74 min**) and highest cancellation rate (**1.41%**).
  - **Short-Haul (`< 500 mi`):** Lowest avg departure delay (**11.11 min**) and highest OTP (**80.43%**).
  - *Caveat:* These distance-band differences reflect correlated network factors (e.g., longer scheduled block buffers on transcontinental flights, aircraft size, and hub exposure) rather than flight distance alone causing fewer cancellations.

---

## 6. Operational Recommendations

1. **Hub Buffer & Turnaround Redesign at `DFW` and `MIA`:** Target schedule recovery buffers and gate turnaround staffing on feeder/spoke routes connecting into `DFW` (which accounts for 4 of the 5 worst-delayed routes) and `MIA`, especially for `AA` mainline/regional banks.
2. **Seasonal Capacity & De-Icing / Storm Contingency Planning:** Concentrate spare aircraft, crew reserve pools, and proactive schedule thinning during **January** (winter storm cancellation peak: `3.73%`) and **July–August** (summer demand + convective weather peak: `2.89%`–`2.05%`), rather than applying uniform year-round reserve ratios.
3. **Mountain & Coastal Regional Airport Contingencies (`ASE`, `EGE`, `JAC`, `ACK`, `MVY`, `EYW`):** Mountain and island airports face terrain/wind/ceiling sensitivities (e.g., `ASE` at `6.54%` cancellation rate). Publishing earlier cutoff windows, flexible rebooking automation, and realistic winter/summer block times can reduce cascading hub misses.
4. **Carrier-Level Maintenance & Crew Dispatch Focus (`F9`, `AA`, `B6`, `9E`):** With Carrier causes (`32.11%`) representing nearly one-third of all cancellations (second only to Weather), reducing controllable carrier-side turn delays on `AA` (`20.65 min` avg dep delay) and cancellations on `F9` (`2.32%`) and `9E` (`2.30%`) offers the highest controllable reliability leverage.
