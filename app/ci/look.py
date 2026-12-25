#!/usr/bin/env python3
"""Opens the Canzify app on the Android emulator that the CI job started, uses it, and takes pictures.

    python3 app/ci/look.py <folder for the pictures> <the .apk> [prefix for the file names] [the build before]
    APP_ID=com.canzify.app        which app the file holds (the test app is com.canzify.app.test, the default)
    LOOK_TABLET=1                 also turn the device sideways (for the tablet run)
    LOOK_SCENARIO=<name>          an experiment instead of the usual look (test app only), see experiment() below

Why: nobody at the keyboard has an Android phone. This is a real Android (not a browser pretending), so it shows
what a phone shows: the status bar, the launch, the phone's own "allow the microphone?" question, the playback
notification, and whether the music goes on when the app is in the background.
It needs adb and a running emulator; .github/workflows/app.yml provides both. The pictures and notes are attached
to the pre-release "android-test". The notes end with one line per check:

    OK        checked, and right
    FAILED    checked, and wrong
    NOT RUN   could not be checked, because the emulator itself stopped answering before or during that step

An emulator on a shared machine sometimes dies. The Android 16 one stopped answering on 3 Dec 2026 in every run,
some seconds after a song started with the app in front; with the app in the background the same song played on
(tablet run of build 11), and the Android 14 one plays the same build without trouble. So every question to the
emulator has a time limit, the notes are saved after every step, the checks of the music are made with the fewest
seconds in front, and what the machine and the phone's own log said up to the last second is kept:

    <prefix>host.txt         the machine every 3 s: free memory, load, the emulator's own memory, the step
    <prefix>logcat-end.txt   the last lines of the phone's log (read while it ran, so it survives the emulator)
    <prefix>after.txt        if the emulator stopped answering: is its process still there, and the machine's kernel log"""
import json, os, re, subprocess, sys, tempfile, threading, time, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cdp

OUT = sys.argv[1] if len(sys.argv) > 1 else "look"
APK = sys.argv[2] if len(sys.argv) > 2 else "canzify-android-test.apk"
TAG = sys.argv[3] if len(sys.argv) > 3 else ""
BEFORE = sys.argv[4] if len(sys.argv) > 4 else ""        # the build before this one, when there is one
APP = os.environ.get("APP_ID") or "com.canzify.app.test"
MAIN = APP + "/com.canzify.app.MainActivity"             # the class keeps the app's own name; only the test id has ".test"
TABLET = bool(os.environ.get("LOOK_TABLET"))
SCEN = os.environ.get("LOOK_SCENARIO") or ""
os.makedirs(OUT, exist_ok=True)
LIVE = os.path.join(tempfile.gettempdir(), f"{TAG}logcat-live.txt")     # the phone's whole log; only its end is kept

GONE = ""                                                # the step during which the emulator stopped answering
COLLECTING = False                                       # the stuck watcher is writing down the emulator's threads
STEP = "the start"
notes, verdicts, said = [], [], set()

def note(line):
    print(line, flush=True); notes.append(line)
def verdict(name, ok, detail="", anyway=False):
    """One line per check. Once the emulator is gone, a check can't be called wrong: it was not run
    (anyway=True: this check does not need the emulator any more)."""
    gone = GONE and not anyway
    state = "NOT RUN" if gone else ("OK     " if ok else "FAILED ")
    line = f"{state}  {name}" + (f"  [{detail}]" if detail and not gone else "")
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
def run_here(cmd, timeout=30):
    """A command on this machine (not on the phone); never stops the look."""
    try: return subprocess.run(cmd, shell=True, capture_output=True, timeout=timeout).stdout.decode("utf-8", "replace")
    except Exception as e: return f"({cmd[:40]}: {str(e)[:80]})\n"
def emulator_pid():
    for d in os.listdir("/proc"):
        if d.isdigit():
            try:
                if b"qemu-system" in open(f"/proc/{d}/cmdline", "rb").read(): return int(d)
            except Exception: pass
    return 0
