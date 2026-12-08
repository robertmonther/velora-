"""Canzify launch checks: the site and the app exactly as config.js publishes them today (the "launch face",
tests/modes.py): free, no shop anywhere, Upload only for the catalogue's own account.

It walks through what a store reviewer and a first visitor meet: no price and no "coming soon", the help and
legal pages, reporting a song and hiding it, the two unticked boxes when an account is made, news by email on
and off, a break from the account, deleting the account, and the owner's desk that takes a song off every
screen. Runs against the stand-in server (tests/fake_backend.py); the real server is never touched.

    python3 tests/launch.py        (needs: pip install playwright, Chrome)"""
import asyncio, json, os, re, sys, urllib.request
from playwright.async_api import async_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modes import launch_config
import fake_backend

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8802
BASE = f"http://localhost:{PORT}/index.html"
API = f"http://localhost:{PORT}/__supa"
SHOTS = os.path.join(ROOT, "tests", "shots", "launch")
CHROME = os.environ.get("CHROME", "/usr/bin/google-chrome")
SONG = "rm-0003"                       # the song that gets reported, hidden and taken off
SHOP_WORDS = r"€|\bRent\b|License this song|\bPremium\b|\bPricing\b|Verify a license|\bBuy\b|per month"
SOON = r"coming soon|coming later|not available yet|under construction|lorem ipsum|\bTODO\b|\bsoon\b"
results = []

def check(name, ok, detail=""):
    results.append(ok); print(("PASS  " if ok else "FAIL  ") + name + (f"   [{detail}]" if detail and not ok else ""), flush=True)
def get(path): return json.loads(urllib.request.urlopen(API + path).read())
def state(): return get("/__state")
def users(): return {u["email"]: u for u in state()["users"]}

async def main():
    os.makedirs(SHOTS, exist_ok=True)
    fake_backend.serve(ROOT, PORT)
    cfg = launch_config()
    assert re.search(r"\n  sales: false,", cfg) and re.search(r"\n  demo: false,", cfg) and re.search(r"\n    open: false,", cfg), "config.js is not the launch face"
    terms = re.search(r'termsVersion:\s*"([^"]+)"', cfg).group(1)
    cfg = re.sub(r'supabase:\s*\{[^}]*\}', f'supabase: {{ url: "{API}", anonKey: "sb_publishable_stand_in_key_0000000000" }}', cfg)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME)
        problems = []
        async def visitor(wide=False):
            c = await b.new_context(viewport={"width": 1280, "height": 860}) if wide else await b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=2)
            await c.route("**/config.js*", lambda r: r.fulfill(body=cfg, content_type="application/javascript"))
            pg = await c.new_page()
            pg.on("pageerror", lambda e: problems.append("error: " + str(e)))
            pg.on("console", lambda m: problems.append("console: " + m.text) if m.type == "error" and "429" not in m.text else None)
            return pg
        async def until(pg, expr, timeout=15000): await pg.wait_for_function("() => { try { return (" + expr + "); } catch (e) { return false; } }", timeout=timeout)
        async def go(pg, route, wait="#main h1, #main .hero, #main .pagetitle"):
            await pg.goto(BASE + "#" + route); await pg.wait_for_selector(wait); await pg.wait_for_timeout(350)
        async def seen(pg): return await pg.evaluate("document.body.innerText")
        async def toast(pg, words=""):
            """The words of the toast; with `words`, waits until a toast with those words shows (an older one may still be up)."""
            try: await until(pg, "document.querySelector('#toast').classList.contains('show') && document.querySelector('#toast').textContent.includes(" + json.dumps(words) + ")", 8000)
            except Exception: pass
            return await pg.inner_text("#toast")

        # ---------- 1. A visitor: no shop, no Upload, nothing "coming soon" ----------
        pg = await visitor()
        async def last_words(e):
            try: print("\nSTOPPED:", str(e).splitlines()[0][:200], "\n  the sheet:", (await pg.inner_text("#mBody"))[:300].replace("\n", " / "), "\n  the page:", (await pg.inner_text("#main"))[:500].replace("\n", " / "), flush=True)
            except Exception: pass
        try: await walk(pg, visitor, until, go, seen, toast, problems, terms)
        except Exception as e: await last_words(e); results.append(False)
        await b.close()
    print(f"\n{sum(results)} of {len(results)} launch checks passed")
    sys.exit(0 if all(results) else 1)

