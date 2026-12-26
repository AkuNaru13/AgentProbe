"""Exercise a disposable Compose workspace using the default development key."""

import json
import os
from pathlib import Path
from uuid import uuid4

from playwright.sync_api import expect, sync_playwright
from qa_browser import launch_browser
from tracevouch_sdk import TraceVouchClient


def main():
    key = os.getenv("API_TOKEN", "dev-secret-token")
    sdk = TraceVouchClient(api_key=key)
    email = uuid4().hex + "@example.com"
    password = uuid4().hex
    name = "UI " + uuid4().hex
    with sync_playwright() as pw:
        browser = launch_browser(pw)
        page = browser.new_page()
        page.set_default_timeout(15000)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        base = "http://localhost:5173"
        page.goto(base + "/scenarios")
        expect(page).to_have_url(base + "/login", timeout=30_000)
        page.get_by_role("link", name="Sign up").click()
        for action in ("Sign up", "Log in"):
            page.get_by_label("Email", exact=True).fill(email)
            page.get_by_label("Password", exact=True).fill(password)
            page.locator("summary").click()
            page.get_by_label("API key", exact=True).fill(key)
            page.get_by_role("button", name=action, exact=True).click()
            expect(page.get_by_text("Trace dashboard")).to_be_visible()
            if action == "Sign up":
                page.get_by_role("button", name="Log out").click()
                expect(page).to_have_url(base + "/login", timeout=30_000)
        sdk.login(email, password)
        assert sdk.get_me()["email"] == email
        assert sdk.list_my_traces()["items"] == []
        page.get_by_role("link", name="Scenarios").click()
        page.get_by_role("button", name="Save", exact=True).click()
        expect(page.get_by_role("alert")).to_contain_text("name")
        page.get_by_label("Scenario name").fill(name)
        page.get_by_label("Agent name").fill("Orders")
        page.get_by_label("Action", exact=True).fill("Check ownership")
        page.get_by_label("Observation").fill("pass")
        page.get_by_label("Expected verdict").select_option("pass")
        page.get_by_role("button", name="Add row").click()
        handles = page.get_by_text("Drag step")
        # Keep both handles away from Chrome's drag auto-scroll zones.
        handles.evaluate_all("""([first, last]) => {
            const middle = (first.getBoundingClientRect().top +
                            last.getBoundingClientRect().bottom) / 2;
            window.scrollBy({top: middle - innerHeight / 2, behavior: "instant"});
        }""")
        expect(handles.first).to_be_in_viewport(ratio=1)
        expect(handles.last).to_be_in_viewport(ratio=1)
        handles.first.hover()
        page.mouse.down()
        box = handles.last.bounding_box()
        page.mouse.move(box["x"] + 10, box["y"] + 10, steps=18)
        page.mouse.move(box["x"] + 18, box["y"] + 10)
        page.mouse.up()
        expect(page.get_by_label("Action", exact=True).last).to_have_value(
            "Check ownership"
        )
        page.get_by_label("Move step 2 up").click()
        expect(page.get_by_text("2 words", exact=True)).to_be_visible()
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
        assert saved in sdk.list_my_scenarios()["items"]
        assert sdk.run_scenario(saved["id"])["verdict"] == "pass"
        page.get_by_role("button", name="Run scenario", exact=True).first.click()
        expect(page.locator("output")).to_contain_text("Expectations matched")
        expect(page.get_by_text("Scenario complete · pass")).to_be_visible()
        page.get_by_text("Duplicate scenario").click()
        expect(page.get_by_label("Scenario name")).to_have_value(name + " - copy")
        page.keyboard.press("Control+z")
        page.get_by_role("checkbox", name=name).check()
        with page.expect_download() as download:
            page.get_by_role("button", name="Export selected as JSON").click()
        records = json.loads(download.value.path().read_text(encoding="utf8"))
        assert records == [saved]
        records.append({**saved, "name": name + " copy"})
        records.append({"name": ""})
        page.get_by_label("Scenario JSON file", exact=True).set_input_files(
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
        before = sdk.list_traces()
        assert sdk.import_trace_csv(",Orders,check,ok,pass")["valid"] == 1
        page.get_by_role("button", name="CSV", exact=True).click()
        upload = page.get_by_label("Trace CSV", exact=True)
        valid_csv = b",Orders,check,ok,fail"
        for content in [valid_csv + b"\n2,Orders,check,ok,invalid", valid_csv]:
            upload.set_input_files(
                {"name": "steps.csv", "mimeType": "text/csv", "buffer": content}
            )
            validate = page.get_by_role("button", name="Validate", exact=True)
            expect(validate).to_be_enabled(timeout=5000)
            validate.click()
            expect(page.locator("table tbody tr")).to_have_count(1)
            if content != valid_csv:
                expect(page.get_by_role("alert")).to_contain_text("Row 2")
                expect(page.get_by_text("Create Scenario from Trace")).to_have_count(0)
                page.get_by_text("Discard preview").click()
        expect(page.get_by_text("Validated · Not saved")).to_be_visible()
        saved_cases = sdk.list_scenarios()
        page.get_by_text("Create Scenario from Trace").click()
        expect(page.get_by_label("Expected verdict")).to_have_value("fail")
        assert sdk.list_traces() == before and sdk.list_scenarios() == saved_cases
        page.once("dialog", lambda dialog: dialog.accept())
        page.get_by_role("link", name="Import trace").click()
        upload = page.get_by_label("Trace JSON", exact=True)
        expect(upload).to_be_visible()
        validate = page.get_by_role("button", name="Validate", exact=True)
        expect(validate).to_be_disabled()
        upload.set_input_files(Path("data/demos/order_cancel.json"))
        expect(validate).to_be_enabled(timeout=5000)
        validate.click()
        expect(page.get_by_text("Validated · Not saved")).to_be_visible()
        assert sdk.list_traces() == before
        assert sdk.validate_trace(
            json.loads(Path("data/demos/order_cancel.json").read_text())
        )["valid"]
        page.get_by_role("checkbox").uncheck()
        page.get_by_role("button", name="Save trace").click()
        expect(page.locator("output")).to_have_text("Saved")
        expect(page.get_by_text("Trace imported", exact=True)).to_be_visible()
        page.get_by_role("button", name="Create Scenario from Trace").click()
        expect(page.get_by_role("textbox", name="Action")).to_have_count(3)
        page.get_by_text("Save scenario").click()
        expect(page.locator("output")).to_contain_text("Saved")
        trace = sdk.get_trace("order-cancel")
        del trace["result"]
        trace["id"] = uuid4().hex
        trace["steps"][0]["action"] = "Changed"
        sdk.upload_trace(trace)
        page.goto(base + "/diff")
        page.get_by_label("Baseline").select_option("order-cancel")
        for candidate, status in [("order-cancel", "pass"), (trace["id"], "fail")]:
            page.get_by_label("Candidate").select_option(candidate)
            page.get_by_role("button", name="Compare").click()
            expect(page.locator("output")).to_have_text(status)
        expect(page.locator("table")).to_be_visible()
        page.get_by_role("button", name="Create scenario from diff").click()
        expect(page.get_by_role("textbox", name="Action")).to_have_value("Changed")
        page.once("dialog", lambda dialog: dialog.accept())
        page.get_by_role("link", name="Dashboard").click()
        expect(
            page.locator("article button").filter(has_text="Timeline").first
        ).to_be_visible()
        page.get_by_label("Search traces").fill("no matching synthetic trace")
        expect(page.get_by_label("Trace cards").locator("article")).to_have_count(0)
        page.get_by_label("Search traces").fill("  ORDER-CANCEL  ")
        expect(page.get_by_label("Trace cards").locator("article")).to_have_count(1)
        page.get_by_label("Search traces").fill("")
        page.get_by_label("Trace totals").get_by_role("button", name="Unknown").click()
        expect(page.get_by_label("Trace cards").locator("article")).to_have_count(2)
        page.locator("article button").filter(has_text="View").first.click()
        expect(page.get_by_text("Execution timeline")).to_be_visible()
        page.get_by_text("Back to dashboard").click()
        page.screenshot(path="build/dashboard.png")
        sdk.run_assertion(
            trace["id"],
            [
                {"path": "steps.0.action", "op": "eq", "value": "Changed"},
                {"path": "steps.1.action", "op": "eq", "value": "Mismatch"},
            ],
        )
        page.locator("article button").filter(has_text="Timeline").first.click()
        expect(page).to_have_url(base + "/timeline/" + trace["id"])
        verdicts = page.get_by_role("list", name="Step verdicts")
        expect(verdicts.locator(".badge")).to_have_text(["pass", "fail", "unknown"])
        slider = page.get_by_label("Step timeline")
        expect(slider).to_have_value("2")
        detail = page.get_by_role("region", name="Selected step")
        expect(detail).to_contain_text("Mismatch")
        slider.press("ArrowRight")
        expect(slider).to_have_value("3")
        verdicts.get_by_role("button").first.click()
        expect(slider).to_have_value("1")
        with page.expect_download() as png:
            page.get_by_text("Export PNG").click()
        assert png.value.path().read_bytes().startswith(b"\x89PNG")
        for width in (768, 360):
            page.set_viewport_size({"width": width, "height": 820})
            expect(detail).to_be_visible()
            expect(page.locator("canvas")).to_have_count(0)

            slider = page.get_by_label("Step timeline")
            slider.press("Home")
            detail.dispatch_event(
                "touchstart",
                {"touches": [{"identifier": 1, "clientX": 240, "clientY": 50}]},
            )
            detail.dispatch_event(
                "touchend",
                {"changedTouches": [{"identifier": 1, "clientX": 40, "clientY": 50}]},
            )
            expect(slider).to_have_value("2")
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.get_by_role("button", name="Back to dashboard").click()
        expect(page.get_by_text("Trace dashboard")).to_be_visible()
        long_trace = {
            **trace,
            "id": uuid4().hex,
            "steps": [{**trace["steps"][0], "id": str(i)} for i in range(11)],
        }
        sdk.upload_trace(long_trace)
        page.emulate_media(reduced_motion="reduce")
        page.set_viewport_size({"width": 1280, "height": 850})
        page.goto(base + "/timeline/" + long_trace["id"])
        expect(verdicts.locator("li")).to_have_count(10)
        expect(page.locator(".step-face")).to_have_css("animation-name", "none")
        page.get_by_role("button", name="Next steps").click()
        expect(verdicts.locator("li")).to_have_count(1)
        page.keyboard.press("Escape")
        expect(page.get_by_text("Trace dashboard")).to_be_visible()
        literal = "<script>alert(1)</script>"
        trace["id"] = uuid4().hex
        trace["steps"][0]["action"] = literal
        trace["steps"][1]["action"] = "cancel_order"
        sdk.upload_trace(trace)
        dialogs = []
        page.on(
            "dialog", lambda dialog: (dialogs.append(dialog.type), dialog.dismiss())
        )
        page.goto(base + "/trace/" + trace["id"])
        expect(page.get_by_text(literal, exact=True)).to_be_visible()
        expect(page.get_by_text("Cancel order", exact=True).first).to_be_visible()
        assert sdk.get_trace(trace["id"])["steps"][1]["action"] == "cancel_order"
        assert not dialogs and not page.locator("main script").count()
        page.get_by_role("button", name="Log out").click()
        expect(page).to_have_url(base + "/login", timeout=30_000)
        sdk.logout()
        assert not errors, errors
        # Synthetic page with the live API policy. No third-party scripts.
        health = "http://127.0.0.1:8000/health"
        policy = page.request.get(health).headers["content-security-policy"]
        page.route(
            health,
            lambda route: route.fulfill(
                headers={"Content-Security-Policy": policy},
                content_type="text/html",
                body="<script>window.executed = true</script>",
            ),
        )
        with page.expect_response("**/csp-report") as reported:
            page.goto(health)
        assert reported.value.status == 204
        assert page.evaluate("window.executed === undefined")
        browser.close()


if __name__ == "__main__":
    main()