def watch_machine():
    """Every 3 s, one line about this machine: so a look that ends with a silent emulator still says whether the
    emulator's process was killed (no memory left), crashed, or is still there and stuck."""
    f = open(os.path.join(OUT, f"{TAG}host.txt"), "w")
    f.write("time  free-memory-MB  load  emulator-pid  emulator-memory-MB  emulator-threads  step\n")
    while True:
        try:
            mem = dict(l.split(":", 1) for l in open("/proc/meminfo").read().splitlines()[:6])
            free = int(mem.get("MemAvailable", "0 kB").split()[0]) // 1024
            pid = emulator_pid(); rss = thr = 0
            if pid:
                st = open(f"/proc/{pid}/status").read()
                rss = int((re.search(r"VmRSS:\s+(\d+)", st) or [0, 0])[1]) // 1024; thr = int((re.search(r"Threads:\s+(\d+)", st) or [0, 0])[1])
            f.write(f"{time.strftime('%H:%M:%S')}  {free}  {open('/proc/loadavg').read().split()[0]}  {pid}  {rss}  {thr}  {STEP}{'  [emulator gone]' if GONE else ''}\n"); f.flush()
        except Exception as e:
            try: f.write(f"({str(e)[:80]})\n"); f.flush()
            except Exception: pass
        time.sleep(3)
def stuck_watch():
    """(LOOK_STUCK=1) Asks the emulator on its own every few seconds. The moment it stops answering while its process
    is still there, what each of its threads is doing is written down, once: <prefix>stuck-threads.txt.
    (An emulator that hangs is ended by its own watchdog some 45 s later, so this has to be quick.)"""
    global COLLECTING
    misses = 0
    while True:
        time.sleep(4)
        pid = emulator_pid()
        if not pid: return
        try: ok = b"here" in subprocess.run(["adb", "shell", "echo", "here"], capture_output=True, timeout=8).stdout
        except Exception: ok = False
        misses = 0 if ok else misses + 1
        if misses < 2: continue
        COLLECTING = True
        t = time.strftime("%H:%M:%S")
        out = [f"{t}: no answer from the emulator twice in a row during: {STEP}. Its process ({pid}) is still there.", "",
               "== its threads, busiest first", run_here(f"top -H -b -n 1 -p {pid} | head -n 40", 20),
               "== where each thread stands (gdb)", run_here(f"sudo -n timeout 45 gdb -q -batch -iex 'set debuginfod enabled off' -iex 'set pagination off' -p {pid} -ex 'thread apply all bt 14' 2>&1 | tail -n 2500", 60)]
        try: open(os.path.join(OUT, f"{TAG}stuck-threads.txt"), "w").write("\n".join(out))
        except Exception: pass
        print(f"(the emulator's threads at the moment it was stuck are in {TAG}stuck-threads.txt)", flush=True)
        COLLECTING = False
        return
def after():
    """The emulator stopped answering: write down what this machine knows about it."""
    pid = emulator_pid()
    out = [f"The emulator stopped answering during: {GONE}", f"Its process is {'still there (pid ' + str(pid) + '): stuck, not crashed' if pid else 'gone: it crashed or was killed'}", ""]
    out += ["== processes", run_here("ps -eo pid,stat,rss,pcpu,etime,comm --sort=-rss | head -n 12"), "== memory", run_here("free -m")]
    if pid: out += ["== the emulator's busiest threads", run_here(f"top -H -b -n 1 -p {pid} | head -n 30")]
    out += ["== the emulator's own crash reports (it writes one when it ends itself)", run_here("ls -laR /tmp/android-runner 2>/dev/null | head -n 40")]
    out += ["== this machine's kernel log, the end (a killed or crashed process is named here)", run_here("sudo -n dmesg -T 2>/dev/null | tail -n 60 || dmesg | tail -n 60")]
    try: open(os.path.join(OUT, f"{TAG}after.txt"), "w").write("\n".join(out))
    except Exception: pass
    note(out[1] + f" (more in {TAG}after.txt and {TAG}host.txt)")
def lost():
    global GONE
    if not GONE and not there():
        GONE = STEP
        note(f"THE EMULATOR STOPPED ANSWERING during: {STEP}. Nothing after this could be checked on it.")
        after()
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
def settle(rounds=4):
    """The emulator's own windows can sit on top of the app: "Pixel Launcher isn't responding" on a slow machine.
    The launcher is not needed here, so it is closed (it comes back by itself); anything else is told to wait.
    If Canzify itself is named, that is written down loudly. Hands back the screen as it is afterwards."""
    xml = screen()
    for _ in range(rounds):
        if not re.search(r"isn.{1,6}t responding", xml): break
        who = " / ".join(t for t in texts(xml) if re.search(r"responding", t))[:120]
        ours = "Canzify" in who
        if ours: note(f"THE APP ITSELF WAS REPORTED AS NOT RESPONDING during: {STEP} ({who})")
        b = find(xml, r"^Wait$") if ours else (find(xml, r"^Close app$") or find(xml, r"^Wait$"))
        if not b: break
        print(f"(the emulator showed \"{who}\" on top; tapped {'Wait' if ours else 'Close app'})", flush=True)
        tap(b); time.sleep(6); xml = screen()
    return xml
