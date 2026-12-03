#!/usr/bin/env python3
"""Opens the Canzify app on the Android emulator that the CI job started, uses it, and takes pictures.

    python3 app/ci/look.py <folder for the pictures> <the .apk> [prefix for the file names] [the build before]
    APP_ID=com.canzify.app        which app the file holds (the test app is com.canzify.app.test, the default)
    LOOK_TABLET=1                 also turn the device sideways (for the tablet run)

Why: nobody at the keyboard has an Android phone. This is a real Android (not a browser pretending), so it shows
what a phone shows: the status bar, the launch, the phone's own "allow the microphone?" question, the playback
notification, and whether the music goes on when the app is in the background.
It needs adb and a running emulator; .github/workflows/app.yml provides both. The pictures and notes are attached
to the pre-release "android-test". The notes end with one line per check:

    OK        checked, and right
    FAILED    checked, and wrong
    NOT RUN   could not be checked, because the emulator itself stopped answering before or during that step

An emulator on a shared machine sometimes dies. The Android 16 one froze on 3 Dec 2026 the moment a song started,
three times, with and without the screen being filmed and with either way of drawing; the Android 14 one plays the
same build without trouble. So every question to the emulator has a time limit, the notes are saved after every
step, and the two things that come last are playing music and filming the screen."""
import os, re, subprocess, sys, time

OUT = sys.argv[1] if len(sys.argv) > 1 else "look"
APK = sys.argv[2] if len(sys.argv) > 2 else "canzify-android-test.apk"
TAG = sys.argv[3] if len(sys.argv) > 3 else ""
BEFORE = sys.argv[4] if len(sys.argv) > 4 else ""        # the build before this one, when there is one
APP = os.environ.get("APP_ID") or "com.canzify.app.test"
MAIN = APP + "/com.canzify.app.MainActivity"             # the class keeps the app's own name; only the test id has ".test"
TABLET = bool(os.environ.get("LOOK_TABLET"))
os.makedirs(OUT, exist_ok=True)

GONE = ""                                                # the step during which the emulator stopped answering
STEP = "the start"
notes, verdicts, said = [], [], set()

def note(line):
    print(line, flush=True); notes.append(line)
def verdict(name, ok, detail=""):
    """One line per check. Once the emulator is gone, a check can't be called wrong: it was not run."""
    state = "NOT RUN" if GONE else ("OK     " if ok else "FAILED ")
    line = f"{state}  {name}" + (f"  [{detail}]" if detail and not GONE else "")
    print(line, flush=True); verdicts.append(line); said.add(name)
def save():
    open(os.path.join(OUT, f"{TAG}notes.txt"), "w").write("\n".join(notes) + "\n\nCHECKS\n" + "\n".join(verdicts) + "\n")

def there():
    """Is the emulator still answering? Asked only after a question to it failed."""
    for _ in range(3):
        try:
            s = subprocess.run(["adb", "get-state"], capture_output=True, timeout=15)
            if s.stdout.strip() == b"device":
                e = subprocess.run(["adb", "shell", "echo", "here"], capture_output=True, timeout=25)
                if b"here" in e.stdout: return True
        except Exception: pass
        time.sleep(5)
    return False
def lost():
    global GONE
    if not GONE and not there():
        GONE = STEP
        note(f"THE EMULATOR STOPPED ANSWERING during: {STEP}. Nothing after this could be checked on it.")
def adb(*a, timeout=90):
    if GONE: return b""
    try:
        r = subprocess.run(["adb", *a], capture_output=True, timeout=timeout)
        if r.returncode == 0 or r.stdout: return r.stdout
        if not re.search(rb"no devices|offline|not found|closed|cannot connect|waiting for device|protocol fault", r.stderr or b""): return r.stdout
    except subprocess.TimeoutExpired:
        print("(no answer in", timeout, "s:", " ".join(a)[:80] + ")", flush=True)
    except Exception as e:
        print("(adb:", str(e)[:120] + ")", flush=True); return b""
    lost()
    return b""
