"""Exercise a disposable Compose workspace using the default development key."""

import json
import os
from pathlib import Path
from uuid import uuid4

from agentprobe_sdk import AgentProbeClient
from playwright.sync_api import expect, sync_playwright


def main():
    key = os.getenv("API_TOKEN", "dev-secret-token")
    sdk = AgentProbeClient(api_key=key)
    email = uuid4().hex + "@example.com"
    password = uuid4().hex
    name = "UI " + uuid4().hex
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=os.getenv("BROWSER_CHANNEL", "chrome"))
        page = browser.new_page()
        page.set_default_timeout(15000)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        base = "http://localhost:5173"
        page.goto(base + "/scenarios")
        expect(page).to_have_url(base + "/login")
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
                expect(page).to_have_url(base + "/login")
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
        before = sdk.list_traces()
        assert sdk.import_trace_csv(",Orders,check,ok,pass")["valid"] == 1
        page.get_by_role("button", name="CSV", exact=True).click()
        upload = page.locator("input[type=file]")
        valid_csv = b",Orders,check,ok,fail"
        for content in [valid_csv + b"\n2,Orders,check,ok,invalid", valid_csv]:
            upload.set_input_files(
                {"name": "steps.csv", "mimeType": "text/csv", "buffer": content}
            )
            page.get_by_role("button", name="Validate", exact=True).click()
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
        page.locator("input[type=file]").set_input_files(
            Path("data/demos/order_cancel.json")
        )
        page.get_by_role("button", name="Validate").click()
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
            page.locator("article button").filter(has_text="3-D").first
        ).to_be_visible()
        page.get_by_label("Search traces").fill("no matching synthetic trace")
        expect(page.get_by_label("Trace cards").locator("article")).to_have_count(0)
        page.get_by_label("Search traces").fill("")
        page.get_by_label("Filter verdict").select_option("unknown")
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
        page.locator("article button").filter(has_text="3-D").first.click()
        expect(page).to_have_url(base + "/trace3d/" + trace["id"])
        verdicts = page.get_by_role("list", name="Step verdicts")
        expect(verdicts.locator(".badge")).to_have_text(["pass", "fail", "unknown"])
        expect(
            page.locator("canvas,svg[aria-label='Step verdict preview']")
        ).to_be_visible()
        print("Desktop canvas count", page.locator("canvas").count())
        if page.locator("canvas").count():
            page.get_by_role("button", name="Pause rotation").click()
            slider = page.get_by_label("Step timeline")
            slider.press("ArrowRight")
            expect(slider).to_have_value("2")
            with page.expect_download() as png:
                page.get_by_text("Export PNG").click()
            assert png.value.path().read_bytes().startswith(b"\x89PNG")
            page.get_by_role("button", name="Zoom in").click()
            page.get_by_role("button", name="Reset camera").click()
            for width, height in [(1280, 500), (769, 400)]:
                page.set_viewport_size({"width": width, "height": 830})
                expect(page.locator("canvas")).to_have_css("height", f"{height}px")
                expect(page.locator("canvas")).to_have_attribute("height", str(height))
            page.set_viewport_size({"width": 1280, "height": 900})
        page.screenshot(path="build/trajectory.png")
        for width in (768, 360):
            page.set_viewport_size({"width": width, "height": 820})
            expect(page.get_by_role("img", name="Step verdict preview")).to_be_visible()
            expect(page.locator("canvas")).to_have_count(0)
            svg = page.get_by_role("img", name="Step verdict preview")
            slider = page.get_by_label("Step timeline")
            slider.press("Home")
            svg.dispatch_event(
                "touchstart",
                {"touches": [{"identifier": 1, "clientX": 240, "clientY": 50}]},
            )
            svg.dispatch_event(
                "touchend",
                {"changedTouches": [{"identifier": 1, "clientX": 40, "clientY": 50}]},
            )
            expect(slider).to_have_value("2")
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.get_by_role("button", name="Close 3-D viewer").click()
        expect(page.get_by_text("Trace dashboard")).to_be_visible()
        long_trace = {
            **trace,
            "id": uuid4().hex,
            "steps": [{**trace["steps"][0], "id": str(i)} for i in range(11)],
        }
        sdk.upload_trace(long_trace)
        page.emulate_media(reduced_motion="reduce")
        page.set_viewport_size({"width": 1280, "height": 850})
        page.goto(base + "/trace3d/" + long_trace["id"])
        expect(verdicts.locator("li")).to_have_count(10)
        expect(
            page.locator("canvas,svg[aria-label='Step verdict preview']")
        ).to_be_visible()
        expect(page.get_by_role("button", name="Pause rotation")).to_have_count(0)
        if page.locator("canvas").count():
            page.wait_for_selector("canvas[data-triangles]")
            triangles = int(page.locator("canvas").get_attribute("data-triangles"))
            assert 0 < triangles < 1000
            print("Ten-step scene triangles", triangles)
        page.get_by_role("button", name="Next steps").click()
        expect(verdicts.locator("li")).to_have_count(1)
        page.keyboard.press("Escape")
        expect(page.get_by_text("Trace dashboard")).to_be_visible()
        literal = "<script>alert(1)</script>"
        trace["id"] = uuid4().hex
        trace["steps"][0]["action"] = literal
        sdk.upload_trace(trace)
        dialogs = []
        page.on(
            "dialog", lambda dialog: (dialogs.append(dialog.type), dialog.dismiss())
        )
        page.goto(base + "/trace/" + trace["id"])
        expect(page.get_by_text(literal, exact=True)).to_be_visible()
        assert not dialogs and not page.locator("main script").count()
        page.get_by_role("button", name="Log out").click()
        expect(page).to_have_url(base + "/login")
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
