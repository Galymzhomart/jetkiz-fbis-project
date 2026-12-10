# Part 4. AI Component and Change Management

Owner: **Didar Bakir** (AI, business case), **Adiz Ashirbekov** (change management).

## 4.1 AI proof of concept: demand forecasting for courier shifts

| Item | Description |
|---|---|
| **Problem** | Shifts are planned "by feeling": couriers do only 0.86 orders per shift hour, but 32% of late orders come from courier shortage at peaks |
| **Data** | All orders from `db/jetkiz.db` (synthetic, 1 Sep – 30 Nov 2026), counted per **date × hour (09–22) × zone**: 91 days × 14 hours × 8 zones = 10,192 rows, 12,124 orders |
| **Features** | hour, day of week, weekend flag, week number (trend), zone (one-hot) |
| **Baseline** | Seasonal naive: average of the same hour, weekday and zone over the last 4 weeks |
| **Method** | `GradientBoostingRegressor` (scikit-learn, 300 trees, depth 3, `random_state=42`) |
| **Validation** | **Time-based split**: train 1 Sep – 9 Nov, test **10–30 Nov** (21 days the model never saw) |
| **Measure** | **MAE** (orders), **MAPE** (%, city-hour totals), share of under-staffed zone-hours |
| **Output** | Forecast per zone-hour → couriers = ⌈forecast × (1 + buffer) ÷ 3⌉, buffer 20% by default |
| **Where** | Notebook `ai/demand_forecasting.ipynb` (executed, all outputs saved); app page *Forecast & shift plan*; code `ai/forecast.py` |

### Results on the test period

| Method | MAE zone-hour | MAE city-hour | MAPE city-hour, all hours | MAPE city-hour, peak hours | Under-staffed zone-hours |
|---|---|---|---|---|---|
| Baseline (4-week seasonal average) | 0.97 | 2.92 | 42.5% | 33.8% | 6.6% |
| Gradient Boosting model | **0.89** | **2.82** | 43.6% | **31.9%** | **5.1%** |

**Interpretation (simple):** on average the model misses by 0.89 orders per zone-hour, about **8% better than the
baseline**, is better in the important peak hours and gives **fewer under-staffed zone-hours** (5.1% vs 6.6%).
In the quiet hours MAPE is high for both methods because there are only 1–4 orders per hour, so one order is 25–100%.
The gain is modest and honest: hourly demand per zone is small and random. With real data (weather, holidays,
promotions) the model can learn more.

**Shift plan example:** for 1 Dec 2026 the plan needs **109 courier-hours**, while a typical manual day used **148**.
The plan puts couriers where and when orders come, instead of fixed 8-hour templates.

### Evaluation

| | |
|---|---|
| **Benefits** | Fewer late orders at peaks, less idle courier time (planned −10% courier-hours ≈ 9.7 M KZT/year, *estimate*), fairer shifts, planning in minutes |
| **Costs** | Low: open-source library, runs on the same server, ~1 hour per week to check and retrain; part of the development budget |
| **Limitations** | Synthetic data; no weather, holidays, city events or promotions; new zones have no history (use the city average first); the "3 orders per hour" rule comes from one courier's experience; zone-hour demand is small and noisy |
| **Risks** | Under-forecast → too few couriers → late orders and bad reviews; over-forecast → idle paid hours; unfair or unstable shifts for couriers; blind trust in the model |

**Human in the loop:** the AI only *recommends*. The dispatcher sees the forecast and the baseline, sets a safety
buffer, edits any zone-hour (rain, holidays, a concert, sick couriers) and presses **Approve**. The approved plan is
saved with the approver's name (`courier_shifts.approved_by`). Couriers still choose shifts from the open slots.
The manager reviews forecast errors weekly; if the error grows, the team retrains or goes back to the baseline.
The same principle is used for courier recommendation: the dispatcher can always choose another courier.

## 4.2 Change-management plan

