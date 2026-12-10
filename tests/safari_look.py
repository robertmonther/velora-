"""Looks at the built website in WebKit, the engine of Safari: what an iPhone, an iPad and a Mac show.

    python3 tests/safari_look.py        (needs: Node, pip install playwright pillow, python -m playwright install webkit)

The other checks use Chrome. Safari is the browser of every iPhone and iPad, and it differs where a music site
lives: it plays a song only from a server that can send a part of a file, and only after a tap. So this check
builds the site, serves it the way the host does (parts of files included), and on each screen size opens the
home page, a song's own address, the player with the song playing (small bar and full player), the browse page, a
genre, an artist, the radio, the videos, settings, the plain pages of rules and help, the open-source notices and the
account page. It writes PASS or FAIL lines and a few sheets of pictures into tests/tmp/safari-look.

It is run on GitHub's Mac machines (.github/workflows/safari-look.yml), where WebKit plays MP3 as Safari does;
the pictures are attached to the pre-release "site-look"."""
import asyncio, functools, http.server, os, re, subprocess, sys, threading
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "tests", "tmp", "site-safari")
SHOTS = os.path.join(ROOT, "tests", "tmp", "safari-look")
PORT = 8823
HOME = f"http://localhost:{PORT}"
SONG = "rm-0006"
IPHONE = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Mobile/15E148 Safari/604.1"
IPAD = "Mozilla/5.0 (iPad; CPU OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Mobile/15E148 Safari/604.1"
# name, width, height, touch, user agent ("" = the engine's own, a Mac)
SIZES = [("iphone-small", 375, 667, True, IPHONE), ("iphone", 390, 844, True, IPHONE), ("iphone-large", 430, 932, True, IPHONE), ("iphone-sideways", 932, 430, True, IPHONE),
         ("ipad-upright", 820, 1180, True, IPAD), ("ipad-sideways", 1180, 820, True, IPAD), ("mac", 1440, 900, False, "")]
results = []

def check(name, ok, detail=""):
    results.append((ok, name, detail)); print(("PASS  " if ok else "FAIL  ") + name + (f"   [{detail}]" if detail and not ok else ""), flush=True)

class Host(http.server.SimpleHTTPRequestHandler):
    """A small stand-in for the web host: the 404 page, and a part of a file when a part is asked for."""
    def log_message(self, *a): pass
    def send_error(self, code, message=None, explain=None):
        page = os.path.join(self.directory, "404.html")
        if code == 404 and os.path.exists(page):
            body = open(page, "rb").read()
            self.send_response(404); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body); return
        super().send_error(code, message, explain)
    def do_GET(self):
        m = re.match(r"bytes=(\d*)-(\d*)$", self.headers.get("Range") or "")
        path = self.translate_path(self.path)
        if not m or not os.path.isfile(path): return super().do_GET()
        size = os.path.getsize(path)
        start = int(m.group(1)) if m.group(1) else max(0, size - int(m.group(2) or 0))
        end = min(int(m.group(2)), size - 1) if m.group(1) and m.group(2) else size - 1
        if start > end or start >= size:
            self.send_response(416); self.send_header("Content-Range", f"bytes */{size}"); self.end_headers(); return
        self.send_response(206); self.send_header("Content-Type", self.guess_type(path)); self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Range", f"bytes {start}-{end}/{size}"); self.send_header("Content-Length", str(end - start + 1)); self.end_headers()
        with open(path, "rb") as f:
            f.seek(start)
            try: self.wfile.write(f.read(end - start + 1))
            except Exception: pass