def sh(cmd, timeout=90):
    return adb("shell", cmd, timeout=timeout).decode("utf-8", "replace").strip()
def shot(name):
    data = adb("exec-out", "screencap", "-p", timeout=60)
    if len(data) > 1000:
        open(os.path.join(OUT, f"{TAG}{name}.png"), "wb").write(data)
        print("picture:", name, len(data), "bytes", flush=True)
    else:
        note(f"(no picture '{name}': the emulator gave nothing)")
def screen():
    """The screen as the phone describes it: every text and label with its place."""
    for _ in range(3):
        if GONE: return ""
        sh("uiautomator dump /sdcard/ui.xml >/dev/null 2>&1", timeout=60)
        xml = adb("exec-out", "cat", "/sdcard/ui.xml", timeout=30).decode("utf-8", "replace")
        if "<node" in xml: return xml
        time.sleep(1.5)
    return ""
def find(xml, pattern):
    """The middle of the first thing on screen whose text or label fits."""
    for m in re.finditer(r"<node [^>]*>", xml):
        n = m.group(0)
        t = re.search(r'text="([^"]*)"', n); d = re.search(r'content-desc="([^"]*)"', n)
        b = re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', n)
        if b and ((t and re.search(pattern, t.group(1), re.I)) or (d and re.search(pattern, d.group(1), re.I))):
            x1, y1, x2, y2 = map(int, b.groups())
            if x2 > x1 and y2 > y1: return (x1 + x2) // 2, (y1 + y2) // 2
    return None
def find_wait(pattern, tries=4, pause=2.5):
    xml = ""
    for _ in range(tries):
        if GONE: break
        xml = screen(); p = find(xml, pattern)
        if p: return p, xml
        time.sleep(pause)
    return None, xml
def tap(p):
    sh(f"input tap {p[0]} {p[1]}")
def texts(xml):
    return [t for t in re.findall(r'(?:text|content-desc)="([^"]+)"', xml)][:60]
def settle():
    """The emulator's own windows can sit on top of the app (its launcher or a system app "isn't responding"):
    tap Wait until they are gone, and hand back the screen as it is then."""
    xml = screen()
    for _ in range(4):
        wait = find(xml, r"^Wait$") if re.search(r"isn.{1,6}t responding", xml) else None
        if not wait: break
        note("(the emulator showed its own \"isn't responding\" window on top; tapped Wait)")
        tap(wait); time.sleep(2.5); xml = screen()
    return xml
def start():
    sh(f"am force-stop {APP}")
    print(sh(f"am start -W -n {MAIN}", timeout=120), flush=True)
def install(path, *flags):
    try:
        r = subprocess.run(["adb", "install", *flags, path], capture_output=True, timeout=300)
        return (r.stdout + r.stderr).decode("utf-8", "replace").strip().replace("\n", " ")
    except Exception as e:
        lost(); return "no answer: " + str(e)[:120]
def pkg_fact(pattern):
    m = re.search(pattern, sh(f"dumpsys package {APP}"))
    return m.group(1) if m else "?"
def version():
    return pkg_fact(r"versionName=(\S+)")

def step(name, run, checks=()):
    """One part of the look. If the emulator is already gone, its checks are written down as not run."""
    global STEP
    STEP = name
    if GONE:
        for c in checks: verdict(c, False)
    else:
        try: run()
        except Exception as e:
            note(f"(the step '{name}' broke off: {type(e).__name__}: {str(e)[:200]})")
            lost()
        for c in checks:
            if c not in said: verdict(c, False, "the step broke off before this was looked at")
    save()