We follow **Kotter's 8 steps** in a light form (Kotter, 1996): create urgency with data
(26.5% late, address problems), build a small guiding team (owner + one dispatcher + two respected couriers), share a
simple vision ("right door, on time"), remove barriers (training, simple app), get **quick wins in a pilot**, then
scale and make it the normal way of work.

| Stakeholder | Interest | Likely resistance | Action |
|---|---|---|---|
| Owner-manager | Fewer late orders, growth, data for decisions | Cost, fear of a long project | Business case, pilot with clear success criteria, sprint demos |
| Dispatchers | Fewer calls, less stress | "WhatsApp is faster", fear of losing the job or control | Involve in design; system recommends but dispatcher decides; show time saved; new role: quality and partner control |
| Couriers | More orders, fair work, fewer address problems | Fear of tracking/control, phone battery and internet costs, low digital skills | Simple app, fair recommendation rules are explained, courier champions, short video training, feedback channel |
| Partners | Clear orders, fewer calls, more customers | Extra work to confirm orders, data about their slow prep | Simple confirm button, monthly report with their prep time, joint improvement plan |
| Customers | Fast delivery, tracking | Must enter more address details; habit of calling | Saved verified addresses (enter once), map pin, short explanation "helps the courier find you" |

**Training:** dispatchers – 2 sessions × 2 hours + cheat sheet; couriers – 30-minute session + 3-minute video in
Kazakh and Russian; partners – one-page guide. **Communication:** kick-off meeting, WhatsApp channel for news, weekly
KPI message during the pilot, Q&A sessions.

**Pilot:** **2 zones for 4 weeks** – Almaly (central, few address problems) and Nauryzbay (private sector, most address
problems). Success criteria: on-time rate **≥ 80%** (now 73.5%), address delays **≤ 3.5%** (now 7.0%, −50%),
dispatcher assignment time **≤ 2 min**, ≥ 80% of couriers use the app daily, no drop in rating. If met → roll out to
the other 6 zones in 3 weeks; if not → fix in two more sprints and repeat.

## 4.3 Business case

All money values are **estimates** (see `report/business_case.py` and assumptions D1–D7). Volume: ~130 orders/day,
47,450 orders/year.

| Expected benefit (per year) | How | KZT |
|---|---|---|
| Better shift planning (−10% courier-hours at the same service level) | AI forecast + approved plan | 9,729,376 |
| More repeat orders (+5% orders from fewer late deliveries) | on-time delivery, tracking | 2,135,250 |
| Less dispatcher work (no 3rd dispatcher needed when orders grow: 0.5 FTE) | recommendation, fewer calls | 2,100,000 |
| Fewer address problems (−60% of address delays, 15 courier-min each) | address check at checkout | 891,919 |
| Fewer cancellations for long waiting (half of `long_wait`) | faster dispatch | 448,403 |
| **Total benefits per year** | | **15,304,947** |

| Costs | KZT |
|---|---|
| One-time (development, BA/PM, UX, training, 10% reserve) | **10,972,500** |
| Per year (hosting, maps API, SMS/WhatsApp, support) | **3,600,000** |

| Result | Value |
|---|---|
| Net benefit per year | 15,304,947 − 3,600,000 = **11,704,947 KZT** |
| Payback period | 10,972,500 ÷ 11,704,947 × 12 ≈ **11 months** |
| 3-year ROI | (3 × 11,704,947 − 10,972,500) ÷ 10,972,500 ≈ **220%** |

**Sensitivity:** if benefits are only half of the estimate (7.65 M KZT/year), net benefit is ~4.05 M KZT and payback is
~2.7 years – still positive. The biggest item (shift planning) must be checked in the pilot.

**Recommendation:** **Go – start with the 4-week pilot in Almaly and Nauryzbay.** The system targets the two biggest
causes of late orders (courier shortage and address problems), supports the strategy of speed and reliability, pays
back in about one year under our estimates, and keeps humans in control of every decision.