def alive(seconds):
    """Only asks the emulator every 2 s whether it is there (no picture, no screen description). Seconds it answered."""
    t0 = time.time()
    while time.time() - t0 < seconds and not GONE:
        time.sleep(2); sh("true", timeout=20)
    return int(min(seconds, time.time() - t0))
def js(script, quiet=False):
    """Runs a script inside the app's page through DevTools. Only a debug build (the test app) can be reached."""
    try:
        pid = (sh(f"pidof {APP}").split() or [""])[0]
        if not pid: raise RuntimeError("the app is not running")
        adb("forward", "tcp:9222", f"localabstract:webview_devtools_remote_{pid}", timeout=20)
        page = cdp.Page(cdp.page_url(9222, "localhost"))
        try: return page.evaluate(script)
        finally: page.close()
    except Exception as e:
        if not quiet: note(f"(could not run a script in the page: {str(e)[:160]})")
        return None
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

def step(name, run, checks=(), anyway=False):
    """One part of the look. If the emulator is already gone, its checks are written down as not run
    (anyway=True: the step does not need the emulator and is run all the same)."""
    global STEP
    if not (GONE and anyway): STEP = name
    if GONE and not anyway:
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
C_WHY = "the microphone first says what it is for; the phone's own question comes after a tap on it"
C_MIC = "a tap on the microphone opens the phone's own permission question"
C_BACKKEY = "Android's Back button goes one page back inside the app"
C_HOMEBACK = "Back on the home page leaves the app in the background, and the music goes on"
C_SWIPE = "swiping the app away from the recent apps stops the music and takes its notification away"
C_LINK = "a song link from the website opens that song in the app: when it starts the app, and while the app is open"
C_ICON = "the icon has a one-colour layer for themed home screens"
C_DARK = "the home page also opens on a phone in dark mode"
C_SIDE = "the tablet turns sideways and the page follows"
C_PLAY = "a song plays and Android sees a media session with its title"
C_SERVICE = "the playback service is started once and runs in the foreground while music plays"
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
    there_, xml = find_wait(r"^(Search|Search songs|Home)$")                 # a slow emulator can hand back nothing at first: asked again
    if xml: open(os.path.join(OUT, f"{TAG}screen-home.xml"), "w").write(xml)
    note("On the home screen the phone sees: " + " / ".join(texts(xml))[:900])
    bar = bool(re.search(r'resource-id="android:id/action_bar(_container)?"', xml))
    note("A native title bar above the page (the bug Robert found on 15 Nov) is " + ("THERE" if bar else "not there"))
    wid = re.escape(APP) + r":id/webview"
    web = re.search(r'resource-id="' + wid + r'"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml) or re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"[^>]*resource-id="' + wid + r'"', xml)
    note("The page fills: " + (str(tuple(map(int, web.groups()))) if web else "?") + " of " + sh("wm size"))
    verdict(C_HOME, bool(there_) and not bar)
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
    xml = find_wait(r"only while this window is open")[1]                    # the big tablet described the page behind the window first
    note("After tapping the mic: " + " / ".join(texts(xml))[:700])
    ask = r"^(While using the app|Only this time|Allow)$"
    why = "only while this window is open" in xml and "keeps no recording" in xml; early = bool(find(xml, ask))
    inside, xml = find_wait(r"^Tap the mic and speak$")                     # the microphone in the app's own window
    verdict(C_WHY, why and not early and bool(inside), f"the sentence is there: {why}; the phone asked before the tap: {early}")
    if inside: tap(inside); time.sleep(3); shot("2b-the-phone-asks")
    allow, xml = find_wait(ask, tries=3); asked = bool(allow)
    if allow:
        note("the phone asked for the microphone; answering 'allow'"); tap(allow); time.sleep(4); shot("3-after-allow")
        xml = screen(); note("After allowing: " + " / ".join(texts(xml))[:700])
    time.sleep(9); shot("4-a-moment-later")
    xml = screen(); note("A moment later: " + " / ".join(texts(xml))[:700])
    verdict(C_MIC, bool(mic) and asked)
    sh("input keyevent 4"); time.sleep(1)

