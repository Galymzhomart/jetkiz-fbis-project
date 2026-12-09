# Part 3. Working Prototype and BI Dashboard

Owners: **Galymzhomart Bekmuratov** (Streamlit app), **Alikhan Murat** (database, data, SQL),
**Didar Bakir** (dashboard).

## 3.1 Prototype

Python + **Streamlit** + **SQLite**, works offline on one laptop: `streamlit run app/Home.py`.
A **role switch** in the sidebar (Customer / Dispatcher / Courier / Manager) replaces login in this prototype.
All actions write to `db/jetkiz.db` and the dashboard reads the same file, so changes are visible immediately.

| # | Feature (role) | Page | Requirement |
|---|---|---|---|
| 1 | **Create an order with address check**: partner, items, zone, address type, street, building + entrance/floor/apartment or landmark, map point; the order is blocked until required fields are filled | Customer → Create order | FR1 |
| 2 | **Dispatcher panel**: queue of new orders, **recommended courier** (free, online, same zone, fewest orders today) with the reason, assign in one click or choose another, list of late / at-risk orders | Dispatcher → Dispatcher panel | FR2, FR3 |
| 3 | **Courier app**: my orders with full address details and map, call customer, status buttons accepted → picked up → delivered (timestamps saved), **report problem** ("cannot find the address") | Courier → Courier app | FR3, FR4 |
| 4 | **Tracking and feedback**: order timeline, call courier; rating 1–5 and review after delivery | Customer → Track order, Rate delivery | FR4, FR5 |
| 5 | **Manager**: BI dashboard and AI forecast with an editable, approvable shift plan | Manager → BI dashboard, Forecast & shift plan | FR6, FR7 |

**Testing:** `python -m pytest -q` runs 19 tests: business logic in `app/db_utils.py` (address rules, full order flow,
recommendation, double assignment, review rules, KPIs, saving a plan) and a smoke test of every page with
`streamlit.testing.AppTest`, including the "incomplete address is blocked" scenario. `screenshots/take_screenshots.py`
runs the whole demo in a real browser (Playwright) and saves the screenshots in `screenshots/`.

## 3.2 Dataset

**Synthetic dataset generated with realistic distributions based on the team's courier experience**
(`db/generate_data.py`, `seed=42`), period **1 Sep – 30 Nov 2026**.

| Table | Rows |
|---|---|
| zones | 8 |
| customers | 2,448 |
| customer_addresses | 2,931 |
| partners | 30 |
| couriers | 58 |
| courier_shifts | 1,716 (before any AI plan is approved) |
| orders | 12,127 (12,124 history + 3 demo orders waiting) |
| order_items | 32,919 |
| deliveries | 11,581 |
| reviews | 5,867 |

Numbers are right after `python db/generate_data.py`; the live demo adds rows. Patterns built in: lunch and evening peaks, weekends +15–20%,
different partner prep times (one slow partner on purpose), ~3 orders/hour courier capacity, manual shifts that do not
follow demand, more address problems in the private sector / new ЖК and in phone orders, `delay_reason` for every late
order (including `address_issue`), customers return less after late/cancelled orders, lower ratings when late,
short reviews in English and Russian, prices in KZT, channels app / web / phone.

## 3.3 SQL queries (10, `db/queries.sql`)

Run all: `python db/run_queries.py` (full output: `docs/sql_results.md`). First rows and what they mean:

**Q1 – Avg delivery time by zone and day part.** Slowest: Nauryzbay lunch peak **46.7 min**, Turksib evening peak
**45.2 min**, i.e. above the 45-min promise. *Peaks in private-sector zones need more couriers and better addresses.*

**Q2 – Late deliveries by reason.**

| delay_reason | late_orders | % of late | % of all delivered |
|---|---|---|---|
| courier_shortage | 983 | 32.1 | 8.5 |
| address_issue | 805 | 26.3 | 7.0 |
| restaurant_delay | 789 | 25.7 | 6.8 |
| traffic | 488 | 15.9 | 4.2 |

*Courier shortage and address problems together cause almost 60% of late orders – both are solved by our system
(forecast-based shifts and address check).*

**Q3 – Address problems by zone and channel.** Nauryzbay **14.7%** (phone 18.5% vs app 12.3%), Turksib 12.0%,
Alatau 11.9%, Almaly only 3.9%. *Start mandatory map pin + details in these three zones; move phone customers to the app.*

