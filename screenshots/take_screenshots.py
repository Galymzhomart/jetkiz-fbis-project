"""Walk through the live demo in a real browser and save screenshots.

1) Start the app:   streamlit run app/Home.py --server.headless true
2) Run:             python screenshots/take_screenshots.py
Uses Playwright with the installed Google Chrome (channel="chrome"), no browser download needed.
The script also works as an end-to-end test of the demo scenario.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from playwright.sync_api import Page, sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8501"
OUT = Path(__file__).resolve().parent


def idle(page: Page, ms: int = 1500) -> None:
    page.wait_for_timeout(400)
    try:
        page.wait_for_selector('[data-testid="stStatusWidget"]', state="detached", timeout=60000)
    except Exception:
        pass
    page.wait_for_timeout(ms)


def shot(page: Page, name: str, height: int = 1000) -> None:
    page.set_viewport_size({"width": 1440, "height": height})
    idle(page, 1200)
    page.screenshot(path=str(OUT / f"{name}.png"))
    print("saved", name)


def role(page: Page, name: str) -> None:
    page.locator('[data-testid="stSidebar"] label').filter(has_text=re.compile(f"^{name}$")).click()
    idle(page)


def nav(page: Page, title: str) -> None:
    page.locator('[data-testid="stSidebarNav"] a').filter(has_text=title).first.click()
    idle(page)


def fill(page: Page, label: str, value: str) -> None:
    box = page.get_by_label(label, exact=True)
    box.fill(value)
    box.press("Tab")
    idle(page, 600)


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 1000})
        page.goto(URL)
        idle(page, 3000)
        shot(page, "01_home")

        # --- Customer creates an order; the system blocks an incomplete address ---
        nav(page, "Create order")
        qty = page.locator('input[type="number"]').first
        qty.fill("2")
        qty.press("Enter")
        idle(page, 600)
        fill(page, "Street / microdistrict *", "Abay ave")
        fill(page, "Building / house No. *", "52")
        page.get_by_role("button", name="Place order").click()
        idle(page)
        page.get_by_text("The order was not sent").scroll_into_view_if_needed()
        shot(page, "02_order_address_check")
        fill(page, "Entrance (подъезд) *", "3")
        fill(page, "Floor *", "7")
        fill(page, "Apartment *", "45")
        page.get_by_role("button", name="Place order").click()
        idle(page)
        msg = page.get_by_text(re.compile(r"Order #\d+ is created")).inner_text()
        order_id = re.search(r"#(\d+)", msg).group(1)
        page.get_by_text(re.compile(r"Order #\d+ is created")).scroll_into_view_if_needed()
        shot(page, "03_order_created")
        nav(page, "Track order")
        shot(page, "04_track_new")

        # --- Dispatcher assigns the recommended courier ---
        role(page, "Dispatcher")
        nav(page, "Dispatcher panel")
        shot(page, "05_dispatcher", 1300)
        exp = page.locator('[data-testid="stExpander"]').filter(has_text=f"#{order_id} ")
        exp.get_by_role("button", name="Assign recommended").click()
        idle(page)

        # --- Courier updates statuses ---
        role(page, "Courier")
        nav(page, "Courier app")
        shot(page, "06_courier_app", 1100)
        for label in ["Accept order", "Picked up from partner"]:
            page.get_by_role("button", name=re.compile(label)).first.click()
            idle(page)
        shot(page, "07_courier_picked_up", 1100)
        page.get_by_role("button", name=re.compile("Delivered")).first.click()
        idle(page)

        # --- Customer tracks and rates ---
        role(page, "Customer")
        nav(page, "Track order")
        shot(page, "08_track_delivered")
        nav(page, "Rate delivery")
        page.get_by_label("Short review (optional)").fill("Fast delivery, courier found the entrance easily!")
        page.get_by_label("Short review (optional)").press("Tab")
        idle(page, 600)
        page.get_by_role("button", name="Send review").click()
        idle(page)
        shot(page, "09_feedback")

        # --- Manager dashboard and forecast ---
        role(page, "Manager")
        nav(page, "BI dashboard")
        idle(page, 4000)
        shot(page, "10_dashboard", 2300)
        nav(page, "Forecast & shift plan")
        idle(page, 8000)
        shot(page, "11_forecast", 1700)
        page.get_by_role("button", name=re.compile("Approve shift plan")).click()
        idle(page)
        page.get_by_text(re.compile("approved by")).first.scroll_into_view_if_needed()
        shot(page, "12_plan_approved")
        browser.close()
        print("Demo order:", order_id)


if __name__ == "__main__":
    main()