def in_front():
    return " ".join(sh("dumpsys activity activities | grep -E 'topResumedActivity|mResumedActivity' | head -n 2").split())
def songs_inside():
    """(number, title) of the songs in the file under test, read from the file itself."""
    with zipfile.ZipFile(APK) as z: t = z.read("assets/public/data/catalogue.js").decode("utf-8")
    return [(s["id"], s["title"]) for s in json.loads(t[t.index("window.VELORA_DATA=") + 19:].rstrip().rstrip(";"))["songs"]]
def song_links():
    # A song's address on the website, opened the way a message or a browser opens it. On a person's phone the website's
    # consent (assetlinks.json) decides whether the app may take it; the emulator's file is signed with the test key, which
    # the website does not name, so here the phone is told that the consent was given. Then it is asked which app takes the link.
    (a, ta), (b, tb) = songs_inside()[:2]
    sh(f"am force-stop {APP}"); sh(f"pm set-app-links --package {APP} 2 canzify.com")
    note("Who may open canzify.com: " + " ".join(sh(f"pm get-app-links {APP}").split())[:300])
    view = lambda i: sh(f"am start -W -a android.intent.action.VIEW -c android.intent.category.BROWSABLE -d https://canzify.com/song/{i}/", timeout=120)
    has = lambda title: (lambda p: bool(p[0]) and APP + "/" in in_front())(find_wait("^" + re.escape(title) + "$", tries=3))
    said1 = " ".join(view(a).split())[:200]; time.sleep(12); settle(); cold = has(ta); shot("5b-opened-by-a-song-link")
    said2 = " ".join(view(b).split())[:200]; time.sleep(4); warm = has(tb)
    note(f"A song link that starts the app: {said1!r}: shows {ta!r}: {cold}. A second one while it is open: {said2!r}: shows {tb!r}: {warm}")
    other = sh("am start -W -a android.intent.action.VIEW -c android.intent.category.BROWSABLE -d https://canzify.com/privacy/", timeout=120); time.sleep(3)
    stays = APP + "/" not in other                                          # only songs: the site's other pages stay with the browser
    note(f"The website's privacy page as a link goes to: {' '.join(other.split())[:200]!r}")
    verdict(C_LINK, cold and warm and stays, f"starting: {cold}, open: {warm}, other pages left alone: {stays}")
    sh("input keyevent 3"); time.sleep(1)
def icon():
    # The compiled icon inside the installed file (its XML keeps the names of its parts as text)
    with zipfile.ZipFile(APK) as z: parts = [n for n in z.namelist() if n.startswith("res/") and n.endswith(".xml") and b"m\0o\0n\0o\0c\0h\0r\0o\0m\0e" in z.read(n) or n.startswith("res/") and n.endswith(".xml") and b"monochrome" in z.read(n)]
    verdict(C_ICON, bool(parts), str(parts[:3]))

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
    note(f"Back on the home page: in front now: {in_front()[:200]!r}; the app's process is {'still there' if sh('pidof ' + APP) else 'gone'}")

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
    """The playback service: (is it there, in the foreground, will Android tell it when nobody needs it any more).
    The last one is False after two starts on top of each other: then the service never ends its media session."""
    d = sh(f"dumpsys activity services {APP}")
    rec = re.search(r"ServiceRecord\{[^}]*MediaSessionService[^}]*\}(.*?)(?=ServiceRecord\{|\Z)", d, re.S)
    bound = re.findall(r"hasBound=(true|false)", rec.group(1)) if rec else []
    return bool(rec), bool(rec and re.search(r"isForeground=true", rec.group(1))), "false" not in bound if bound else None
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
    # The order matters on the newer emulators: they stop answering some seconds after a song starts with the app in
    # front. So the four checks are made first, with only a few seconds in front and without pictures; the long look
    # at the playing app in front comes after them, one kind of question at a time, to see which one it cannot take.
    global STEP
    filming = 0 < API < 35                               # the newer emulators are filmed last, on their own
    start(); time.sleep(13); settle()
    rec = film_start(55) if filming else None            # a short film of it, for Google Play's "foreground service" form
    if not filming: note("(no screen film during this part on this Android: it is tried at the very end)")
    time.sleep(1.5)
    play, xml = find_wait(r"^Stream$")
    if play: tap(play)
    else: note("the Stream tab was not found by its label")
    STEP = "playing a song, the first seconds after the tap on Stream"
    alive(8)
    s1 = media(); svc1 = service()
    note(f"Playing, app in front: media session state {s1[0]} (3 = playing), position {s1[1]} ms, shows: {s1[2]!r}; playback service there: {svc1[0]}, in the foreground: {svc1[1]}, started once: {'not known' if svc1[2] is None else svc1[2]}")
    verdict(C_PLAY, s1[0] == 3 and bool(s1[2]), f"state {s1[0]}, {s1[2][:60]}")
    verdict(C_SERVICE, svc1[0] and svc1[1] and svc1[2] is not False, f"there {svc1[0]}, in the foreground {svc1[1]}, started once {svc1[2]}")
    if filming: settle(); shot("6-playing")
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
    leave_by_back()
    front()
    film_end(rec, 55)
    if not GONE: swiped_away()
    sh("input keyevent 127"); time.sleep(1)