**Q4 – Late rate by partner.** Kazy Karta Grill: 66.2% late, 45.4% because of the restaurant; Shashlyk Bar Arman 63.0% / 37.5%.
*Review terms or prep-time promises with these partners.*

**Q5 – Repeat customers after a late first order.**

| first experience | customers | repeat rate % | avg orders |
|---|---|---|---|
| first order on time | 1,738 | 80.5 | 5.27 |
| first order late | 665 | 66.9 | 3.61 |

*A late first order costs about 1.7 orders per customer – reliability is directly money.*

**Q6 – Courier workload.** Bikes 0.91, foot 0.86, cars 0.76 orders per shift hour (capacity ~3). Orders per courier
range from **60 to 640** in 3 months. *Couriers are idle much of the time, and work is not shared fairly.*

**Q7 – Revenue by channel and zone.** App in Bostandyk is the top segment (**7.8 M KZT**, 1,264 orders); phone orders are
still large in central zones. *App adoption is worth pushing (it also reduces address errors).*

**Q8 – Cancellations.** `long_wait` is the main reason (2.11% of closed orders), 173 of 256 in peak hours.
*Faster dispatch at peaks directly reduces lost orders.*

**Q9 – Rating by delivery result.** On time **4.52**, late (other) **3.08**, late because of address **2.96**
(36.6% low ratings). *Address delays hurt satisfaction the most.*

**Q10 – Orders by hour.** Weekday lunch peak ~15 orders/hour, weekend ~18; at 3 orders/courier-hour we need ~5
couriers at peak and only ~1–2 in the morning. *This pattern is the input for the AI forecast.*

## 3.4 BI dashboard and KPIs

Manager → BI dashboard (`app/pages/6_Dashboard.py`). Filters: **period** and **zones**. A **"Today (live)"** block
shows today's demo orders. Values for the history period (1 Sep – 30 Nov 2026, all zones; generated by `report/metrics.py`):

| KPI | Formula | Value |
|---|---|---|
| Avg delivery time | AVG(delivered_at − created_at), delivered orders | **39.5 min** |
| On-time delivery rate | delivered within 45 min ÷ delivered | **73.5%** |
| Share of orders delayed by address issues | late with `delay_reason = address_issue` ÷ delivered | **7.0%** |
| Repeat-customer rate | customers with ≥ 2 delivered orders ÷ customers with ≥ 1 | **76.7%** |
| Courier utilization | delivered orders ÷ courier shift hours | **0.86 orders/h** (capacity 3) |
| Revenue (by channel / zone) | SUM(items + delivery fee), delivered | **74,188,450 KZT** |
| Average rating | AVG(rating) | **4.13** |
| Cancellation rate | cancelled ÷ (delivered + cancelled) | **4.6%** |

Charts (plotly): orders and late orders per day; heatmap hour × weekday; average delivery time by zone (colour = % address
delays, line = 45-min promise); reasons for late deliveries; revenue by channel and zone.

![Dashboard](../screenshots/10_dashboard.png)

## 3.5 Two key decisions the dashboard supports

| Decision | Level | Structure | Why |
|---|---|---|---|
| **How many couriers to put on shift in each zone at peak hours** (daily / weekly) | **Operational** | **Structured** | Repeats every day, clear data (heatmap, forecast) and a clear rule: forecast ÷ 3 orders per courier-hour + buffer. The dispatcher only adjusts for weather or events. |
| **In which zones to make map pin + address details mandatory first, and with which partners to review terms** (monthly / quarterly) | **Managerial (tactical)** | **Semi-structured** | Data shows where the problem is (Q3, Q4, "delayed by address"), but the decision also needs judgement: cost of the change, customer habits, partner relations. |

(A strategic, unstructured decision – e.g. "expand to a new city or a new zone" – can also use the dashboard, but it
needs much more outside information.)

## 3.6 Screenshots

All in `screenshots/` (made automatically by `screenshots/take_screenshots.py`):
`01_home`, `02_order_address_check` (blocked incomplete address), `03_order_created`, `04_track_new`,
`05_dispatcher`, `06_courier_app`, `07_courier_picked_up`, `08_track_delivered`, `09_feedback`, `10_dashboard`,
`11_forecast`, `12_plan_approved`.
