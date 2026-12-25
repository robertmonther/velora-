"""Checks the server settings (hosting/.htaccess) on a real Apache, with the site as it is built for the web host.

    python3 tests/hosting.py            builds the site into a temporary folder and serves it
    python3 tests/hosting.py <folder>   serves a folder that is already built (for example dist/site)

Hostinger's server (LiteSpeed) reads the same Apache-style file, so what holds here is what the host will do:
https only, one address (no www), the safety headers, no folder listings, nothing hidden or private served (also
not the ".git" folder a deploy by Git leaves behind), the right file types, songs that can be played from the
middle (range requests), and the page for an address that does not exist.

Needs Apache (apt-get install apache2) and openssl. Without Apache it says so and stops: nothing is checked.
Nothing outside a temporary folder is touched; the server listens on this machine only and is stopped at the end."""
import json, os, shutil, ssl, subprocess, sys, tempfile, time, http.client
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APACHE = shutil.which("apache2") or shutil.which("httpd")
if not APACHE:
    print("Apache is not installed on this machine: the server settings were NOT checked (apt-get install apache2)"); sys.exit(0)
MODS = next((d for d in ("/usr/lib/apache2/modules", "/usr/lib64/httpd/modules", "/usr/lib/httpd/modules") if os.path.isdir(d)), "")
BUILT_IN = subprocess.run([APACHE, "-l"], capture_output=True, text=True).stdout     # modules that are compiled in
HTTP, HTTPS = 8471, 8472
tmp = tempfile.mkdtemp(prefix="canzify-hosting-"); site = os.path.join(tmp, "site")
if len(sys.argv) > 1: shutil.copytree(os.path.abspath(sys.argv[1]), site)
else:
    r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "build_site.py"), "--media", "--out", site], capture_output=True, text=True)
    if r.returncode != 0: sys.exit("the site could not be built: " + (r.stderr or r.stdout)[-300:])
# things that must never be served, put there on purpose
os.makedirs(os.path.join(site, ".git")); open(os.path.join(site, ".git", "config"), "w").write("[core]\n")
os.makedirs(os.path.join(site, ".well-known", "acme-challenge"), exist_ok=True); open(os.path.join(site, ".well-known", "acme-challenge", "token"), "w").write("ok")
for f in ("notes.md", "schema.sql", ".env", "deploy.sh"): open(os.path.join(site, f), "w").write("private")
subprocess.run(["chmod", "-R", "a+rX", tmp], check=True)
subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "2", "-subj", "/CN=localhost",
                "-keyout", os.path.join(tmp, "key.pem"), "-out", os.path.join(tmp, "cert.pem")], capture_output=True, check=True)
mods = ["mpm_event", "unixd", "authz_core", "dir", "mime", "rewrite", "headers", "deflate", "filter", "socache_shmcb", "ssl", "log_config"]
conf = "\n".join([f'ServerRoot "{tmp}"', f'PidFile "{tmp}/apache.pid"', f'ErrorLog "{tmp}/error.log"', "ServerName localhost",
                  f"Listen 127.0.0.1:{HTTP}", f"Listen 127.0.0.1:{HTTPS}", "User www-data", "Group www-data"]
                 + [f"LoadModule {m}_module {MODS}/mod_{m}.so" for m in mods if f"mod_{m}.c" not in BUILT_IN]
                 + ["TypesConfig /etc/mime.types", f'DocumentRoot "{site}"',
                    f'<Directory "{site}">', "  AllowOverride All", "  Require all granted", "</Directory>",
                    f"<VirtualHost 127.0.0.1:{HTTPS}>", "  SSLEngine on", f'  SSLCertificateFile "{tmp}/cert.pem"', f'  SSLCertificateKeyFile "{tmp}/key.pem"', "</VirtualHost>"]) + "\n"
open(os.path.join(tmp, "httpd.conf"), "w").write(conf)
started = subprocess.run([APACHE, "-f", os.path.join(tmp, "httpd.conf"), "-k", "start"], capture_output=True, text=True)

def ask(path, https=True, host="localhost", method="GET", **headers):
    """One request, no redirect followed: (status, headers in lower case, body)."""
    if https: c = http.client.HTTPSConnection("127.0.0.1", HTTPS, timeout=20, context=ssl._create_unverified_context())
    else: c = http.client.HTTPConnection("127.0.0.1", HTTP, timeout=20)
    h = {"Host": host}; h.update({k.replace("_", "-"): v for k, v in headers.items()})
    c.request(method, path, headers=h); r = c.getresponse(); body = r.read(); c.close()
    return r.status, {k.lower(): v for k, v in r.getheaders()}, body
def first(ext, under=""):
    for dp, _, fs in os.walk(os.path.join(site, under)):
        for f in sorted(fs):
            if f.endswith(ext): return "/" + os.path.relpath(os.path.join(dp, f), site).replace(os.sep, "/")
    return ""

results = []
def check(name, ok, detail=""):
    results.append(ok); print(("PASS  " if ok else "FAIL  ") + name + ("" if ok or not detail else f"  [{detail}]"), flush=True)