def leave_by_back():
    """The app in front, a song playing: Back closes the player, then leaves the app from its home page. The song goes on."""
    global STEP
    STEP = "leaving the app with the Back button while a song plays"
    sh(f"am start -n {MAIN}"); time.sleep(3); n = 0; s0 = media()
    while n < 4 and APP + "/" in in_front(): sh("input keyevent 4"); n += 1; time.sleep(2.5)
    left = APP + "/" not in in_front(); s1 = media(); time.sleep(10); s2 = media()  # the page tells its place every 4 s or more, so 10 s show at least 3.5 s of it
    note(f"Back {n} times while a song plays: the app left the front: {left}; the song: state {s2[0]}, position {s0[1]} -> {s1[1]} -> {s2[1]} ms")
    verdict(C_HOMEBACK, left and 1 <= n <= 3 and s2[0] == 3 and s1[1] is not None and s2[1] is not None and s2[1] - s1[1] >= 3500, f"{n} times Back, state {s2[0]}, {s1[1]} -> {s2[1]} ms")

def swiped_away():
    """A song playing, the app in the background, then taken off the list of recent apps: the music and its notification end."""
    global STEP
    STEP = "swiping the app away from the recent apps while a song plays"
    s0 = media()
    if s0[0] != 3: sh("input keyevent 126"); time.sleep(4); s0 = media()
    sh("input keyevent 3"); time.sleep(3)
    task = lambda: (re.search(r"taskId=(\d+): " + re.escape(APP) + "/", sh("am stack list")) or [None, ""])[1]
    t = task(); said_so = sh(f"am stack remove {t}") if t else ""; time.sleep(7)
    left = task(); s1 = media(); svc = service(); shade = sh("dumpsys notification --noredact"); note_there = bool(re.search(r"NotificationRecord\(.*pkg=" + re.escape(APP) + r"\b", shade))
    note(f"Swiped away while a song played (state {s0[0]}, task {t or 'not found'}{', ' + said_so[:80] if said_so else ''}): still in the recent apps: {bool(left)}; media session: {s1[0]}; playback service there: {svc[0]}; a notification of the app: {note_there}")
    verdict(C_SWIPE, s0[0] == 3 and bool(t) and not left and s1[0] is None and not svc[0] and not note_there, f"state {s0[0]} -> {s1[0]}, service {svc[0]}, notification {note_there}")

def front(seconds=40):
    """The playing app in front again, one kind of question at a time: first only "are you there?", then the
    screen's own description, then a picture. Written down, not judged: it says what an emulator cannot take."""
    global STEP
    STEP = "the playing app in front again, only asking the emulator whether it is there"
    sh(f"am start -n {MAIN}")
    n = alive(seconds); s = media()
    note(f"In front again while playing: the emulator answered for {n} of {seconds} s" + ("" if GONE else f"; the song is at {s[1]} ms, state {s[0]}"))
    if GONE: return
    STEP = "the playing app in front again, reading the screen's own description"
    xml = settle(); alive(6)
    note("In front again: the screen's description was read" + (" and the emulator went on answering" if not GONE else "") + ": " + " / ".join(texts(xml))[:200])
    if GONE: return
    STEP = "the playing app in front again, taking a picture"
    shot("8-back-in-the-app"); alive(6)
    if not GONE: note("In front again: a picture was taken and the emulator went on answering")

