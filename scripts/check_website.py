import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from playwright.sync_api import expect, sync_playwright
from qa_browser import launch_browser


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kw):
        super().__init__(*args, directory="frontend/dist/site", **kw)

    def translate_path(self, path):
        return super().translate_path(path.removeprefix("/TraceVouch"))

    def log_message(self, *args):
        pass


srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{srv.server_port}/TraceVouch/"
with sync_playwright() as pw:
    b = launch_browser(pw)
    p = b.new_page(color_scheme="light")
    p.set_default_timeout(4000)
    errs = []
    p.on("pageerror", lambda e: errs.append(str(e)))
    p.on("response", lambda r: errs.append(r.url) if r.status >= 400 else None)
    static = b.new_page(java_script_enabled=False)
    static.goto(url)
    expect(static.locator("h1")).to_have_text("Did your agent call the right tool?")
    static.locator("summary").last.click()
    expect(static.locator("#setup-guide")).to_be_visible()
    static.locator("main > img").evaluate("img => img.decode()")
    static.close()
    for motion, width in [("reduce", 390), ("no-preference", 1280)]:
        demo = b.new_page(reduced_motion=motion, viewport={"width": width, "height": 844})
        demo.goto(url)
        video = demo.locator("video")
        expect(video).to_be_visible()
        expect(video).to_have_js_property("muted", True)
        expect(video).to_have_js_property("paused", motion == "reduce")
        assert video.evaluate("v => v.controls && v.playsInline")
        assert video.evaluate("async v => { const i = new Image(); i.src = v.poster; await i.decode(); return i.width > 0 }")
        video.evaluate("v => v.textTracks[0].mode = 'showing'")
        demo.get_by_role("button", name="Play from start with sound").click()
        expect(video).to_have_js_property("muted", False)
        expect(video).to_have_js_property("paused", False)
        expect(video).to_have_js_property("readyState", 4)
        expect(video).not_to_have_js_property("currentTime", 0)
        assert video.evaluate("v => v.duration > 0 && v.currentTime > 0")
        expect(video.locator("track")).to_have_js_property("readyState", 2)
        assert video.evaluate("v => v.textTracks[0].cues.length > 0")
        demo.close()
    for route in ["about.html", "contact.html"]:
        p.goto(url + route)
        expect(p.locator("nav a[aria-current=page]")).to_have_text(
            route.split(".")[0].title()
        )
        expect(p.get_by_role("link", name="Home")).to_have_attribute("href", "./")
        if route == "about.html":
            p.locator("figure img").evaluate("img => img.decode()")
            expect(p.get_by_text("Try it locally")).to_have_attribute(
                "href", "http://127.0.0.1:5173/"
            )
        else:
            expect(p.get_by_label("Issue title")).to_be_visible()
            expect(p.locator("form")).to_have_attribute(
                "action", "https://github.com/AkuNaru13/TraceVouch/issues/new"
            )
        for width in (360, 1280):
            p.set_viewport_size({"width": width, "height": 820})
            assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
    for mode in ["light", "dark"]:
        if mode == "dark":
            p.get_by_label("Toggle dark mode").click()
        for path in ["", "features/", "pricing/", "about/", "contact/"]:
            source = p.goto(url + path).text()
            assert "127.0.0.1" not in source
            assert source.count('property="og:title"') == 1
            assert source.count('name="description"') == 1
            assert ("Did your agent call the right tool?" in source) == (path == "")
            assert all(
                x in source
                for x in [
                    'name="description"',
                    'property="og:title"',
                    'property="og:image"',
                    'name="twitter:card"',
                    "https://akunaru13.github.io/TraceVouch/" + path + '"',
                ]
            )
            if path == "contact/":
                p.locator("#contact").wait_for()
                if p.locator("#email").count():
                    assert not p.locator("form").evaluate(
                        "(form)=>form.checkValidity()"
                    )
                    p.get_by_label("Name", exact=True).fill("Visitor")
                    p.get_by_label("Email", exact=True).fill("test@example.com")
                    p.get_by_label("Message", exact=True).fill("Local test")
                    assert p.locator("form").evaluate("(form)=>form.checkValidity()")
                else:
                    expect(p.get_by_text("Open GitHub draft")).to_be_visible()
                    assert not p.locator("form").evaluate(
                        "(form)=>form.checkValidity()"
                    )
                    p.get_by_label("Issue title").fill("Synthetic test")
                    assert p.locator("form").evaluate("(form)=>form.checkValidity()")
            expect(p.locator("h1")).to_be_visible()
            expect(p.locator("html")).to_have_attribute("data-theme", mode)
            p.add_script_tag(path="frontend/node_modules/axe-core/axe.min.js")
            for w in [360, 768, 1280]:
                p.set_viewport_size({"width": w, "height": 820})
                p.evaluate("document.fonts.ready")
                p.evaluate(
                    "Promise.all(document.getAnimations().map(a=>a.finished.catch(()=>{})))"
                )
                if p.evaluate("document.documentElement.scrollWidth>innerWidth"):
                    errs.append((path, w, "overflow"))
                issues = p.evaluate(
                    """async()=> (await axe.run(document,{runOnly:[
                    'color-contrast','button-name','link-name','label','select-name',
                    'aria-input-field-name','aria-toggle-field-name','tabindex'
                    ]})).violations.flatMap(v=>v.nodes.map(n=>[v.id,n.target]))"""
                )
                if issues:
                    errs.append((path, mode, w, issues))

            if not path:
                answer = p.get_by_text("Does replay call my tools again?")
                answer.click()
                expect(p.get_by_text("No. Replay reads", exact=False)).to_be_visible()
                p.get_by_role("button", name="Show fix", exact=True).click()
                expect(
                    p.get_by_text("The agent canceled the order as requested.")
                ).to_be_visible()
                p.locator('main a[href="#features"]').click()
                p.set_viewport_size({"width": 360, "height": 820})
                p.get_by_label("Navigation menu").click()
                p.get_by_role("link", name="Pricing").click()
                expect(p.locator("h1")).to_have_text("Pricing")
    print("30 viewport/contrast checks", str(errs)[:800])
    assert not errs
    b.close()