def sheets():
    """A few sheets of small pictures, so the whole look fits in a handful of files."""
    try: from PIL import Image, ImageDraw
    except Exception: return
    groups = {"sheet-iphone": ["iphone-small", "iphone", "iphone-large"], "sheet-iphone-sideways-and-ipad-upright": ["iphone-sideways", "ipad-upright"], "sheet-ipad-sideways-and-mac": ["ipad-sideways", "mac"]}
    for name, sizes in groups.items():
        ims = []
        for s in sizes:
            for v in ("home", "song", "player", "browse", "genre", "radio", "privacy", "account"):
                p = os.path.join(SHOTS, f"{s}-{v}.png")
                if os.path.exists(p):
                    im = Image.open(p).convert("RGB"); h = 520 if im.height >= im.width else 300; im = im.resize((int(im.width * h / im.height), h)); ims.append((im, f"{s} {v}"))
        if not ims: continue
        cols = 8; w = max(i.width for i, _ in ims) + 10; rows = (len(ims) + cols - 1) // cols; hh = max(i.height for i, _ in ims) + 26
        sh = Image.new("RGB", (cols * w + 10, rows * hh + 10), (40, 40, 44)); d = ImageDraw.Draw(sh)
        for k, (im, label) in enumerate(ims):
            x = 10 + (k % cols) * w; y = 10 + (k // cols) * hh; sh.paste(im, (x, y + 16)); d.text((x, y), label, fill=(255, 255, 255))
        sh.save(os.path.join(SHOTS, name + ".jpg"), quality=80)

async def main():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "build_site.py"), "--media", "--out", OUT], capture_output=True, text=True)
    check("the site builds", r.returncode == 0, (r.stdout + r.stderr)[-300:])
    if r.returncode != 0: return
    os.makedirs(SHOTS, exist_ok=True)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), functools.partial(Host, directory=OUT)); srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    async with async_playwright() as p:
        if os.environ.get("LOOK_ENGINE") == "chromium":      # only to try this script itself where WebKit is not installed
            b = await p.chromium.launch(executable_path=os.environ.get("CHROME", "/usr/bin/google-chrome")); print("engine: Chrome (a dry run of this script, not a Safari check)", b.version, flush=True)
        else:
            b = await p.webkit.launch(); print("engine: WebKit", b.version, flush=True)
        for name, w, h, touch, agent in SIZES:
            problems = []
            opts = {"viewport": {"width": w, "height": h}, "is_mobile": touch, "has_touch": touch, "device_scale_factor": 2 if touch else 1}
            if agent: opts["user_agent"] = agent
            c = await b.new_context(**opts)
            # the built site names the real server; here a stand-in answers, so nothing leaves this machine
            async def stand_in(route):
                await route.fulfill(status=200, content_type="application/json", body='{"complete":true,"songs":[],"artists":[],"hidden":[]}' if "public_catalogue" in route.request.url else "{}")
            await c.route(re.compile(r"^https://[a-z0-9]+\.supabase\.co/"), stand_in)
            pg = await c.new_page()
            pg.on("pageerror", lambda e: problems.append("error: " + str(e)[:160]))
            pg.on("console", lambda m: problems.append("console: " + m.text[:160]) if m.type == "error" else None)
            wide = []
            async def look(view, path, wait):
                try:
                    await pg.goto(HOME + path); await pg.wait_for_selector(wait, timeout=20000); await pg.wait_for_timeout(700)
                    over = await pg.evaluate("document.documentElement.scrollWidth - window.innerWidth")
                    if over > 1:
                        # which things stick out: those past the right edge that no box around them cuts off
                        who = await pg.evaluate("""() => { const vw = document.documentElement.clientWidth, out = [];
                            for (const e of document.querySelectorAll('body *')) { const r = e.getBoundingClientRect(); if (!(r.width > 0 && r.right > vw + 1)) continue;
                              let p = e.parentElement, cut = false; while (p && p !== document.body) { if (/(auto|scroll|hidden|clip)/.test(getComputedStyle(p).overflowX)) { cut = true; break; } p = p.parentElement; }
                              if (!cut) out.push(e.tagName.toLowerCase() + '.' + String(e.className && e.className.baseVal !== undefined ? e.className.baseVal : e.className).slice(0, 40) + ' right=' + Math.round(r.right) + ' width=' + Math.round(r.width) + ' pos=' + getComputedStyle(e).position + ' "' + (e.textContent || '').trim().slice(0, 28) + '"'); }
                            return out.slice(0, 8); }""")
                        wide.append(f"{view} +{over}px: " + " ; ".join(who))
                    await pg.screenshot(path=os.path.join(SHOTS, f"{name}-{view}.png")); return True
                except Exception as e:
                    problems.append(f"{view}: {str(e)[:120]}"); return False
            ok_home = await look("home", "/", "#main [data-song]")
            ok_song = await look("song", f"/song/{SONG}/", "#main [data-report]")
            where = await pg.evaluate("location.pathname + location.hash")
            played = False; at = 0
            try:
                await pg.click("#main [data-play]")
                await pg.wait_for_function("() => { const a = document.querySelector('#audio'); return a && a.currentTime > 0.4 && !a.paused; }", timeout=30000)
                await pg.wait_for_timeout(1200)
                at = await pg.evaluate("document.querySelector('#audio').currentTime"); played = at > 0.4
                # the tap opens the full player: it must fit the screen too, the page behind it and the sheet itself
                over = await pg.evaluate("""() => { const np = document.querySelector('#np'); let most = document.documentElement.scrollWidth - window.innerWidth;
                    for (const e of [np, ...np.querySelectorAll('*')]) { if (e.clientHeight < innerHeight * .5 || !/(auto|scroll)/.test(getComputedStyle(e).overflowY)) continue;
                      most = Math.max(most, e.scrollWidth - e.clientWidth); }
                    return most; }""")
                if over > 1: wide.append(f"player +{over}px")
                await pg.screenshot(path=os.path.join(SHOTS, f"{name}-player.png"))
                # from the middle of the song, the way a listener drags the line: needs a host that sends parts of files
                await pg.evaluate("document.querySelector('#audio').currentTime = 120"); await pg.wait_for_timeout(2500)
                mid = await pg.evaluate("document.querySelector('#audio').currentTime")
                await pg.evaluate("document.querySelector('#audio').pause()")
                await pg.evaluate("document.querySelector('#npClose').click()"); await pg.wait_for_timeout(500)      # the next pictures show the pages, not the player
            except Exception as e:
                mid = 0; problems.append("playing: " + str(e)[:160])
            check(f"{name} ({w}x{h}): the home page and a song's own address open", ok_home and ok_song and where == f"/#/song/{SONG}", where)
            check(f"{name}: a tap on Play plays the song, and it goes on from the middle (2:00)", played and mid >= 120, f"at {at:.1f} s, after the jump {mid:.1f} s")
            ok_rest = [await look("browse", "/#/search", "#main .btile"), await look("privacy", "/privacy/", "#main h1"), await look("account", "/#/account", "#main h1")]
            check(f"{name}: browse, the privacy policy and the account page open", all(ok_rest))
            ok_more = []
            try:
                await pg.goto(HOME + "/#/search"); await pg.wait_for_selector("#main .btile", timeout=20000)
                genre = await pg.evaluate("(document.querySelector('#main .btile') || document.body).getAttribute('href') || ''")
                artist = await pg.evaluate("(document.querySelector('#main .atile') || document.body).getAttribute('href') || ''")
            except Exception as e:
                genre = artist = ""; problems.append("finding a genre and an artist: " + str(e)[:120])
            any_title = "#main :is(h1,h2)"
            for view, path, wait in [("genre", "/" + genre, any_title), ("artist", "/" + artist, any_title), ("radio", "/#/radio", any_title), ("videos", "/#/videos", any_title),
                                     ("settings", "/#/settings", any_title), ("help", "/support/", "#main h1"), ("terms", "/terms/", "#main h1"), ("who", "/imprint/", "#main h1"),
                                     ("notices", "/#/notices", "#main .notices")]:
                ok_more.append(bool(path.strip("/")) and await look(view, path, wait))
            try: notices = await pg.evaluate("(document.querySelector('#main .notices') || document.body).textContent.length")
            except Exception: notices = 0
            check(f"{name}: a genre, an artist, the radio, videos, settings, help, terms, who we are and the open-source notices open", all(ok_more) and notices > 20000, f"{ok_more}, notices {notices} letters")
            check(f"{name}: nothing is wider than the screen", not wide, ", ".join(wide))
            check(f"{name}: no script error", not problems, " | ".join(problems[:3]))
            await c.close()
        await b.close()
    srv.shutdown()
    sheets()

asyncio.run(main())
good = sum(1 for ok, _, _ in results if ok)
summary = "\n".join(("PASS  " if ok else "FAIL  ") + n + (f"   [{d}]" if d and not ok else "") for ok, n, d in results) + f"\n\n{good} of {len(results)} Safari-engine checks passed\n"
os.makedirs(SHOTS, exist_ok=True); open(os.path.join(SHOTS, "summary.txt"), "w").write(summary)
print(f"\n{good} of {len(results)} Safari-engine checks passed")
sys.exit(0 if good == len(results) else 1)
