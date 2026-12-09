# Assumptions and Evidence Base

**Jetkiz Delivery** is a fictional name for a *representative composite* business: a small/medium
food and grocery delivery service in Almaty. It is modelled on the experience of a team member
who worked as a bicycle delivery courier in Almaty.

We did **not** run a separate interview or survey. The evidence has two kinds of basis:

- **Courier experience**: facts from the team member's own work as a delivery courier in Almaty.
- **Logical estimate**: a number we estimated from the courier experience and common sense.
  These are **not measurements**. In the report every such number is marked "(estimate)".

All later parts (dataset generator, KPIs, forecast, business case) use the numbers in this table.
If you change a value here, also change it in `db/generate_data.py` (constants at the top),
`ai/forecast.py` (`ORDERS_PER_COURIER_HOUR`) and `report/business_case.py`.

## 1. Business size

| # | Assumption | Value | Basis |
|---|---|---|---|
| A1 | Partners (restaurants, cafes, grocery shops) | 30 (20 restaurants/cafes, 10 grocery shops) | Logical estimate |
| A2 | Couriers on the roster | 58 (foot 14, bike 28, car 16) | Logical estimate |
| A3 | Couriers are part-time; shifts per courier | ~2 shifts per week, shift length 7-8 hours | Courier experience (shift length); estimate (shifts per week) |
| A4 | Dispatchers / manager | 2 dispatchers, 1 owner-manager | Logical estimate |
| A5 | Delivery zones | 8 zones = 8 districts of Almaty | Logical estimate |
| A6 | Average orders per day | ~130 orders/day (about 12,000 in 3 months) | Logical estimate |
| A7 | Weekend demand | Saturday about +20%, Sunday about +15% vs. Monday-Thursday | Logical estimate |
| A8 | Peak hours | Lunch 12:00-14:00 and evening 18:00-21:00; working hours 09:00-23:00 | Courier experience |

## 2. Courier work

| # | Assumption | Value | Basis |
|---|---|---|---|
| B1 | Orders per shift | ~25 orders in a 7-8 hour shift | Courier experience |
| B2 | Courier capacity used for planning | **3 orders per courier per hour** (B1 / 8 hours, rounded up) | Courier experience |
| B3 | Couriers often cannot find the address | No house or entrance number, complex residential complexes (ЖК), private sector | Courier experience |
| B4 | Customers give a wrong or incomplete address | Causes late deliveries and extra phone calls | Courier experience |
| B5 | Courier waits at the restaurant | Typically 5-15 min, more for slow partners | Logical estimate based on courier experience |
| B6 | Uneven workload | Dispatcher gives more orders to "favourite" couriers; others wait without orders | Logical estimate based on courier experience |

## 3. Service level and problems (AS-IS)

| # | Assumption | Value | Basis |
|---|---|---|---|
| C1 | Promised delivery time | 45 minutes | Logical estimate |
| C2 | Share of late orders today | ~25% of delivered orders (20-30%) | Logical estimate |
| C3 | Address problem probability per order | 4% (central zones) to 18% (private sector / new ЖК) | Logical estimate based on courier experience (B3, B4) |
| C4 | Extra time when the address is unclear | +8 to +20 minutes, 1-3 phone calls | Logical estimate based on courier experience |
| C5 | Phone/WhatsApp orders have more address errors | ~1.5x compared with app orders | Logical estimate |
| C6 | Manual dispatch time (order created -> courier assigned) | 3-15 min, longer in peak hours | Logical estimate |
| C7 | Cancellation rate | ~4-6% of orders | Logical estimate |
| C8 | Dispatcher phone load | ~150-250 calls and messages on a busy day | Logical estimate |
| C9 | Customers who order again | Less likely after a late or cancelled order | Logical estimate |

## 4. Money (Kazakhstani tenge, KZT)

| # | Assumption | Value | Basis |
|---|---|---|---|
| D1 | Average basket (items only) | ~4,000-6,000 KZT | Logical estimate |
| D2 | Delivery fee | 600-1,200 KZT depending on zone | Logical estimate |
| D3 | Jetkiz commission from partners | 15-20% of the basket | Logical estimate |
| D4 | Order channels | App ~55%, Web ~20%, Phone/WhatsApp ~25% | Logical estimate |
| D5 | Payment methods | Kaspi ~60%, card ~25%, cash ~15% | Logical estimate |
| D6 | Courier pay | ~1,800 KZT per hour | Logical estimate |
| D7 | Dispatcher salary | ~350,000 KZT per month | Logical estimate |

## 5. Dataset

The dataset in `db/jetkiz.db` is a **synthetic dataset generated with realistic distributions
based on the team's courier experience** (`db/generate_data.py`, `seed=42`).
It covers **1 September - 30 November 2026** (91 days). The generator simulates:
order demand by hour, weekday and zone; manual dispatch with a limited number of couriers on shift;
partner preparation times; address problems by zone and channel; late deliveries; cancellations;
customer return behaviour; ratings and short reviews (English and Russian).

> Note: the task brief suggested ~500 customers. The generator creates new customers as orders come in
> (2,448 customers in the final database, seed = 42) so that the
> repeat-customer KPI is meaningful (with only 500 customers and 12,000 orders almost every
> customer would be "repeat").

## 6. Statistics slot (to verify)

| Topic | Value | Source |
|---|---|---|
| Almaty is the largest city of Kazakhstan; retail trade Jan–Jun 2026 grew by 3.6% vs 2025 | context | Bureau of National Statistics, stat.gov.kz (Almaty region page) |
| Personal data of Kazakhstan citizens must be stored in Kazakhstan | legal constraint | Law No. 94-V, Article 12 |