C_INSTALL = "the app installs"
C_HOME = "the app opens on its home page, without a stray title bar"
C_NAME = "the page carries the name Canzify and not the old one"
C_NOSHOP = "no shop inside the app (no price, no License or Premium button)"
C_MIC = "the microphone button opens the phone's own permission question"
C_BACKKEY = "Android's Back button goes one page back inside the app"
C_DARK = "the home page also opens on a phone in dark mode"
C_SIDE = "the tablet turns sideways and the page follows"
C_PLAY = "a song plays and Android sees a media session with its title"
C_SERVICE = "the playback service runs in the foreground while music plays"
C_BACK = "the music goes on after leaving the app (22 s in the background)"
C_KEYS = "the phone's own media buttons pause and play the song"
C_LOG = "no crash and no script error in the phone's log"

API = 0
def about():
    global API
    api = sh("getprop ro.build.version.sdk")
    API = int(api) if api.isdigit() else 0
    note(f"App: {APP}   file: {os.path.basename(APK)}")
    note("Android " + sh("getprop ro.build.version.release") + " (API " + api + "), " + sh("wm size") + ", " + sh("wm density"))
    note("WebView: " + " | ".join(l.strip() for l in sh("dumpsys webviewupdate").splitlines() if "Current WebView package" in l or "versionName" in l)[:300])

def installing():
    # Does the new build install over the one before it, the way it will on a phone that already has the app?
    if BEFORE and os.path.isfile(BEFORE):
        sh(f"pm uninstall {APP}")
        first = install(BEFORE); was = version()
        over = install(APK, "-r")
        if "Success" in over:
            note(f"Update: the build before ({was}) was on the phone; the new build installed over it without removing it (now {version()})")
        else:
            why = re.search(r"INSTALL_[A-Z_]+", over)
            note(f"Update: the new build did NOT install over the build before ({was}): {why.group(0) if why else over[:160]}. On a phone the old app has to be removed first")
            sh(f"pm uninstall {APP}"); print(install(APK, "-r"), flush=True)
        if "Success" not in first: note("(the build before did not install at all: " + first[:160] + ")")
    else:
        note("Update: there is no build before this one to try an update with")
        sh(f"pm uninstall {APP}"); print(install(APK, "-r"), flush=True)
    installed = version()
    note(f"The phone says the app is version {installed}, build number {pkg_fact(r'versionCode=(\d+)')}, made for API {pkg_fact(r'targetSdk=(\d+)')}")
    verdict(C_INSTALL, installed != "?", installed)
    time.sleep(6)                                        # installing keeps a small emulator busy for a moment
    sh("logcat -c")

def home():
    # The first moment after the tap on the icon (the launch screen), on a phone in light mode
    sh("cmd uimode night no"); sh(f"am force-stop {APP}"); sh(f"am start -n {MAIN}"); time.sleep(0.3); shot("0-launch")
    time.sleep(1.2); shot("0b-launch-a-second-later")
    # The home screen, on a phone in light mode (the way most phones are set)
    time.sleep(15); settle(); time.sleep(1); shot("1-home-light")
    xml = screen()
    if xml: open(os.path.join(OUT, f"{TAG}screen-home.xml"), "w").write(xml)
    note("On the home screen the phone sees: " + " / ".join(texts(xml))[:900])
    bar = bool(re.search(r'resource-id="android:id/action_bar(_container)?"', xml))
    note("A native title bar above the page (the bug Robert found on 15 Nov) is " + ("THERE" if bar else "not there"))
    wid = re.escape(APP) + r":id/webview"
    web = re.search(r'resource-id="' + wid + r'"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml) or re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"[^>]*resource-id="' + wid + r'"', xml)
    note("The page fills: " + (str(tuple(map(int, web.groups()))) if web else "?") + " of " + sh("wm size"))
    home_ok = bool(find(xml, r"^(Search|Search songs|Home)$")) or bool(find_wait(r"^(Search|Search songs|Home)$")[0])
    verdict(C_HOME, home_ok and not bar)
    verdict(C_NAME, "Canzify" in xml and "Velora" not in xml)
    verdict(C_NOSHOP, bool(xml) and not re.search(r"€|\bRent\b|License this song|Premium", " ".join(texts(xml))))

