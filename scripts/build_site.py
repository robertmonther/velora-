"""Builds the folder that goes on the web host: only the site's own files, nothing else from this repo.

    python3 scripts/build_site.py --media         -> dist/site, ready for canzify.com: songs and covers inside
    python3 scripts/build_site.py --media --zip   -> also dist/canzify-site.zip, to upload by hand
    python3 scripts/build_site.py                 -> without the media folder: songs and covers come from the CDN copy
    python3 scripts/build_site.py --preview       -> a test copy: search engines stay out
    python3 scripts/build_site.py --out /some/folder --base https://another.address

What it does, in order:
  1. copies the site's files (the page, its styles and scripts, data, fonts, icons, and the owner's console in
     admin/) and, from hosting/, the server settings (.htaccess), plain.js, the icon file (favicon.ico) and
     .well-known/assetlinks.json (it lets the Android app open song links);
  2. with --media, copies the media folder and tells the page to use it (config.js: mediaFrom "site");
  3. runs scripts/site_pages.mjs (needs Node): the plain pages /song/<id>/, /privacy/, /terms/, /support/,
     /delete-account/, /content/, /imprint/, /legal/, plus sitemap.xml, robots.txt and 404.html; it also takes the
     "keep search engines out" line out of the pages (not with --preview);
  4. checks that every file the home page names is in the folder.

Left out on purpose: tests, docs, the database files, the phone app, scripts, notes.
The GitHub workflow .github/workflows/site.yml runs this with --media and keeps the result on the branch "site";
the web host (Hostinger) takes that branch."""
import argparse, os, re, shutil, subprocess, sys, zipfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = ["index.html", "styles.css", "studio.css", "config.js", "app.js", "backend.js", "voice.js", "studio.js", "studio-audio.js", "encoder-worker.js", "legal.js", "manifest.json"]
FOLDERS = ["data", "vendor", "assets", "admin"]          # admin/: the owner's console (docs/ADMIN.md), a page of the website only
HOSTING = [".htaccess", "plain.js", "favicon.ico", os.path.join(".well-known", "assetlinks.json")]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--media", action="store_true"); ap.add_argument("--zip", action="store_true"); ap.add_argument("--preview", action="store_true")
    ap.add_argument("--base", default=""); ap.add_argument("--out", default=os.path.join(ROOT, "dist", "site"))
    a = ap.parse_args(); out = os.path.abspath(a.out)
    if os.path.exists(out): shutil.rmtree(out)
    os.makedirs(out)
    for f in FILES: shutil.copy2(os.path.join(ROOT, f), os.path.join(out, f))
    for d in FOLDERS: shutil.copytree(os.path.join(ROOT, d), os.path.join(out, d))
    for f in HOSTING: os.makedirs(os.path.dirname(os.path.join(out, f)), exist_ok=True); shutil.copy2(os.path.join(ROOT, "hosting", f), os.path.join(out, f))
    if a.media:
        shutil.copytree(os.path.join(ROOT, "media"), os.path.join(out, "media"))
        p = os.path.join(out, "config.js"); s = open(p, encoding="utf-8").read()
        s2, n = re.subn(r'mediaFrom:\s*""', 'mediaFrom: "site"', s)
        if n != 1: sys.exit("config.js: could not switch mediaFrom to the site's own folder")
        open(p, "w", encoding="utf-8").write(s2)
    # the plain pages, the sitemap, robots.txt, 404.html
    cmd = ["node", os.path.join(ROOT, "scripts", "site_pages.mjs"), out] + ([a.base] if a.base else []) + (["--preview"] if a.preview else [])
    try: r = subprocess.run(cmd, capture_output=True, text=True)
    except FileNotFoundError: sys.exit("Node is needed for the plain pages (scripts/site_pages.mjs) and was not found")
    sys.stdout.write(r.stdout); sys.stderr.write(r.stderr)
    if r.returncode != 0: sys.exit("the plain pages could not be written")
    # every script and style the home page and the owner's console name must be in the folder
    missing = []
    for page in ("index.html", os.path.join("admin", "index.html")):
        html = open(os.path.join(out, page), encoding="utf-8").read(); at = os.path.dirname(os.path.join(out, page))
        missing += [f"{page}: {m}" for m in re.findall(r'(?:src|href)="([^"#?:]+)(?:\?[^"]*)?"', html) if not m.startswith(("http", "data:", "mailto:", "/")) and not os.path.exists(os.path.normpath(os.path.join(at, m)))]
    if missing: sys.exit("a page names files that are not in the build: " + ", ".join(missing))
    n = sum(len(fs) for _, _, fs in os.walk(out)); size = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(out) for f in fs)
    print(f"site built in {out}: {n} files, {size / 1e6:.1f} MB" + (" (with media)" if a.media else " (media from the CDN copy)") + (" (test copy)" if a.preview else ""))
    if a.zip:
        z = os.path.join(os.path.dirname(out), "canzify-site.zip")
        with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
            for dp, _, fs in os.walk(out):
                for f in fs: full = os.path.join(dp, f); zf.write(full, os.path.relpath(full, out))
        print(f"zip written: {z} ({os.path.getsize(z) / 1e6:.1f} MB)")

if __name__ == "__main__": main()
