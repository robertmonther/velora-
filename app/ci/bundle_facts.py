#!/usr/bin/env python3
"""Reads a store bundle (.aab) back and prints what Google Play will see. Stops with an error if a fact is wrong.

    python3 app/ci/bundle_facts.py <the .aab> <bundletool.jar> [<version> <build>]

Checked: the package name (it can never change once the app is on Google Play), the version and build number,
the Android level it targets, the permissions it asks for (nothing beyond the list below), and that it carries no
native libraries (so Google's 16 KB page-size rule cannot be broken: that rule is about native libraries only)."""
import base64, re, subprocess, sys, zipfile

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

with zipfile.ZipFile(AAB) as z:
    names = z.namelist(); size = sum(i.file_size for i in z.infolist())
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

import os
print(f"file: {os.path.basename(AAB)}  ({os.path.getsize(AAB) / 1e6:.2f} MB; {size / 1e6:.2f} MB unpacked)")
print(f"package: {package}")
print(f"version: {version}  build number (versionCode): {code}")
print(f"runs on Android {min_sdk and 'API ' + min_sdk} and newer; targets API {target}")
print("permissions:"); [print("  " + p) for p in perms]
print("services:"); [print("  " + re.sub(r"\s+", " ", s)[:200]) for s in services]
print(f"debuggable: {debuggable or 'no'}; phone backups of the app's storage: {backup or '(default)'}")
print(f"native libraries (.so): {len(native)}" + (" -> 16 KB page size: nothing to align" if not native else ": " + ", ".join(native)))
print(f"web files inside: {len(web)}; signature inside: {'yes: ' + ', '.join(signed) if signed else 'none (unsigned)'}")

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
if secrets: bad.append("something that looks like a secret key is inside: " + ", ".join(secrets))
if not any(n.endswith("base/assets/public/index.html") for n in names): bad.append("the web page is not inside")
if bad:
    print("\nWRONG:"); [print("  - " + b) for b in bad]; sys.exit(1)
print("\nAll facts are right.")
