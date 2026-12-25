"""Canzify website checks: builds the folder that goes on the web host (scripts/build_site.py) and looks at it the
way three readers do: a browser with scripts, a reader without scripts (a chat app, a store's checker, a search
engine), and a person who mistypes an address.

    python3 tests/site_build.py        (needs: Node, pip install playwright, Chrome)

The folder is served from a small local server at the top of an address, the way the web host serves it."""
import asyncio, functools, html as html_lib, http.server, json, os, re, subprocess, sys, threading
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "tests", "tmp", "site")
TEST = os.path.join(ROOT, "tests", "tmp", "site-test-copy")
PORT = 8811
HOME = f"http://localhost:{PORT}"
CHROME = os.environ.get("CHROME", "/usr/bin/google-chrome")
SONG = "rm-0003"
PAGES = {"/support/": "Help and contact", "/terms/": "Terms of use", "/privacy/": "Privacy policy", "/delete-account/": "Delete your account", "/content/": "Content rules, AI and reports", "/imprint/": "Who we are", "/legal/": "Terms and privacy"}
results = []

def check(name, ok, detail=""):
    results.append(ok); print(("PASS  " if ok else "FAIL  ") + name + (f"   [{detail}]" if detail and not ok else ""), flush=True)
def build(*flags, out=OUT):
    r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "build_site.py"), "--out", out, *flags], capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()
def text(rel, out=OUT): return open(os.path.join(out, rel), encoding="utf-8").read()
def serve(folder):
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
        def send_error(self, code, message=None, explain=None):       # an unknown address gets 404.html, as on the host
            if code == 404 and os.path.exists(os.path.join(folder, "404.html")):
                body = open(os.path.join(folder, "404.html"), "rb").read()
                self.send_response(404); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body); return
            super().send_error(code, message, explain)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), functools.partial(Quiet, directory=folder)); srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start(); return srv

