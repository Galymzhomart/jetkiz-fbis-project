"""Build the Word report: report/Jetkiz_Endterm_Report.docx

Usage:  python report/build_report.py
All numbers are read from report/metrics.json (created by report/metrics.py, run automatically here).
"""
from __future__ import annotations

import json
import re
import sqlite3
import sys
from datetime import date
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from docx import Document  # noqa: E402
from docx.enum.section import WD_ORIENT  # noqa: E402,F401
from docx.enum.table import WD_TABLE_ALIGNMENT  # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK  # noqa: E402
from docx.oxml import OxmlElement  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.shared import Cm, Pt, RGBColor  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "report"))
sys.path.insert(0, str(ROOT / "ai"))
import metrics as metrics_mod  # noqa: E402

OUT = ROOT / "report" / "Jetkiz_Endterm_Report.docx"
FIG = ROOT / "report" / "figures"
D = ROOT / "diagrams"
S = ROOT / "screenshots"
TEAM = [("Nuraslanbek Yessentur", "Team lead, strategy and requirements, report editor"),
        ("Adiz Ashirbekov", "Business analyst: BPMN, IS types, implementation and change plan"),
        ("Alikhan Murat", "Database engineer: ERD, schema, dataset, SQL"),
        ("Galymzhomart Bekmuratov", "App developer: Streamlit prototype"),
        ("Didar Bakir", "BI and AI: dashboard, forecast, business case")]


# ------------------------------------------------------------------ helpers
def kzt(x: float) -> str:
    return f"{x:,.0f}".replace(",", " ") + " KZT"


def mkzt(x: float) -> str:
    return f"{x / 1e6:.1f} M KZT"


def pct(x: float) -> str:
    return f"{100 * x:.1f}%"


