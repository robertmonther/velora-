"""The phone app is the clean edition: songs for adults stay on the website only (Robert's rule, 22 Dec 2026).

These checks build the app's pages (node app/build-www.mjs) and prove three things:
  1. the built folder holds nothing of a song for adults: no name, number, lyric, cover address, category or word;
  2. the built app, opened in a phone-size browser with the app's bridge, shows and plays only the other songs,
     and refuses a song for adults that the server sends later;
  3. the second lock holds by itself: the site's own files, told that they run inside the app, do the same.
The website is untouched: it still has every song.

    python3 tests/app_clean.py        (needs: node, pip install playwright, Chrome)"""
import asyncio, json, os, re, subprocess, sys, threading
from functools import partial
from http.server import ThreadingHTTPServer
from playwright.async_api import async_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from server import H
import app_mode as A

ROOT = A.ROOT; WWW = os.path.join(ROOT, "app", "www"); PORT_APP, PORT_SITE = 8797, 8798
results = []
def check(name, ok, detail=""):
    results.append(bool(ok)); print(("PASS  " if ok else "FAIL  ") + name + (f"   [{detail}]" if detail and not ok else ""), flush=True)

def data_of(path, name):
    """The object a data file sets on window (the files are written as  window.NAME=<JSON>;  or as plain script)."""
    out = subprocess.run(["node", "-e", "const vm=require('vm'),fs=require('fs');const b={window:{}};vm.runInNewContext(fs.readFileSync(process.argv[1],'utf8'),b);"
                          "process.stdout.write(JSON.stringify(b.window[process.argv[2]]))", path, name], capture_output=True, text=True, check=True).stdout
    return json.loads(out)

FULL = json.load(open(os.path.join(ROOT, "data", "catalogue.json"), encoding="utf-8"))
ADULT_CATS = {c["name"] for c in FULL["categories"] if c.get("adult")}
def for_adults(s): return bool(s.get("adult") or s.get("explicit") or ADULT_CATS & {s.get("genre"), s.get("mood"), *s.get("tags", [])})
OUT = [s for s in FULL["songs"] if for_adults(s)]; KEEP = [s for s in FULL["songs"] if not for_adults(s)]

# What the server sends after the app is installed: one song for everyone and three for adults (each marked differently).
MEDIA = A.SUPA + "/storage/v1/object/public/media/"
def remote(i, title, **kw): return {"id": f"up-{i}", "title": title, "genre": "Pop", "tags": ["Playful"], "mood": "Playful", "language": "English", "duration": 120,
                                    "audio": MEDIA + f"up-{i}.mp3", "sections": [{"name": "Start", "start": 0}], **kw}
SERVER = {"complete": True, "artists": [], "songs": [remote(1, "Server Song For Everyone"), remote(2, "Server Song Marked Adult", adult=True),
          remote(3, "Server Song Marked Explicit", explicit=True), remote(4, "Server Song In An Adult Category", tags=["Sensual"])]}

async def backend(route):
    u = route.request.url
    if route.request.method == "OPTIONS": await route.fulfill(status=204, headers=A.CORS)
    elif "/rpc/public_catalogue" in u: await route.fulfill(status=200, headers={**A.CORS, "content-type": "application/json"}, body=json.dumps(SERVER))
    else: await A.backend(route)

async def page(browser, port):
    pg = await A.app_page(browser)
    if A.SUPA: await pg.context.unroute(A.SUPA + "/**"); await pg.context.route(A.SUPA + "/**", backend)
    pg.base = f"http://localhost:{port}/index.html"
    return pg

SEEN = "el => !!el && getComputedStyle(el).display !== 'none' && el.getClientRects().length > 0"
async def text_of(pg, hash_, wait="main"):
    await pg.goto(pg.base + hash_); await pg.wait_for_selector(wait); await pg.wait_for_timeout(500)
    return await pg.evaluate("document.querySelector('main').innerText")