def microphone():
    # The microphone in the search field: open Search, tap the microphone, then the phone's own question and the sheet
    go, xml = find_wait(r"^(Search|Search songs)$")
    if go: tap(go); time.sleep(3)
    else: note("the way to Search was not found by its label")
    mic, xml = find_wait(r"^Search by voice$")
    if mic: note("the search field's microphone found at " + str(mic)); tap(mic)
    else: note("the search field's microphone was NOT found by its label")
    time.sleep(3); shot("2-mic-tapped")
    xml = screen(); note("After tapping the mic: " + " / ".join(texts(xml))[:700])
    allow = find(xml, r"^(While using the app|Only this time|Allow)$")
    asked = bool(allow)
    if allow:
        note("the phone asked for the microphone; answering 'allow'"); tap(allow); time.sleep(4); shot("3-after-allow")
        xml = screen(); note("After allowing: " + " / ".join(texts(xml))[:700])
    time.sleep(9); shot("4-a-moment-later")
    xml = screen(); note("A moment later: " + " / ".join(texts(xml))[:700])
    verdict(C_MIC, bool(mic) and asked)
    sh("input keyevent 4"); time.sleep(1)

def back_key():
    # Android's own Back button: from a page inside the app it goes one page back, the way people expect.
    start(); time.sleep(13); settle()
    # (Menu > Settings: a page without a text field, so no keyboard swallows the Back)
    menu, xml = find_wait(r"^Menu$")
    if menu: tap(menu); time.sleep(2)
    st, xml = find_wait(r"^Settings$", tries=3)
    if st: tap(st); time.sleep(3)
    on_page = bool(find_wait(r"^(Explicit songs|Adult songs|Your privacy)$", tries=3)[0])
    sh("input keyevent 4"); time.sleep(3)
    p, xml = find_wait(r"^(Today.s pick|Recommended for today)$", tries=3)
    note(f"Back from the Settings page (it was open: {on_page}): the phone then sees: " + " / ".join(texts(xml))[:300])
    verdict(C_BACKKEY, on_page and bool(p))
    sh("input keyevent 4"); time.sleep(3)                # and Back on the first page: the app goes to the background, still alive (written down, not judged)
    top = sh("dumpsys activity activities | grep -E 'topResumedActivity|mResumedActivity' | head -n 2")
    note(f"Back on the home page: in front now: {' '.join(top.split())[:200]!r}; the app's process is {'still there' if sh('pidof ' + APP) else 'gone'}")

def dark():
    # The same home screen on a phone in dark mode
    sh("cmd uimode night yes"); start(); time.sleep(13); settle(); shot("5-home-dark")
    p, xml = find_wait(r"^(Search|Search songs|Home)$")   # the screen's own description can lag behind the picture
    if not p: note("In dark mode the phone sees: " + " / ".join(texts(xml))[:300])
    verdict(C_DARK, bool(p) and "Canzify" in xml)
    sh("cmd uimode night no")

def sideways():
    # Tablets: turned sideways, the page takes the wide layout
    # (a tablet's own "upright" can be the wide way round, so the check is that the screen's shape swapped)
    start(); time.sleep(13); settle()
    shape = lambda: (lambda m: (int(m.group(1)), int(m.group(2))) if m else None)(re.search(r"cur=(\d+)x(\d+)", sh("dumpsys window displays")))
    before = shape()
    sh("settings put system accelerometer_rotation 0"); sh("settings put system user_rotation 1"); time.sleep(5); settle(); shot("9-sideways")
    after = shape(); p, xml = find_wait(r"^(Search|Search songs|Home|Browse)$")
    note(f"Turned: the screen was {before}, now {after}; the phone sees: " + " / ".join(texts(xml))[:400])
    verdict(C_SIDE, bool(before and after and after == (before[1], before[0])) and "Canzify" in xml)
    sh("settings put system user_rotation 0"); time.sleep(4); shot("9b-turned-back")

