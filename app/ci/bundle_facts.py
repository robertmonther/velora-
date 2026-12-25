#!/usr/bin/env python3
"""Reads a store bundle (.aab) back and prints what Google Play will see. Stops with an error if a fact is wrong.

    python3 app/ci/bundle_facts.py <the .aab> <bundletool.jar> [<version> <build>]

Checked: the package name (it can never change once the app is on Google Play), the version and build number,
the Android level it targets, the permissions it asks for (nothing beyond the list below), that it carries no
native libraries (so Google's 16 KB page-size rule cannot be broken: that rule is about native libraries only),
that it is the clean edition: no song for adults is inside (Robert's rule, 22 Dec 2026: those stay on the website),
and that the website's song links, the phone's own way back and the one-colour icon are declared."""
import base64, json, re, subprocess, sys, zipfile

AAB, TOOL = sys.argv[1], sys.argv[2]
WANT_VERSION = sys.argv[3] if len(sys.argv) > 3 else ""
WANT_BUILD = sys.argv[4] if len(sys.argv) > 4 else ""
PACKAGE = "com.canzify.app"
TARGET = 36                                # Google Play: new apps must target Android 16 (API 36) since 31 Aug 2026
ALLOWED = {
    "android.permission.INTERNET",                              # the songs and the account server
    "android.permission.RECORD_AUDIO",                          # voice requests: asked the first time the mic is tapped
    "android.permission.FOREGROUND_SERVICE",                    # music keeps playing with the screen off
    "android.permission.FOREGROUND_SERVICE_MEDIA_PLAYBACK",     # the kind of service: media playback
    PACKAGE + ".DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION",      # added by Android's own library; private to the app
}

xml = subprocess.run(["java", "-jar", TOOL, "dump", "manifest", "--bundle=" + AAB], capture_output=True, text=True, check=True).stdout
def attr(tag, name):
    m = re.search(r"<" + tag + r"\b[^>]*\b" + re.escape(name) + r'="([^"]*)"', xml)
    return m.group(1) if m else ""
package = attr("manifest", "package"); code = attr("manifest", "android:versionCode"); version = attr("manifest", "android:versionName")
min_sdk = attr("uses-sdk", "android:minSdkVersion"); target = attr("uses-sdk", "android:targetSdkVersion")
perms = sorted(set(re.findall(r'<uses-permission\b[^>]*android:name="([^"]+)"', xml)))
services = re.findall(r'<service\b[^>]*>', xml)
debuggable = attr("application", "android:debuggable"); backup = attr("application", "android:allowBackup")
# Song links: the only web addresses the app may ask for are this site's /song/ pages, with the website's consent (autoVerify)
filters = re.findall(r"<intent-filter\b.*?</intent-filter>", xml, re.S); web_links = [f for f in filters if "android.intent.action.VIEW" in f]
links = [(("autoVerify" in f and 'android:autoVerify="true"' in f), sorted(re.findall(r'android:(scheme|host|pathPrefix|path|pathPattern)="([^"]+)"', f))) for f in web_links]
LINKS = [(True, [("host", "canzify.com"), ("pathPrefix", "/song/"), ("scheme", "https")])]
back = attr("application", "android:enableOnBackInvokedCallback")