# Experiments (LOOK_SCENARIO, the test app only, which a script can reach from outside): the player with one part
# switched off, or something else in its place, to find what an emulator cannot take. Each stays in front for some
# three minutes: 45 s in which the emulator is only asked whether it is there, six rounds of "describe the screen"
# and "take a picture", and 30 s more.
#   full      the song plays as it does for a listener (nothing switched off)
#   bare      the app's playback service is never told anything: the page's audio element plays alone, as in a browser
#   tone      no song, no download, no player: the page plays a plain test tone
#   ticker    no sound at all: a small counter on the page changes four times a second
NO_SERVICE = """(() => { const C = window.Capacitor, p = C.nativePromise.bind(C);
  C.nativePromise = (plugin, method, o) => plugin === "MediaSession" ? Promise.resolve({}) : p(plugin, method, o); return "the playback service hears nothing"; })()"""
TONE = """(() => { const c = new (window.AudioContext || window.webkitAudioContext)(), o = c.createOscillator(), g = c.createGain();
  g.gain.value = 0.05; o.frequency.value = 330; o.connect(g); g.connect(c.destination); o.start(); window.__tone = c;
  return "a plain test tone plays (" + c.state + ")"; })()"""
TICKER = """(() => { const d = document.createElement("div"); d.style.cssText = "position:fixed;left:8px;bottom:90px;z-index:99;background:#333;color:#fff;padding:4px 8px;border-radius:6px;font:14px sans-serif";
  document.body.appendChild(d); let n = 0; setInterval(() => { d.textContent = "tick " + (++n); d.style.width = (60 + n % 40) + "px"; }, 250); return "a counter ticks four times a second"; })()"""
STATE = r"""(() => { const a = document.querySelector("#audio"), t = document.querySelector("#npTitle"), c = window.__tone;
  return { at: Math.round(a.currentTime * 10) / 10, paused: a.paused, bigPlayer: document.body.classList.contains("np-open"), song: t ? t.textContent : "",
           tone: c ? c.state + " " + Math.round(c.currentTime) + " s" : "", webView: (navigator.userAgent.match(/Chrome\/([\d.]+)/) || [])[1] }; })()"""
def experiment():
    global STEP
    start(); time.sleep(13); settle()
    play, xml = find_wait(r"^Stream$")
    did = []
    if SCEN == "bare": did.append(js(NO_SERVICE))
    if SCEN == "tone": did.append(js(TONE))
    elif SCEN == "ticker": did.append(js(TICKER))
    elif play: tap(play); time.sleep(2)
    else: note("the Stream tab was not found by its label")
    note(f"EXPERIMENT {SCEN}: {'; '.join(str(x) for x in did if x) or 'nothing switched off'}. At the start: {js(STATE)}")
    STEP = f"experiment {SCEN}: in front for 45 s, only asking the emulator whether it is there"
    n = alive(45)
    now = None if GONE else js(STATE, quiet=True); s = media(); svc = service()
    note(f"EXPERIMENT {SCEN}: the emulator answered for {n} of 45 s. Then: {now}; Android's media session: state {s[0]}, {s[2]!r}; playback service there: {svc[0]}")
    verdict(f"experiment {SCEN}: the emulator goes on answering for 45 s", n >= 45 and not GONE)
    rounds = 0
    for i in range(6):
        if GONE: break
        STEP = f"experiment {SCEN}: round {i + 1} of 6, reading the screen's own description"
        settle()
        if GONE: break
        STEP = f"experiment {SCEN}: round {i + 1} of 6, taking a picture"
        shot("x-" + SCEN); alive(6)
        if not GONE: rounds += 1
    note(f"EXPERIMENT {SCEN}: rounds of screen description and picture it went through: {rounds} of 6" + ("" if GONE else f". Then: {js(STATE, quiet=True)}"))
    verdict(f"experiment {SCEN}: and through six rounds of screen descriptions and pictures", rounds == 6 and not GONE)
    n2 = 0
    if not GONE:
        STEP = f"experiment {SCEN}: 30 s more in front"
        n2 = alive(30); end = None if GONE else js(STATE, quiet=True)
        note(f"EXPERIMENT {SCEN}: 30 s more: answered for {n2} s. At the end: {end}")
    verdict(f"experiment {SCEN}: and for 30 s more", n2 >= 30 and not GONE)
    sh("input keyevent 127")

