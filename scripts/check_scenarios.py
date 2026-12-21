"""Exercise a disposable Compose workspace using the default development key."""

import json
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
        page.get_by_role("button", name="Save", exact=True).click()
        expect(page.get_by_role("alert")).to_contain_text("name")
        page.get_by_label("Scenario name").fill(name)
        page.get_by_label("Agent name").fill("Orders")
        page.get_by_label("Action", exact=True).fill("Check ownership")
        page.get_by_label("Observation").fill("pass")
        page.get_by_label("Expected verdict").select_option("pass")
        page.get_by_role("button", name="Add row").click()
        page.get_by_label("Select row 2").check()
        page.keyboard.press("Delete")
        expect(page.get_by_text("Remove row")).to_have_count(1)
        page.keyboard.press("Control+z")
        expect(page.get_by_text("Remove row")).to_have_count(2)
        page.get_by_role("button", name="Redo").click()
        expect(page.get_by_text("Remove row")).to_have_count(1)
        page.keyboard.press("Control+s")
        expect(page.locator("output")).to_contain_text("Saved")
        saved = next(s for s in sdk.list_scenarios() if s["name"] == name)
        assert sdk.run_scenario(saved["id"])["verdict"] == "pass"
        page.get_by_role("button", name="Run", exact=True).first.click()
        expect(page.locator("output")).to_contain_text("Expectations matched")
        page.get_by_role("checkbox", name=name).check()
        with page.expect_download() as download:
            page.get_by_text("Export selected as JSON").click()
        records = json.loads(download.value.path().read_text(encoding="utf8"))
        assert records == [saved]
        records.append({**saved, "name": name + " copy"})
        records.append({"name": ""})
        page.locator("input[type=file]").set_input_files(
            {
                "name": "cases.json",
                "mimeType": "application/json",
                "buffer": json.dumps(records).encode(),
            }
        )
        expect(page.locator("output")).to_contain_text("Imported 1")
        expect(page.get_by_role("alert")).to_contain_text("Item 3")
        page.get_by_role("checkbox", name=name + " copy").check()
        page.get_by_role("button", name="Batch Run").click()
        expect(page.locator("tbody tr")).to_have_count(2)
        page.once("dialog", lambda dialog: dialog.accept())
        page.get_by_role("button", name="Delete", exact=True).click()
        expect(page.locator("output")).to_contain_text("deleted")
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
