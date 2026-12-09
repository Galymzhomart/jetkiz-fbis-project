"""Business case numbers (all values in KZT are ESTIMATES, see docs/01_research/assumptions.md).

One place for the budget and the benefit estimates, used by the report, the slides and the docs.
"""
from __future__ import annotations

ORDERS_PER_YEAR = 130 * 365            # A6: ~130 orders/day (estimate)
CONTRIBUTION_PER_ORDER = 900           # KZT left from fee + commission after courier pay (estimate)
COURIER_PAY_PER_HOUR = 1_800           # D6
DISPATCHER_SALARY_MONTH = 350_000      # D7

# ---- one-time costs (implementation, ~4.5 months) ----
ONE_TIME = [
    ("Development: 2 developers x 4.5 months", 2 * 4.5 * 800_000),
    ("Business analyst / project manager (half time)", 0.5 * 4.5 * 700_000),
    ("UX design (customer and courier apps)", 800_000),
    ("Training of dispatchers and couriers", 400_000),
]
CONTINGENCY_RATE = 0.10                # reserve 10% of one-time costs

# ---- yearly running costs ----
YEARLY = [
    ("Cloud hosting in Kazakhstan", 12 * 60_000),
    ("Maps / geocoding API (2GIS)", 600_000),
    ("SMS and WhatsApp Business messages", 1_200_000),
    ("Support and small changes (15% of development)", 0.15 * 2 * 4.5 * 800_000),
]


def benefits(late_share_address: float, courier_hours_per_day: float) -> list[tuple[str, float, str]]:
    """Yearly benefits. Inputs come from the database (historical KPIs)."""
    address_issues_year = ORDERS_PER_YEAR * late_share_address
    return [
        ("Fewer address problems (-60% of address delays, 15 courier-min each)",
         0.60 * address_issues_year * 0.25 * COURIER_PAY_PER_HOUR,
         "address check at checkout"),
        ("Better shift planning (-10% courier-hours at the same service level)",
         0.10 * courier_hours_per_day * 365 * COURIER_PAY_PER_HOUR,
         "AI forecast + approved plan"),
        ("More repeat orders (+5% orders from fewer late deliveries)",
         0.05 * ORDERS_PER_YEAR * CONTRIBUTION_PER_ORDER,
         "on-time delivery, tracking"),
        ("Less dispatcher work (no 3rd dispatcher needed when orders grow: 0.5 FTE)",
         0.5 * 12 * DISPATCHER_SALARY_MONTH,
         "auto-recommendation, fewer calls"),
        ("Fewer cancellations for long waiting (half of 'long_wait')",
         0.5 * 0.021 * ORDERS_PER_YEAR * CONTRIBUTION_PER_ORDER,
         "faster dispatch"),
    ]


def summary(late_share_address: float, courier_hours_per_day: float) -> dict:
    one_time = sum(v for _, v in ONE_TIME)
    contingency = CONTINGENCY_RATE * one_time
    one_time_total = one_time + contingency
    yearly_cost = sum(v for _, v in YEARLY)
    ben = benefits(late_share_address, courier_hours_per_day)
    yearly_benefit = sum(v for _, v, _ in ben)
    net = yearly_benefit - yearly_cost
    three_year_roi = (3 * net - one_time_total) / one_time_total
    return {
        "one_time": ONE_TIME + [("Reserve (10%)", contingency)],
        "one_time_total": one_time_total,
        "yearly": YEARLY,
        "yearly_cost": yearly_cost,
        "benefits": ben,
        "yearly_benefit": yearly_benefit,
        "net_yearly": net,
        "payback_months": 12 * one_time_total / net if net > 0 else None,
        "roi_3y": three_year_roi,
    }