with zipfile.ZipFile(AAB) as z:
    names = z.namelist(); size = sum(i.file_size for i in z.infolist())
    icon = b"".join(z.read(n) for n in names if re.search(r"/mipmap-anydpi[^/]*/ic_launcher(_round)?\.xml$", n))
    native = sorted(n for n in names if n.endswith(".so"))
    signed = sorted(n for n in names if re.match(r"META-INF/.*\.(RSA|DSA|EC)$", n))
    web = [n for n in names if n.startswith("base/assets/public/")]
    secrets = []
    for n in web:
        if n.endswith((".js", ".json", ".html")):
            t = z.read(n).decode("utf-8", "replace")
            # the shapes real secrets have (the words "service_role" in a comment are not one)
            if re.search(r"sk_(live|test)_[0-9A-Za-z]{16,}|rk_(live|test)_[0-9A-Za-z]{16,}|whsec_[0-9A-Za-z]{16,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|sb_secret_[0-9A-Za-z_-]{16,}", t): secrets.append(n)
            for tok in re.findall(r"eyJ[0-9A-Za-z_-]{10,}\.(eyJ[0-9A-Za-z_-]{10,})\.[0-9A-Za-z_-]{10,}", t):      # a signed token: is it the server's own key?
                try:
                    if b"service_role" in base64.urlsafe_b64decode(tok + "=" * (-len(tok) % 4)): secrets.append(n)
                except Exception: pass
    # The clean edition: what the catalogue, the settings and the microphone's words inside the bundle really hold.
    def inside(name, var):
        try:
            t = z.read("base/assets/public/" + name).decode("utf-8")
            return json.loads(t[t.index("window." + var + "=") + len("window." + var + "="):].rstrip().rstrip(";"))
        except Exception as e:
            return {"_unreadable": f"{name}: {e}"}
    cat, cfg, words = inside("data/catalogue.js", "VELORA_DATA"), inside("config.js", "VELORA_CONFIG"), inside("data/voice-words.js", "VELORA_VOICE_WORDS")
    adult_cats = set(cat.get("adultCats", [])) | {c.get("name") for c in cat.get("categories", []) if c.get("adult")}
    songs = cat.get("songs", [])
    for_adults = [s.get("id", "?") for s in songs if s.get("adult") or s.get("explicit") or adult_cats & {s.get("genre"), s.get("mood"), *s.get("tags", [])}]
    adult_left = [x for x in [d.get("_unreadable") for d in (cat, cfg, words)] if x]
    if not songs: adult_left.append("no songs in the catalogue inside the bundle")
    if for_adults: adult_left.append("songs for adults inside: " + ", ".join(for_adults))
    if any(c.get("adult") or c.get("name") in adult_cats for c in cat.get("categories", [])): adult_left.append("an adult category is inside")
    if any(adult_cats & set(r.get("cats", [])) for r in cfg.get("radio", [])): adult_left.append("the radio inside names an adult category")
    if cfg.get("ageGate"): adult_left.append("the age question is switched on inside the app")
    if any(adult_cats & set(m.get("play", [])) for m in words.get("moods", [])): adult_left.append("the microphone knows an adult mood")
    if "base/assets/public/data/catalogue.json" in names: adult_left.append("the website's full catalogue file is inside")
    # The open-source page inside the app must carry the licence texts of the app's own parts (app/build-www.mjs).
    try: notices = z.read("base/assets/public/vendor/THIRD-PARTY-NOTICES.txt").decode("utf-8", "replace")
    except KeyError: notices = ""
    notices_missing = [w for w in ("THE PHONE APP", "MIT License: Capacitor", "Mozilla Public License", "Apache License", "GNU LESSER GENERAL PUBLIC LICENSE") if w.lower() not in notices.lower()]

import os
print(f"file: {os.path.basename(AAB)}  ({os.path.getsize(AAB) / 1e6:.2f} MB; {size / 1e6:.2f} MB unpacked)")
print(f"package: {package}")
print(f"version: {version}  build number (versionCode): {code}")
print(f"runs on Android {min_sdk and 'API ' + min_sdk} and newer; targets API {target}")
print("permissions:"); [print("  " + p) for p in perms]
print("services:"); [print("  " + re.sub(r"\s+", " ", s)[:200]) for s in services]
print(f"debuggable: {debuggable or 'no'}; phone backups of the app's storage: {backup or '(default)'}")
print("song links it opens: " + ("; ".join("https://" + dict(d).get("host", "?") + dict(d).get("pathPrefix", "?") + "..." + (" (with the website's consent)" if v else " (WITHOUT asking the website)") for v, d in links) or "none"))
print(f"the phone's own way back, with its preview: {back or 'no'}; one-colour icon for themed home screens: {'yes' if b'monochrome' in icon else 'no'}")
print(f"native libraries (.so): {len(native)}" + (" -> 16 KB page size: nothing to align" if not native else ": " + ", ".join(native)))
print(f"web files inside: {len(web)}; signature inside: {'yes: ' + ', '.join(signed) if signed else 'none (unsigned)'}")
print(f"open-source notices inside: {'complete' if not notices_missing else 'INCOMPLETE'} ({len(notices.splitlines())} lines)")
print(f"songs inside: {len(songs)}; songs for adults: {len(for_adults)}; adult categories, radio slots or voice moods: {'none' if not adult_left else 'SEE BELOW'}")

bad = []
if package != PACKAGE: bad.append(f"package is {package}, not {PACKAGE}")
if str(target) != str(TARGET): bad.append(f"targets API {target}, not {TARGET}")
if WANT_VERSION and version != WANT_VERSION: bad.append(f"version is {version}, not {WANT_VERSION}")
if WANT_BUILD and code != WANT_BUILD: bad.append(f"build number is {code}, not {WANT_BUILD}")
extra = [p for p in perms if p not in ALLOWED]
if extra: bad.append("permissions nobody decided on: " + ", ".join(extra))
if native: bad.append("native libraries inside: check 16 KB alignment before uploading")
if debuggable == "true": bad.append("the bundle is debuggable")
if backup != "false": bad.append("phone backups are not switched off")
if links != LINKS: bad.append(f"the web addresses the app asks for are {links}, not {LINKS}")
if back != "true": bad.append("Android's newer way of asking the app about Back (enableOnBackInvokedCallback) is not switched on")
if b"monochrome" not in icon: bad.append("the icon has no one-colour layer")
if secrets: bad.append("something that looks like a secret key is inside: " + ", ".join(secrets))
bad += ["not the clean edition: " + x for x in adult_left]
if notices_missing: bad.append("the open-source notices inside the app miss: " + ", ".join(notices_missing))
if not any(n.endswith("base/assets/public/index.html") for n in names): bad.append("the web page is not inside")
if bad:
    print("\nWRONG:"); [print("  - " + b) for b in bad]; sys.exit(1)
print("\nAll facts are right.")
