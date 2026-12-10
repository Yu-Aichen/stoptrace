import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from tempfile import TemporaryDirectory
URL=Path(__file__).with_name("StopTrace.html").as_uri()
outcomes=["Low-voltage pattern","Stale encoder pattern","Evidence incomplete","Conflicting signals","No repeated pattern","No stop recorded"]
with sync_playwright() as pw, TemporaryDirectory() as out:
    br=pw.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"))
    for width,height in [(1280,900),(390,844),(320,740)]:
        ctx=br.new_context(viewport={"width":width,"height":height},is_mobile=width<700,has_touch=width<700,offline=True)
        page=ctx.new_page()
        errors=[]; network=[]
        page.on("pageerror",lambda err:errors.append(str(err)))
        page.on("request",lambda r:network.append(r.url) if not r.url.startswith("file:") else None)
        page.goto(URL)
        status=page.locator("#status")
        expect(status).to_have_text(outcomes[0])
        layout=page.evaluate("""() => ({vw:innerWidth, width:document.documentElement.scrollWidth, a:document.querySelector('.panel').getBoundingClientRect().top,b:document.querySelectorAll('.panel')[1].getBoundingClientRect().top})""")
        assert layout["vw"]==width and layout["width"]==width,layout
        assert (layout["a"]==layout["b"])==(width>=700),layout
        page.screenshot(path=str(Path(out)/f"{width}.png"))
        dest=Path(__file__).parent/"qa-screens"
        dest.mkdir(exist_ok=True)
        (dest/f"{width}.png").write_bytes((Path(out)/f"{width}.png").read_bytes())
        for i,x in enumerate(outcomes):
            page.locator("#scenario").select_option(str(i))
            expect(status).to_have_text(x)
            if i==2:
                expect(page.locator("#excluded")).to_contain_text("1 row")
                assert "601 ms" not in page.locator("#evidence").inner_text()
        page.reload()
        for selected in ["scenario","trace","run"]:
            page.keyboard.press("Tab")
            expect(page.locator("#"+selected)).to_be_focused()
            assert page.locator("#"+selected).evaluate("e => getComputedStyle(e).outlineStyle")=="solid"
        evidence=page.locator("#evidence").inner_text()
        trace=page.locator("#trace"); original=trace.input_value()
        for broken,error in [("{!","invalid JSON"),('{"t":1,"kind":"stop","value":2}',"invalid schema"),('{"t":2,"kind":"stop","value":1}\n{"t":1,"kind":"stop","value":1}',"timestamp order")]:
            trace.fill(broken)
            expect(page.locator("#pending")).to_be_visible()
            page.keyboard.press("Tab")
            page.keyboard.press("Enter")
            expect(page.locator("#notice")).to_contain_text(error)
            expect(status).to_have_text(outcomes[0])
            assert evidence==page.locator("#evidence").inner_text()
        trace.fill(original)
        page.keyboard.press("Tab");page.keyboard.press("Enter")
        expect(page.locator("#pending")).to_be_hidden()
        expect(page.locator("#notice")).to_be_empty()
        assert not errors and not network,(errors,network)
        print(f"{width}x{height}: PASS: six scenarios; evidence bounds; no overflow; keyboard only; three failures, recovery; offline")
        ctx.close()
