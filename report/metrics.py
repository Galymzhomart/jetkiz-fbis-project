"""Collect every number used in the report and slides from the database (one source of truth).

Usage:  python report/metrics.py   ->  report/metrics.json
The dashboard shows the same KPIs when its period is 2026-09-01 .. 2026-11-30 and all zones.
"""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in ("app", "ai", "db", "report"):
    sys.path.insert(0, str(ROOT / p))

import business_case  # noqa: E402
import db_utils  # noqa: E402
import forecast  # noqa: E402
import run_queries  # noqa: E402
from reference_data import HISTORY_END, HISTORY_START  # noqa: E402

OUT = ROOT / "report" / "metrics.json"


def collect() -> dict:
    con = sqlite3.connect(ROOT / "db" / "jetkiz.db")
    con.row_factory = sqlite3.Row
    k = db_utils.compute_kpis(con, HISTORY_START.isoformat(), HISTORY_END.isoformat())
    counts = {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in
              ["zones", "customers", "customer_addresses", "partners", "couriers", "courier_shifts",
               "orders", "order_items", "deliveries", "reviews"]}
    days = (HISTORY_END - HISTORY_START).days + 1
    courier_hours_per_day = k["courier_hours"] / days
    queries = run_queries.run_all(con)
    ev = forecast.evaluate(con)
    bc = business_case.summary(k["address_delay_share"], courier_hours_per_day)
    con.close()
    return {
        "period": [HISTORY_START.isoformat(), HISTORY_END.isoformat()],
        "kpis": {key: k[key] for key in ["orders", "delivered", "cancelled", "avg_delivery_min", "on_time_rate",
                                         "address_delay_share", "repeat_customer_rate", "courier_utilization",
                                         "courier_hours", "revenue_kzt", "avg_rating", "cancellation_rate"]},
        "orders_per_day": k["orders"] / days,
        "courier_hours_per_day": courier_hours_per_day,
        "table_counts": counts,
        "queries": {q["id"]: {"title": q["title"], "question": q["question"],
                              "rows": q["result"].head(8).to_dict(orient="records")} for q in queries},
        "forecast": {"metrics": ev["metrics"].to_dict(orient="records"),
                     "train_period": [str(d) for d in ev["train_period"]],
                     "test_period": [str(d) for d in ev["test_period"]],
                     "train_rows": ev["train_rows"], "test_rows": ev["test_rows"]},
        "business_case": bc,
    }


if __name__ == "__main__":
    m = collect()
    OUT.write_text(json.dumps(m, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    k = m["kpis"]
    print(json.dumps(k, indent=1, default=str))
    print("orders/day", round(m["orders_per_day"], 1), "courier-h/day", round(m["courier_hours_per_day"], 1))
    print(m["forecast"]["metrics"])
    bc = m["business_case"]
    print({x: bc[x] for x in ["one_time_total", "yearly_cost", "yearly_benefit", "net_yearly", "payback_months", "roi_3y"]})
    for b in bc["benefits"]:
        print(b)
    print("Saved", OUT)