try:
    for _ in range(40):
        try: ask("/"); break
        except Exception: time.sleep(0.25)
    else:
        sys.exit("Apache did not start: " + (started.stderr or open(os.path.join(tmp, "error.log")).read())[-600:])

    s, h, b = ask("/song/rm-0001/?x=1", https=False)
    check("plain http is sent to https, same address", s == 301 and h.get("location", "").startswith("https://localhost") and h["location"].endswith("/song/rm-0001/?x=1"), f"{s} {h.get('location')}")
    s, h, b = ask("/", https=False, X_Forwarded_Proto="https")
    check("behind a proxy that already speaks https there is no redirect loop", s == 200, str(s))
    s, h, b = ask("/privacy/", host="www.localhost")
    check("www goes to the address without www, in one step", s == 301 and h.get("location") == "https://localhost/privacy/", f"{s} {h.get('location')}")
    s, h, b = ask("/privacy/", https=False, host="www.localhost")
    check("http and www together still take one step", s == 301 and h.get("location") == "https://localhost/privacy/", f"{s} {h.get('location')}")
    s1, _, b1 = ask("/.well-known/acme-challenge/token", https=False); s2, _, _ = ask("/.well-known/acme-challenge/token", https=False, host="www.localhost")
    check("the certificate check (/.well-known/) stays reachable over plain http, with and without www", s1 == 200 and b1 == b"ok" and s2 == 200, f"{s1} {s2}")
    s, h, b = ask("/.well-known/assetlinks.json"); links = json.loads(b) if s == 200 else []
    check("Android gets its answer about song links straight away, as JSON", s == 200 and h.get("content-type", "").split(";")[0] == "application/json" and links and links[0]["target"]["package_name"] == "com.canzify.app", f"{s} {h.get('content-type')}")

    s, h, b = ask("/")
    want = {"content-security-policy": "frame-ancestors 'none'", "x-frame-options": "DENY", "x-content-type-options": "nosniff",
            "referrer-policy": "strict-origin-when-cross-origin", "strict-transport-security": "max-age=31536000"}
    miss = [k for k, v in want.items() if h.get(k) != v] + ([] if "microphone=(self)" in h.get("permissions-policy", "") else ["permissions-policy"])
    check("the home page comes with every safety header", s == 200 and not miss, f"{s} missing or different: {miss}")
    check("pages are sent as UTF-8 html and asked for again each time", "text/html" in h.get("content-type", "") and "utf-8" in h.get("content-type", "").lower() and h.get("cache-control") == "no-cache", f"{h.get('content-type')} / {h.get('cache-control')}")
    pages = ["/privacy/", "/terms/", "/support/", "/delete-account/", "/content/", "/imprint/", "/legal/", "/song/rm-0001/", "/sitemap.xml", "/robots.txt", "/manifest.json"]
    bad = [p for p in pages if ask(p)[0] != 200]
    check("the rules pages, a song's page, the sitemap, robots.txt and the manifest open", not bad, str(bad))
    s, h, b = ask("/privacy")
    check("an address without its last slash is sent to the one with it, on https", s == 301 and h.get("location", "").startswith("https://localhost") and h["location"].endswith("/privacy/"), f"{s} {h.get('location')}")
    s, h, b = ask("/no-such-page")
    check("an address that does not exist answers 404 with our own page, safety headers included", s == 404 and b"Canzify" in b and h.get("x-frame-options") == "DENY", f"{s}")
    codes = {p: ask(p)[0] for p in ["/.htaccess", "/.git/config", "/.git/", "/.env", "/notes.md", "/schema.sql", "/deploy.sh", "/NOTES.MD"]}
    check("nothing hidden or private is served (.htaccess, the .git folder, .env, notes, database and script files)", all(c in (403, 404) for c in codes.values()), str(codes))
    codes = {p: ask(p)[0] for p in ["/media/", "/media/audio/", "/assets/", "/data/", "/vendor/"]}
    check("folders do not list their files", all(c in (403, 404) for c in codes.values()), str(codes))

    mp3 = first(".mp3", "media"); jpg = first(".jpg", "media"); woff = first(".woff2", "assets")
    s, h, b = ask(mp3, method="HEAD")
    check("a song is sent as audio, kept by the browser for a month, and other addresses (the phone app) may load it",
          s == 200 and h.get("content-type") == "audio/mpeg" and "max-age=2592000" in h.get("cache-control", "") and h.get("access-control-allow-origin") == "*", f"{s} {h.get('content-type')} {h.get('cache-control')} {h.get('access-control-allow-origin')}")
    s, h, b = ask(mp3, Range="bytes=100000-100099")
    check("a song can be played from the middle (range requests)", s == 206 and len(b) == 100 and h.get("content-range", "").startswith("bytes 100000-100099/"), f"{s} {len(b)} {h.get('content-range')}")
    s, h, b = ask(jpg, method="HEAD")
    check("a cover is sent as a picture, cached, and loadable by the phone app", s == 200 and h.get("content-type") == "image/jpeg" and "max-age" in h.get("cache-control", "") and h.get("access-control-allow-origin") == "*", f"{s} {h.get('content-type')}")
    s, h, b = ask(woff, method="HEAD")
    check("the fonts are sent as fonts and cached", s == 200 and h.get("content-type") == "font/woff2" and "max-age" in h.get("cache-control", ""), f"{s} {h.get('content-type')} {h.get('cache-control')}")
    s, h, b = ask("/app.js", Accept_Encoding="gzip")
    check("scripts are sent as scripts, compressed, and asked for again each time", s == 200 and "javascript" in h.get("content-type", "") and h.get("content-encoding") == "gzip" and h.get("cache-control") == "no-cache", f"{s} {h.get('content-type')} {h.get('content-encoding')} {h.get('cache-control')}")
    s, h, b = ask("/robots.txt")
    check("robots.txt lets search engines in and names the sitemap", s == 200 and b"Sitemap: https://canzify.com/sitemap.xml" in b and b"Disallow: /\n" not in b, b.decode()[:120])
finally:
    subprocess.run([APACHE, "-f", os.path.join(tmp, "httpd.conf"), "-k", "stop"], capture_output=True)
    time.sleep(0.5); shutil.rmtree(tmp, ignore_errors=True)
print(f"\n{sum(results)} of {len(results)} hosting checks passed")
sys.exit(0 if all(results) else 1)
