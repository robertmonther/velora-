"""Store pictures: screenshots of the app at the sizes Google Play and the App Store ask for, and Play's feature graphic.

    python3 app/store/make_pictures.py        (from the repo folder; needs: node, pip install playwright pillow numpy fonttools brotli, Chrome)

The screenshots are real: the script first builds the app's own pages (node app/build-www.mjs) and opens exactly that
folder, the one that is packed into the app, in a phone-size browser with the app's bridge (no shop, no preview
banner). The app is the clean edition (no songs for adults), so the pictures show only songs that suit every age.
Written to app/store/pictures/."""
import asyncio, os, subprocess, sys, threading
from functools import partial
from http.server import ThreadingHTTPServer
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tests")); sys.path.insert(0, HERE)
import app_mode as A
from server import H
import make_icons as I
from playwright.async_api import async_playwright

OUT = os.path.join(HERE, "pictures"); WWW = os.path.join(ROOT, "app", "www"); PORT = 8795; BASE = f"http://localhost:{PORT}/index.html"
# name: (page width, page height, pixels per point). The foldable is an opened fold (about 7.6 inch), held upright.
SIZES = {"play-phone-1080x1920": (360, 640, 3), "play-tablet-7in-1200x1920": (600, 960, 2), "play-tablet-10in-1600x2560": (800, 1280, 2),
         "play-foldable-1840x2208": (920, 1104, 2),
         "apple-iphone-6.9in-1320x2868": (440, 956, 3), "apple-ipad-13in-2064x2752": (1032, 1376, 2)}
CLEAN = "try{ localStorage.setItem('velora_intro_seen', 'true'); }catch(e){}"

async def shots(b, name, w, h, scale):
    folder = os.path.join(OUT, name); os.makedirs(folder, exist_ok=True)
    pg = await A.app_page(b, w, h, scale); await pg.context.add_init_script(CLEAN)
    snap = lambda n: pg.screenshot(path=os.path.join(folder, n + ".jpg"), type="jpeg", quality=92)      # both stores take JPEG; it keeps the repo small
    await pg.goto(BASE); await pg.wait_for_selector(".feat"); await pg.wait_for_timeout(1200); await snap("1-home")
    await pg.click(".feat-cover"); await pg.wait_for_selector("#np:not([hidden])"); await pg.wait_for_timeout(2500); await snap("2-player")
    # The lyrics picture: the row of song parts sits at the top, the lyrics card under it (nothing cut in half above)
    framed = await pg.evaluate("""() => { const el = document.querySelector('#npSections'); if (!el || !document.querySelector('#npCards').children.length) return false;
        let sc = el.parentElement; while (sc && sc !== document.body) { const o = getComputedStyle(sc).overflowY; if ((o === 'auto' || o === 'scroll') && sc.scrollHeight > sc.clientHeight) break; sc = sc.parentElement; }
        if (!sc || sc === document.body) sc = document.scrollingElement;
        sc.scrollTop += el.getBoundingClientRect().top - Math.max(0, sc.getBoundingClientRect().top) - 6; return true; }""")
    if framed: await pg.wait_for_timeout(700); await snap("3-lyrics")
    await pg.evaluate("document.querySelector('#npClose').click()"); await pg.wait_for_timeout(400)
    await pg.goto(BASE + "#/radio"); await pg.wait_for_selector("main h1, main .pagetitle"); await pg.wait_for_timeout(900); await snap("4-radio")
    await pg.goto(BASE + "#/search"); await pg.wait_for_selector("main"); await pg.wait_for_timeout(900); await snap("5-browse")
    song = await pg.evaluate("(document.querySelector('[data-song]')||{dataset:{}}).dataset.song || ''")
    if song: await pg.goto(BASE + "#/song/" + song); await pg.wait_for_selector("[data-share]"); await pg.wait_for_timeout(900); await snap("6-song")
    await pg.context.close()
    return sorted(os.listdir(folder))

def feature_graphic():
    """Google Play's feature graphic, 1024 x 500: the mark, the working name and one line."""
    W, H = 1024, 500; img = Image.new("RGBA", (W, H), I.INK + (255,))
    img.alpha_composite(I.disc(380, 0.47, 0.095), (70, 60))
    d = ImageDraw.Draw(img); d.text((500, 150), "Canzify", font=I.serif(120), fill=I.CREAM + (255,))
    d.text((504, 300), "Every song, whole.", font=I.serif(44), fill=(224, 169, 176, 255))
    img.convert("RGB").save(os.path.join(OUT, "play-feature-graphic-1024x500.png"))
    I.icon_a(512).convert("RGB").save(os.path.join(OUT, "play-icon-512.png"))

async def main():
    os.makedirs(OUT, exist_ok=True)
    subprocess.run(["node", os.path.join(ROOT, "app", "build-www.mjs")], check=True)       # the app's own pages, the clean edition
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), partial(H, directory=WWW)); srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=A.CHROME, args=["--autoplay-policy=no-user-gesture-required"])
        for name, (w, h, s) in SIZES.items(): print(name, await shots(b, name, w, h, s))
        await b.close()
    feature_graphic(); print("feature graphic and icon written")

if __name__ == "__main__": asyncio.run(main())
