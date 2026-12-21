"""Exercise a disposable Compose workspace using the default development key."""

import os
from pathlib import Path
from uuid import uuid4

from agentprobe_sdk import AgentProbeClient
from playwright.sync_api import expect, sync_playwright


def main():
    sdk = AgentProbeClient()
    name = "UI " + uuid4().hex
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=os.getenv("BROWSER_CHANNEL", "chrome"))
        page = browser.new_page()
        page.set_default_timeout(15000)
        page.goto("http://127.0.0.1:5173/scenarios")
        page.get_by_label("Scenario name").fill(name)
        page.get_by_label("Agent name").fill("Orders")
        page.get_by_label("Action", exact=True).fill("Check ownership")
        page.get_by_label("Observation").fill("pass")
        page.get_by_label("Expected verdict").select_option("pass")
        page.get_by_role("button", name="Add row").click()
        page.get_by_text("Remove row").last.click()
        page.get_by_text("Save scenario").click()
        expect(page.locator("output")).to_contain_text("Saved")
        saved = next(s for s in sdk.list_scenarios() if s["name"] == name)
        assert sdk.run_scenario(saved["id"])["verdict"] == "pass"
        page.get_by_role("link", name="Import trace").click()
        page.locator("input[type=file]").set_input_files(
            Path("data/demos/order_cancel.json")
        )
        page.get_by_role("button", name="Validate").click()
        page.get_by_role("button", name="Create Scenario from Trace").click()
        expect(page.get_by_role("textbox", name="Action")).to_have_count(3)
        page.get_by_text("Save scenario").click()
        expect(page.locator("output")).to_contain_text("Saved")
        trace = sdk.get_trace("order-cancel")
        del trace["result"]
        trace["id"] = uuid4().hex
        trace["steps"][0]["action"] = "Changed"
        sdk.upload_trace(trace)
        page.goto("http://127.0.0.1:5173/diff")
        page.get_by_label("Baseline").select_option("order-cancel")
        for candidate, status in [("order-cancel", "pass"), (trace["id"], "fail")]:
            page.get_by_label("Candidate").select_option(candidate)
            page.get_by_role("button", name="Compare").click()
            expect(page.locator("output")).to_have_text(status)
        expect(page.locator("table")).to_be_visible()
        page.get_by_role("button", name="Create scenario from diff").click()
        expect(page.get_by_role("textbox", name="Action")).to_have_value("Changed")
        browser.close()


if __name__ == "__main__":
    main()