async def main():
    # ---------- 1. the folder itself ----------
    code, said = build("--media")
    check("the site builds, with the songs inside", code == 0 and "plain pages written for https://canzify.com" in said, said[-300:])
    if code != 0: print("\n0 of 1 site checks passed"); sys.exit(1)
    songs = json.load(open(os.path.join(ROOT, "data", "catalogue.json"), encoding="utf-8"))["songs"]
    names = sorted(os.listdir(OUT))
    stray = [os.path.join(dp, f) for dp, _, fs in os.walk(OUT) for f in fs if re.search(r"\.(md|sql|py|mjs|ts|sh|yml|yaml|lock|log|env)$", f) or (f.startswith(".") and f != ".htaccess")]
    check("only the site's own files are in the folder: no notes, tests, scripts or database files", not stray and not any(n in names for n in ("tests", "docs", "supabase", "app", "scripts", "HANDOFF.md")), str(stray[:5]))
    adm = text("admin/index.html")
    check("the owner's console is in the folder as its own page, closed to search engines, and the phone app's bundle leaves it out",
          sorted(os.listdir(os.path.join(OUT, "admin"))) == ["admin.css", "admin.js", "index.html", "manifest.json"] and 'name="robots" content="noindex,nofollow"' in adm
          and "admin" not in text("sitemap.xml") and "admin" not in text("robots.txt") and "admin" not in open(os.path.join(ROOT, "app", "build-www.mjs"), encoding="utf-8").read())
    # The page names its scripts twice: first in the head, so that they are all asked for at once, then at the end, where they run.
    twice = []
    for rel in ("index.html", f"song/{SONG}/index.html", "privacy/index.html"):
        h = text(rel); ahead = re.findall(r'<link rel="preload" href="([^"]+)" as="script">', h); run = [s for s in re.findall(r'<script src="([^"]+)"></script>', h) if s != "/plain.js"]
        first = h.index('<script src="/plain.js"></script>')
        if not (len(run) == 4 and ahead == run and all(h.index(f'<link rel="preload" href="{a}"') < first for a in ahead) and 0 < h.index('<link rel="stylesheet"') < first): twice.append((rel, ahead, run))
    check("every page asks for its scripts and its styles at once, before anything runs, under the same addresses it runs them from", not twice, str(twice)[:300])
    keys = []
    for dp, _, fs in os.walk(OUT):
        for f in fs:
            if f.endswith((".js", ".html", ".json", ".css", ".txt", ".xml", ".htaccess")):
                s = open(os.path.join(dp, f), encoding="utf-8", errors="replace").read()
                if re.search(r"sk_(live|test)_[0-9A-Za-z]{10,}|rk_(live|test)_[0-9A-Za-z]{10,}|whsec_[0-9A-Za-z]{10,}|sb_secret_[0-9A-Za-z_-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY-----", s): keys.append(f)
    check("no secret key in any file of the site", not keys, str(keys))
    home = text("index.html")
    check("the home page is open to search engines and names its own address and share picture", "noindex" not in home and '<link rel="canonical" href="https://canzify.com/">' in home and 'og:image" content="https://canzify.com/assets/share/canzify-1200x630.jpg"' in home and os.path.exists(os.path.join(OUT, "assets/share/canzify-1200x630.jpg")))
    cfg = text("config.js")
    check("the built site plays from its own media folder", 'mediaFrom: "site"' in cfg and os.path.exists(os.path.join(OUT, songs[0]["audio"])))
    robots = text("robots.txt"); smap = text("sitemap.xml"); locs = re.findall(r"<loc>([^<]+)</loc>", smap)
    there = all(os.path.exists(os.path.join(OUT, l.replace("https://canzify.com/", ""), "index.html")) for l in locs)
    check("robots.txt lets search engines in and points to a sitemap whose every address exists", "Allow: /" in robots and "Disallow" not in robots and "Sitemap: https://canzify.com/sitemap.xml" in robots and len(locs) == 1 + len(songs) + len(PAGES) and there, f"{len(locs)} addresses")
    ht = text(".htaccess")
    check("the server settings carry https, the safety headers, the 404 page and the permission the app needs for covers", all(w in ht for w in ("RewriteCond %{HTTPS} !=on", "frame-ancestors 'none'", "Strict-Transport-Security", "ErrorDocument 404 /404.html", "Access-Control-Allow-Origin")))
    links = json.loads(text(".well-known/assetlinks.json")); man = open(os.path.join(ROOT, "app", "android", "app", "src", "main", "AndroidManifest.xml"), encoding="utf-8").read()
    flt = (re.search(r'<intent-filter android:autoVerify="true">.*?</intent-filter>', man, re.S) or [""])[0]; prints = [p for l in links for p in l["target"]["sha256_cert_fingerprints"]]
    gradle = open(os.path.join(ROOT, "app", "android", "app", "build.gradle"), encoding="utf-8").read(); testkey = open(os.path.join(ROOT, "app", "android", "test-signing", "SHA256"), encoding="utf-8").read().strip().lower()
    check("song links open in the Android app: the site names the store app and its certificates (never the public test key), and the app asks for this site's /song/ addresses only",
          [(l["relation"], l["target"]["namespace"], l["target"]["package_name"]) for l in links] == [(["delegate_permission/common.handle_all_urls"], "android_app", re.search(r'applicationId "([^"]+)"', gradle)[1])]
          and prints and all(re.fullmatch(r"([0-9A-F]{2}:){31}[0-9A-F]{2}", p) and p.replace(":", "").lower() != testkey for p in prints)
          and re.findall(r'<data android:(\w+)="([^"]+)" />', flt) == [("scheme", "https"), ("host", "canzify.com"), ("pathPrefix", "/song/")] and all(w in flt for w in ("action.VIEW", "category.DEFAULT", "category.BROWSABLE")), str(links)[:300] + flt[:200])
    bad = []
    for s in songs:
        h = text(f"song/{s['id']}/index.html"); m = re.search(r'<script type="application/ld\+json">(.*?)</script>', h, re.S)
        try: d = json.loads(m.group(1))
        except Exception: d = {}
        img = re.search(r'og:image" content="https://canzify\.com/([^"]+)"', h)
        named = html_lib.unescape((re.search(r"<title>(.*?)</title>", h) or ["", ""])[1])
        ok = named.startswith(s["title"]) and named.endswith("· Canzify") and d.get("@type") == "MusicRecording" and d.get("name") == s["title"] and img and os.path.exists(os.path.join(OUT, img.group(1))) \
            and f'<link rel="canonical" href="https://canzify.com/song/{s["id"]}/">' in h and '<script src="/plain.js"></script>' in h and "noindex" not in h and 'src="/app.js' in h and '<div class="plain">' in h
        if not ok: bad.append(s["id"])
    check("every bundled song has its own page: its name, its cover for the share card, facts for search engines", not bad, str(bad))
    shop = {}
    for dp, _, fs in os.walk(OUT):
        for f in fs:
            if f.endswith(".html"):
                h = re.sub(r"<symbol\b.*?</symbol>", "", open(os.path.join(dp, f), encoding="utf-8").read(), flags=re.S)
                m = re.search(r"data-shop|demo-banner|Pricing|Premium|Verify a license|License this song|Prototype preview|Checkout|€", h)
                if m: shop[os.path.relpath(os.path.join(dp, f), OUT)] = m.group(0)
    check("while the shop is off, no page of the built site carries a word of it, not even hidden in the file", not shop, str(list(shop.items())[:4]))
    check("every page names a real icon file, and it is in the folder", os.path.getsize(os.path.join(OUT, "favicon.ico")) > 500 and 'href="/favicon.ico"' in home and 'href="/favicon.ico"' in text(f"song/{SONG}/index.html"))
    with_words = [s for s in songs if s.get("lyrics")]
    lyr = text(f"song/{SONG}/index.html")
    first = next(l[1] for l in next(s for s in songs if s["id"] == SONG)["lyrics"] if l[1])
    check("a song's page carries its lyrics as plain text", first in lyr and len(with_words) > 0, first)

    # ---------- 2. a browser, with scripts ----------
    srv = serve(OUT)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME)
        problems = []
        c = await b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=2)
        # the built site names the real server; here a stand-in answers "no uploaded songs", so nothing leaves this machine
        async def stand_in(route):
            await route.fulfill(status=200, content_type="application/json", body='{"complete":true,"songs":[],"artists":[],"hidden":[]}' if "public_catalogue" in route.request.url else "{}")
        await c.route(re.compile(r"^https://[a-z0-9]+\.supabase\.co/"), stand_in)
        pg = await c.new_page()
        pg.on("pageerror", lambda e: problems.append("error: " + str(e)))
        pg.on("console", lambda m: problems.append("console: " + m.text) if m.type == "error" else None)
        failed = []
        pg.on("response", lambda r: failed.append(f"{r.status} {r.url}") if r.status >= 400 and "/__" not in r.url and "supabase" not in r.url else None)
        title = next(s for s in songs if s["id"] == SONG)["title"]
        await pg.goto(f"{HOME}/song/{SONG}/"); await pg.wait_for_selector("#main [data-report]")
        where = await pg.evaluate("location.pathname + location.hash")
        cover = await pg.evaluate("(() => { const i = document.querySelector('#main img, #main [style*=\"background-image\"]'); return i ? (i.currentSrc || i.getAttribute('style') || '') : ''; })()")
        icon = await pg.evaluate("(() => { const u = document.querySelector('#menuBtn svg'); const r = u.getBoundingClientRect(); return r.width > 10 && r.height > 10; })()")
        twice = await pg.evaluate("[document.querySelectorAll('#main .plain').length, document.querySelectorAll('#main h1').length, document.documentElement.classList.contains('js')]")
        check("with scripts the page's plain text is not shown beside the app's own page", twice == [0, 1, True], str(twice))
        check("a song's plain address opens the app on that song", where == f"/#/song/{SONG}" and title in await pg.inner_text("#main h1") and icon, f"{where} | {cover[:80]}")
        await pg.screenshot(path=os.path.join(ROOT, "tests", "tmp", "site-song.png"))
        await pg.click("#main [data-play]"); await pg.wait_for_function("() => { const a = document.querySelector('#audio'); return a && a.currentTime > 0.3 && !a.paused; }", timeout=20000)
        src = await pg.evaluate("document.querySelector('#audio').currentSrc")
        check("the song plays from the site's own folder", src.startswith(f"{HOME}/media/audio/"), src)
        await pg.evaluate("document.querySelector('#audio').pause()")
        seen = {}
        for at, name in PAGES.items():
            await pg.goto(f"{HOME}{at}"); await pg.wait_for_selector("#main h1"); await pg.wait_for_timeout(400)
            seen[at] = [await pg.evaluate("location.pathname + location.hash"), (await pg.inner_text("#main h1")).strip()]
        check("help and every rules page open inside the app from their plain addresses", all(v == ["/#" + at.rstrip("/"), PAGES[at]] for at, v in seen.items()), str({k: v for k, v in seen.items() if v != ["/#" + k.rstrip("/"), PAGES[k]]}))
        await pg.goto(f"{HOME}/"); await pg.wait_for_selector("#main [data-song]")
        check("the home page shows the songs", len(await pg.query_selector_all("#main [data-song]")) > 5)
        await pg.goto(f"{HOME}/admin/"); await pg.wait_for_selector("#siEmail")
        door = await pg.evaluate("({nav: !!document.querySelector('.nav'), words: document.body.innerText, title: document.title})")
        check("the console's address shows a visitor a sign-in form and nothing of the catalogue's back room", not door["nav"] and "Sign in" in door["words"] and "Reports" not in door["words"] and door["title"].startswith("Admin"), door["words"][:160].replace("\n", " / "))
        check("no script error and no missing file on the way", not problems and not failed, " | ".join((problems + failed)[:4]))
        # one file that comes late holds up none of the others: the last script is asked for before the first one has come
        slow = await b.new_context(viewport={"width": 390, "height": 844}); order = []; await slow.route(re.compile(r"^https://[a-z0-9]+\.supabase\.co/"), stand_in)
        async def late(route): await asyncio.sleep(1.5); order.append("config.js came"); await route.continue_()
        await slow.route(re.compile(r"/config\.js"), late); sp = await slow.new_page(); sp.on("request", lambda q: order.append("app.js asked") if re.search(r"/app\.js", q.url) else None)
        await sp.goto(f"{HOME}/"); await sp.wait_for_selector("#main [data-song]"); await slow.close()
        check("a script that comes late does not hold up the asking for the others", order[:2] == ["app.js asked", "config.js came"] and order.count("app.js asked") == 1, str(order))
        r = await pg.goto(f"{HOME}/no-such-page/"); gone = await pg.inner_text("body")
        check("a mistyped address gets a small page that leads home", r.status == 404 and "This page is not here" in gone and await pg.evaluate("!!document.querySelector('a[href=\"/\"]')"), gone[:120])

        # ---------- 3. a reader without scripts ----------
        n = await b.new_context(java_script_enabled=False, viewport={"width": 390, "height": 844})
        np = await n.new_page()
        await np.goto(f"{HOME}/song/{SONG}/"); st = await np.inner_text("main")
        audio = await np.get_attribute("main audio", "src")
        check("without scripts a song's page still shows its name, its lyrics and a plain player", title in st and first in st and bool(audio) and os.path.exists(os.path.join(OUT, audio.lstrip("/"))), st[:160].replace("\n", " / "))
        await np.goto(f"{HOME}/privacy/"); pv = await np.inner_text("main")
        check("without scripts the privacy policy is readable at its own address", "Privacy policy" in pv and "Supabase" in pv and "Last updated: " in pv and len(pv) > 2500, str(len(pv)))
        await np.goto(f"{HOME}/delete-account/"); da = await np.inner_text("main")
        check("without scripts the delete-account page gives the steps and the email address", "Delete my account" in da and "support@canzify.com" in da, da[:200].replace("\n", " / "))
        links = await np.evaluate("[...document.querySelectorAll('main a[href^=\"/\"]')].map(a => a.getAttribute('href'))")
        dead = [l for l in links if not l.startswith("/#") and not (os.path.isfile(os.path.join(OUT, l.strip("/"))) or os.path.exists(os.path.join(OUT, l.strip("/"), "index.html") if l != "/" else os.path.join(OUT, "index.html")))]
        check("every link on a plain page leads somewhere", bool(links) and not dead, str(dead))
        await np.goto(f"{HOME}/"); hm = await np.inner_text("main")
        whole = await np.evaluate("document.body.innerText")
        check("without scripts no shop word shows either (the shop's links are hidden in the page itself)", not re.search(r"Pricing|Premium|License this song|Verify a license|Prototype|€", whole), str(re.findall(r"Pricing|Premium|License this song|Verify a license|Prototype|€", whole)[:5]))
        check("without scripts the home page lists every song with a link to its page", all(s["title"] in hm for s in songs) and "Help and rules" in hm, hm[:160].replace("\n", " / "))
        await b.close()
    srv.shutdown()

    # ---------- 4. a test copy stays out of search engines ----------
    code, said = build("--preview", out=TEST)
    t = text("index.html", TEST)
    check("a test copy keeps search engines out, in its pages and its robots.txt", code == 0 and 'name="robots" content="noindex"' in t and "Disallow: /" in text("robots.txt", TEST) and 'name="robots" content="noindex"' in text(f"song/{SONG}/index.html", TEST) and not os.path.exists(os.path.join(TEST, "media")), said[-200:])

    print(f"\n{sum(results)} of {len(results)} site checks passed")
    sys.exit(0 if all(results) else 1)

asyncio.run(main())
