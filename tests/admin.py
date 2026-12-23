"""Canzify admin console checks: the page /admin/ of the website (docs/ADMIN.md), for the owner only.

Builds the site folder the way the web host gets it (scripts/build_site.py --media), serves it with the stand-in
server (tests/fake_backend.py; the real server is never touched) and walks through the console as a visitor, as a
listener and as the owner: Today, Reports, Songs, People, Tools, the password that is asked again for people's
data, small and wide screens.

    python3 tests/admin.py        (needs: Node, pip install playwright, Chrome)"""
import asyncio, json, os, re, subprocess, sys, urllib.parse, urllib.request
from playwright.async_api import async_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fake_backend

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "tests", "tmp", "admin-site")
PORT = 8829
HOME = f"http://localhost:{PORT}"
ADMIN = HOME + "/admin/"
API = HOME + "/__supa"
SHOTS = os.path.join(ROOT, "tests", "shots", "admin")
CHROME = os.environ.get("CHROME", "/usr/bin/google-chrome")
OWNER, OWNER_PW = "owner@example.test", "owner-password-123"
LINA, OMAR, EVE, PW = "lina@example.test", "omar@example.test", "eve@example.test", "a-good-password"
results = []

def check(name, ok, detail=""):
    results.append(ok); print(("PASS  " if ok else "FAIL  ") + name + (f"   [{detail}]" if detail and not ok else ""), flush=True)
def get(path): return json.loads(urllib.request.urlopen(API + path).read())
def post(path, body):
    r = urllib.request.Request(API + path, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(r).read())
def state(): return get("/__state")
def rpc_as(email, password, fn, body):
    """Calls a server function as a signed-in person, without the console; answers the HTTP status and what came back."""
    tok = post("/auth/v1/token?grant_type=password", {"email": email, "password": password})["access_token"]
    r = urllib.request.Request(API + "/rest/v1/rpc/" + fn, data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "Authorization": "Bearer " + tok})
    try:
        with urllib.request.urlopen(r) as a: return a.status, json.loads(a.read() or b"null")
    except urllib.error.HTTPError as e: return e.code, json.loads(e.read() or b"null")
def user(email): return next((u for u in state()["users"] if u["email"] == email), None)
def clean_ids():
    """The bundled songs the phone app shows, worked out here from the catalogue itself (not from the console's code)."""
    d = json.load(open(os.path.join(ROOT, "data", "catalogue.json"), encoding="utf-8"))
    adult = {c["name"] for c in d["categories"] if c.get("adult")}
    return sorted(s["id"] for s in d["songs"] if not (s.get("adult") or s.get("explicit") or adult & {s.get("genre"), s.get("mood"), *(s.get("tags") or [])}))