def shade(cell, color: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    tc_pr.append(shd)


class Report:
    def __init__(self) -> None:
        self.doc = Document()
        sec = self.doc.sections[0]
        sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
        sec.left_margin = sec.right_margin = Cm(2.0)
        sec.top_margin = sec.bottom_margin = Cm(1.8)
        st = self.doc.styles["Normal"]
        st.font.name = "Calibri"
        st.font.size = Pt(11)
        st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
        st.paragraph_format.space_after = Pt(4)
        st.paragraph_format.line_spacing = 1.08
        for lvl, size in ((1, 14), (2, 12)):
            h = self.doc.styles[f"Heading {lvl}"]
            h.font.name = "Calibri"
            h.font.size = Pt(size)
            h.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
            h.paragraph_format.space_before = Pt(10 if lvl == 1 else 6)
            h.paragraph_format.space_after = Pt(3)
        self.fig_no = 0
        self.tab_no = 0

    def h1(self, text: str) -> None:
        self.doc.add_heading(text, level=1)

    def h2(self, text: str) -> None:
        self.doc.add_heading(text, level=2)

    def p(self, text: str, size: float | None = None, italic: bool = False, align=None):
        """Paragraph; **bold** parts are supported."""
        par = self.doc.add_paragraph()
        for i, part in enumerate(re.split(r"\*\*", text)):
            if part:
                run = par.add_run(part)
                run.bold = i % 2 == 1
                run.italic = italic
                if size:
                    run.font.size = Pt(size)
        if align:
            par.alignment = align
        return par

    def bullets(self, items: list[str]) -> None:
        for it in items:
            par = self.p(it)
            par.style = self.doc.styles["List Bullet"]
            par.paragraph_format.space_after = Pt(1)

    def table(self, rows: list[list], header: bool = True, widths: list[float] | None = None,
              size: float = 9, caption: str | None = None) -> None:
        if caption:
            self.tab_no += 1
            c = self.p(f"Table {self.tab_no}. {caption}", size=9, italic=True)
            c.paragraph_format.space_after = Pt(1)
            c.paragraph_format.keep_with_next = True
        t = self.doc.add_table(rows=len(rows), cols=len(rows[0]))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, row in enumerate(rows):
            for j, val in enumerate(row):
                cell = t.cell(i, j)
                cell.text = ""
                par = cell.paragraphs[0]
                par.paragraph_format.space_after = Pt(0)
                # keep short tables on one page (and never leave a header row alone)
                if i < len(rows) - 1 and (i == 0 or len(rows) <= 8):
                    par.paragraph_format.keep_with_next = True
                for k, part in enumerate(re.split(r"\*\*", str(val))):
                    if part:
                        r = par.add_run(part)
                        r.font.size = Pt(size)
                        r.bold = (header and i == 0) or k % 2 == 1
                if header and i == 0:
                    shade(cell, "DCE6F1")
                if widths:
                    cell.width = Cm(widths[j])
        self.doc.add_paragraph().paragraph_format.space_after = Pt(2)

    def image(self, path: Path, width_cm: float, caption: str) -> None:
        par = self.doc.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        par.paragraph_format.keep_with_next = True
        par.add_run().add_picture(str(path), width=Cm(width_cm))
        self.fig_no += 1
        c = self.p(f"Figure {self.fig_no}. {caption}", size=9, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)
        c.paragraph_format.space_after = Pt(6)

    def page_break(self) -> None:
        self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


# ------------------------------------------------------------------ figures
def make_figures(m: dict) -> None:
    FIG.mkdir(exist_ok=True)
    import forecast as F
    con = sqlite3.connect(ROOT / "db" / "jetkiz.db")
    res = F.evaluate(con)
    city = res["city"]
    week = city[city["date"] >= city["date"].max() - __import__("pandas").Timedelta(days=6)].reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(9, 2.6), dpi=200)
    ax.plot(week.index, week["orders"], color="#333333", lw=1.2, label="actual")
    ax.plot(week.index, week["baseline"], color="#74a9cf", lw=1.2, ls="--", label="baseline (4-week average)")
    ax.plot(week.index, week["model"], color="#d94801", lw=1.6, label="Gradient Boosting")
    ticks = [i for i in week.index if week.loc[i, "hour"] == 9]
    ax.set_xticks(ticks, [week.loc[i, "date"].strftime("%a %d %b") for i in ticks], fontsize=7)
    ax.set_ylabel("orders per hour (city)", fontsize=8)
    ax.tick_params(axis="y", labelsize=7)
    ax.legend(fontsize=7, ncol=3, loc="upper left", frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_title("Last test week: actual vs forecast", fontsize=9)
    fig.tight_layout()
    fig.savefig(FIG / "forecast_test_week.png")
    plt.close(fig)
    con.close()


# ------------------------------------------------------------------ content
def build(m: dict) -> None:
    k = m["kpis"]
    q = {key: v["rows"] for key, v in m["queries"].items()}
    fm = {r["method"]: r for r in m["forecast"]["metrics"]}
    base = fm["Baseline (4-week seasonal average)"]
    gbr = fm["Gradient Boosting model"]
    bc = m["business_case"]
    late_reasons = {r["delay_reason"]: r for r in q["Q2"]}
    addr_zone = {r["zone"]: r for r in q["Q3"]}
    first = {r["first_experience"]: r for r in q["Q5"]}
    rating = {r["delivery_result"]: r for r in q["Q9"]}
    r = Report()

    # ---------- title page ----------
    for _ in range(5):
        r.p("")
    r.p("Kazakh-British Technical University", 13, align=WD_ALIGN_PARAGRAPH.CENTER)
    r.p("Course: Information Systems in Business (FBIS)", 12, align=WD_ALIGN_PARAGRAPH.CENTER)
    r.p("")
    t = r.p("**Jetkiz Delivery**", 26, align=WD_ALIGN_PARAGRAPH.CENTER)
    r.p("Design and Prototype of an Information System for a Food and Grocery Delivery Service in Almaty",
        14, align=WD_ALIGN_PARAGRAPH.CENTER)
    r.p("Endterm Group Project – Report", 12, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    for _ in range(3):
        r.p("")
    r.p("Instructor: Saimasaeva Sholpan", 12, align=WD_ALIGN_PARAGRAPH.CENTER)
    r.p("")
    r.p("**Team**", 12, align=WD_ALIGN_PARAGRAPH.CENTER)
    for name, role in TEAM:
        r.p(f"{name} – {role}", 11, align=WD_ALIGN_PARAGRAPH.CENTER)
    r.p("")
    r.p(f"Almaty, {date.today():%B %Y}", 12, align=WD_ALIGN_PARAGRAPH.CENTER)
    r.p("Repository: https://github.com/Galymzhomart/jetkiz-fbis-project", 10, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    del t
    r.page_break()

    # ---------- 1. Business and problem ----------
    r.h1("1. Business and Problem")
    r.p("**Jetkiz Delivery** (from Kazakh \"жеткіз\" – \"deliver!\") is a fictional name for a **representative composite** "
        "food and grocery delivery service in Almaty: about 30 partners (restaurants, cafes, grocery shops), 58 part-time "
        "couriers (on foot, by bike, by car), 2 dispatchers and an owner-manager, 8 delivery zones (the districts of "
        f"Almaty) and about 130 orders per day (estimate). The business is modelled on the **experience of a team member "
        "who worked as a delivery courier in Almaty**; it is not one real company.")
    r.p("**Problem.** Orders are taken and dispatched by hand: WhatsApp, phone calls and an Excel file. The courier "
        "experience gives three facts: a 7–8 hour shift is about 25 orders (~3 orders per hour); couriers often cannot "
        "find the address (no house or entrance number, complex residential complexes (ЖК), private sector); customers "
        "give wrong or incomplete addresses, which causes late deliveries and extra calls. Based on these facts we "
        "estimated the other numbers (marked \"estimate\") and generated a **synthetic dataset with realistic "
        "distributions** (seed = 42) for 1 Sep – 30 Nov 2026. It shows:")
    r.bullets([
        f"only **{pct(k['on_time_rate'])}** of {k['delivered']:,} delivered orders arrive within the promised 45 minutes "
        f"(average {k['avg_delivery_min']:.1f} min);",
        f"**{pct(k['address_delay_share'])}** of all delivered orders are late because of address problems; in the private "
        f"sector (Nauryzbay) {addr_zone['Nauryzbay']['pct_address_issue']}% of orders have an address problem, and phone "
        f"orders more than app orders ({addr_zone['Nauryzbay']['pct_issue_phone']}% vs {addr_zone['Nauryzbay']['pct_issue_app']}%);",
        f"couriers do only **{k['courier_utilization']:.2f} orders per shift hour** (capacity ~3), but "
        f"{late_reasons['courier_shortage']['pct_of_late']}% of late orders are caused by courier shortage at peak hours;",
        f"customers with a late first order return less: repeat rate {first['first order late']['repeat_rate_pct']}% vs "
        f"{first['first order on time']['repeat_rate_pct']}%; late orders get ~3 stars, on-time {rating['on time']['avg_rating']}.",
    ])
    r.table([
        ["Side", "Main pain points"],
        ["Customers", "Long waiting, cold food, no tracking (\"where is my order?\" calls), cancellations after long waiting"],
        ["Couriers", "Cannot find addresses, extra calls, waiting at restaurants (5–15 min, estimate), unfair workload, idle time in quiet hours"],
        ["Business", "Dispatchers overloaded with calls (150–250 per busy day, estimate), Excel errors, slow partners, decisions without data"],
    ], widths=[3, 14], caption="Pain points of the three sides")
    r.p("All three sides interact only by phone: customer → dispatcher → partner and courier → courier calls customer → "
        "customer calls dispatcher again. Nothing is recorded, so problems repeat.")

    # ---------- 2. Strategy and requirements ----------
    r.h1("2. Strategy and Requirements")
    r.image(D / "value_chain.png", 9.5, "Value Chain of Jetkiz Delivery (★ = where IT creates the most value)")
    r.p("Using Porter's **Value Chain** (Porter, 1985), the biggest value is in **operations** (order intake and dispatch: "
        "address check, courier recommendation), **outbound logistics** (verified address, courier app, timestamps) and "
        "**service** (tracking, ratings, CRM). Support activities get an AI shift plan (HR), one system instead of "
        "WhatsApp + Excel (technology) and a BI dashboard (infrastructure). A short **Five Forces** check (Porter, 2008): "
        "rivalry is high (large platforms), buyer power is high (one click to switch apps), new entrants and substitutes "
        "are medium, partner and courier power is medium. Jetkiz cannot win on price against big platforms.")
    r.p("**Competitive strategy: focused differentiation** – speed and reliability (\"right door, on time\") in one city, "
        "Almaty. Local knowledge of zones, private-sector landmarks and new ЖК is hard for big platforms to copy. The "
        "system supports this with address checks, fast dispatch, tracking, AI shift planning and on-time KPIs per zone.")
    r.table([
        ["ID", "Requirement", "Stakeholder", "MoSCoW", "Acceptance criterion"],
        ["FR1", "Order with checked address: zone, map point, street, building + entrance/floor/apartment or landmark", "Customer, courier", "Must", "Order cannot be sent without required details"],
        ["FR2", "System recommends a courier (free, same zone, lowest load); dispatcher assigns in 1 click", "Dispatcher", "Must", "Recommendation + reason shown; 1 click"],
        ["FR3", "Courier statuses accepted → picked up → delivered with timestamps; report a problem", "Courier, dispatcher", "Must", "Each change saved with time; late orders highlighted"],
        ["FR4", "Order tracking for the customer; call courier / customer from the order screen", "Customer, courier", "Should", "Status and time of each step visible; phone one tap away"],
        ["FR5", "Rating 1–5 and review after delivery", "Customer, manager", "Should", "Only delivered orders can be rated"],
        ["FR6", "BI dashboard with KPIs and filters by date and zone", "Manager", "Must", "KPIs update right after new orders"],
        ["FR7", "Demand forecast and courier plan edited and approved by the dispatcher", "Dispatcher, manager", "Could", "Approved plan saved with approver's name"],
        ["NFR1", "Performance and availability", "All", "Must", "Action ≤ 2 s with 12,000+ orders; ≥ 99% in 09:00–23:00"],
        ["NFR2", "Roles and personal data protection; data stored in Kazakhstan (Law No. 94-V, Art. 12)", "Customers, business", "Must", "Couriers see only their orders; access logged"],
        ["NFR3", "Mobile-friendly courier and customer screens", "Courier, customer", "Must", "All courier actions work on a 375 px screen"],
    ], widths=[1.2, 6.8, 2.6, 1.6, 4.8], size=8, caption="Requirements (7 functional, 3 non-functional)")

    # ---------- 3. Process redesign ----------
    r.h1("3. Process Redesign: Order-to-Delivery")
    r.p("We modelled the core process in **BPMN 2.0** (OMG, 2011) as AS-IS and TO-BE (files .bpmn open in demo.bpmn.io and "
        "Camunda Modeler). **AS-IS** (lanes: customer, dispatcher, partner, courier): the order is phoned in and written to "
        "Excel; a parallel gateway splits \"call the partner\" and \"look for a free courier in a WhatsApp group\" (loop "
        "\"courier found?\"); the courier searches for the address (loop \"address found?\" → call the customer); the "
        "customer calls to ask about the order. Bottlenecks: manual entry, phone dispatch, address search, no tracking.")
    r.image(D / "bpmn_as_is.png", 17, "BPMN AS-IS (manual process, bottlenecks as annotations)")
    r.p("**TO-BE** adds a **system lane**: the customer orders with a map pin and address details; the system checks the "
        "required fields (gateway \"address complete?\"); then in parallel it sends the order to the partner and "
        "recommends a courier; the dispatcher approves in one click; the courier works with statuses in the app; the "
        "customer gets tracking and rates the delivery; every step saves a timestamp for KPIs and the forecast. "
        "The address problem is solved **at checkout, not on the street**.")
    r.image(D / "bpmn_to_be.png", 17, "BPMN TO-BE (with the Jetkiz system)")

    # ---------- 4. System design ----------
    r.h1("4. System Design")
    r.table([
        ["Process step", "IS type", "Used?"],
        ["Order entry, payments, statuses with timestamps", "TPS", "Yes – the base of all data"],
        ["Regular reports: orders, late rate, revenue by zone", "MIS", "Yes – dashboard KPIs"],
        ["Courier recommendation, dashboard analysis, demand forecast", "DSS", "Yes – main value; human decides"],
        ["Customer history, verified addresses, ratings, repeat orders", "CRM", "Yes"],
        ["Partners, preparation time, order hand-over", "SCM (light)", "Yes"],
        ["Accounting, payroll, inventory", "ERP", "No – too expensive and complex for a 30-partner service; accounting stays in the current accounting software (e.g. 1C)"],
    ], widths=[7, 2.5, 7.5], caption="Process steps mapped to IS types")
    r.p("The database has **10 tables**: zones, customers, customer_addresses (entrance, floor, apartment, landmark, "
        "lat/lon, is_verified), partners, couriers, courier_shifts, orders, order_items, deliveries (timestamps, "
        "is_late, delay_reason, issue_reported) and reviews. Delivery and review are 1:1 with an order. The full ERD "
        "(same as db/schema.sql) is in Appendix B.")
    r.image(D / "architecture.png", 16, "System architecture (yellow = what the prototype implements)")
    r.p("**Architecture.** Four user groups use a customer app/web, a courier mobile app, a dispatcher panel and a BI "
        "dashboard. They call a backend REST API with roles and authentication; data is in PostgreSQL; the AI module "
        "(scikit-learn) is retrained weekly. We choose a **cloud with a data centre in Kazakhstan** because the Law "
        "\"On Personal Data and Their Protection\" requires personal data of citizens to be stored in Kazakhstan (Article 12), "
        "and the company has no IT staff for its own servers. Integrations: 2GIS maps and geocoding, Kaspi Pay and cards, "
        "SMS/push, WhatsApp Business API. The prototype is a simplified version: one Streamlit app + "
        "SQLite + the forecast module, offline on one laptop.")
    r.p("**Development approach: Agile (Scrum, 1-week sprints) with prototyping.** Requirements are not fully clear and "
        "users (dispatchers, couriers) may resist, so they must try a prototype early and give feedback every week. "
        "Waterfall would fix requirements at the start and show the system only at the end – too risky here.")

    # ---------- 5. Prototype and dashboard ----------
    r.h1("5. Prototype and BI Dashboard")
    r.p("The prototype (Python, Streamlit, SQLite) has a role switch instead of login and **five working features**: "
        "(1) customer order with address check (the order is blocked until entrance/floor/apartment or a landmark is "
        "given); (2) dispatcher panel with the recommended courier and one-click assignment, late and at-risk orders; "
        "(3) courier app with full address, status buttons with timestamps and \"report problem\"; (4) tracking and "
        "rating; (5) manager dashboard and AI shift plan. All actions write to SQLite and the dashboard shows them at once. "
        f"The dataset has {m['table_counts']['orders']:,} orders, {m['table_counts']['deliveries']:,} deliveries and "
        f"{m['table_counts']['reviews']:,} reviews. We wrote **10 SQL queries** for business questions (Appendix A); "
        "19 automated tests check the logic and every page.")
    r.table([
        ["KPI", "Formula", "Value"],
        ["Avg delivery time", "AVG(delivered − created), delivered orders", f"{k['avg_delivery_min']:.1f} min"],
        ["On-time delivery rate", "delivered ≤ 45 min ÷ delivered", pct(k["on_time_rate"])],
        ["Delayed by address issues", "late with reason address_issue ÷ delivered", pct(k["address_delay_share"])],
        ["Repeat-customer rate", "customers with ≥ 2 delivered orders ÷ customers with ≥ 1", pct(k["repeat_customer_rate"])],
        ["Courier utilization", "delivered orders ÷ courier shift hours", f"{k['courier_utilization']:.2f} orders/h"],
        ["Revenue (by channel / zone)", "SUM(basket + delivery fee), delivered", kzt(k["revenue_kzt"])],
        ["Average rating / Cancellation rate", "AVG(rating) / cancelled ÷ (delivered + cancelled)",
         f"{k['avg_rating']:.2f} / {pct(k['cancellation_rate'])}"],
    ], widths=[4.5, 8.5, 4], caption="Dashboard KPIs, 1 Sep – 30 Nov 2026 (same values as the dashboard; screenshot in Appendix C)")
    r.p(f"Key query results: courier shortage ({late_reasons['courier_shortage']['pct_of_late']}%) and address problems "
        f"({late_reasons['address_issue']['pct_of_late']}%) cause most late orders; two partners have more than 60% late "
        "orders; work per courier ranges from 60 to 640 orders in 3 months.")
    r.p("**Decision 1 – how many couriers to put on shift per zone and hour:** operational, structured (daily, clear rule: "
        "forecast ÷ 3 orders per courier-hour). **Decision 2 – in which zones to make the map pin and address details "
        "mandatory first and with which partners to review terms:** managerial, semi-structured (data shows where, but "
        "cost, customer habits and partner relations need judgement).")

    # ---------- 6. AI ----------
    r.h1("6. AI Component: Demand Forecast for Courier Shifts")
    r.p(f"**Data:** all orders per date × hour (09–22) × zone, {m['forecast']['train_rows'] + m['forecast']['test_rows']:,} rows. "
        "**Method:** GradientBoostingRegressor (scikit-learn; Pedregosa et al., 2011) with hour, weekday, weekend, week "
        "number and zone, compared with a **seasonal naive baseline** (average of the same hour, weekday and zone in the "
        "last 4 weeks; Hyndman & Athanasopoulos, 2021). **Validation:** time-based split, test = "
        f"{m['forecast']['test_period'][0]} – {m['forecast']['test_period'][1]}. The forecast becomes a plan: couriers per "
        "zone-hour = ⌈forecast × 1.2 ÷ 3⌉; the dispatcher edits and approves it (notebook ai/demand_forecasting.ipynb and "
        "the app page \"Forecast & shift plan\").")
    r.table([
        ["Method", "MAE zone-hour", "MAE city-hour", "MAPE city-hour (all / peak)", "Under-staffed zone-hours"],
        ["Baseline", f"{base['MAE zone-hour (orders)']:.2f}", f"{base['MAE city-hour (orders)']:.2f}",
         f"{base['MAPE city-hour, all hours (%)']:.1f}% / {base['MAPE city-hour, peak hours (%)']:.1f}%",
         f"{base['Under-staffed zone-hours (%)']:.1f}%"],
        ["Gradient Boosting", f"**{gbr['MAE zone-hour (orders)']:.2f}**", f"**{gbr['MAE city-hour (orders)']:.2f}**",
         f"{gbr['MAPE city-hour, all hours (%)']:.1f}% / **{gbr['MAPE city-hour, peak hours (%)']:.1f}%**",
         f"**{gbr['Under-staffed zone-hours (%)']:.1f}%**"],
    ], widths=[3.5, 2.8, 2.8, 4.4, 3.5], caption="Forecast quality on the test period")
    r.image(FIG / "forecast_test_week.png", 15, "Actual vs forecast, last test week (city total per hour)")
    imp = 100 * (1 - gbr["MAE zone-hour (orders)"] / base["MAE zone-hour (orders)"])
    r.p(f"The model is about **{imp:.0f}% better than the baseline** on MAE and gives fewer under-staffed hours. The gain is "
        "modest: zone-hour demand is small and random, and MAPE is high in quiet hours (1 order = 25–100%). "
        "**Benefits:** more couriers at peaks, less idle time, fairer shifts. **Costs:** low (open source, same server). "
        "**Limitations:** synthetic data, no weather/holidays/events, new zones without history, the 3-orders rule is from "
        "one courier's experience. **Risks:** under-forecast → late orders; unfair shifts; blind trust. "
        "**Human in the loop:** the dispatcher sees forecast and baseline, sets a buffer, edits cells and approves; the "
        "plan is saved with the approver's name; the manager checks errors weekly.")

    # ---------- 7. Implementation and change ----------
    r.h1("7. Implementation Plan and Change Management")
    one = dict(bc["one_time"])
    r.table([
        ["Phase (weeks)", "What", "Roles"],
        ["1. Analysis and design (1–3)", "Workshops with dispatchers and couriers, final requirements, UX", "BA/PM, designer"],
        ["2. MVP build (4–11)", "Ordering + address check, dispatcher panel, courier app, 2GIS, payments", "2 developers, BA"],
        ["3. Dashboard + AI (10–13)", "KPIs, forecast and shift-plan page", "Developer, BI/AI"],
        ["4. Pilot (14–17)", "Almaly + Nauryzbay, 4 weeks, training", "PM, dispatchers, couriers"],
        ["5. Roll-out (18–20)", "All 8 zones, partners onboarding, support", "Whole team"],
    ], widths=[4.5, 8.5, 4], caption="Implementation plan (~5 months)")
    r.p(f"**Budget (estimates):** one-time {kzt(bc['one_time_total'])} (development {kzt(one['Development: 2 developers x 4.5 months'])}, "
        f"BA/PM {kzt(one['Business analyst / project manager (half time)'])}, UX {kzt(one['UX design (customer and courier apps)'])}, "
        f"training {kzt(one['Training of dispatchers and couriers'])}, 10% reserve); running {kzt(bc['yearly_cost'])} per year "
        "(KZ cloud hosting, 2GIS API, SMS/WhatsApp, support).")
    r.p("**Top-3 risks:** (1) couriers and dispatchers resist → involve them in design, simple app, pilot, courier champions; "
        "(2) poor address data → mandatory fields and map pin, couriers correct addresses, start in the worst zones; "
        "(3) integration failures → fallbacks (manual address, cash/card on delivery, in-app status), monitoring, sandbox tests.")
    r.table([
        ["Stakeholder", "Interest", "Likely resistance", "Action"],
        ["Owner", "Fewer late orders, data", "Cost, long project", "Business case, pilot criteria, sprint demos"],
        ["Dispatchers", "Fewer calls", "\"WhatsApp is faster\", loss of control", "Co-design; system recommends, human decides"],
        ["Couriers", "More orders, fair work", "Fear of tracking, low digital skills", "Simple app, clear fair rules, champions, video"],
        ["Partners", "Clear orders", "Extra clicks, prep-time data", "One confirm button, monthly report"],
        ["Customers", "Fast delivery", "More address fields", "Saved verified address, map pin"],
    ], widths=[2.6, 3.6, 4.8, 6], size=8, caption="Stakeholders and change actions (Kotter's 8 steps, light)")
    r.p("**Training:** dispatchers 2 × 2 h; couriers 30 min + 3-min video in Kazakh and Russian; partners a one-page guide. "
        "**Communication:** kick-off, WhatsApp news channel, weekly KPI message. **Pilot:** Almaly + Nauryzbay for 4 weeks; "
        f"success = on-time ≥ 80% (now {pct(k['on_time_rate'])}), address delays ≤ 3.5% (now {pct(k['address_delay_share'])}), "
        "assignment ≤ 2 min, ≥ 80% couriers use the app; then roll out to all zones.")

    # ---------- 8. Business case ----------
    r.h1("8. Business Case and Recommendation")
    rows = [["Expected benefit per year (estimate)", "KZT"]]
    rows += [[name, kzt(v)] for name, v, _ in sorted(bc["benefits"], key=lambda x: -x[1])]
    rows += [["**Total benefits**", f"**{kzt(bc['yearly_benefit'])}**"],
             ["Costs: one-time / per year", f"{kzt(bc['one_time_total'])} / {kzt(bc['yearly_cost'])}"],
             ["**Net benefit per year**", f"**{kzt(bc['net_yearly'])}**"],
             ["**Payback / 3-year ROI**", f"**≈ {bc['payback_months']:.0f} months / {100 * bc['roi_3y']:.0f}%**"]]
    r.table(rows, widths=[12, 5], caption="Business case (all values are estimates)")
    r.p("Even with half of the benefits, the project pays back in under 3 years. **Recommendation: go ahead with a "
        "4-week pilot in Almaly and Nauryzbay.** The system attacks the two biggest causes of late orders (courier "
        "shortage and address problems), supports the strategy of speed and reliability, and keeps people in control of "
        "every decision.")

    # ---------- references ----------
    r.h1("References")
    for line in (ROOT / "docs" / "references.md").read_text(encoding="utf-8").splitlines():
        mm = re.match(r"\d+\. (.*)", line)
        if mm:
            par = r.p(mm.group(1).replace("*", "").replace("`", ""), size=9.5)
            par.paragraph_format.left_indent = Cm(0.8)
            par.paragraph_format.first_line_indent = Cm(-0.8)
            par.paragraph_format.space_after = Pt(2)

    # ---------- appendix ----------
    r.page_break()
    r.h1("Appendix A. SQL queries")
    sql = (ROOT / "db" / "queries.sql").read_text(encoding="utf-8")
    for block in re.split(r"\n(?=-- Q\d+:)", sql)[1:]:
        title = re.match(r"-- (Q\d+: .*)", block).group(1)
        question = re.search(r"-- Business question: (.*)", block).group(1)
        r.h2(title)
        r.p(f"Business question: {question}", size=9, italic=True)
        body = "\n".join(l for l in block.splitlines() if not l.startswith("--")).strip()
        par = r.doc.add_paragraph()
        run = par.add_run(body)
        run.font.name = "Consolas"
        run.font.size = Pt(7.5)
        par.paragraph_format.space_after = Pt(4)
    r.h1("Appendix B. Entity-Relationship Diagram")
    r.image(D / "erd.png", 15.5, "ERD – 10 tables (same as db/schema.sql)")
    r.h1("Appendix C. Prototype screenshots")
    for name, cap in [("10_dashboard", "BI dashboard (Manager role)"),
                      ("02_order_address_check", "Order blocked: address details missing"),
                      ("05_dispatcher", "Dispatcher panel with recommended courier"),
                      ("07_courier_picked_up", "Courier app with status buttons"),
                      ("08_track_delivered", "Customer tracking"),
                      ("11_forecast", "Forecast and editable shift plan")]:
        if (S / f"{name}.png").exists():
            r.image(S / f"{name}.png", 12, cap)
    r.h1("Appendix D. Contribution statement")
    rows = [["Member", "Role and tasks", "Main files"]]
    for line in (ROOT / "docs" / "contribution_statement.md").read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 5 and cells[0] not in ("Member", "---") and not cells[0].startswith("-"):
            rows.append([cells[0], f"{cells[1]}. {cells[2]}", cells[3].replace("`", "")])
    r.table(rows, widths=[3.5, 8, 5.5], size=8)
    r.p("Repository and version history: https://github.com/Galymzhomart/jetkiz-fbis-project", size=10, italic=True)

    r.doc.save(OUT)
    print("Saved", OUT)


if __name__ == "__main__":
    m = metrics_mod.collect()
    (ROOT / "report" / "metrics.json").write_text(json.dumps(m, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    make_figures(m)
    build(m)