def log():
    # Read from the copy that was written while the phone ran, so it is there even when the emulator is not.
    global LOGCAT
    try:
        if LOGCAT: LOGCAT.terminate(); LOGCAT.wait(timeout=10)
    except Exception: pass
    LOGCAT = None
    try: lines = open(LIVE, encoding="utf-8", errors="replace").read().splitlines()
    except Exception: lines = []
    keep = [l for l in lines if re.search(r"Capacitor|SpeechRecognition|MediaSession|AndroidRuntime|chromium.*(Uncaught|Error)|com\.canzify|lowmemory|Watchdog|ANR in", l)]
    # a crash counts when it is the app's own process: Android writes "Process: <the app>" under "FATAL EXCEPTION"
    # (the tool that reads the screen, uiautomator, sometimes dies with one of its own: that is not the app)
    crashed = []
    for i, l in enumerate(lines):
        if "FATAL EXCEPTION" in l and any("Process: " + APP.replace(".test", "") in x for x in lines[i:i + 6]): crashed.append(l.strip())
        if "ANR in " + APP.replace(".test", "") in l: crashed.append(l.strip())
    script_errors = [l.strip() for l in lines if re.search(r"chromium.*Uncaught", l)]
    try:
        open(os.path.join(OUT, f"{TAG}log.txt"), "w").write("\n".join(keep[-600:]))
        open(os.path.join(OUT, f"{TAG}logcat-end.txt"), "w").write("\n".join(lines[-4000:]))
    except Exception: pass
    verdict(C_LOG, bool(lines) and not crashed and not script_errors, (crashed + script_errors)[0][-140:] if (crashed or script_errors) else f"{len(lines)} lines read", anyway=True)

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

LOGCAT = None
def listen():
    """From here on the phone's log is copied to this machine as it is written."""
    global LOGCAT
    try: LOGCAT = subprocess.Popen(["adb", "logcat", "-v", "threadtime"], stdout=open(LIVE, "wb"), stderr=subprocess.DEVNULL)
    except Exception as e: note("(the phone's log could not be followed: " + str(e)[:80] + ")")

threading.Thread(target=watch_machine, daemon=True).start()
WATCH = threading.Thread(target=stuck_watch, daemon=True) if os.environ.get("LOOK_STUCK") else None
if WATCH: WATCH.start()
step("reading what the emulator is", about)
step("installing the app", installing, [C_INSTALL])
listen()
if SCEN:
    step("opening the app on its home page", home, [C_HOME, C_NAME, C_NOSHOP])
    step(f"experiment {SCEN}", experiment)
    step("reading the phone's log", log, [C_LOG], anyway=True)
else:
    step("opening the app on its home page", home, [C_HOME, C_NAME, C_NOSHOP])
    step("the icon", icon, [C_ICON])
    step("the microphone in the search field", microphone, [C_WHY, C_MIC])
    step("Android's Back button", back_key, [C_BACKKEY])
    step("a song link from the website", song_links, [C_LINK])
    step("the home page in dark mode", dark, [C_DARK])
    if TABLET: step("turning the tablet sideways", sideways, [C_SIDE])
    step("playing a song", playback, [C_PLAY, C_SERVICE, C_BACK, C_KEYS, C_HOMEBACK, C_SWIPE])
    if not GONE: step("filming the screen (tried last on the newer Android)", film_last)
    step("reading the phone's log", log, [C_LOG], anyway=True)
if WATCH and COLLECTING: WATCH.join(90)                  # let it finish writing before this script ends
save()

bad = [v for v in verdicts if not v.startswith("OK")]
print(f"\n{len(verdicts) - len(bad)} of {len(verdicts)} checks OK" + (f"; the emulator stopped answering during: {GONE}" if GONE else ""), flush=True)
summary = os.environ.get("GITHUB_STEP_SUMMARY")
if summary:
    try: open(summary, "a").write(f"### {TAG.rstrip('-') or 'look'}\n\n```\n" + "\n".join(verdicts) + "\n```\n")
    except Exception: pass
# The job does not stop on a failed check: the pictures and notes are the result, and a person (or the next
# session) reads them. An emulator on a shared machine is slow, and one missed tap must not hide all the rest.