async def main():
    os.makedirs(SHOTS, exist_ok=True)
    r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "build_site.py"), "--media", "--out", OUT], capture_output=True, text=True)
    files = sorted(os.listdir(os.path.join(OUT, "admin"))) if r.returncode == 0 else []
    check("the site builds with the console inside: its page, script, styles and home-screen file", r.returncode == 0 and files == ["admin.css", "admin.js", "index.html", "manifest.json"], (r.stdout + r.stderr)[-300:] + str(files))
    if r.returncode != 0: print("\n0 of 1 admin checks passed"); sys.exit(1)
    page = open(os.path.join(OUT, "admin", "index.html"), encoding="utf-8").read()
    csp = (re.search(r'Content-Security-Policy" content="([^"]+)"', page) or ["", ""])[1]
    check("the console's page stays out of search engines and out of the sitemap, and allows no inline script or style",
          'name="robots" content="noindex,nofollow"' in page and "admin" not in open(os.path.join(OUT, "sitemap.xml")).read() and "script-src 'self';" in csp and "style-src 'self';" in csp and "unsafe" not in csp
          and not re.search(r"<script(?![^>]*\bsrc=)|\sstyle=|\son[a-z]+=", page), csp)
    refs = [m for m in re.findall(r'(?:src|href)="([^"#]+)"', page) if not m.startswith(("http", "data:", "mailto:"))]
    check("every file the console's page names is found from /admin as well as from /admin/ (a host may serve it without the last slash)",
          len(refs) >= 9 and all(urllib.parse.urljoin(HOME + "/admin", m) == urllib.parse.urljoin(ADMIN, m) for m in refs), str([m for m in refs if urllib.parse.urljoin(HOME + "/admin", m) != urllib.parse.urljoin(ADMIN, m)]))
    app_list = open(os.path.join(ROOT, "app", "build-www.mjs"), encoding="utf-8").read()
    check("the phone app's bundle does not take the console in", "admin" not in app_list)
    src = "".join(open(os.path.join(ROOT, "admin", f), encoding="utf-8").read() for f in ("admin.js", "index.html"))
    check("the console's code writes people's words as text only, and carries no key", not re.search(r"innerHTML|outerHTML|insertAdjacentHTML|document\.write|\beval\(|new Function", src)
          and not re.search(r"sb_secret_|service_role|sk_(live|test)_|-----BEGIN", src))

    fake_backend.serve(OUT, PORT)
    post("/functions/v1/owner-setup", {"code": fake_backend.SETUP_CODE, "email": OWNER, "password": OWNER_PW, "name": "Robert"})
    get("/__add_user?" + urllib.parse.urlencode({"email": LINA, "name": "Lina", "news": "1"}))
    get("/__add_user?" + urllib.parse.urlencode({"email": OMAR, "name": "Omar"}))
    get("/__add_user?" + urllib.parse.urlencode({"email": EVE, "name": "=HYPERLINK(1)"}))
    up = get("/__add_song?" + urllib.parse.urlencode({"email": OMAR, "title": "Night Drive"}))["id"]
    post("/rest/v1/rpc/report_song", {"p_song": "rm-0003", "p_reason": "rights", "p_details": "This sounds like <b>my</b> song.", "p_contact": "fan@example.test"})
    post("/rest/v1/rpc/report_song", {"p_song": up, "p_reason": "explicit", "p_details": None, "p_contact": None})
    cfg = open(os.path.join(OUT, "config.js"), encoding="utf-8").read()
    cfg = re.sub(r'supabase:\s*\{[^}]*\}', f'supabase: {{ url: "{API}", anonKey: "sb_publishable_stand_in_key_0000000000" }}', cfg)
    clean = clean_ids()

    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME)
        problems = []
        async def visitor(width=390, height=844, phone=True):
            c = await b.new_context(viewport={"width": width, "height": height}, is_mobile=phone, has_touch=phone, device_scale_factor=2 if phone else 1, permissions=["clipboard-read", "clipboard-write"])
            await c.route("**/config.js*", lambda r: r.fulfill(body=cfg, content_type="application/javascript"))
            pg = await c.new_page()
            pg.on("pageerror", lambda e: problems.append("error: " + str(e)))
            # the stand-in's own refusals (a wrong password, "only the owner") are part of the walk; anything else counts
            pg.on("console", lambda m: problems.append("console: " + m.text) if m.type == "error" and not ("/__supa/" in (m.location or {}).get("url", "") and re.search(r"status of (400|401)", m.text)) else None)
            pg.on("response", lambda r: problems.append(f"{r.status} {r.url}") if r.status >= 400 and "/__supa/" not in r.url else None)
            return pg
        async def until(pg, expr, timeout=15000): await pg.wait_for_function("() => { try { return (" + expr + "); } catch (e) { return false; } }", timeout=timeout)
        async def loaded(pg, title):
            await until(pg, f"document.querySelector('#main h1') && document.querySelector('#main h1').textContent === '{title}' && !document.querySelector('#main .boot')")
        async def tab(pg, name, title):
            await pg.click(f".nav a[data-tab={name}]"); await loaded(pg, title)
        async def sign_in(pg, email, pw):
            await pg.wait_for_selector("#siEmail"); await pg.fill("#siEmail", email); await pg.fill("#siPw", pw); await pg.click("form button[type=submit]")
        async def closed(pg): await until(pg, "!document.querySelector('dialog[open]')")
        async def toast(pg): await until(pg, "document.querySelector('#toast.show')"); return await pg.inner_text("#toast")
        async def count(pg, sel): return await pg.evaluate(f"document.querySelectorAll({json.dumps(sel)}).length")
        async def fits(pg): return await pg.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")
        async def small_targets(pg):
            return await pg.evaluate("""[...document.querySelectorAll('.btn, .chip, .nav a, summary, .tile, .links a')].filter(e => { const r = e.getBoundingClientRect(); return r.width > 0 && (r.height < 43.5 || r.width < 43.5); })
                .map(e => e.textContent.trim().slice(0, 30) + ' ' + Math.round(e.getBoundingClientRect().width) + 'x' + Math.round(e.getBoundingClientRect().height))""")

        # ---------- 1. a visitor ----------
        pg = await visitor()
        await pg.goto(ADMIN); await pg.wait_for_selector("#siEmail")
        seen = await pg.evaluate("({nav: !!document.querySelector('.nav'), text: document.body.innerText})")
        check("a visitor gets a sign-in form and nothing else: no section, no number, no name", not seen["nav"] and "Sign in" in seen["text"] and "example.test" not in seen["text"] and "Reports" not in seen["text"], seen["text"][:200])
        await pg.screenshot(path=f"{SHOTS}/01-sign-in.png")
        await pg.click("form button[type=submit]"); await until(pg, "document.querySelector('#siErr').textContent")
        empty = await pg.inner_text("#siErr")
        await sign_in(pg, OWNER, "not-the-password"); await until(pg, "/Wrong/.test(document.querySelector('#siErr').textContent)")
        check("an empty form and a wrong password are answered in words, and the door stays shut", "Type your email" in empty and not await count(pg, ".nav"), empty)

        # ---------- 2. another account ----------
        await sign_in(pg, LINA, PW); await until(pg, "/This page is for the owner/.test(document.body.innerText) && /lina@example.test/.test(document.body.innerText)")
        refused = await pg.evaluate("""(async () => { const out = {}; for (const f of ['admin_overview', 'admin_songs', 'admin_people', 'admin_history', 'my_reports']) { try { await VeloraBackend.rpc(f, {}); out[f] = 'let in'; } catch (e) { out[f] = e.message; } } return out; })()""")
        check("a listener who signs in is told the page is for the owner, and the server refuses every question", not await count(pg, ".nav") and all(v == "Only the owner can do this." for v in refused.values()), str(refused))
        await pg.screenshot(path=f"{SHOTS}/02-not-the-owner.png")
        await pg.click("button:has-text('Sign out')"); await pg.wait_for_selector("#siEmail")

        # ---------- 3. the owner: Today ----------
        await sign_in(pg, OWNER, OWNER_PW); await loaded(pg, "Today")
        await until(pg, "document.querySelectorAll('.checks li').length >= 7 && !document.querySelector('.checks .wait')")
        today = await pg.evaluate("""({tabs: [...document.querySelectorAll('.nav a')].map(a => a.querySelector('span').textContent), names: [...document.querySelectorAll('.nav a')].map(a => a.textContent), tiles: [...document.querySelectorAll('.tile')].map(t => t.innerText.replace(/\\n+/g, ' | ')),
            good: document.querySelectorAll('.checks .good').length, bad: [...document.querySelectorAll('.checks .bad')].map(l => l.innerText), count: document.querySelector('#navCount').textContent, hidden: document.querySelector('#navCount').hidden,
            needs: document.querySelector('.rows') ? document.querySelector('.rows').innerText : '', title: document.title})""")
        check("the owner lands on Today with the five sections", today["tabs"] == ["Today", "Reports", "Songs", "People", "Tools"] and today["title"].startswith("Today"), str(today["tabs"]))
        tiles = " || ".join(today["tiles"])
        check("Today counts what is true: 2 open reports, 26 songs on the website, 11 in the app, 4 accounts, 1 on the news list, the shop closed",
              all(w in tiles for w in ("2 | Open reports", "26 | Songs on the website", "11 | Songs in the app", "4 | Accounts", "1 | On the news list", "Closed | The shop")), tiles)
        check("Today says what needs the owner and shows the open reports on the Reports tab", "2 reports are waiting" in today["needs"] and today["names"][1] == "Reports, 2 open" and not today["hidden"], today["needs"] + " / " + today["names"][1])
        check("the health check finds the server, the song list, a cover and the four pages the stores ask for", today["good"] == 7 and not today["bad"], str(today["bad"]))
        await pg.screenshot(path=f"{SHOTS}/03-today-phone.png", full_page=True)

        # ---------- 4. Songs ----------
        await tab(pg, "songs", "Songs"); await pg.wait_for_selector("#songList li")
        got = await pg.evaluate("""({all: document.querySelectorAll('#songList li').length, bundled: document.querySelectorAll('#songList li[data-song^="rm-"]').length,
            app: [...document.querySelectorAll('#songList li[data-song^="rm-"]')].filter(l => l.querySelector('.badge.app')).map(l => l.dataset.song).sort(),
            web: document.querySelectorAll('#songList li[data-song^="rm-"] .badge.adult').length, first: document.querySelector('#songList li').dataset.song, sub: document.querySelector('.head p').textContent})""")
        check("Songs lists the 25 bundled songs and the uploaded one, newest upload first", got["all"] == 26 and got["bundled"] == 25 and got["first"] == up, str(got)[:200])
        check("exactly the clean songs carry the badge \"In the app\": 10 of the 25, the same ones the catalogue itself says", got["app"] == clean and len(clean) == 10 and got["web"] == 15, f"{got['app']} vs {clean}")
        await pg.fill("#songFind", "zzzz"); await until(pg, "/No song matches/.test(document.querySelector('#main').innerText)")
        await pg.fill("#songFind", "night dr"); await until(pg, "document.querySelectorAll('#songList li').length === 1")
        await pg.fill("#songFind", ""); await until(pg, "document.querySelectorAll('#songList li').length === 26")
        await pg.click(".chip:has-text('In the app')"); await until(pg, "document.querySelectorAll('#songList li').length === 11")
        check("the search box and the filters narrow the list", True)
        await pg.click(".chip:has-text('All (')"); await until(pg, "document.querySelectorAll('#songList li').length === 26")
        await pg.screenshot(path=f"{SHOTS}/04-songs-phone.png")
        await pg.click('#songList li[data-song="rm-0002"] button:has-text("Take off")'); await pg.wait_for_selector("dialog[open]")
        ask = await pg.evaluate("({focus: document.activeElement.tagName, title: document.querySelector('dialog h2').textContent, modal: document.querySelector('dialog').matches(':modal')})")
        await pg.screenshot(path=f"{SHOTS}/05-take-off-dialog.png")
        await pg.keyboard.press("Escape"); await closed(pg)
        check("taking a song off asks first, in a real dialog, and Escape backs out without changing anything", ask["modal"] and "off every screen" in ask["title"] and ask["focus"] == "TEXTAREA" and "rm-0002" not in state()["hidden"], str(ask))
        await pg.click('#songList li[data-song="rm-0002"] button:has-text("Take off")'); await pg.fill("dialog textarea", "A test <i>reason</i>"); await pg.click("dialog button[type=submit]"); await closed(pg)
        await until(pg, """document.querySelector('#songList li[data-song="rm-0002"] .badge.off')""")
        cat = get("/rest/v1/rpc/public_catalogue")
        row = await pg.inner_text('#songList li[data-song="rm-0002"]')
        check("a bundled song taken off is hidden for every visitor at once, shows as taken off with the reason, and can be put back", "rm-0002" in cat["hidden"] and "Put back" in row and "Why: A test" in row and not await count(pg, '#songList li[data-song="rm-0002"] i'), row)
        await pg.click('#songList li[data-song="rm-0002"] button:has-text("Put back")'); await pg.click("dialog button[type=submit]"); await closed(pg)
        await until(pg, """document.querySelector('#songList li[data-song="rm-0002"] .badge.app')""")
        check("putting it back shows it again", "rm-0002" not in get("/rest/v1/rpc/public_catalogue")["hidden"])
        await pg.click(f'#songList li[data-song="{up}"] button:has-text("Take off")'); await pg.fill("dialog textarea", 'Asked by jo.lawyer@example.test, "urgent"'); await pg.click("dialog button[type=submit]"); await closed(pg)
        await until(pg, f"""document.querySelector('#songList li[data-song="{up}"] .badge.off')""")
        st = state(); song = next(s for s in st["songs"] if s["id"] == up); rec = [x for x in st["records"] if x["song_id"] == up]
        check("an uploaded song taken off the list leaves the public catalogue and gets a line in its record, without the reason", song["status"] == "unlisted" and rec[-1]["kind"] == "unlisted" and rec[-1]["details"] == {"by": "catalogue owner"}
              and not get("/rest/v1/rpc/public_catalogue")["songs"], str(rec[-1]))
        back = rpc_as(OMAR, PW, "set_song_listed", {"p_song": up, "p_listed": True})
        check("its uploader cannot put back a song the owner took off: it stays off", back[0] >= 400 and "took this song off" in str(back[1].get("message")) and next(s for s in state()["songs"] if s["id"] == up)["status"] == "unlisted"
              and not get("/rest/v1/rpc/public_catalogue")["songs"], str(back))
        await pg.click(f'#songList li[data-song="{up}"] button:has-text("Put back")'); await pg.click("dialog button[type=submit]"); await closed(pg)
        await until(pg, f"""document.querySelector('#songList li[data-song="{up}"] .badge.app')""")
        check("and comes back the same way", next(s for s in state()["songs"] if s["id"] == up)["status"] == "published" and state()["records"][-1]["kind"] == "relisted")
        own_off = rpc_as(OMAR, PW, "set_song_listed", {"p_song": up, "p_listed": False})
        await tab(pg, "today", "Today"); await tab(pg, "songs", "Songs"); await pg.wait_for_selector(f'#songList li[data-song="{up}"]')
        theirs = await pg.inner_text(f'#songList li[data-song="{up}"]')
        forced = rpc_as(OWNER, OWNER_PW, "admin_set_listed", {"p_song": up, "p_listed": True})
        own_on = rpc_as(OMAR, PW, "set_song_listed", {"p_song": up, "p_listed": True})
        check("a song its uploader took off says so, has no Put back for the owner, and only the uploader brings it back",
              own_off == (200, "unlisted") and "Taken off by its uploader" in theirs and not await count(pg, f'#songList li[data-song="{up}"] button')
              and forced[0] >= 400 and "Only the uploader puts it back" in str(forced[1].get("message")) and own_on == (200, "published"), str([own_off, theirs, forced, own_on]))
        await tab(pg, "today", "Today"); await tab(pg, "songs", "Songs"); await pg.wait_for_selector(f'#songList li[data-song="{up}"] .badge.app')

        # ---------- 5. Reports ----------
        await tab(pg, "reports", "Reports"); await pg.wait_for_selector(".report")
        rp = await pg.evaluate("""({n: document.querySelectorAll('.report').length, said: document.querySelector('.report .said').textContent, tags: document.querySelectorAll('.report .said *').length,
            mail: document.querySelector('.report a[href^="mailto:"]').getAttribute('href'), text: document.querySelector('#main').innerText})""")
        check("Reports shows the two open reports with what was written, as plain text, and the contact to write back to", rp["n"] == 2 and "my" in rp["said"] and rp["tags"] == 0 and rp["mail"] == "mailto:fan@example.test"
              and "Someone else's song, words or voice" in rp["text"], str(rp)[:300])
        await pg.screenshot(path=f"{SHOTS}/06-reports-phone.png", full_page=True)
        first = next(x["id"] for x in state()["reports"] if x["song_id"] == "rm-0003")
        await pg.click(f'.report[data-report="{first}"] button:has-text("Take the song off everywhere")'); await pg.wait_for_selector("dialog[open] input[type=checkbox]")
        await pg.fill("dialog textarea", "Looks like a copy"); await pg.click("dialog button[type=submit]"); await closed(pg)
        await until(pg, "document.querySelectorAll('.report').length === 1")
        st = state(); r1 = next(x for x in st["reports"] if x["id"] == first)
        check("one step takes the reported song off every screen and marks the report as dealt with", "rm-0003" in st["hidden"] and r1["status"] == "handled", str(r1))
        await pg.click(".report button:has-text('Mark as dealt with')"); await pg.fill("dialog textarea", "Checked, it is fine"); await pg.click("dialog button[type=submit]"); await closed(pg)
        await until(pg, "/No open report/.test(document.querySelector('#main').innerText)")
        check("a report can be closed with a note, and the tab's number goes away when none is open", all(x["status"] == "handled" for x in state()["reports"]) and await pg.evaluate("document.querySelector('#navCount').hidden"))
        await pg.click(".chip:has-text('Dealt with')"); await until(pg, "document.querySelectorAll('.report').length === 2")
        note = await pg.inner_text("#main")
        await pg.click(f'.report[data-report="{first}"] button:has-text("Open again")'); await until(pg, "/Open \\(1\\)/.test(document.querySelector('.chips').innerText)")
        check("handled reports keep the note and the mark that the song is off, and can be opened again", "Checked, it is fine" in note and "The song is off every screen" in note and next(x for x in state()["reports"] if x["id"] == first)["status"] == "open")

        # ---------- 6. People ----------
        await tab(pg, "people", "People"); await pg.wait_for_selector("details.person")
        ppl = await pg.evaluate("({rows: [...document.querySelectorAll('details.person')].map(d => d.dataset.person).sort(), sub: document.querySelector('.head p').textContent, dialog: !!document.querySelector('dialog[open]')})")
        check("People lists every account, without asking again for a password typed a moment ago", ppl["rows"] == sorted([OWNER, LINA, OMAR, EVE]) and "4 accounts" in ppl["sub"] and not ppl["dialog"], str(ppl))
        await pg.fill("#peopleFind", "LINA"); await pg.click("form[role=search] button"); await until(pg, "document.querySelectorAll('details.person').length === 1")
        await pg.fill("#peopleFind", ""); await pg.click("form[role=search] button"); await until(pg, "document.querySelectorAll('details.person').length === 4")
        await pg.click(".chip:has-text('News list')"); await until(pg, "document.querySelectorAll('details.person').length === 1")
        only = await pg.evaluate("document.querySelector('details.person').dataset.person")
        await pg.click(".chip:has-text('All')"); await until(pg, "document.querySelectorAll('details.person').length === 4")
        check("an account is found by name or email, and the filters work", only == LINA, only)
        own = await pg.evaluate(f"""(() => {{ const d = document.querySelector('details[data-person="{OWNER}"]'); d.open = true; return [...d.querySelectorAll('button')].map(b => b.textContent); }})()""")
        check("the owner's own account offers no delete and no change of role", "Delete the account" not in own and "Make creator" not in own and "Back to listener" not in own, str(own))
        lina = f'details[data-person="{LINA}"]'
        await pg.click(lina + " summary"); await pg.screenshot(path=f"{SHOTS}/07-people-phone.png", full_page=True)
        await pg.click(lina + " button:has-text('Make creator')"); await pg.click("dialog button[type=submit]"); await closed(pg)
        await until(pg, f"document.querySelector('{lina} .badge.app')"); made = user(LINA)["role"]
        kept_open = await pg.evaluate(f"document.querySelector('{lina}').open")
        await pg.click(lina + " button:has-text('Back to listener')"); await pg.click("dialog button[type=submit]"); await closed(pg)
        await until(pg, f"!document.querySelector('{lina} .badge.app')")
        check("an account can be made a creator and set back to listener, and its row stays open on the way", made == "creator" and user(LINA)["role"] == "listener" and kept_open, made)
        async with pg.expect_download() as d: await pg.click(lina + " button:has-text('Download their data')")
        dl = await d.value; data = json.load(open(await dl.path(), encoding="utf-8"))
        check("what is kept about a person can be saved as a file for them", dl.suggested_filename.endswith(".json") and data["account"]["email"] == LINA and data["profile"]["news"] is True and "password" not in json.dumps(data), dl.suggested_filename)
        async with pg.expect_download() as d: await pg.click("button:has-text('All accounts as a file')")
        dl = await d.value; sheet = open(await dl.path(), encoding="utf-8-sig", newline="").read()
        check("all accounts can be saved as a sheet, and a name that looks like a formula is kept as text", sheet.startswith('"email","name","role"') and "\"'=HYPERLINK(1)\"" in sheet and sheet.count("\r\n") == 5, sheet[:200])
        await pg.click("button:has-text('Copy the news list')"); await until(pg, "/copied/.test(document.querySelector('#toast').textContent)"); said = await toast(pg)
        clip = await pg.evaluate("navigator.clipboard.readText()")
        check("the news list holds only the people who asked for news, and copies in one tap", clip == LINA and "1 address copied" in said, f"{clip} / {said}")
        omar = f'details[data-person="{OMAR}"]'
        await pg.click(omar + " summary"); await pg.click(omar + " button:has-text('Delete the account')"); await pg.fill("dialog input[type=email]", OMAR); await pg.click("dialog button[type=submit]")
        await until(pg, "/songs on record/.test(document.querySelector('dialog .err').textContent)")
        await pg.screenshot(path=f"{SHOTS}/08-delete-refused.png")
        await pg.click("dialog button:has-text('Cancel')"); await closed(pg)
        check("an account with published songs is not deleted: the dialog says why and what to do instead", user(OMAR) is not None)
        token = post("/auth/v1/token?grant_type=password", {"email": LINA, "password": PW})["access_token"]     # Lina, signed in, reports a song and leaves her address
        urllib.request.urlopen(urllib.request.Request(API + "/rest/v1/rpc/report_song", data=json.dumps({"p_song": "rm-0001", "p_reason": "other", "p_details": "Sent from my account", "p_contact": LINA}).encode(),
                                                      headers={"Content-Type": "application/json", "Authorization": "Bearer " + token}))
        hers = lambda: next(x for x in state()["reports"] if x["song_id"] == "rm-0001")
        with_address = hers()["contact"] == LINA
        await pg.click(lina + " summary") if not await pg.evaluate(f"document.querySelector('{lina}').open") else None
        await pg.click(lina + " button:has-text('Delete the account')"); await pg.fill("dialog input[type=email]", "someone@else.test"); await pg.click("dialog button[type=submit]")
        await until(pg, "/not this account/.test(document.querySelector('dialog .err').textContent)"); still = user(LINA) is not None
        await pg.fill("dialog input[type=email]", LINA.upper()); await pg.click("dialog button[type=submit]"); await closed(pg)
        await until(pg, "document.querySelectorAll('details.person').length === 3")
        check("deleting an account needs its email typed; a wrong one stops it, the right one deletes it", still and user(LINA) is None)
        check("a report the deleted person had sent stays, but the email address typed into it is gone", with_address and hers()["contact"] is None and hers()["details"] == "Sent from my account", str(hers()))

        # ---------- 7. the password again, for people's data ----------
        get("/__age_signin?" + urllib.parse.urlencode({"email": OWNER}))
        await tab(pg, "songs", "Songs"); await pg.wait_for_selector("#songList li")
        calm = not await count(pg, "dialog[open]")
        await pg.click(".nav a[data-tab=people]"); await pg.wait_for_selector("dialog[open] input[type=password]")
        d1 = await pg.evaluate("({title: document.querySelector('dialog h2').textContent, mail: document.querySelector('dialog input[type=email]').value, ro: document.querySelector('dialog input[type=email]').readOnly, focus: document.activeElement.type})")
        await pg.screenshot(path=f"{SHOTS}/09-password-again.png")
        await pg.fill("dialog input[type=password]", "not-the-password"); await pg.click("dialog button[type=submit]"); await until(pg, "/Wrong/.test(document.querySelector('dialog .err').textContent)")
        await pg.fill("dialog input[type=password]", OWNER_PW); await pg.click("dialog button[type=submit]"); await closed(pg); await pg.wait_for_selector("details.person")
        check("after half an hour the songs still open, but people's data asks for the password again: a wrong one is refused, the right one opens the list",
              calm and d1 == {"title": "Type your password again", "mail": OWNER, "ro": True, "focus": "password"} and await count(pg, "details.person") == 3, str(d1))
        get("/__age_signin?" + urllib.parse.urlencode({"email": OWNER}))
        await tab(pg, "today", "Today"); await pg.click(".nav a[data-tab=people]"); await pg.wait_for_selector("dialog[open]"); await pg.click("dialog button:has-text('Cancel')"); await closed(pg)
        await until(pg, "/opens after you type your password/.test(document.querySelector('#main').innerText)")
        shut = not await count(pg, "details.person")
        await pg.click("#main button:has-text('Type the password')"); await pg.fill("dialog input[type=password]", OWNER_PW); await pg.click("dialog button[type=submit]"); await closed(pg); await pg.wait_for_selector("details.person")
        check("backing out of the password leaves the list shut, with a way to try again", shut)

        # ---------- 8. Tools ----------
        await tab(pg, "tools", "Tools"); await pg.wait_for_selector("#logList li")
        tl = await pg.evaluate("""({links: [...document.querySelectorAll('.links a')].map(a => [a.getAttribute('href'), a.target, a.rel]), log: document.querySelector('#logList').innerText, lines: document.querySelectorAll('#logList li').length, shop: document.querySelector('#main').innerText})""")
        hosts = " ".join(l[0] for l in tl["links"])
        check("Tools opens the places the owner works in, each in a new tab without handing the page over", len(tl["links"]) >= 8 and all(l[1] == "_blank" and "noopener" in l[2] for l in tl["links"])
              and all(w in hosts for w in ("../#/upload", "play.google.com/console", "appstoreconnect.apple.com", "hpanel.hostinger.com")), hosts)
        log = state()["admin_log"]; acts = [x["action"] for x in log]
        check("every change made from the console is in the log, in words, and the log holds no email address",
              all(a in acts for a in ("song_hidden", "song_shown", "song_unlisted", "song_listed", "report_closed", "report_reopened", "role_changed", "person_data_taken", "news_list_taken", "account_deleted"))
              and tl["lines"] == len(log) and "Song taken off every screen" in tl["log"] and "Account deleted" in tl["log"] and "@" not in tl["log"] and "@" not in json.dumps(log)
              and next(x["details"].get("reason") for x in log if x["action"] == "song_unlisted") == 'Asked by [address] "urgent"', str(acts) + json.dumps(log)[:600])
        check("the shop shows as closed, with its prices, and is not a switch here", "The shop is closed" in tl["shop"] and "docs/PAYMENTS.md" in tl["shop"] and not await count(pg, "#main input[type=checkbox]"))
        await pg.screenshot(path=f"{SHOTS}/10-tools-phone.png", full_page=True)

        # ---------- 9. small screens: nothing wider than the screen, every control big enough for a finger ----------
        wide, small = {}, {}
        for w in (390, 320):
            await pg.set_viewport_size({"width": w, "height": 700})
            for name, title in (("today", "Today"), ("reports", "Reports"), ("songs", "Songs"), ("people", "People"), ("tools", "Tools")):
                await tab(pg, name, title); await pg.wait_for_timeout(250)
                if name == "people": await pg.click("details.person summary")
                if not await fits(pg): wide[f"{name}@{w}"] = await pg.evaluate("document.documentElement.scrollWidth")
                t = await small_targets(pg)
                if t: small[f"{name}@{w}"] = t[:3]
            if w == 320: await pg.screenshot(path=f"{SHOTS}/11-tools-320.png", full_page=True)
        check("no section is wider than a phone screen, down to 320 pixels", not wide, str(wide))
        check("every button, filter, tab and row is at least 44 pixels to touch", not small, str(small))
        await pg.click(".top button:has-text('Sign out')"); await pg.wait_for_selector("#siEmail")
        kept = await pg.evaluate("Object.keys(localStorage).filter(k => /auth/.test(k)).map(k => localStorage.getItem(k)).join('')")
        check("signing out closes the console and leaves no sign-in on the device", not await count(pg, ".nav") and "access_token" not in kept, kept[:80])

        # ---------- 10. a wide screen, and the keyboard ----------
        dk = await visitor(1280, 800, phone=False)
        await dk.goto(ADMIN + "#/songs"); await dk.keyboard.press("Tab")
        skip = await dk.evaluate("document.activeElement.className")
        await sign_in(dk, OWNER, OWNER_PW); await loaded(dk, "Songs")
        lay = await dk.evaluate("""(() => { const n = document.querySelector('.nav').getBoundingClientRect(), m = document.querySelector('#main').getBoundingClientRect(); return {navLeft: n.left, navW: n.width, navH: n.height, mainLeft: m.left, here: document.querySelector('.nav a[aria-current=page]').dataset.tab}; })()""")
        check("an address with a section in it opens that section after sign-in, and on a wide screen the sections sit at the side", lay["here"] == "songs" and lay["navLeft"] == 0 and lay["navW"] < 260 and lay["mainLeft"] >= lay["navW"] and lay["navH"] > 400, str(lay))
        for name, title in (("today", "Today"), ("reports", "Reports"), ("songs", "Songs"), ("people", "People"), ("tools", "Tools")):
            await tab(dk, name, title); await dk.wait_for_timeout(400)
            if name == "people": await dk.click("details.person summary")
            await dk.screenshot(path=f"{SHOTS}/2{TABS.index(name)}-{name}-wide.png", full_page=True)
        focus = await dk.evaluate("document.activeElement.tagName + ':' + document.activeElement.textContent")
        await dk.keyboard.press("Tab"); await dk.keyboard.press("Tab")
        ring = await dk.evaluate("(() => { const e = document.activeElement, s = getComputedStyle(e); return e.tagName + ' ' + s.outlineStyle + ' ' + parseFloat(s.outlineWidth); })()")
        check("the keyboard works: a skip link comes first, a new section takes the focus to its title, and the focused control shows a ring", skip == "skip" and focus == "H1:Tools" and re.search(r" solid [23]", ring) is not None, f"{skip} / {focus} / {ring}")
        check("no script error, no missing file and no refused style or script on the whole walk", not problems, " | ".join(problems[:5]))

        # ---------- 11. a server that was never given the console's database part ----------
        c = await b.new_context(viewport={"width": 390, "height": 844})
        await c.route("**/config.js*", lambda r: r.fulfill(body=cfg, content_type="application/javascript"))
        await c.route("**/rest/v1/rpc/admin_overview", lambda r: r.fulfill(status=404, content_type="application/json",
              body='{"code":"PGRST202","message":"Could not find the function public.admin_overview without parameters in the schema cache"}'))
        bare = await c.new_page()
        await bare.goto(ADMIN); await sign_in(bare, OWNER, OWNER_PW)
        await until(bare, "/does not know this console yet/.test(document.querySelector('#main').innerText)")
        told = await bare.inner_text("#main")
        check("on a server without the console's database part the owner is told what is missing, in plain words", "admin_console" in told and "docs/ADMIN.md" in told and "schema cache" not in told and "Try again" in told, told[:200])
        await b.close()

    print(f"\n{sum(results)} of {len(results)} admin checks passed")
    sys.exit(0 if all(results) else 1)

TABS = ["today", "reports", "songs", "people", "tools"]
asyncio.run(main())