async def looks(pg, label):
    """The same questions for the built app and for the site's files told that they are the app."""
    await pg.goto(pg.base); await pg.wait_for_selector(".feat"); await pg.wait_for_timeout(900)
    titles = await pg.evaluate("[...new Set([...document.querySelectorAll('[data-song]')].map(e => e.dataset.song))]")
    home = await pg.evaluate("document.body.innerText")
    out_ids = {s["id"] for s in OUT}; out_titles = [s["title"] for s in OUT]
    check(f"{label}: the home page lists no song for adults, and shows no adult category, E mark or 18+ mark",
          not (set(titles) & out_ids) and not any(t in home for t in out_titles) and not any(c in home for c in ADULT_CATS)
          and await pg.evaluate("!document.querySelector('.e-badge, .a18')"), str(sorted(set(titles) & out_ids))[:200])
    check(f"{label}: the song the server sends for everyone is there; the three it sends for adults are not",
          "up-1" in titles and not ({"up-2", "up-3", "up-4"} & set(titles)) and "Server Song Marked" not in home and "Adult Category" not in home, str(titles)[:300])
    t = await text_of(pg, "#/song/" + OUT[0]["id"]); neutral = lambda t: "Not in the app" in t and "Open the website" in t and not re.search(r"adult|explicit|sensual|18", t, re.I)
    check(f"{label}: the page of a song for adults does not exist in the app: it says so in neutral words and names nothing of the song", neutral(t) and OUT[0]["title"] not in t and OUT[0]["id"] not in t, t[:160])
    t = await text_of(pg, "#/song/up-2")
    check(f"{label}: the page of an adult song from the server does not exist either", neutral(t) and "Server Song" not in t, t[:160])
    adult_id = next(c["id"] for c in FULL["categories"] if c.get("adult"))
    t = await text_of(pg, "#/genre/" + adult_id)
    check(f"{label}: the adult category has no page", "Category not found" in t, t[:120])
    gone_artist = next((a["id"] for a in FULL.get("artists", []) if not any(s.get("artist") == a["id"] for s in KEEP)), None)
    if gone_artist:
        t = await text_of(pg, "#/artist/" + gone_artist)
        check(f"{label}: an artist with only songs for adults has no page", "Artist not found" in t, t[:120])
    t = await text_of(pg, "#/search")
    check(f"{label}: Browse offers no adult category", not any(c in t for c in ADULT_CATS), t[:200])
    await pg.fill("#libq", "sensual"); await pg.wait_for_timeout(700)
    t = await pg.evaluate("document.querySelector('main').innerText")
    check(f"{label}: searching for an adult word finds nothing", "No results" in t and not any(x in t for x in out_titles), t[:200])
    t = await text_of(pg, "#/radio")
    slots = await pg.evaluate("[...document.querySelectorAll('.schedule .slot')].map(e => e.innerText.replace(/\\s+/g, ' '))")
    check(f"{label}: the radio has the app's own six slots, none for adults, and what is on air is not a song for adults",
          len(slots) == 6 and not any(c in t for c in ADULT_CATS) and not any(x in t for x in out_titles) and "After Dark" not in t, " | ".join(slots)[:300])
    tl = await pg.evaluate("""() => { const ids = new Set(); for (const e of document.querySelectorAll('main [data-song], main .srow')) { const id = e.dataset && e.dataset.song; if (id) ids.add(id); } return [...ids]; }""")
    check(f"{label}: nothing listed on the radio page is a song for adults", not (set(tl) & out_ids), str(tl)[:200])
    t = await text_of(pg, "#/settings")
    check(f"{label}: Settings has no switch for explicit songs and no age question, and still has privacy and the account",
          "Explicit songs" not in t and "Adult songs" not in t and "Your privacy" in t and "Account" in t and "explicit" not in t.lower(), t[:300])
    t = await text_of(pg, "#/terms", "article.legal")
    t2 = await text_of(pg, "#/support", "article.legal"); t3 = await text_of(pg, "#/content", "article.legal"); t4 = await text_of(pg, "#/privacy", "article.legal")
    said = "The phone app has no songs with explicit lyrics and no songs made for adults."
    check(f"{label}: the rules and the help inside the app say what the app carries, and point at no switch that is not there",
          said in t and said in t2 and said in t3 and "Hide explicit songs" not in t2 and "E” mark" not in t + t2 + t3 and "explicit songs, voice" not in t4, (t + t2)[:200])
    check(f"{label}: no script errors", not pg.problems, str(pg.problems[:3]))

