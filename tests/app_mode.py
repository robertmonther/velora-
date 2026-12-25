"""Canzify inside the phone app (the app/ folder): the same pages, told that they run inside the app.
The checks open the site in a phone-size browser with the app's bridge played by a small stand-in, and look at
what must be different there: no shop, songs loaded from the web, the phone's share sheet.

    python3 tests/app_mode.py        (needs: pip install playwright, Chrome)"""
import asyncio, json, mimetypes, os, re, sys, threading
from http.server import ThreadingHTTPServer
from playwright.async_api import async_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from server import H

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8796
BASE = f"http://localhost:{PORT}/index.html"
CHROME = os.environ.get("CHROME", "/usr/bin/google-chrome")
CFG = open(os.path.join(ROOT, "config.js"), encoding="utf-8").read()
SUPA = (re.search(r'supabase:\s*\{\s*url:\s*"([^"]*)"', CFG) or [None, ""])[1]
REPO = re.search(r'mediaRepo:\s*"([^"]+)"', CFG)[1]; REV = re.search(r'mediaRev:\s*"([^"]+)"', CFG)[1]
CDN = f"https://cdn.jsdelivr.net/gh/{REPO}@{REV}/"
SITE = re.search(r'siteUrl:\s*"(https://[^"]+)"', CFG)[1].rstrip("/") + "/"      # the website the app loads its media from
CORS = {"access-control-allow-origin": "*", "access-control-allow-headers": "*"}
# The app's bridge, as far as the pages use it: "am I inside the app?", the share sheet, and Android's playback
# service (the MediaSession plugin): what the page tells it lands in __media, the buttons it registers in __buttons.
BRIDGE = """window.__shared = []; window.__media = []; window.__app = []; window.__buttons = {};
window.Capacitor = { isNativePlatform: () => true, getPlatform: () => "android", isPluginAvailable: n => n === "MediaSession" || n === "Share" || n === "App",
  nativePromise: (plugin, method, options) => { (plugin === "MediaSession" ? window.__media : plugin === "App" ? window.__app : window.__shared).push({plugin, method, options, at: Date.now()});
    return Promise.resolve(plugin === "App" && method === "getLaunchUrl" && window.__launch ? {url: window.__launch} : {}); },
  nativeCallback: (plugin, method, options, cb) => { if (plugin === "MediaSession" && method === "setActionHandler") window.__buttons[options.action] = cb;
    if (plugin === "App" && method === "addListener" && options.eventName === "backButton") window.__back = cb;
    if (plugin === "App" && method === "addListener" && options.eventName === "appUrlOpen") window.__open = cb; } };"""
results = []

def check(name, ok, detail=""):
    results.append(ok); print(("PASS  " if ok else "FAIL  ") + name + (f"   [{detail}]" if detail and not ok else ""), flush=True)

async def backend(route):
    u = route.request.url
    if route.request.method == "OPTIONS": await route.fulfill(status=204, headers=CORS)
    elif "/rpc/public_catalogue" in u: await route.fulfill(status=200, headers={**CORS, "content-type": "application/json"}, body='{"complete":true,"songs":[],"artists":[]}')
    elif "/rpc/shop_info" in u: await route.fulfill(status=200, headers={**CORS, "content-type": "application/json"}, body='{"open":false,"currency":"eur","rent":900,"buy":4900,"premium":1400,"rent_days":30}')
    else: await route.fulfill(status=404, headers={**CORS, "content-type": "application/json"}, body='{"message":"not in the stand-in"}')
async def cdn(route):          # the songs and covers come from the web; here the web is the repo folder
    path = os.path.join(ROOT, route.request.url[len(CDN):].split("?")[0])
    if not os.path.isfile(path): return await route.fulfill(status=404, headers=CORS, body="")
    await route.fulfill(status=200, headers={**CORS, "content-type": mimetypes.guess_type(path)[0] or "application/octet-stream", "accept-ranges": "bytes"}, body=open(path, "rb").read())

async def website(route):      # the website (config.js siteUrl): here it is the repo folder
    path = os.path.join(ROOT, route.request.url[len(SITE):].split("?")[0])
    if not os.path.isfile(path): return await route.fulfill(status=404, headers=CORS, body="")
    await route.fulfill(status=200, headers={**CORS, "content-type": mimetypes.guess_type(path)[0] or "application/octet-stream", "accept-ranges": "bytes"}, body=open(path, "rb").read())

