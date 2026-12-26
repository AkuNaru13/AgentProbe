"""Exercise local synthetic demos in Edge with both dev servers running."""

import os
from uuid import uuid4

from playwright.sync_api import expect, sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="msedge")
    page = browser.new_page()
    page.goto("http://127.0.0.1:5173/signup")
    page.get_by_label("Email", exact=True).fill(f"{uuid4().hex}@example.com")
    page.get_by_label("Password", exact=True).fill(uuid4().hex)
    if key := os.getenv("API_TOKEN"):
        page.locator("summary").click()
        page.get_by_label("API key", exact=True).fill(key)
    page.get_by_role("button", name="Sign up", exact=True).click()
    expect(page.get_by_text("Trace dashboard")).to_be_visible()
    for key, status in [
        ("order-cancel", "pass"),
        ("wrong-owner", "fail"),
        ("missing-owner", "unknown"),
    ]:
        page.get_by_label("Demo scenario").select_option(key)
        page.get_by_text("Run demo").click()
        expect(page.locator("section.panel .badge").first).to_have_text(status)
    page.get_by_text("Replay", exact=True).click()
    expect(page.get_by_text("Recorded replay", exact=False)).to_be_visible()
    for fmt in ["json", "csv"]:
        with page.expect_download() as dl:
            page.get_by_text("↓ " + fmt, exact=True).click()
        assert dl.value.path().stat().st_size > 0
    page.set_viewport_size({"width": 360, "height": 740})
    assert page.evaluate("document.body.scrollWidth <= window.innerWidth")
    browser.close()
