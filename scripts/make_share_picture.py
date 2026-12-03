"""Makes the picture that chat and social apps show next to a link to Canzify: assets/share/canzify-1200x630.jpg.

    python3 scripts/make_share_picture.py        (needs: pip install playwright pillow, Chrome)

It draws a small page with the site's own fonts and colours, the disc of the app icon, the name, one line of
words and four covers (songs that are neither explicit nor sensual), and photographs it. Run it again when the
name, the words or the look change. The file is part of the site; scripts/build_site.py checks it is there."""
import asyncio, io, json, os, sys
from playwright.async_api import async_playwright
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "share", "canzify-1200x630.jpg")
CHROME = os.environ.get("CHROME", "/usr/bin/google-chrome")

def page():
    songs = [s for s in json.load(open(os.path.join(ROOT, "data", "catalogue.json"), encoding="utf-8"))["songs"] if s.get("art") and not s.get("explicit") and not s.get("adult")][:4]
    if len(songs) < 4: sys.exit("fewer than four covers to show")
    tiles = "".join(f'<i style="background-image:url(\'file://{ROOT}/{s["art"]}\')"></i>' for s in songs)
    return f"""<!doctype html><meta charset="utf-8"><style>
@font-face{{font-family:"Inter";src:url("file://{ROOT}/assets/fonts/inter-latin.woff2") format("woff2");font-weight:100 900}}
@font-face{{font-family:"Playfair Display";src:url("file://{ROOT}/assets/fonts/playfair-700-latin.woff2") format("woff2");font-weight:700}}
html,body{{margin:0}}
body{{width:1200px;height:630px;overflow:hidden;background:#121214;color:#f3eee8;font-family:"Inter",sans-serif;position:relative}}
body:before{{content:"";position:absolute;inset:0;background:radial-gradient(700px 520px at 8% 0%,rgba(91,122,153,.42),transparent 70%),radial-gradient(760px 560px at 100% 100%,rgba(176,82,74,.40),transparent 70%),radial-gradient(520px 400px at 62% 18%,rgba(224,169,176,.16),transparent 70%)}}
.in{{position:absolute;left:84px;top:86px;right:84px}}
.brand{{display:flex;align-items:center;gap:34px}}
.disc{{width:150px;height:150px;border-radius:50%;flex:none;background:radial-gradient(circle,#121214 0 19%,transparent 20%),conic-gradient(#5b7a99,#e0a9b0,#b0524a,#5b7a99);box-shadow:0 18px 60px rgba(0,0,0,.45)}}
h1{{font-family:"Playfair Display",serif;font-weight:700;font-size:148px;line-height:1;margin:0;letter-spacing:1px}}
p{{font-size:44px;line-height:1.25;margin:44px 0 0;font-weight:600;color:#efe4d2;max-width:1000px}}
p span{{color:#e0a9b0}}
.tiles{{position:absolute;left:84px;right:84px;bottom:64px;display:flex;gap:22px}}
.tiles i{{flex:1;aspect-ratio:1/1;border-radius:22px;background-size:cover;background-position:center;box-shadow:0 14px 40px rgba(0,0,0,.5)}}
.tiles{{height:150px}} .tiles i{{flex:none;width:150px;height:150px}}
.free{{position:absolute;right:84px;bottom:92px;font-size:32px;font-weight:600;color:#a9a3a0;text-align:right;line-height:1.4}}
.free b{{display:block;color:#f3eee8;font-size:42px}}
</style><body><div class="in"><div class="brand"><div class="disc"></div><h1>Canzify</h1></div>
<p>Every song, <span>whole</span>. Lyrics that move with the music, and one radio that never stops.</p></div>
<div class="tiles">{tiles}</div><div class="free"><b>Free to listen</b>canzify.com</div></body>"""

async def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    tmp = os.path.join(ROOT, "tests", "tmp"); os.makedirs(tmp, exist_ok=True)
    src = os.path.join(tmp, "share-picture.html"); open(src, "w", encoding="utf-8").write(page())
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=["--allow-file-access-from-files"])
        pg = await b.new_page(viewport={"width": 1200, "height": 630}, device_scale_factor=1)
        await pg.goto("file://" + src); await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(600)
        png = await pg.screenshot(type="png"); await b.close()
    im = Image.open(io.BytesIO(png)).convert("RGB")
    im.save(OUT, "JPEG", quality=86, optimize=True, progressive=True)
    print(f"{OUT}: {im.size[0]}x{im.size[1]}, {os.path.getsize(OUT) // 1024} KB")

asyncio.run(main())
