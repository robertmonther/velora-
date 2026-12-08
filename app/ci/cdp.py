"""A very small client for Chrome's DevTools protocol, with nothing but Python's own library.

    import cdp
    page = cdp.Page(cdp.page_url(9222, "localhost"))     # the first open page whose address has "localhost" in it
    page.evaluate("document.title")                      # runs the script in the page and hands back its value
    page.close()

Why: app/ci/look.py uses it on the emulator to switch one part of the player off at a time (only the test app
allows this: a debug build's web view can be reached from adb). The store build cannot be reached this way.
On the emulator the web view's DevTools socket is first forwarded to a local port:
    adb forward tcp:9222 localabstract:webview_devtools_remote_<pid of the app>"""
import base64, json, os, socket, struct, urllib.request
from urllib.parse import urlparse

def pages(port, timeout=10):
    return json.loads(urllib.request.urlopen(f"http://127.0.0.1:{port}/json", timeout=timeout).read())

def page_url(port, part="", timeout=10):
    """The DevTools address of the first page whose own address contains `part`."""
    for p in pages(port, timeout):
        if p.get("type", "page") == "page" and part in p.get("url", "") and p.get("webSocketDebuggerUrl"): return p["webSocketDebuggerUrl"]
    raise RuntimeError("no page with '%s' in its address is open" % part)

class Page:
    def __init__(self, ws_url, timeout=20):
        u = urlparse(ws_url)
        self.s = socket.create_connection((u.hostname, u.port or 80), timeout=timeout)
        self.s.settimeout(timeout); self.n = 0
        key = base64.b64encode(os.urandom(16)).decode()
        self.s.sendall((f"GET {u.path or '/'} HTTP/1.1\r\nHost: {u.hostname}:{u.port or 80}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                        f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n").encode())
        head = b""
        while b"\r\n\r\n" not in head:
            c = self.s.recv(1)
            if not c: raise RuntimeError("the DevTools socket closed during the handshake")
            head += c
        if b" 101 " not in head.split(b"\r\n", 1)[0]: raise RuntimeError("DevTools refused the connection: " + head[:80].decode("latin1"))

    def _read(self, n):
        out = b""
        while len(out) < n:
            c = self.s.recv(n - len(out))
            if not c: raise RuntimeError("the DevTools socket closed")
            out += c
        return out
    def _send(self, payload, opcode=1):
        mask = os.urandom(4); n = len(payload)
        head = bytes([0x80 | opcode]) + (bytes([0x80 | n]) if n < 126 else bytes([0x80 | 126]) + struct.pack(">H", n) if n < 65536 else bytes([0x80 | 127]) + struct.pack(">Q", n))
        self.s.sendall(head + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(payload)))
    def _message(self):
        """One whole text message (frames put together); pings are answered, a close ends it."""
        whole = b""
        while True:
            b0, b1 = self._read(2)
            n = b1 & 0x7F
            if n == 126: n = struct.unpack(">H", self._read(2))[0]
            elif n == 127: n = struct.unpack(">Q", self._read(8))[0]
            mask = self._read(4) if b1 & 0x80 else b""
            data = self._read(n)
            if mask: data = bytes(b ^ mask[i % 4] for i, b in enumerate(data))
            op = b0 & 0x0F
            if op == 9: self._send(data, 10); continue
            if op == 8: raise RuntimeError("DevTools closed the connection")
            if op in (0, 1, 2): whole += data
            if b0 & 0x80 and op in (0, 1, 2): return whole.decode("utf-8", "replace")

    def call(self, method, params=None):
        self.n += 1; me = self.n
        self._send(json.dumps({"id": me, "method": method, "params": params or {}}).encode())
        while True:
            m = json.loads(self._message())
            if m.get("id") == me:
                if "error" in m: raise RuntimeError(m["error"].get("message", "DevTools error"))
                return m.get("result", {})
    def evaluate(self, expression):
        """Runs the script in the page (as if the person had tapped: sound may start) and returns its value."""
        r = self.call("Runtime.evaluate", {"expression": expression, "returnByValue": True, "awaitPromise": True, "userGesture": True})
        if r.get("exceptionDetails"):
            d = r["exceptionDetails"]; raise RuntimeError((d.get("exception", {}).get("description") or d.get("text") or "script error")[:300])
        return r.get("result", {}).get("value")
    def close(self):
        try: self.s.close()
        except Exception: pass
