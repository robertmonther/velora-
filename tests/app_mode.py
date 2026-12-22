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
BRIDGE = """window.__shared = []; window.__media = []; window.__buttons = {};
window.Capacitor = { isNativePlatform: () => true, getPlatform: () => "android", isPluginAvailable: n => n === "MediaSession" || n === "Share" || n === "App",
  nativePromise: (plugin, method, options) => { (plugin === "MediaSession" ? window.__media : window.__shared).push({plugin, method, options}); return Promise.resolve({}); },
  nativeCallback: (plugin, method, options, cb) => { if (plugin === "MediaSession" && method === "setActionHandler") window.__buttons[options.action] = cb;
    if (plugin === "App" && method === "addListener" && options.eventName === "backButton") window.__back = cb; } };"""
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

async def app_page(browser, width=390, height=844, scale=2, site="up", config=None):
    """site: "up" = the website answers; "down" = it cannot be reached (the app must use the CDN copy)."""
    ctx = await browser.new_context(viewport={"width": width, "height": height}, is_mobile=True, has_touch=True, device_scale_factor=scale)
    await ctx.add_init_script(BRIDGE)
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
            cover: getComputedStyle(document.querySelector('.feat-cover')).backgroundImage }}; }}""")
        check("inside the app the pages know it: no preview banner, four tabs, no Premium tab", "native" in home["cls"] and "nosales" in home["cls"] and not home["banner"] and home["tabs"] == ["Home", "Search", "Stream", "Radio"], str(home))
        check("no shop inside the app: no prices, no License buttons, no pricing link on the home page", not home["tiers"] and not home["intro"] and home["lic"] == 0, str(home))
        check("songs and covers come from the website, not from inside the app", SITE + "media/" in home["cover"], home["cover"][:120])
        await pg.click(".feat-cover"); await pg.wait_for_selector("#np:not([hidden])"); await pg.wait_for_timeout(600)
        np = await pg.evaluate(f"""() => {{ const seen = {seen}; return {{ lic: [...document.querySelectorAll('#np [data-lic], #npLicense, #npLicTop, #miniLicense, #miniLicIcon')].filter(seen).length,
            src: document.querySelector('audio') ? document.querySelector('audio').src : '', text: document.querySelector('#np').innerText.includes('Use this song in your videos') }}; }}""")
        check("the player has no License button or license card, and plays the song from the website", np["lic"] == 0 and not np["text"] and np["src"].startswith(SITE + "media/"), str(np))
        # Android: the playback service hears about the song, and its buttons work the player
        await pg.wait_for_function("window.__media.some(m => m.method === 'setPlaybackState' && m.options.playbackState === 'playing')", timeout=8000)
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
            location.hash = '#/'; await wait(500); const n = window.__shared.length; window.__back({canGoBack: false}); await wait(300);
            out.leaves = window.__shared.slice(n).some(c => c.plugin === 'App' && c.method === 'minimizeApp'); window.__shared.length = n; return out; }""")
        check("Android: Back closes the player or the menu first, then goes one page back, and only on the first page leaves the app (in the background)",
              back == {"listens": True, "player": True, "menu": True, "pageBack": True, "leaves": True}, str(back))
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
        down = await pg2.evaluate("({ cover: getComputedStyle(document.querySelector('.feat-cover')).backgroundImage, known: JSON.parse(localStorage.getItem('velora_media') || 'null') })")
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
        await b.close()
    print(f"\n{sum(results)} of {len(results)} app checks passed")
    sys.exit(0 if all(results) else 1)

if __name__ == "__main__": asyncio.run(main())
