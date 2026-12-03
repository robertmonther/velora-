"""The site has two faces, chosen in config.js.

  launch  the way it is published today: sales:false, demo:false, upload.open:false. No shop anywhere, and the
          Upload button only for an account that may upload. tests/launch.py walks through this face.
  full    everything switched on, the way it will be once the shop opens and creators can upload: sales:true,
          demo:true (payments are examples), upload.open:true. The older checks (run.py, payments.py, upload.py,
          accounts.py, voice.py) walk through this face, so the shop that is switched off today stays checked.

full_config(text) turns the config.js of this repo into the full face. It stops if config.js no longer has the
three switches where it expects them, so a renamed switch cannot make the checks test the wrong face silently."""
import os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def launch_config():
    return open(os.path.join(ROOT, "config.js"), encoding="utf-8").read()

def full_config(text=None):
    s = launch_config() if text is None else text
    for pattern, new in ((r"\n  sales: false,", "\n  sales: true,"), (r"\n  demo: false,", "\n  demo: true,"), (r"\n    open: false,", "\n    open: true,")):
        s, n = re.subn(pattern, new, s)
        if n != 1: raise SystemExit("tests/modes.py: config.js no longer has the switch " + pattern.strip())
    return s

async def use_full(ctx, text=None):
    """Give every page of this browser context the full face."""
    body = full_config(text)
    await ctx.route("**/config.js*", lambda r: r.fulfill(body=body, content_type="application/javascript"))