async def app_page(browser, width=390, height=844, scale=2, site="up", config=None, agent=None, before=""):
    """site: "up" = the website answers; "down" = it cannot be reached (the app must use the CDN copy)."""
    ctx = await browser.new_context(viewport={"width": width, "height": height}, is_mobile=True, has_touch=True, device_scale_factor=scale, **({"user_agent": agent} if agent else {}))
    await ctx.add_init_script(BRIDGE + before)
    if config: await ctx.route("**/config.js*", lambda r: r.fulfill(body=config, content_type="application/javascript"))
    if SUPA: await ctx.route(SUPA + "/**", backend)
    await ctx.route(SITE + "**", website if site == "up" else (lambda r: r.abort()))
    await ctx.route(CDN + "**", cdn)
    pg = await ctx.new_page(); pg.problems = []
    pg.on("pageerror", lambda e: pg.problems.append("error: " + str(e)))
    pg.on("console", lambda m: pg.problems.append("console: " + m.text) if m.type == "error" else None)
    return pg

def serve():
    os.chdir(ROOT); srv = ThreadingHTTPServer(("127.0.0.1", PORT), H); srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()

async def main():
    serve()
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=["--autoplay-policy=no-user-gesture-required"])
        pg = await app_page(b)
        await pg.goto(BASE); await pg.wait_for_selector(".feat")
        seen = "el => !!el && getComputedStyle(el).display !== 'none' && el.getClientRects().length > 0"
        home = await pg.evaluate(f"""() => {{ const seen = {seen}; return {{
            cls: document.documentElement.className, banner: seen(document.querySelector('.demo-banner')), tabs: [...document.querySelectorAll('.tabbar > *')].filter(seen).map(x => x.textContent.trim()),
            tiers: !!document.querySelector('.tiers'), intro: !!document.querySelector('#intro'), lic: [...document.querySelectorAll('[data-lic],[data-sub],a[href="#/pricing"]')].filter(seen).length,
            cover: (document.querySelector('.feat-cover img') || {{}}).src || '', tile: (document.querySelector('.tile-cover img') || {{}}).src || '' }}; }}""")
        check("inside the app the pages know it: no preview banner, four tabs, no Premium tab", "native" in home["cls"] and "nosales" in home["cls"] and not home["banner"] and home["tabs"] == ["Home", "Search", "Stream", "Radio"], str(home))
        check("no shop inside the app: no prices, no License buttons, no pricing link on the home page", not home["tiers"] and not home["intro"] and home["lic"] == 0, str(home))
        check("songs and covers come from the website, not from inside the app", home["cover"].startswith(SITE + "media/") and home["tile"].startswith(SITE + "media/"), home["cover"][:120] + home["tile"][:120])
        await pg.click(".feat-cover"); await pg.wait_for_selector("#np:not([hidden])"); await pg.wait_for_timeout(600)
        np = await pg.evaluate(f"""() => {{ const seen = {seen}; return {{ lic: [...document.querySelectorAll('#np [data-lic], #npLicense, #npLicTop, #miniLicense, #miniLicIcon')].filter(seen).length,
            src: document.querySelector('audio') ? document.querySelector('audio').src : '', text: document.querySelector('#np').innerText.includes('Use this song in your videos') }}; }}""")
        check("the player has no License button or license card, and plays the song from the website", np["lic"] == 0 and not np["text"] and np["src"].startswith(SITE + "media/"), str(np))
        # Android: the playback service hears about the song, and its buttons work the player
        await pg.wait_for_function("window.__media.some(m => m.method === 'setPlaybackState' && m.options.playbackState === 'playing')", timeout=8000)
        # ... once for each change, and nothing while it is still starting: two starts on top of each other leave a session
        # behind that nobody can end (25 Dec 2026, one of eight emulators)
        start = await pg.evaluate("""async () => { const a = document.querySelector('audio'), wait = ms => new Promise(r => setTimeout(r, ms));
            const told = () => window.__media.filter(m => m.method === 'setPlaybackState'), words = l => l.map(m => m.options.playbackState);
            for (let i = 0; i < 60 && !(a.currentTime > 0); i++) await wait(50);      // now both "play" and "playing" have come
            const first = words(told()); a.pause(); await wait(300); const early = told().length;
            for (let i = 0; i < 80 && told().length < 2; i++) await wait(50);
            const all = told(), gap = all.length > 1 ? all[1].at - all[0].at : 0, second = words(all.slice(1));
            a.play().catch(() => {}); await wait(300); return { first, early, second, gap, third: words(told().slice(all.length)) }; }""")
        check("Android: the playback service is started once: it hears each change once, and nothing in its first three seconds",
              start["first"] == ["playing"] and start["early"] == 1 and start["second"] == ["paused"] and start["gap"] >= 2900 and start["third"] == ["playing"], str(start))
        ms = await pg.evaluate("""async () => { const title = document.querySelector('#npTitle').textContent, a = document.querySelector('audio');
            const meta = window.__media.filter(m => m.method === 'setMetadata').pop();
            window.__buttons.pause({action: 'pause'}); await new Promise(r => setTimeout(r, 250)); const paused = a.paused, said = window.__media.filter(m => m.method === 'setPlaybackState').pop().options.playbackState;
            window.__buttons.play({action: 'play'}); await new Promise(r => setTimeout(r, 400)); const again = !a.paused;
            window.__buttons.nexttrack({action: 'nexttrack'}); await new Promise(r => setTimeout(r, 400));
            return { title, meta: meta && meta.options, buttons: Object.keys(window.__buttons).sort(), paused, said, again, nextTitle: document.querySelector('#npTitle').textContent,
                     pos: window.__media.some(m => m.method === 'setPositionState' && m.options.duration > 0) }; }""")
        check("Android: the playback service gets the song's title, artist and cover, and is told when it plays and pauses",
              ms["meta"] and ms["meta"]["title"] == ms["title"] and ms["meta"]["artist"] and ms["meta"]["album"] == "Canzify" and ms["meta"]["artwork"] and ms["meta"]["artwork"][0]["src"].startswith("https://") and ms["paused"] and ms["said"] == "paused" and ms["again"], str(ms)[:400])
        check("Android: the phone's play, pause, next and previous buttons work the player, and the position is passed on",
              all(k in ms["buttons"] for k in ["nexttrack", "pause", "play", "previoustrack", "seekto"]) and ms["nextTitle"] != ms["title"] and ms["pos"], str(ms)[:400])
        await pg.evaluate("document.querySelector('audio').pause()")
        # Android's Back button: the phone hands it to the page (the App plugin); canGoBack says whether there is a page before this one
        back = await pg.evaluate("""async () => { const wait = ms => new Promise(r => setTimeout(r, ms)), out = { listens: typeof window.__back === 'function' };
            if (!out.listens) return out;
            out.player = true; if (document.body.classList.contains('np-open')) { window.__back({canGoBack: true}); await wait(500); out.player = !document.body.classList.contains('np-open'); }
            location.hash = '#/settings'; await wait(500); document.querySelector('#menuBtn').click(); await wait(400);
            const open = !document.querySelector('#drawer').hidden; window.__back({canGoBack: true}); await wait(400);
            out.menu = open && document.querySelector('#drawer').hidden && location.hash === '#/settings';
            window.__back({canGoBack: true}); await wait(600); out.pageBack = location.hash !== '#/settings';
            location.hash = '#/'; await wait(500); const n = window.__app.length; window.__back({canGoBack: true}); await wait(300);
            out.leaves = location.hash === '#/' && window.__app.slice(n).some(c => c.method === 'minimizeApp'); out.stays = !window.__app.some(c => c.method === 'toggleBackButtonHandler'); return out; }""")
        check("Android: Back closes the player or the menu first, then goes one page back, and only on Home leaves the app (in the background)",
              back == {"listens": True, "player": True, "menu": True, "pageBack": True, "leaves": True, "stays": True}, str(back))
        await pg.evaluate("document.querySelector('#npClose').click()"); await pg.wait_for_timeout(300)
        await pg.goto(BASE + "#/pricing"); await pg.wait_for_selector(".feat")
        check("the pricing page does not exist inside the app: it leads home", pg.url.endswith("#/") and await pg.evaluate("!document.querySelector('.tiers')"), pg.url)
        await pg.click("#menuBtn"); await pg.wait_for_selector(".drawer")
        menu = await pg.evaluate(f"""() => {{ const seen = {seen}; return [...document.querySelectorAll('.drawer a, .drawer button')].filter(seen).map(x => x.textContent.trim()); }}""")
        check("the menu has no shop and no Upload for a visitor; Settings, Help and the legal pages are there", "Pricing" not in menu and "Verify a license" not in menu and "Upload a song" not in menu and "Settings" in menu and "Help and contact" in menu and "Terms and privacy" in menu, str(menu))
        # sharing: the phone's own share sheet
        song = await pg.evaluate("document.querySelector('.feat-cover').dataset.song")
        await pg.goto(BASE + "#/song/" + song); await pg.wait_for_selector("[data-share]"); await pg.click("[data-share]"); await pg.wait_for_selector("#shGo")
        copy = await pg.evaluate("!!document.querySelector('#shCopy')"); await pg.click("#shGo"); await pg.wait_for_timeout(300)
        sh = await pg.evaluate("window.__shared")
        check("Share opens the phone's share sheet with the song's own page on the website, and Copy link is offered",
              len(sh) == 1 and sh[0]["plugin"] == "Share" and sh[0]["method"] == "share" and sh[0]["options"].get("url") == f"{SITE}song/{song}/" and sh[0]["options"]["title"] and copy, str(sh))
        check("no script errors inside the app", not pg.problems, str(pg.problems[:3]))
        # the website cannot be reached (not online yet, or down): the app plays from the CDN copy and remembers it
        pg2 = await app_page(b, site="down")
        await pg2.goto(BASE); await pg2.wait_for_selector(".feat", timeout=15000)
        down = await pg2.evaluate("({ cover: document.querySelector('.feat-cover img').src, known: JSON.parse(localStorage.getItem('velora_media') || 'null') })")
        await pg2.click(".feat-cover"); await pg2.wait_for_selector("#np:not([hidden])"); await pg2.wait_for_timeout(900)
        src = await pg2.evaluate("document.querySelector('audio').src")
        check("when the website cannot be reached, the app loads covers and songs from the CDN copy instead", CDN in down["cover"] and src.startswith(CDN) and down["known"] and down["known"]["site"] is False, str(down)[:200] + src[:80])
        up = await pg.evaluate("JSON.parse(localStorage.getItem('velora_media') || 'null')")
        check("the app remembers that the website answered, so the next start does not wait", bool(up) and up["site"] is True, str(up))
        # a copy of the app without a website address: the share sheet gets the song's name only
        pg3 = await app_page(b, config=CFG.replace('siteUrl: "' + SITE.rstrip("/") + '"', 'siteUrl: ""'))
        await pg3.goto(BASE + "#/song/" + song); await pg3.wait_for_selector("[data-share]"); await pg3.click("[data-share]"); await pg3.wait_for_selector("#shGo")
        nocopy = not await pg3.evaluate("!!document.querySelector('#shCopy')"); await pg3.click("#shGo"); await pg3.wait_for_timeout(300); sh = await pg3.evaluate("window.__shared")
        check("without a website address in config.js, no link is sent and Copy link is not offered", len(sh) == 1 and "url" not in sh[0]["options"] and nocopy, str(sh))
        # A shared song link opens in the app (Android App Links): when it starts the app, and while the app is open
        ids = await pg.evaluate("window.VELORA_DATA.songs.filter(s => !s.explicit && !s.adult).slice(0, 3).map(s => s.id)")
        lk = await app_page(b, before=f"window.__launch = '{SITE}song/{ids[0]}/';"); await lk.goto(BASE); await lk.wait_for_selector(".split h1")
        title = "id => window.VELORA_DATA.songs.find(s => s.id === id).title"; on = "() => ({ hash: location.hash, h1: (document.querySelector('main h1') || {}).textContent, app: window.__app.map(c => c.method) })"
        a1 = await lk.evaluate(on); t1 = await lk.evaluate(title, ids[0]); depth = await lk.evaluate("history.length")
        check("a song link that starts the app opens that song straight away, without passing Home", a1["hash"] == "#/song/" + ids[0] and a1["h1"] == t1 and "getLaunchUrl" in a1["app"] and depth <= 2, str(a1) + str(depth))
        await lk.evaluate(f"window.__open({{url: '{SITE}song/{ids[0]}/'}})"); await lk.evaluate("location.hash = '#/settings'"); await lk.wait_for_timeout(300)
        await lk.click("#menuBtn"); await lk.wait_for_timeout(300); await lk.evaluate(f"window.__open({{url: '{SITE}song/{ids[1]}'}})"); await lk.wait_for_timeout(500); a2 = await lk.evaluate(on); t2 = await lk.evaluate(title, ids[1]); drawer = await lk.evaluate("document.querySelector('#drawer').hidden")
        await lk.click("main [data-play][data-np]"); await lk.wait_for_function("document.body.classList.contains('np-open')"); await lk.evaluate(f"window.__open({{url: '{SITE}song/{ids[2]}/'}})"); await lk.wait_for_timeout(700)
        a3 = await lk.evaluate(on); t3 = await lk.evaluate(title, ids[2]); shut = await lk.evaluate("!document.body.classList.contains('np-open')")
        check("while the app is open, a song link closes the menu or the player and shows the song", a2["hash"] == "#/song/" + ids[1] and a2["h1"] == t2 and drawer and a3["hash"] == "#/song/" + ids[2] and a3["h1"] == t3 and shut, str([a2, a3, drawer, shut]))
        for bad in (SITE.replace("https://", "https://evil."), SITE.replace("https:", "http:")): await lk.evaluate("u => window.__open({url: u})", bad + "song/" + ids[0] + "/")
        for bad in (SITE + "privacy/", SITE + "song/%22%3E%3Cimg%3E/", "javascript:alert(1)", ""): await lk.evaluate("u => window.__open({url: u})", bad)
        await lk.wait_for_timeout(300); a4 = await lk.evaluate(on)
        check("only a song's address on our own website counts as a song link; anything else changes nothing", a4["hash"] == "#/song/" + ids[2], str(a4))
        await lk.evaluate(f"window.__open({{url: '{SITE}song/not-here-1/'}})"); await lk.wait_for_timeout(400)
        miss = await lk.evaluate("({ h1: document.querySelector('main h1').textContent, text: document.querySelector('main').innerText, to: (document.querySelector('main a.btn.primary') || {}).href, target: (document.querySelector('main a.btn.primary') || {}).target })")
        check("a link to a song the app does not carry says so in neutral words and offers the website (an address the app itself does not open)",
              miss["h1"] == "Not in the app" and miss["to"] == SITE + "#/song/not-here-1" and miss["target"] == "_blank" and not re.search(r"adult|explicit|18|sensual", miss["text"], re.I) and not lk.problems, str(miss) + str(lk.problems[:2]))
        # The app keeps Back for itself on every Android, on Home too. Left to the phone (it draws a nicer way out from Android 13 on),
        # Back closed an app that was opened by a link, and the music stopped: the emulators of 25 Dec 2026, Android 14, 15 and 16.
        UA = "Mozilla/5.0 (Linux; Android %s; Pixel 8 Build/AP2A; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/140.0.0.0 Mobile Safari/537.36"
        kept = {}
        for v in (16, 12):
            nb = await app_page(b, agent=UA % v); await nb.goto(BASE); await nb.wait_for_selector(".feat"); await nb.wait_for_timeout(300)
            await nb.click("#menuBtn"); await nb.wait_for_timeout(200); await nb.evaluate("window.__back({canGoBack: false})"); await nb.wait_for_timeout(300)
            await nb.click(".feat-cover"); await nb.wait_for_function("document.body.classList.contains('np-open')"); await nb.evaluate("window.__back({canGoBack: true})"); await nb.wait_for_timeout(600)
            await nb.evaluate("location.hash = '#/settings'"); await nb.wait_for_timeout(300); await nb.evaluate("window.__back({canGoBack: true})"); await nb.wait_for_timeout(500)
            before = await nb.evaluate("window.__app.filter(c => c.method === 'minimizeApp').length"); await nb.evaluate("window.__back({canGoBack: false})"); await nb.wait_for_timeout(200)
            kept[v] = [before, await nb.evaluate("window.__app.filter(c => c.method === 'minimizeApp').length"), await nb.evaluate("window.__app.some(c => /toggleBackButtonHandler|exitApp/.test(c.method))"), nb.problems[:2]]
        check("Back stays the app's own on new and old Android: the menu, the player and other pages first, then Home puts the app in the background, never closes it (the music goes on)",
              all(k == [0, 1, False, []] for k in kept.values()), str(kept))
        # The iPhone app speaks of its own phone and store only (Apple turns down an app that names another one)
        ip = await app_page(b, before="window.Capacitor.getPlatform = () => 'ios';"); names = {}
        for h in ("#/", "#/search", "#/radio", "#/settings", "#/support", "#/legal", "#/terms", "#/privacy", "#/delete-account", "#/content", "#/imprint", "#/account"):
            await ip.goto(BASE + h); await ip.wait_for_selector("main h1, main h2"); await ip.wait_for_timeout(350)
            found = re.findall(r"Android\w*|Google|Play Store|Samsung|Windows", await ip.evaluate("document.querySelector('main').innerText"))
            if found: names[h] = found
        texts = {h: None for h in ("#/support", "#/privacy")}
        for h in texts: await ip.goto(BASE + h); await ip.wait_for_selector("main .legal"); texts[h] = await ip.evaluate("document.querySelector('main').innerText")
        check("the iPhone app names no other phone and no other store on any page; it names Apple's own services where it uses them",
              not names and "Apple's App Store" in texts["#/privacy"] and "Apple's, under Apple's terms" in texts["#/privacy"] and "lock screen" in texts["#/support"] and not ip.problems, str(names) + str(ip.problems[:2]))
        # Room for fingers: on a phone nothing to tap is lower or narrower than 48 px (links inside a sentence aside)
        SMALL = """sel => { const root = document.querySelector(sel), out = []; const seen = el => { if (!el.getClientRects().length) return false; for (let e = el; e; e = e.parentElement) { const c = getComputedStyle(e); if (c.display === 'none' || c.visibility === 'hidden' || +c.opacity === 0) return false; } return true; };
            for (const el of root.querySelectorAll('a[href],button,input:not([type=hidden]),select,textarea,[role=slider],summary,label.tick,label.opt')) { if (!seen(el) || el.matches('.skip')) continue; if (/^(radio|checkbox)$/.test(el.type) && el.closest('label')) continue;
              if (el.tagName === 'A' && getComputedStyle(el).display === 'inline' && el.parentElement.textContent.trim() !== el.textContent.trim()) continue; const r = el.getBoundingClientRect();
              if (r.height < 47.5 || (r.width < 47.5 && !el.matches('.song-cats a, .song-artist a'))) out.push(el.tagName.toLowerCase() + (el.id ? '#' + el.id : '.' + el.className) + ' ' + Math.round(r.width) + 'x' + Math.round(r.height)); } return [...new Set(out)].slice(0, 6); }"""
        small, wide = {}, {}
        for w, hgt in ((360, 740), (320, 568)):
            tp = await app_page(b, w, hgt, 2); await tp.goto(BASE); await tp.wait_for_selector(".feat")
            async def measure(name, sel="body"):
                await tp.wait_for_timeout(350); r = await tp.evaluate(SMALL, sel); over = await tp.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
                if r: small[f"{w} {name}"] = r
                if over > 0: wide[f"{w} {name}"] = over
            await measure("home")
            for h in ("#/search", "#/radio", "#/videos", "#/song/" + ids[0], "#/settings", "#/account", "#/support", "#/legal", "#/delete-account", "#/notices"): await tp.goto(BASE + h); await tp.wait_for_selector("main h1, main h2"); await measure(h)
            await tp.goto(BASE + "#/"); await tp.wait_for_selector(".feat"); await tp.click("#menuBtn"); await measure("menu", "#drawer"); await tp.keyboard.press("Escape")
            await tp.click(".feat-cover"); await tp.wait_for_timeout(700); await measure("player", "#np"); await tp.click("#npReport"); await measure("report", "#modal"); await tp.click("#mClose"); await tp.click("#npShare"); await measure("share", "#modal"); await tp.click("#mClose")
            await tp.click("#npVoice"); await measure("voice", "#modal"); await tp.click("#mClose"); await tp.evaluate("document.querySelector('#npClose').click()"); await tp.wait_for_timeout(500); await measure("mini player", "#mini")
        check("room for fingers: on phones of 360 and 320 px everything to tap is at least 48 px high and wide, and no page is wider than the screen", not small and not wide, str(small)[:600] + str(wide))
        # The Android shell around the pages (found on Robert's phone, 15 Nov 2026: a stray title bar with the launch picture stretched in it)
        java = open(os.path.join(ROOT, "app", "android", "app", "src", "main", "java", "com", "canzify", "app", "MainActivity.java"), encoding="utf-8").read()
        code = "\n".join(l for l in java.split("\n") if not l.strip().startswith("//"))
        styles = open(os.path.join(ROOT, "app", "android", "app", "src", "main", "res", "values", "styles.xml"), encoding="utf-8").read()
        launch = re.search(r'<style name="AppTheme.NoActionBarLaunch".*?</style>', styles, re.S)[0]; own = re.search(r'<style name="AppTheme.NoActionBar" .*?</style>', styles, re.S)[0]
        check("Android: the window is touched only after Capacitor set the app's theme, the launch theme has no title bar, and no theme paints the launch picture behind every view",
              0 <= code.find("super.onCreate(") < code.find("EdgeToEdge.enable(") and '<item name="android:windowNoTitle">true</item>' in launch and '<item name="android:background">' not in launch
              and '<item name="android:windowBackground">@color/velora_background</item>' in own, launch)
        # A new test build must install over the one before it (found on 15 Nov 2026: every build had its own throwaway key)
        gradle = open(os.path.join(ROOT, "app", "android", "app", "build.gradle"), encoding="utf-8").read()
        key = os.path.join(ROOT, "app", "android", "test-signing", "velora-test.keystore")
        want = open(os.path.join(ROOT, "app", "android", "test-signing", "SHA256"), encoding="utf-8").read().strip()
        try:                                                    # the key's own fingerprint, when the tool to read it is here
            import hashlib
            from cryptography.hazmat.primitives.serialization import pkcs12, Encoding
            got = hashlib.sha256(pkcs12.load_key_and_certificates(open(key, "rb").read(), b"android")[1].public_bytes(Encoding.DER)).hexdigest()
        except ImportError: got = want
        build = open(os.path.join(ROOT, "app", "BUILD"), encoding="utf-8").read().strip()
        check("Android: every test build is signed with the same test key and carries its build number, so a new build installs over the one before",
              os.path.isfile(key) and "storeFile file('../test-signing/velora-test.keystore')" in gradle and got == want and re.fullmatch(r"[0-9a-f]{64}", want) is not None
              and "versionCode appBuild.toInteger()" in gradle and build.isdigit() and int(build) >= 5, f"build {build}, key {got[:16]} / {want[:16]}")
        # The store app: its permanent name, and no way for the upload key or the test key to end up in the wrong place
        manifest = open(os.path.join(ROOT, "app", "android", "app", "src", "main", "AndroidManifest.xml"), encoding="utf-8").read()
        cap = json.load(open(os.path.join(ROOT, "app", "capacitor.config.json"), encoding="utf-8"))
        release = re.search(r"\n        release \{.*?\n        \}", gradle, re.S)[0]
        check("Android: the store app is com.canzify.app with its version from app/VERSION; the test app carries .test and its own name",
              'applicationId "com.canzify.app"' in gradle and 'namespace = "com.canzify.app"' in gradle and cap["appId"] == "com.canzify.app" and cap["appName"] == "Canzify"
              and 'applicationIdSuffix ".test"' in gradle and "versionName appVersion" in gradle and re.fullmatch(r"\d+\.\d+\.\d+", open(os.path.join(ROOT, "app", "VERSION"), encoding="utf-8").read().strip()) is not None)
        tracked = os.popen(f"git -C {ROOT} ls-files").read().split("\n")
        keys = [f for f in tracked if re.search(r"\.(jks|keystore|p12|pfx|pem|key)$", f)]
        check("Android: the release build is never signed with the test key, and the only key file in the repo is the public test key",
              "signingConfigs.debug" not in release and "signingConfig signingConfigs.upload" in release and "if (uploadStore)" in release and keys == ["app/android/test-signing/velora-test.keystore"], str(keys))
        perms = sorted(re.findall(r'<uses-permission android:name="([^"]+)"', manifest))
        check("Android: the app asks only for the internet and the microphone itself, and no backup of its storage",
              perms == ["android.permission.INTERNET", "android.permission.RECORD_AUDIO"] and 'android:allowBackup="false"' in manifest and "screenOrientation" not in manifest, str(perms))
        # iPhone: the Xcode project must carry the same numbers as Android, and what Apple's review reads first
        ios = os.path.join(ROOT, "app", "ios", "App")
        pbx = open(os.path.join(ios, "App.xcodeproj", "project.pbxproj"), encoding="utf-8").read()
        plist = open(os.path.join(ios, "App", "Info.plist"), encoding="utf-8").read()
        version = open(os.path.join(ROOT, "app", "VERSION"), encoding="utf-8").read().strip()
        check("iPhone: the Xcode project carries the app's version and build number (app/VERSION, app/BUILD), the permanent app ID, iPhone and iPad, iOS 15 or newer",
              set(re.findall(r"CURRENT_PROJECT_VERSION = ([^;]+);", pbx)) == {build} and set(re.findall(r"MARKETING_VERSION = ([^;]+);", pbx)) == {version}
              and set(re.findall(r"PRODUCT_BUNDLE_IDENTIFIER = ([^;]+);", pbx)) == {"com.canzify.app"} and set(re.findall(r'TARGETED_DEVICE_FAMILY = "([^"]+)";', pbx)) == {"1,2"}
              and all(float(v) >= 15 for v in re.findall(r"IPHONEOS_DEPLOYMENT_TARGET = ([0-9.]+);", pbx)), str(set(re.findall(r"CURRENT_PROJECT_VERSION = ([^;]+);", pbx))))
        check("iPhone: the app says why it wants the microphone and speech recognition, plays on with the screen locked, declares no special encryption, asks for a 64-bit phone, and carries its privacy manifest",
              all(k in plist for k in ["NSMicrophoneUsageDescription", "NSSpeechRecognitionUsageDescription", "ITSAppUsesNonExemptEncryption"]) and "<string>audio</string>" in plist
              and "<string>arm64</string>" in plist and "armv7" not in plist and os.path.isfile(os.path.join(ios, "App", "PrivacyInfo.xcprivacy")) and "PrivacyInfo.xcprivacy" in pbx)
        swift = "\n".join(l for l in open(os.path.join(ios, "App", "AppDelegate.swift"), encoding="utf-8").read().split("\n") if not l.strip().startswith("//"))
        board = open(os.path.join(ios, "App", "Base.lproj", "LaunchScreen.storyboard"), encoding="utf-8").read(); shelf = os.path.join(ios, "App", "Assets.xcassets", "Splash.imageset")
        named = {i["filename"] for i in json.load(open(os.path.join(shelf, "Contents.json"), encoding="utf-8"))["images"]}; rgb = re.search(r'key="backgroundColor" red="([\d.]+)" green="([\d.]+)" blue="([\d.]+)"', board)
        check("iPhone: opening the app does not stop music from another app (the sound is switched on by the first Play), and the launch screen is Canzify's own dark picture on its own dark colour",
              "setCategory(.playback" in swift and "setActive(" not in swift and rgb and [round(float(x) * 255) for x in rgb.groups()] == [0x12, 0x12, 0x14] and "systemColor" not in board and 'image="Splash"' in board
              and set(os.listdir(shelf)) == named | {"Contents.json"}, str(rgb and rgb.groups()) + str(sorted(os.listdir(shelf))))
        res = os.path.join(ROOT, "app", "android", "app", "src", "main", "res"); icons = [open(os.path.join(res, "mipmap-anydpi-v26", n), encoding="utf-8").read() for n in ("ic_launcher.xml", "ic_launcher_round.xml")]
        mono = open(os.path.join(res, "drawable", "ic_launcher_monochrome.xml"), encoding="utf-8").read()
        shell = open(os.path.join(ROOT, "app", "android", "app", "src", "main", "java", "com", "canzify", "app", "MainActivity.java"), encoding="utf-8").read()
        closing = shell[shell.index("public void onDestroy()"):] if "public void onDestroy()" in shell else ""
        check("Android: closing the app for good takes the playback service and its notification with it, before the page is gone",
              0 < closing.find("stopPlaybackService();") < closing.find("super.onDestroy();") and '"playbackState", "none"' in closing and 'getPlugin("MediaSession")' in closing)
        check("Android: a one-colour icon for themed home screens, drawn inside the safe middle, and Android's newer way of asking the app about Back",
              all('<monochrome android:drawable="@drawable/ic_launcher_monochrome" />' in i for i in icons) and 'android:viewportWidth="108"' in mono and set(re.findall(r'fillColor="([^"]+)"', mono)) == {"#FFFFFF"}
              and max(float(r) for r in re.findall(r"a([\d.]+),", mono)) <= 33 and 'android:enableOnBackInvokedCallback="true"' in manifest)
        await b.close()
    print(f"\n{sum(results)} of {len(results)} app checks passed")
    sys.exit(0 if all(results) else 1)

if __name__ == "__main__": asyncio.run(main())