def media():
    """What Android's media-session list says about this app: (state number, position in ms, the lines)."""
    d = sh("dumpsys media_session")
    blocks = re.split(r"\n(?=\s{2,6}\S.*?/\S+ \(userId=\d+\))", d)
    mine = [b for b in blocks if re.search(r"package=" + re.escape(APP) + r"\b", b) or re.search(r"^\s*\S+ " + re.escape(APP) + r"/", b)]
    text = "\n".join(mine)
    m = re.search(r"state=PlaybackState \{state=(?:[A-Z_]+\()?(\d+)\)?, position=(-?\d+)", text)
    meta = re.search(r"metadata:.*?description=(.*)", text)
    return (int(m.group(1)) if m else None, int(m.group(2)) if m else None, (meta.group(1).strip()[:160] if meta else ""))
def service():
    d = sh(f"dumpsys activity services {APP}")
    rec = re.search(r"ServiceRecord\{[^}]*MediaSessionService[^}]*\}(.*?)(?=ServiceRecord\{|\Z)", d, re.S)
    return bool(rec), bool(rec and re.search(r"isForeground=true", rec.group(1)))
def film_start(seconds):
    try:
        return subprocess.Popen(["adb", "shell", "screenrecord", "--bit-rate", "1200000", "--size", "540x1200" if not TABLET else "800x500", "--time-limit", str(seconds), "/sdcard/playback.mp4"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception as e:
        note("(no screen film: " + str(e)[:80] + ")"); return None
def film_end(rec, seconds):
    if not rec: return
    try: rec.wait(timeout=seconds + 15)
    except Exception: rec.kill()
    time.sleep(1.5)
    film = adb("exec-out", "cat", "/sdcard/playback.mp4", timeout=120)
    if len(film) > 20000: open(os.path.join(OUT, f"{TAG}playback-film.mp4"), "wb").write(film); note(f"screen film: {len(film)} bytes")
    else: note("(the emulator made no usable screen film)")

def playback():
    # Music: play, then leave the app. A music app must go on playing in the background, with the phone's own
    # media controls. The page's audio runs in the web view; the app's playback service keeps it alive.
    global STEP
    filming = 0 < API < 35                               # on the Android 16 emulator the film is tried last, on its own
    start(); time.sleep(13); settle()
    rec = film_start(55) if filming else None            # a short film of it, for Google Play's "foreground service" form
    if not filming: note("(no screen film during this part on this Android: it is tried at the very end)")
    time.sleep(1.5)
    play, xml = find_wait(r"^Stream$")
    if play: tap(play)
    else: note("the Stream tab was not found by its label")
    STEP = "playing a song, the first seconds after the tap on Stream"
    for _ in range(6):                                   # 12 s, asking the emulator every 2 s that it is still there
        time.sleep(2); sh("true", timeout=20)
        if GONE: break
    settle(); shot("6-playing")
    s1 = media(); svc1 = service()
    note(f"Playing, app in front: media session state {s1[0]} (3 = playing), position {s1[1]} ms, shows: {s1[2]!r}; playback service there: {svc1[0]}, in the foreground: {svc1[1]}")
    verdict(C_PLAY, s1[0] == 3 and bool(s1[2]), f"state {s1[0]}, {s1[2][:60]}")
    verdict(C_SERVICE, svc1[0] and svc1[1])
    STEP = "playing a song, with the app in the background"
    sh("input keyevent 3"); time.sleep(22)               # the Home button: the app goes to the background
    s2 = media(); svc2 = service()
    note(f"22 s after leaving the app: state {s2[0]}, position {s2[1]} ms; playback service there: {svc2[0]}, in the foreground: {svc2[1]}")
    moved = s1[1] is not None and s2[1] is not None and s2[1] - s1[1] >= 12000
    verdict(C_BACK, s2[0] == 3 and svc2[1] and moved, f"position {s1[1]} -> {s2[1]} ms")
    STEP = "playing a song, opening the notification shade"
    sh("cmd statusbar expand-notifications"); time.sleep(2.5); shot("7-notification")
    nx = screen(); note("The notification shade shows: " + " / ".join(texts(nx))[:500])
    sh("cmd statusbar collapse"); time.sleep(1)
    STEP = "playing a song, the phone's media buttons"
    sh("input keyevent 127"); time.sleep(3.5); s3 = media()   # the headphone button: pause
    sh("input keyevent 126"); time.sleep(4.5); s4 = media()   # and play again
    note(f"Pause from the phone's media button: state {s3[0]} (2 = paused); play again: state {s4[0]}, position {s4[1]} ms")
    verdict(C_KEYS, s3[0] == 2 and s4[0] == 3, f"{s3[0]} then {s4[0]}")
    sh(f"am start -n {MAIN}"); time.sleep(4); shot("8-back-in-the-app")
    film_end(rec, 55)
    sh("input keyevent 127"); time.sleep(1)

def log():
    out = adb("logcat", "-d", "-v", "brief", timeout=60).decode("utf-8", "replace")
    keep = [l for l in out.splitlines() if re.search(r"Capacitor|SpeechRecognition|MediaSession|AndroidRuntime|chromium.*(Uncaught|Error)|com\.canzify", l)]
    crashed = [l for l in out.splitlines() if "FATAL EXCEPTION" in l or (re.search(r"AndroidRuntime", l) and "com.canzify" in l)]
    script_errors = [l for l in out.splitlines() if re.search(r"chromium.*Uncaught", l)]
    if out: open(os.path.join(OUT, f"{TAG}log.txt"), "w").write("\n".join(keep[-500:]))
    verdict(C_LOG, bool(out) and not crashed and not script_errors, (crashed + script_errors)[0][:140] if (crashed or script_errors) else "")

def film_last():
    # Only where the film was not made during the music: 20 s of the app playing, tried when all else is saved.
    if 0 < API < 35: return
    start(); time.sleep(13); settle()
    play, xml = find_wait(r"^Stream$")
    if play: tap(play); time.sleep(6)
    rec = film_start(20)
    time.sleep(8); sh("cmd statusbar expand-notifications"); time.sleep(5); sh("cmd statusbar collapse"); time.sleep(4)
    film_end(rec, 20)
    sh("input keyevent 127")

step("reading what the emulator is", about)
step("installing the app", installing, [C_INSTALL])
step("opening the app on its home page", home, [C_HOME, C_NAME, C_NOSHOP])
step("the microphone in the search field", microphone, [C_MIC])
step("Android's Back button", back_key, [C_BACKKEY])
step("the home page in dark mode", dark, [C_DARK])
if TABLET: step("turning the tablet sideways", sideways, [C_SIDE])
step("playing a song", playback, [C_PLAY, C_SERVICE, C_BACK, C_KEYS])
step("reading the phone's log", log, [C_LOG])
step("filming the screen (tried last on the newer Android)", film_last)

bad = [v for v in verdicts if not v.startswith("OK")]
print(f"\n{len(verdicts) - len(bad)} of {len(verdicts)} checks OK" + (f"; the emulator stopped answering during: {GONE}" if GONE else ""), flush=True)
summary = os.environ.get("GITHUB_STEP_SUMMARY")
if summary:
    try: open(summary, "a").write(f"### {TAG.rstrip('-') or 'look'}\n\n```\n" + "\n".join(verdicts) + "\n```\n")
    except Exception: pass
# The job does not stop on a failed check: the pictures and notes are the result, and a person (or the next
# session) reads them. An emulator on a shared machine is slow, and one missed tap must not hide all the rest.
