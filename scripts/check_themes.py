"""Run against the disposable development stack with axe-core available."""

import os
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4

from playwright.sync_api import expect, sync_playwright
from qa_browser import launch_browser


def check_palette(page, mode):
    colors = page.evaluate("""() => {
        const style = getComputedStyle(document.documentElement);
        return Object.fromEntries(['pass','fail','unknown','positive','negative','warning',
            'bg','surface','fg','secondary','focus'].map(key =>
            [key, style.getPropertyValue('--'+key).trim()]));
    }""")

    def luminance(name):
        value = colors[name].removeprefix("#")
        if len(value) == 3:
            value = "".join(c * 2 for c in value)
        rgb = bytes.fromhex(value)
        channels = [v / 255 for v in rgb]
        linear = [
            c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
            for c in channels
        ]
        return sum(
            c * weight
            for c, weight in zip(linear, (0.2126, 0.7152, 0.0722), strict=True)
        )

    for ink, fill in (
        ("pass", "positive"),
        ("fail", "negative"),
        ("unknown", "warning"),
        ("fg", None),
        ("secondary", None),
        ("focus", None),
    ):
        ratios = []
        for surface in ["bg", "surface"] + ([fill] if fill else []):
            low, high = sorted((luminance(ink), luminance(surface)))
            ratio = (high + 0.05) / (low + 0.05)
            assert ratio >= (3 if ink == "focus" else 4.5), (mode, ink, surface, ratio)
            ratios.append(round(ratio, 2))
        print(mode, ink, ratios)