async def main():
    # ---- 1. the built folder ----
    b = subprocess.run(["node", os.path.join(ROOT, "app", "build-www.mjs")], capture_output=True, text=True)
    check("the app's pages build, and the build says how many songs it left out", b.returncode == 0 and f"{len(KEEP)} songs inside, {len(OUT)} for adults left out" in b.stdout, (b.stdout + b.stderr)[-300:])
    if b.returncode != 0: print(f"\n{sum(results)} of {len(results)} clean-edition checks passed"); sys.exit(1)
    cat = data_of(os.path.join(WWW, "data", "catalogue.js"), "VELORA_DATA")
    check("the app's catalogue holds exactly the songs that are not for adults, in the site's order",
          [s["id"] for s in cat["songs"]] == [s["id"] for s in KEEP] and len(OUT) > 0 and len(KEEP) > 0 and not any(for_adults(s) for s in cat["songs"]), f"{len(cat['songs'])} songs")
    check("the app's catalogue has no adult category and no artist without a song; it keeps only the names of the adult categories, to refuse them",
          not any(c.get("adult") or c["name"] in ADULT_CATS for c in cat["categories"]) and all(any(s.get("artist") == a["id"] for s in cat["songs"]) for a in cat["artists"])
          and set(cat.get("adultCats", [])) == ADULT_CATS, str([a["id"] for a in cat["artists"]]))
    files = [os.path.join(d, f) for d, _, fs in os.walk(WWW) for f in fs if re.search(r"\.(js|json|html|css|txt|svg|xml|webmanifest)$", f)]
    blob = {os.path.relpath(f, WWW): open(f, encoding="utf-8", errors="replace").read() for f in files}
    left = []
    for s in OUT:
        marks = [s["id"]] + [s[k] for k in ("audio", "art", "video", "poster", "clip") if isinstance(s.get(k), str) and s.get(k)]
        marks += [l[1] for l in (s.get("lyrics") or []) if isinstance(l[1], str) and len(l[1]) >= 24 and not any(l[1] == k[1] for c in KEEP for k in (c.get("lyrics") or []))][:6]
        left += [(m[:40], n) for m in marks for n, t in blob.items() if m in t or json.dumps(m)[1:-1] in t]
        left += [(s["title"], n) for n, t in blob.items() if n.startswith("data") and json.dumps(s["title"])[1:-1] in t and not any(k["title"] == s["title"] for k in KEEP)]
    check("no file of the app holds the number, the name, a lyric line or a media address of a song for adults", not left, str(left[:4]))
    words = data_of(os.path.join(WWW, "data", "voice-words.js"), "VELORA_VOICE_WORDS"); site_words = data_of(os.path.join(ROOT, "data", "voice-words.js"), "VELORA_VOICE_WORDS")
    gone_moods = [m for m in site_words["moods"] if set(m["play"]) <= ADULT_CATS]
    said = [w for m in gone_moods for w in m.get("en", []) + m.get("ar", []) if len(w) > 3]
    wtext = blob["data/voice-words.js"]
    still = [w for w in said if json.dumps(w)[1:-1] in json.dumps([m for m in words["moods"]], ensure_ascii=True)]
    check("the microphone's words: the adult mood is gone with every word people say for it, in English and in Arabic; the other moods are all there",
          gone_moods and not any(ADULT_CATS & set(m["play"]) for m in words["moods"]) and not still and len(words["moods"]) == len(site_words["moods"]) - len(gone_moods)
          and len(wtext) > 5000, str(still[:5]))
    cfg = data_of(os.path.join(WWW, "config.js"), "VELORA_CONFIG"); site_cfg = data_of(os.path.join(ROOT, "config.js"), "VELORA_CONFIG")
    hours = sorted((r["from"], r["to"]) for r in cfg["radio"])
    check("the app's settings carry the app's own radio (24 hours, no adult category, every slot with songs), no age question, and the same server and website as the site",
          cfg["radio"] == site_cfg["app"]["radio"] and hours[0][0] == 2 and hours[-1][1] == 26 and all(a[1] == b[0] for a, b in zip(hours, hours[1:]))
          and not any(ADULT_CATS & set(r["cats"]) for r in cfg["radio"]) and all(any(s["genre"] in r["cats"] or set(s.get("tags", [])) & set(r["cats"]) for s in KEEP) for r in cfg["radio"])
          and cfg["ageGate"] is False and cfg["supabase"] == site_cfg["supabase"] and cfg["siteUrl"] == site_cfg["siteUrl"] and cfg["app"]["sales"] is False and cfg["sales"] is False, str(hours))
    tax = data_of(os.path.join(WWW, "data", "taxonomy.js"), "VELORA_TAXONOMY")
    check("the upload form's lists inside the app offer no adult mood, and the full catalogue file is not inside",
          not any(m.get("adult") or m["name"] in ADULT_CATS for m in tax.get("moods", [])) and not os.path.exists(os.path.join(WWW, "data", "catalogue.json")))
    site_cat = data_of(os.path.join(ROOT, "data", "catalogue.js"), "VELORA_DATA")
    check("the website is untouched: its catalogue still has every song, its radio and its adult category",
          len(site_cat["songs"]) == len(FULL["songs"]) and any(c.get("adult") for c in site_cat["categories"]) and any(ADULT_CATS & set(r["cats"]) for r in site_cfg["radio"]))

    # ---- 2 and 3. the pages ----
    for port, folder in ((PORT_APP, WWW), (PORT_SITE, ROOT)):
        srv = ThreadingHTTPServer(("127.0.0.1", port), partial(H, directory=folder)); srv.daemon_threads = True
        threading.Thread(target=srv.serve_forever, daemon=True).start()
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path=A.CHROME, args=["--autoplay-policy=no-user-gesture-required"])
        pg = await page(br, PORT_APP); await looks(pg, "built app")
        # it plays: the first song of the home page starts, from the website, and the queue after it is clean too
        await pg.goto(pg.base); await pg.wait_for_selector(".feat"); await pg.click(".feat-cover"); await pg.wait_for_selector("#np:not([hidden])"); await pg.wait_for_timeout(1200)
        st = await pg.evaluate("({ src: document.querySelector('audio').src, title: document.querySelector('#npTitle').textContent })")
        check("built app: a song plays, from the website, and it is one of the songs that are not for adults",
              st["src"].startswith(A.SITE + "media/") and st["title"] in [s["title"] for s in KEEP] + ["Server Song For Everyone"], str(st))
        await pg.context.close()
        pg = await page(br, PORT_SITE); await looks(pg, "second lock (the site's files told they are the app)")
        await pg.context.close()
        # the website itself, in a plain browser: every song is still there, with the adult category and the switch
        ctx = await br.new_context(viewport={"width": 390, "height": 844})
        if A.SUPA: await ctx.route(A.SUPA + "/**", A.backend)
        w = await ctx.new_page(); await w.goto(f"http://localhost:{PORT_SITE}/index.html#/search"); await w.wait_for_selector("main"); await w.wait_for_timeout(700)
        browse = await w.evaluate("document.querySelector('main').innerText")
        await w.goto(f"http://localhost:{PORT_SITE}/index.html#/settings"); await w.wait_for_timeout(600); sett = await w.evaluate("document.querySelector('main').innerText")
        await w.goto(f"http://localhost:{PORT_SITE}/index.html#/song/" + OUT[0]["id"]); await w.wait_for_timeout(700); sp = await w.evaluate("document.querySelector('main').innerText")
        check("the website in a plain browser still has the adult category, the switch for explicit songs and the page of every song",
              all(c in browse for c in ADULT_CATS) and "Explicit songs" in sett and OUT[0]["title"] in sp, browse[:120])
        await br.close()
    # each phone's copy carries its own open-source notices: every part it ships, and no part of the other phone's app
    note = lambda: open(os.path.join(WWW, "vendor", "THIRD-PARTY-NOTICES.txt"), encoding="utf-8").read(); droid = note()
    ios = subprocess.run(["node", "build-www.mjs", "--ios"], cwd=os.path.join(ROOT, "app"), capture_output=True, text=True); apple = note() if ios.returncode == 0 else ios.stderr
    back = subprocess.run(["node", "build-www.mjs"], cwd=os.path.join(ROOT, "app"), capture_output=True, text=True)
    both = ("Supabase", "lamejs", "Inter", "Playfair", "Capacitor", "Capgo", "Apache Cordova")
    check("each phone's app lists its own open-source parts: AndroidX and Kotlin on Android, none of it (and no other phone's name) on the iPhone",
          back.returncode == 0 and all(w in droid and w in apple for w in both) and all(w in droid for w in ("AndroidX", "Kotlin", "cordova-android")) and not re.search("android|kotlin|google play", apple, re.I) and "cordova-ios" in apple, apple[-200:])
    print(f"\n{sum(results)} of {len(results)} clean-edition checks passed")
    sys.exit(0 if all(results) else 1)

if __name__ == "__main__": asyncio.run(main())