async def walk(pg, visitor, until, go, seen, toast, problems, terms):
    if True:
        await go(pg, "/", "#main [data-song]")
        home = await seen(pg)
        check("the home page shows songs and no price, license or Premium word", len(await pg.query_selector_all("#main [data-song]")) > 5 and not re.search(SHOP_WORDS, home), str(re.findall(SHOP_WORDS, home)[:5]))
        await pg.screenshot(path=f"{SHOTS}/01-home-phone.png")
        up = await pg.evaluate("[...document.querySelectorAll('#uploadBtn,[data-upload-link]')].map(e => !!e.offsetParent)")
        check("a visitor sees no Upload button, in the header or the footer", up and not any(up), str(up))
        await pg.click("#menuBtn"); await pg.wait_for_selector("#drawer.open, #drawer:not([hidden])"); await pg.wait_for_timeout(300)
        menu = await pg.inner_text("#drawerNav")
        check("the menu has Help and contact, and no Upload, Pricing or Verify", "Help and contact" in menu and not re.search(r"Upload|Pricing|Verify|Premium", menu), menu.replace("\n", " / ")[:300])
        await pg.screenshot(path=f"{SHOTS}/02-menu.png")
        await pg.keyboard.press("Escape")
        words = {}
        for route in ("/", "/search", "/stream", "/radio", "/library", "/settings", "/account", "/videos", f"/song/{SONG}", "/support", "/privacy", "/terms", "/delete-account", "/content", "/imprint"):
            await pg.goto(BASE + "#" + route); await pg.wait_for_timeout(700)
            t = await seen(pg)
            bad = re.findall(SHOP_WORDS, t) + re.findall(SOON, t, re.I)
            if bad: words[route] = bad[:4]
        check("no page a visitor can open shows a price, a shop word or \"coming soon\"", not words, str(words))
        homes = {}
        for route in ("/pricing", "/verify", "/thanks", "/license", "/sales"):
            await pg.goto(BASE + "#" + route); await pg.wait_for_timeout(600)
            homes[route] = await pg.evaluate("location.hash")
        check("the shop's own addresses lead back home while the shop is off", all(h in ("#/", "", "#") for h in homes.values()), str(homes))

        # ---------- 2. The song page: Report instead of a price ----------
        await go(pg, f"/song/{SONG}", "#main [data-report]")
        song = await pg.inner_text("#main"); title = (await pg.inner_text("#main h1")).strip()
        check("a song page has Play, Share and Report, and no license button", await pg.evaluate("!!document.querySelector('#main [data-play]') && !!document.querySelector('#main [data-share]')") and "Report" in song and not re.search(SHOP_WORDS, song), song[:200].replace("\n", " / "))
        await pg.screenshot(path=f"{SHOTS}/03-song.png", full_page=True)

        # ---------- 3. Reporting a song ----------
        await pg.click("#main [data-report]"); await pg.wait_for_selector("#rpForm")
        sheet = await pg.inner_text("#mBody")
        check("the report sheet asks what is wrong, in plain words, and offers to hide the song", all(w in sheet for w in ("What is wrong?", "someone else's", "Hide this song on this device", "Only hide it")), sheet[:300].replace("\n", " / "))
        await pg.screenshot(path=f"{SHOTS}/04-report.png")
        await pg.check("input[name=rpWhy][value=rights]"); await pg.fill("#rpText", "It is <my> song. The original: example.test/original"); await pg.fill("#rpMail", "writer@example.test")
        await pg.click("#rpForm button[type=submit]"); thanks = await toast(pg, "Thank you")
        rep = state()["reports"]
        check("a report reaches the server with the song, the reason, the details and the email", "Thank you" in thanks and len(rep) == 1 and rep[0]["song_id"] == SONG and rep[0]["reason"] == "rights" and "original" in rep[0]["details"] and "<" not in rep[0]["details"] and rep[0]["contact"] == "writer@example.test", str(rep))
        for i in range(4):
            await pg.click("#main [data-report]"); await pg.wait_for_selector("#rpForm"); await pg.check("input[name=rpWhy][value=other]"); await pg.click("#rpForm button[type=submit]")
            await until(pg, "!document.querySelector('#rpForm')")
        await pg.click("#main [data-report]"); await pg.wait_for_selector("#rpForm"); await pg.check("input[name=rpWhy][value=other]"); await pg.click("#rpForm button[type=submit]")
        await until(pg, "document.querySelector('#rpMsg').textContent.length > 0"); many = await pg.inner_text("#rpMsg")
        check("after five reports from one place the sixth is refused, with the way to write instead", "Too many reports" in many and "Help and contact" in many and len(state()["reports"]) == 5, many)

        # ---------- 4. Hiding a song on this device, and bringing it back ----------
        await pg.click("#rpOnlyHide"); hid = await toast(pg, "Hidden"); await pg.wait_for_timeout(500)
        gone_page = await pg.inner_text("#main")
        await go(pg, "/", "#main [data-song]")
        on_home = await pg.evaluate(f"document.querySelectorAll('[data-song=\"{SONG}\"],[href=\"#/song/{SONG}\"]').length")
        check("\"Only hide it\" takes the song off this device's lists", "Hidden on this device" in hid and on_home == 0, f"{hid} | {on_home} | {gone_page[:80]}")
        await go(pg, "/settings", "#unhide")
        check("Settings says a song is hidden and brings it back", "1 song hidden" in await pg.inner_text("#main"))
        await pg.click("#unhide"); await toast(pg, "back"); await pg.wait_for_timeout(400)
        await go(pg, f"/song/{SONG}", "#main [data-report]")
        check("the song is back after \"Show them again\"", title in await pg.inner_text("#main h1"))

        # ---------- 5. Help and the legal pages ----------
        await go(pg, "/support", "#main .legal")
        helppage = await pg.inner_text("#main")
        check("Help and contact gives the support address and the way to delete an account", "support@canzify.com" in helppage and "Delete" in helppage, helppage[:200].replace("\n", " / "))
        await pg.screenshot(path=f"{SHOTS}/05-help.png", full_page=True)
        legal = {}
        for route in ("/privacy", "/terms", "/delete-account", "/content", "/imprint"):
            await go(pg, route, "#main .legal"); legal[route] = await pg.inner_text("#main")
        day = re.search(r'const DATE = "([^"]+)"', open(os.path.join(ROOT, "legal.js"), encoding="utf-8").read()).group(1)      # the date the texts carry
        dated = all(f"Last updated: {day}" in t and "Draft" not in t for t in legal.values())
        check("privacy, terms, delete-account, content and imprint are dated pages, not drafts", dated, str({k: v[:60] for k, v in legal.items() if "Last updated" not in v or "Draft" in v}))
        pr = legal["/privacy"]
        check("the privacy policy names who processes data and says how to delete it", all(w in pr for w in ("Supabase", "Hostinger", "delete", "support@canzify.com")), str([w for w in ("Supabase", "Hostinger", "delete", "support@canzify.com") if w not in pr]))
        check("the delete-account page gives the steps inside the app and the email route", all(w in legal["/delete-account"] for w in ("Delete my account", "support@canzify.com")), legal["/delete-account"][:300].replace("\n", " / "))
        listed = await pg.evaluate("[...document.querySelectorAll('#main .legal-nav a, #main .legalnav a, #main nav a')].map(a => a.getAttribute('href'))")
        check("the list of legal pages leaves out the shop's two pages", not any("/license" in (h or "") or "/sales" in (h or "") for h in listed), str(listed))

        # ---------- 6. A new account: two boxes, none ticked ----------
        await go(pg, "/account", "#si")
        await pg.click("#toJoin"); await pg.wait_for_selector("#ju")
        boxes = await pg.evaluate("({ok: document.querySelector('#jok').checked, news: document.querySelector('#jnews').checked})")
        join = await pg.inner_text("#ju")
        check("the two boxes start unticked: the agreement (with the age) and the optional news", boxes == {"ok": False, "news": False} and "16 or older" in join and "Terms of use" in join and "Privacy policy" in join and "optional" in join, f"{boxes} {join[-300:]}")
        await pg.screenshot(path=f"{SHOTS}/06-create-account.png", full_page=True)
        await pg.click("#ju a[data-legal='/privacy']"); await pg.wait_for_selector("#reader:not([hidden]) #rdBody .legal, #reader.open #rdBody")
        reader = await pg.inner_text("#rdBody")
        check("the privacy link opens on top of the form, so nothing typed is lost", "Privacy policy" in reader and await pg.evaluate("!!document.querySelector('#ju')"), reader[:80])
        await pg.click("#rdClose"); await pg.wait_for_timeout(300)
        await pg.fill("#jnm", "Nour Test"); await pg.fill("#jem", "nour@example.test"); await pg.fill("#jpw", "a-good-password")
        await pg.click("#ju button[type=submit]"); await pg.wait_for_timeout(400)
        check("without the agreement no account is made", "nour@example.test" not in users() and await pg.evaluate("!!document.querySelector('#ju')"))
        await pg.check("#jok"); await pg.check("#jnews"); await pg.click("#ju button[type=submit]"); await pg.wait_for_selector("#cf")
        u = users().get("nour@example.test", {})
        check("the account records which terms were agreed to and when, and the yes to news", u.get("terms_version") == terms and bool(u.get("agreed_at")) and u.get("news") is True, str(u))
        mail = get("/__mail?to=nour@example.test")
        await pg.fill("#ccode", mail["code"]); await pg.click("#cf button[type=submit]"); await pg.wait_for_selector("#so")
        acc = await pg.inner_text("#acct")
        check("the account page has no shop part: no licenses, no Premium", "Nour Test" in acc and not re.search(r"licen[cs]e|Premium|€", acc, re.I), acc[:300].replace("\n", " / "))
        check("a listener still sees no Upload button", not any(await pg.evaluate("[...document.querySelectorAll('#uploadBtn,[data-upload-link]')].map(e => !!e.offsetParent)")))
        await pg.screenshot(path=f"{SHOTS}/07-account.png", full_page=True)

        # ---------- 7. News by email, off and on ----------
        before = await pg.inner_text("#newsBtn")
        await pg.click("#newsBtn"); off = await toast(pg, "No more news"); await until(pg, "document.querySelector('#newsBtn').textContent.includes('Send me news')")
        mid = users()["nour@example.test"]["news"]
        await pg.click("#newsBtn"); await until(pg, "document.querySelector('#newsBtn').textContent.includes('Stop the news')")
        check("news by email can be stopped and started again from the account", "Stop the news" in before and "No more news" in off and mid is False and users()["nour@example.test"]["news"] is True, f"{before} | {off} | {mid}")

        # ---------- 8. A break ----------
        await pg.click("#pauseAcc"); await pg.wait_for_selector("#brkYes")
        brk = await pg.inner_text("#mBody")
        await pg.screenshot(path=f"{SHOTS}/08-break.png")
        await pg.check("input[name=brk][value='30']"); await pg.click("#brkYes"); started = await toast(pg, "break has started"); await pg.wait_for_selector("#si")
        check("a break signs out and marks the account as resting; nothing is deleted", "Nothing is deleted" in brk and "break has started" in started and users()["nour@example.test"]["paused"] is True, f"{started} {users().get('nour@example.test')}")
        await pg.fill("#em", "nour@example.test"); await pg.fill("#pw", "a-good-password"); await pg.click("#si button[type=submit]"); await pg.wait_for_selector("#resumeAcc")
        await pg.click("#resumeAcc"); await until(pg, "!document.querySelector('#pausedBox') && !!document.querySelector('#pauseAcc')")
        check("signing in again shows the break and ends it with one tap", users()["nour@example.test"]["paused"] is False)

        # ---------- 9. Deleting the account ----------
        await pg.click("#delAcc"); await pg.wait_for_selector("#delYes")
        sure = await pg.inner_text("#mBody")
        await pg.click("#delYes"); await pg.wait_for_selector("#si")
        check("the account can be deleted from inside, with plain words about what happens", "for good" in sure and "Take a break" in sure and "nour@example.test" not in users(), sure[:200])

        # ---------- 10. The upload door, and the owner's desk ----------
        await go(pg, "/upload", "#stAuth #si")
        door = await pg.inner_text("#main")
        check("the upload address shows a plain door for the catalogue's own account, not an invitation", "Uploading is for the catalogue's own account" in door and "in a few minutes" not in door, door[:200].replace("\n", " / "))
        await pg.click("#toSetup"); await pg.wait_for_selector("#su")
        await pg.fill("#snm", "Robert Monther"); await pg.fill("#sem", "owner@example.test"); await pg.fill("#spw", "owner-password-123"); await pg.fill("#spw2", "owner-password-123"); await pg.fill("#scode", fake_backend.SETUP_CODE)
        await pg.click("#su button[type=submit]"); await until(pg, "document.querySelector('#uploadBtn') && !document.querySelector('#uploadBtn').hidden", 20000)
        check("the owner, once signed in, gets the Upload button", True)
        await go(pg, "/studio", "#msReports .panel")
        await until(pg, "document.querySelector('#msReports').textContent.includes('open')")
        desk = await pg.inner_text("#msReports")
        check("the owner's desk lists the open reports with their reason, details and email", "5 open" in desk and title in desk and "writer@example.test" in desk and "original" in desk, desk[:300].replace("\n", " / "))
        await pg.screenshot(path=f"{SHOTS}/09-owner-desk.png", full_page=True)
        await pg.click(f"#msReports [data-off='{SONG}']"); off = await toast(pg, "off every screen"); await until(pg, "document.querySelector('#msReports').textContent.includes('taken off everywhere')")
        check("one tap takes the song off every screen", "off every screen" in off and state()["hidden"] == [SONG], f"{off} {state()['hidden']}")
        other = await visitor()
        await go(other, "/", "#main [data-song]"); await other.wait_for_timeout(900)
        there = await other.evaluate(f"document.querySelectorAll('[data-song=\"{SONG}\"],[href=\"#/song/{SONG}\"]').length")
        await other.goto(BASE + f"#/song/{SONG}"); await other.wait_for_timeout(900)
        gone = await other.inner_text("#main")
        check("another visitor no longer finds that song, in the lists or at its own address", there == 0 and "Song not found" in gone, f"{there} | {gone[:80]}")
        await other.goto(BASE + f"#/song/{SONG}"); await other.wait_for_timeout(300)
        await pg.click("#msReports [data-done]"); await toast(pg, "dealt with")
        await until(pg, "document.querySelector('#msReports').textContent.includes('4 open')")
        await pg.click(f"#msReports [data-back='{SONG}']"); back = await toast(pg, "is back")
        check("a report can be marked as dealt with, and the song put back", "back" in back and state()["hidden"] == [] and sum(1 for r in state()["reports"] if r["status"] == "handled") == 1, f"{back} {state()['hidden']}")

        # ---------- 11. The wide screen ----------
        wide = await visitor(wide=True)
        await go(wide, "/", "#main [data-song]")
        t = await seen(wide)
        check("on a wide screen too: songs, no shop word, no Upload button", not re.search(SHOP_WORDS, t) and not any(await wide.evaluate("[...document.querySelectorAll('#uploadBtn,[data-upload-link]')].map(e => !!e.offsetParent)")), str(re.findall(SHOP_WORDS, t)[:5]))
        await wide.screenshot(path=f"{SHOTS}/10-home-wide.png")
        foot = await wide.inner_text("footer")
        check("the footer links to Help and contact, Privacy and Terms", all(w in foot for w in ("Help and contact", "Privacy", "Terms")), foot.replace("\n", " / ")[:300])

        check("no script error on any page of the walk", not problems, " | ".join(problems[:4]))

asyncio.run(main())