def main():
    failures = []
    with sync_playwright() as pw:
        browser = launch_browser(pw)
        page = browser.new_page(color_scheme="light")
        page.set_default_timeout(10000)
        external = set()

        def observe(request):
            url = urlsplit(request.url)
            if url.scheme in ("http", "https") and url.hostname not in (
                "127.0.0.1",
                "localhost",
            ):
                external.add(url.hostname)

        page.on("request", observe)
        home = "http://127.0.0.1:5173"
        page.add_init_script(path=Path("build/contrast/node_modules/axe-core/axe.min.js"))
        response = page.goto(home)
        assert response.headers["x-content-type-options"] == "nosniff"
        assert response.headers["referrer-policy"] == "strict-origin-when-cross-origin"
        assert "script-src 'self'" in response.headers["content-security-policy"].split("; ")
        icon = page.locator('link[rel="icon"][type="image/svg+xml"]')
        expect(icon).to_have_attribute("href", "/favicon.svg")
        expect(page.locator('link[rel="apple-touch-icon"]')).to_have_attribute(
            "href", "/favicon.svg"
        )
        assert icon.evaluate("""async link=>{
            const image=new Image()
            image.src=link.href
            await image.decode()
            return [image.naturalWidth,image.naturalHeight]
        }""") == [32, 32]
        page.get_by_role("link", name="About", exact=True).click()
        expect(page.get_by_role("heading", name="About AgentProbe")).to_be_visible()
        page.locator("figure img").evaluate("img=>img.decode()")
        page.get_by_role("link", name="Contact", exact=True).click()
        expect(page.get_by_role("link", name="AgentProbe on GitHub")).to_be_visible()
        page.locator("a[aria-label=Home]").click()
        expect(page.get_by_role("link", name="Create local account")).to_be_visible()
        for width in (360, 768, 1280):
            page.set_viewport_size({"width": width, "height": 850})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.get_by_role("link", name="Create local account").click()
        for label in ["About", "Contact"]:
            link = page.get_by_role("link", name=label, exact=True)
            expect(link).to_have_attribute("href", "/" + label.lower())
        page.get_by_label("Email", exact=True).fill(uuid4().hex + "@example.com")
        page.get_by_label("Password", exact=True).fill(uuid4().hex)
        page.locator("summary").click()
        page.get_by_label("API key", exact=True).fill(
            os.getenv("API_TOKEN", "dev-secret-token")
        )
        page.get_by_role("button", name="Sign up", exact=True).click()
        with page.expect_response("**/scenarios/order-cancel/run") as run:
            page.get_by_role("button", name="Run demo").click()
        viewer = "/timeline/" + run.value.json()["id"]
        headers = run.value.request.all_headers()
        result = page.request.post(
            home + "/api/traces/" + run.value.json()["id"] + "/assert",
            headers={
                "Authorization": headers["authorization"],
                "X-API-KEY": headers["x-api-key"],
            },
            data=[
                {"path": "steps.owner.observation.owned", "op": "eq", "value": True},
                {"path": "steps.cancel.action", "op": "eq", "value": "Mismatch"},
            ],
        )
        assert result.ok
        expect(page.get_by_text("Execution timeline")).to_be_visible()
        for mode in ["light", "dark"]:
            if mode == "dark":
                page.get_by_role("button", name="Toggle dark mode").click()
                page.reload()
            for path in ["/", "/scenarios", "/trace-importer", "/diff", viewer]:
                page.goto(home + path)
                expect(page.locator("main h1")).to_be_visible()
                expect(page.locator("html")).to_have_attribute("data-theme", mode)
                if path == "/":
                    check_palette(page, mode)
                    page.locator("article button.badge").first.click()
                    expect(
                        page.get_by_role("heading", name="Rule breakdown")
                    ).to_be_visible()
                if path == viewer:
                    expect(
                        page.get_by_role("list", name="Step verdicts").locator(".badge")
                    ).to_have_text(["pass", "fail", "unknown"])
                if path == "/scenarios":
                    page.get_by_role("button", name="Save", exact=True).click()
                    expect(page.get_by_role("alert")).to_be_visible()
                    expect(page.locator("#name-error")).to_be_visible()
                if path == "/trace-importer":
                    page.get_by_role("button", name="CSV", exact=True).click()
                    page.get_by_label("Trace CSV", exact=True).set_input_files(
                        {
                            "name": "demo.csv",
                            "mimeType": "text/csv",
                            "buffer": b",Agent,Check,ok,pass",
                        }
                    )
                    page.get_by_role("button", name="Validate").click()
                    expect(page.locator("table")).to_be_visible()
                page.evaluate("document.fonts.ready")
                for width in (360, 768, 1280):
                    page.set_viewport_size({"width": width, "height": 850})
                    if path == viewer:
                        expect(
                            page.get_by_role("region", name="Selected step")
                        ).to_be_visible()
                    page.evaluate(
                        "Promise.all(document.getAnimations().filter(a=>a.effect.getTiming().iterations===1).map(a=>a.finished.catch(()=>{})))"
                    )
                    if page.evaluate(
                        "document.documentElement.scrollWidth > innerWidth"
                    ):
                        failures.append((mode, path, width, "overflow"))
                    if path == "/":
                        page.evaluate(
                            "window.dispatchEvent(new CustomEvent('agentprobe:toast',{detail:'Trace imported'}))"
                        )
                        expect(page.get_by_text("Trace imported")).to_be_visible()
                    violations = page.evaluate(
                        """async () => (await axe.run(document,{runOnly:[
                        'color-contrast','button-name','link-name','label','select-name',
                        'aria-input-field-name','aria-toggle-field-name','tabindex'
                        ]})).violations.flatMap(v=>v.nodes.map(n=>[n.target,n.failureSummary]))"""
                    )
                    if violations:
                        failures.append((mode, path, width, violations))
        page.emulate_media(reduced_motion="reduce")
        page.goto(home + "/login")
        email = page.get_by_label("Email", exact=True)
        password = page.get_by_label("Password", exact=True)
        email.focus()
        page.keyboard.press("Tab")
        expect(password).to_be_focused()
        expect(password).to_have_css("outline-style", "solid")
        expect(password).to_have_css("outline-width", "2px")
        page.keyboard.press("Shift+Tab")
        expect(email).to_be_focused()
        page.goto(home + "/scenarios")
        expect(page.locator("main h1")).to_be_visible()
        assert page.evaluate(
            "getComputedStyle(document.querySelector('main')).animationName === 'none'"
        )
        assert not external, sorted(external)
        browser.close()
    if failures:
        raise AssertionError(failures)
    print("Theme persistence, reduced motion and 30 contrast/viewport checks passed")


if __name__ == "__main__":
    main()
