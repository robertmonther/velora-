"""A stand-in for the Canzify server (Supabase) and for the payment provider, for the checks only.

It serves the site's files and answers the same addresses the real server has, under /__supa/:
sign-in, the owner setup, the server functions, file storage, and the shop (starting a payment, a stand-in
payment page, licenses, Premium). It keeps everything in memory and applies the same main rules as
supabase/schema.sql (who may upload, what Publish checks, who gets a license), so the site can be walked
through from start to finish without touching the real project or a real payment provider.

    python3 tests/fake_backend.py <site folder> <port>
"""
import random
import base64, hashlib, json, os, re, sys, threading, time, uuid
from email.parser import BytesParser
from http.server import ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs, unquote
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from server import H

P = "/__supa"
SETUP_CODE = "TEST-CODE-1234"
LOCK = threading.Lock()
DB = {"users": {}, "tokens": {}, "artists": {}, "songs": {}, "records": [], "files": {}, "setup_used": False, "next": 1001, "log": [], "mail": [],
      # the shop (payments): closed by default, like the real one
      "shop": {"open": False, "currency": "eur", "rent": 900, "buy": 4900, "premium": 1400, "rent_days": 30}, "licenses": [], "premium": {}, "checkouts": {}, "hook_delay": 0.0,
      # reports about songs, and the bundled songs the owner took off every screen
      "reports": [], "hidden": {},
      # what the owner changed from the admin console
      "admin_log": []}
def new_code(): return "%06d" % random.randrange(1000000)
def send_mail(usr, kind, key):
    usr[key] = new_code(); DB["mail"].append({"to": usr["email"], "kind": kind, "code": usr[key]})

def b64(d): return base64.urlsafe_b64encode(json.dumps(d).encode()).decode().rstrip("=")
def token_for(u):
    now = int(time.time())
    return b64({"alg": "HS256", "typ": "JWT"}) + "." + b64({"sub": u["id"], "email": u["email"], "role": "authenticated", "aud": "authenticated", "iat": now, "exp": now + 3600, "session_id": str(uuid.uuid4())}) + ".c2ln"
def user_json(u):
    return {"id": u["id"], "aud": "authenticated", "role": "authenticated", "email": u["email"], "email_confirmed_at": "2026-11-11T10:00:00Z", "phone": "",
            "app_metadata": {"provider": "email", "providers": ["email"]}, "user_metadata": {}, "identities": [], "created_at": "2026-11-11T10:00:00Z", "updated_at": "2026-11-11T10:00:00Z"}
def session(u):
    t = token_for(u); DB["tokens"][t] = u["id"]
    return {"access_token": t, "token_type": "bearer", "expires_in": 3600, "expires_at": int(time.time()) + 3600, "refresh_token": "rt-" + u["id"], "user": user_json(u)}
def add_user(email, password, role="listener", name=""):
    u = {"id": str(uuid.uuid4()), "email": email.lower(), "password": password, "role": role, "name": name, "joined": time.time()}
    DB["users"][u["email"]] = u; return u
def by_id(uid): return next((u for u in DB["users"].values() if u["id"] == uid), None)
def song_json(s):
    rec = next((r for r in DB["records"] if r["song_id"] == s["id"] and r["kind"] == "published"), None)
    title = s["title"] + (f" ({s['version']})" if s.get("version") else "")
    return {"id": s["id"], "title": title, "genre": s["genre"], "subgenre": s.get("subgenre"), "tags": s["moods"], "mood": s["moods"][0], "language": s["language"], "explicit": s["explicit"], "adult": s["adult"],
            "duration": s["duration"], "bpm": None, "key": None, "audio": s["audio_path"], "art": s["cover_path"], "color": s.get("color"), "sections": s["sections"], "bestPart": s["best_part"],
            "lyrics": s["lyrics"], "lyricsSynced": s["lyrics_synced"], "lyricsNote": None if not s["lyrics"] else ("Lyrics from the artist." if s["lyrics_synced"] else "Lyrics from the artist; not timed to the music yet."),
            "created": s.get("created_on") or None, "published": s["published_at"][:10], "artist": s["artist_id"], "credits": s["credits"], "ai": s["ai"], "holder": s["holder"], "release": s.get("release_info") or {},
            "record": {"id": rec["id"], "at": rec["at"], "hash": rec["hash"]} if rec else None}
def add_record(song, kind, title, artist, holder, details):
    prev = DB["records"][-1]["hash"] if DB["records"] else None
    at = time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime()) + ".000Z"
    h = hashlib.sha256("|".join([prev or "", song, kind, at, title, artist or "", holder or "", json.dumps(details, sort_keys=True)]).encode()).hexdigest()
    r = {"id": len(DB["records"]) + 1, "song_id": song, "kind": kind, "at": at, "title": title, "artist": artist, "holder": holder, "details": details, "prev": prev, "hash": h}
    DB["records"].append(r); return r

# ---------- The shop: what supabase/schema.sql and the two payment functions do, in memory ----------
USE = {"rent": "One piece of content on one channel, published within {d} days of purchase. Content published in time may stay online.",
       "buy": "Unlimited content on the buyer's own channels, for life. Not exclusive.",
       "premium": "Content published on the member's own channels while Premium is active. Content published in that time may stay online."}
def iso(t=None): return time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(t if t is not None else time.time())) + "+00:00"
def is_member(uid): return bool(uid) and DB["premium"].get(uid, {}).get("until", 0) > time.time()
def lic_json(l, public=False):
    st = l["status"]
    if public and st == "active" and l["type"] == "premium" and not is_member(l.get("user")): st = "membership ended"
    return {"id": l["id"], "song_id": l["song_id"], "song_title": l["song_title"], "type": l["type"], "buyer_name": l["buyer_name"], "allowed_use": l["allowed_use"],
            "issued_at": l["issued_at"], "valid_until": l["valid_until"], "status": st}
BUNDLED = {x["id"]: x["title"] for x in json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "catalogue.json"), encoding="utf-8"))["songs"]}
def song_title(song_id):
    """The catalogue's own title of a song that can be licensed: a published upload or a bundled song. None = unknown."""
    sg = DB["songs"].get(song_id)
    if sg and sg.get("status") == "published": return sg["title"] + (f" ({sg['version']})" if sg.get("version") else "")
    return BUNDLED.get(song_id)
def real_title(song_id, fallback): return song_title(song_id) or fallback
def new_license(kind, song_id, title, name, user=None, email=None, ref=None, amount=None):
    old = next((l for l in DB["licenses"] if ref and l.get("ref") == ref), None)
    if old: return old                                   # the same payment told twice gives the same license
    l = {"id": "VL-%s-%s" % (time.strftime("%Y", time.gmtime()), uuid.uuid4().hex[:10].upper()), "song_id": song_id, "song_title": real_title(song_id, re.sub(r"[<>\x00-\x1f]", "", title or "").strip()[:160] or None),
         "type": kind, "buyer_name": re.sub(r"[<>\x00-\x1f]", "", name or "").strip()[:120] or ("Premium member" if kind == "premium" else "Licensee"), "allowed_use": USE[kind].format(d=DB["shop"]["rent_days"]),
         "issued_at": iso(), "valid_until": iso(time.time() + DB["shop"]["rent_days"] * 86400) if kind == "rent" else None, "status": "active",
         "user": user, "email": (email or "").strip().lower() or None, "ref": ref, "amount": amount}
    DB["licenses"].append(l); return l
def settle(sid):
    """What the payment webhook does once the provider says "paid"."""
    c = DB["checkouts"].get(sid)
    if not c or c.get("done"): return
    c["done"] = True
    if c["kind"] == "premium": DB["premium"][c["user"]] = {"until": time.time() + 32 * 86400, "customer": "cus_test_" + c["user"][:8]}
    else: new_license(c["kind"], c["song_id"], c["song_title"], c["buyer_name"] or c.get("paid_name") or "", c.get("user"), c.get("paid_email"), sid, DB["shop"][c["kind"]])
def page(title, body):
    return ("<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>" + title + "</title>"
            "<body style='font:16px system-ui;max-width:420px;margin:40px auto;padding:0 16px'><p style='color:#777'>Stand-in payment provider (tests only)</p>" + body).encode()

class Err(Exception):
    def __init__(self, msg, status=400, code="P0001"): self.msg, self.status, self.code = msg, status, code

# ---------- The admin console: what the admin_... functions of supabase/schema.sql do, in memory ----------
ADDRESS = re.compile(r'[^\s<>@"\\]+@[^\s<>@"\\]+')
def no_address(v):
    """The log never keeps an email address: a word that looks like one is blanked, wherever it sits."""
    if isinstance(v, str): return ADDRESS.sub("[address]", v)
    if isinstance(v, dict): return {k: no_address(x) for k, x in v.items()}
    if isinstance(v, list): return [no_address(x) for x in v]
    return v
def admin_note(action, target=None, details=None):
    DB["admin_log"].append({"id": len(DB["admin_log"]) + 1, "at": iso(), "action": action, "target": no_address(target), "details": no_address(details or {})})
def off_by_owner(song_id):
    """True when the last "taken off the list" record of a song was written by the catalogue's owner."""
    last = next((r for r in reversed(DB["records"]) if r["song_id"] == song_id and r["kind"] == "unlisted"), None)
    return bool(last and (last.get("details") or {}).get("by") == "catalogue owner")
def full_title(s): return (s.get("title") or "") + (f" ({s['version']})" if s.get("version") else "")
def admin(fn, args, u):
    """Only the owner; the functions about other people's accounts also want the password typed in the last 30 minutes
    (kept per account here; the real server reads it from the sign-in itself)."""
    if u["role"] != "owner": raise Err("Only the owner can do this.", 400, "42501")
    if fn in ("admin_people", "admin_news_list", "admin_person", "admin_set_role", "admin_delete_account") and time.time() - u.get("signed_at", 0) > 1800:
        raise Err("Type your password again to go on.")
    people = list(DB["users"].values()); now = time.time()
    paused = lambda x: x.get("paused_until", 0) > now
    target = lambda: next((x for x in people if x["id"] == str(args.get("p_user") or "")), None)
    if fn == "admin_overview":
        st = [s["status"] for s in DB["songs"].values()]
        return {"now": iso(), "reports": {"open": sum(r["status"] == "open" for r in DB["reports"]), "handled": sum(r["status"] == "handled" for r in DB["reports"])},
                "songs": {"bundled": len(BUNDLED), "hidden": len(DB["hidden"]), "uploaded": st.count("published"), "unlisted": st.count("unlisted"), "drafts": st.count("draft")},
                "people": {"all": len(people), "week": sum(x.get("joined", 0) > now - 7 * 86400 for x in people), "month": sum(x.get("joined", 0) > now - 30 * 86400 for x in people),
                           "creators": sum(x["role"] == "creator" for x in people), "news": sum(bool(x.get("news")) for x in people), "paused": sum(paused(x) for x in people)},
                "shop": {"open": DB["shop"]["open"], "currency": DB["shop"]["currency"], "rent": DB["shop"]["rent"], "buy": DB["shop"]["buy"], "premium": DB["shop"]["premium"], "rent_days": DB["shop"]["rent_days"]},
                "money": {"licenses": sum(l["status"] == "active" and l["type"] != "premium" for l in DB["licenses"]), "members": sum(is_member(x["id"]) for x in people)},
                "last": [{k: r[k] for k in ("at", "action", "target", "details")} for r in reversed(DB["admin_log"][-5:])]}
    if fn == "admin_songs":
        return {"bundled": [{"id": k, "title": t, "hidden": k in DB["hidden"], "reason": DB["hidden"].get(k, {}).get("reason"), "at": DB["hidden"].get(k, {}).get("at")} for k, t in sorted(BUNDLED.items())],
                "uploaded": [{"id": s["id"], "status": s["status"], "off_by": None if s["status"] != "unlisted" else "owner" if s["owner"] == u["id"] or off_by_owner(s["id"]) else "uploader", "title": full_title(s), "artist": DB["artists"].get(s.get("artist_id"), {}).get("name"), "art": s.get("cover_path"), "explicit": bool(s.get("explicit")),
                              "adult": bool(s.get("adult")), "genre": s.get("genre"), "tags": s.get("moods") or [], "published_at": s.get("published_at"), "owner": s["owner"], "by": (by_id(s["owner"]) or {}).get("name") or None}
                             for s in sorted(DB["songs"].values(), key=lambda x: x.get("published_at") or "", reverse=True) if s["status"] != "draft"]}
    if fn == "admin_set_listed":
        s = DB["songs"].get(str(args.get("p_song") or "")); why = re.sub(r"[<>\x00-\x1f]", " ", str(args.get("p_reason") or "")).strip()[:500]
        if not s or s["status"] == "draft": raise Err("This song was not found.", 400, "22023")
        artist = DB["artists"].get(s.get("artist_id"), {}).get("name")
        if args.get("p_listed") and s["status"] == "unlisted":
            if s["owner"] != u["id"] and not off_by_owner(s["id"]): raise Err("Its uploader took this song off the list. Only the uploader puts it back.", 400, "22023")
            s["status"] = "published"; add_record(s["id"], "relisted", full_title(s), artist, s.get("holder"), {"by": "catalogue owner"}); admin_note("song_listed", s["id"], {"title": full_title(s)})
        elif not args.get("p_listed") and s["status"] == "published":
            s["status"] = "unlisted"; add_record(s["id"], "unlisted", full_title(s), artist, s.get("holder"), {"by": "catalogue owner"})
            admin_note("song_unlisted", s["id"], dict({"title": full_title(s)}, **({"reason": why} if why else {})))
        return s["status"]
    if fn == "admin_reopen_report":
        r = next((x for x in DB["reports"] if x["id"] == int(args.get("p_id") or 0)), None)
        if not r: raise Err("No such report.", 400, "22023")
        r["status"] = "open"; admin_note("report_reopened", str(r["id"]), {"song": r["song_id"]}); return "open"
    if fn == "admin_people":
        q = str(args.get("p_search") or "").strip().lower(); f = str(args.get("p_filter") or "all").strip().lower()
        lim = min(max(int(args.get("p_limit") or 50), 1), 200); skip = max(int(args.get("p_offset") or 0), 0)
        rows = [x for x in people if (not q or q in x["email"].lower() or q in (x["name"] or "").lower())
                and (f == "all" or (f == "creators" and x["role"] in ("creator", "owner")) or (f == "news" and x.get("news")) or (f == "paused" and paused(x)) or (f == "unconfirmed" and not x.get("confirmed", True)))]
        rows.sort(key=lambda x: (-x.get("joined", 0), x["id"]))
        return {"total": len(rows), "rows": [{"id": x["id"], "email": x["email"], "name": x["name"] or None, "role": x["role"], "joined": iso(x.get("joined")), "confirmed": x.get("confirmed", True),
                "seen": iso(x["signed_at"]) if x.get("signed_at") else None, "news": bool(x.get("news")), "paused": paused(x), "terms": x.get("terms_version"),
                "songs": sum(s["owner"] == x["id"] and s["status"] != "draft" for s in DB["songs"].values()), "premium": is_member(x["id"]),
                "licenses": sum(l.get("user") == x["id"] for l in DB["licenses"])} for x in rows[skip:skip + lim]]}
    if fn == "admin_news_list":
        out = [{"email": x["email"], "name": x["name"] or None, "since": x.get("news_at")} for x in sorted(people, key=lambda x: x["email"]) if x.get("news") and x.get("confirmed", True) and not paused(x)]
        admin_note("news_list_taken", None, {"count": len(out)}); return out
    if fn == "admin_person":
        x = target()
        if not x: raise Err("This account was not found.", 400, "22023")
        admin_note("person_data_taken", x["id"])
        return {"taken_at": iso(), "account": {"id": x["id"], "email": x["email"], "created_at": iso(x.get("joined")), "email_confirmed_at": iso(x.get("joined")) if x.get("confirmed", True) else None, "last_sign_in_at": iso(x["signed_at"]) if x.get("signed_at") else None},
                "profile": {"name": x["name"] or None, "role": x["role"], "created_at": iso(x.get("joined")), "agreed_at": x.get("agreed_at"), "terms_version": x.get("terms_version"), "news": bool(x.get("news")), "news_at": x.get("news_at"),
                            "paused_until": None if not paused(x) else ("infinity" if x["paused_until"] == float("inf") else iso(x["paused_until"]))},
                "premium": {"premium_until": iso(DB["premium"][x["id"]]["until"])} if x["id"] in DB["premium"] else None,
                "licenses": [dict(lic_json(l), buyer_email=l.get("email"), amount_cents=l.get("amount")) for l in DB["licenses"] if l.get("user") == x["id"]],
                "artists": [{"id": a["id"], "name": a["name"], "tagline": a.get("tagline"), "bio": a.get("bio")} for a in DB["artists"].values() if a["owner"] == x["id"]],
                "songs": [{"id": s["id"], "title": s.get("title"), "status": s["status"], "published_at": s.get("published_at"), "holder": s.get("holder")} for s in DB["songs"].values() if s["owner"] == x["id"]],
                "reports_sent": [{k: r[k] for k in ("id", "song_id", "reason", "details", "contact", "at", "status")} for r in DB["reports"] if r.get("user") == x["id"]]}
    if fn == "admin_set_role":
        role = str(args.get("p_role") or "").strip().lower(); x = target()
        if role not in ("listener", "creator"): raise Err("Choose listener or creator.", 400, "22023")
        if not x: raise Err("This account was not found.", 400, "22023")
        if x["role"] == "owner": raise Err("The owner account stays the owner.", 400, "42501")
        if x["role"] != role: admin_note("role_changed", x["id"], {"from": x["role"], "to": role}); x["role"] = role
        return role
    if fn == "admin_delete_account":
        x = target()
        if not x: raise Err("This account was not found.", 400, "22023")
        if x["role"] == "owner": raise Err("The owner account cannot be deleted.", 400, "42501")
        if str(args.get("p_email") or "").strip().lower() != x["email"]: raise Err("The email does not match this account.", 400, "22023")
        if any(s["owner"] == x["id"] and s["status"] != "draft" for s in DB["songs"].values()):
            raise Err("This account has songs on record. Their ownership records cannot be removed, so the account stays. Take its songs off the list (Songs) and set the account back to listener instead.", 400, "42501")
        if is_member(x["id"]): raise Err("Premium is still being paid on this account. Stop it at the payment provider first, then delete the account.", 400, "42501")
        for k in [k for k, s in DB["songs"].items() if s["owner"] == x["id"]]: del DB["songs"][k]
        for k in [k for k, a in DB["artists"].items() if a["owner"] == x["id"]]: del DB["artists"][k]
        for r in DB["reports"]:
            if r.get("user") == x["id"]: r["user"] = None; r["contact"] = None      # a report stays, without the account and the address
        for l in DB["licenses"]:
            if l.get("user") == x["id"]: l["user"] = None           # a paid license stays, without the account
        DB["premium"].pop(x["id"], None); DB["tokens"] = {t: i for t, i in DB["tokens"].items() if i != x["id"]}
        del DB["users"][x["email"]]; admin_note("account_deleted", x["id"]); return "deleted"
    if fn == "admin_history": return [dict(r) for r in reversed(DB["admin_log"][-min(max(int(args.get("p_limit") or 100), 1), 500):])]
    raise Err("Could not find the function public." + fn, 404, "PGRST202")

def rpc(fn, args, u):
    """The server functions. u is the signed-in user or None."""
    can = bool(u) and u["role"] in ("owner", "creator")
    if fn == "public_catalogue":
        songs = [song_json(s) for s in sorted(DB["songs"].values(), key=lambda x: x.get("published_at") or "", reverse=True) if s["status"] == "published"]
        ids = {s["artist"] for s in songs}
        return {"complete": True, "songs": songs, "artists": [{"id": a["id"], "name": a["name"], "tagline": a.get("tagline"), "bio": a.get("bio"), "color": a.get("color"), "image": a.get("image_path")} for a in DB["artists"].values() if a["id"] in ids],
                "hidden": sorted(DB["hidden"])}
    if fn == "report_song":                                   # everyone; 5 an hour from one place, then "too many" (429)
        sid = str(args.get("p_song") or "")[:80]; why = str(args.get("p_reason") or "").strip().lower(); mail = re.sub(r"[\s<>]", "", str(args.get("p_contact") or ""))[:254]
        if why not in ("rights", "explicit", "hateful", "misleading", "other"): raise Err("Choose what is wrong.", 400, "22023")
        if not song_title(sid) or sid in DB["hidden"]: raise Err("Unknown song.", 400, "22023")
        if mail and not re.fullmatch(r"[^@]+@[^@]+\.[^@]+", mail): raise Err("That email address does not look right.", 400, "22023")
        if sum(1 for r in DB["reports"] if r["at_s"] > time.time() - 3600) >= 5: raise Err("Too many reports from here. Try again in an hour, or write to us.", 429, "429")
        DB["reports"].append({"id": len(DB["reports"]) + 1, "song_id": sid, "song_title": song_title(sid), "reason": why, "details": re.sub(r"[<>\x00-\x1f]", " ", str(args.get("p_details") or "")).strip()[:2000] or None,
                              "contact": mail or None, "user": u["id"] if u else None, "at": iso(), "at_s": time.time(), "status": "open", "note": None})
        return {"ok": True}
    if fn == "song_record":
        s = DB["songs"].get(args.get("p_song"))       # the public record never carries the name of the uploaded file
        return [dict(r, details={k: v for k, v in r["details"].items() if k != "original_name"}) for r in DB["records"] if s and s["status"] == "published" and r["song_id"] == s["id"]]
    if fn == "shop_info": return dict(DB["shop"])
    if fn == "claim_purchase":
        ref = str(args.get("p_ref") or ""); l = next((x for x in DB["licenses"] if len(ref) >= 20 and x.get("ref") == ref), None)
        return lic_json(l) if l else None
    if fn == "verify_license":
        want = str(args.get("license_id") or "").strip().upper(); l = next((x for x in DB["licenses"] if x["id"] == want), None)
        return lic_json(l, True) if l else None
    if fn in ("record_purchase", "record_premium", "record_refund", "premium_customer"): raise Err("permission denied for function " + fn, 401, "42501")
    if not u: raise Err("permission denied for function " + fn, 401, "42501")
    if fn == "my_profile": return {"role": u["role"], "display_name": u["name"] or None, "premium": is_member(u["id"]), "news": bool(u.get("news")), "paused": u.get("paused_until", 0) > time.time()}
    if fn == "set_my_news": u["news"] = bool(args.get("p_on")); return u["news"]
    if fn == "pause_my_account":
        d = int(args.get("p_days") or 0); u["paused_until"] = float("inf") if d <= 0 else time.time() + min(d, 366) * 86400
        return "open" if d <= 0 else iso(u["paused_until"])[:10]
    if fn == "resume_my_account": u["paused_until"] = 0; return "back"
    if fn in ("my_reports", "close_report", "set_bundled_hidden"):
        if u["role"] != "owner": raise Err("Only the owner can do this.", 400, "42501")
        if fn == "my_reports":
            rows = sorted(DB["reports"], key=lambda r: (r["status"] != "open", -r["at_s"]))
            return {"reports": [{k: r[k] for k in ("id", "song_id", "song_title", "reason", "details", "contact", "at", "status", "note")} for r in rows],
                    "hidden": [{"song_id": k, "title": song_title(k) or v.get("title"), "reason": v.get("reason"), "at": v["at"]} for k, v in DB["hidden"].items()]}
        if fn == "close_report":
            r = next((x for x in DB["reports"] if x["id"] == int(args.get("p_id") or 0)), None)
            if not r: raise Err("No such report.", 400, "22023")
            r["status"] = "handled"; r["note"] = str(args.get("p_note") or "")[:1000] or None; admin_note("report_closed", str(r["id"]), {"song": r["song_id"]}); return "handled"
        sid = str(args.get("p_song") or "")
        if not re.fullmatch(r"rm-[0-9]{4,}", sid): raise Err("Unknown song.", 400, "22023")
        if sid not in BUNDLED: raise Err("Unknown song.", 400, "22023")
        if args.get("p_hidden"):
            why = re.sub(r"[<>\x00-\x1f]", " ", str(args.get("p_reason") or "")).strip()[:500] or None
            DB["hidden"][sid] = {"reason": why, "at": iso(), "title": BUNDLED[sid]}; admin_note("song_hidden", sid, {"reason": why} if why else {}); return "hidden"
        if DB["hidden"].pop(sid, None): admin_note("song_shown", sid)
        return "shown"
    if fn.startswith("admin_"): return admin(fn, args, u)
    if fn == "my_licenses": return [lic_json(l) for l in reversed(DB["licenses"]) if l.get("user") == u["id"]]
    if fn == "link_my_purchases":
        mine = [l for l in DB["licenses"] if not l.get("user") and l.get("email") == u["email"] and u.get("confirmed", True)]
        for l in mine: l["user"] = u["id"]
        return len(mine)
    if fn == "premium_license":
        sid = str(args.get("p_song") or "")
        if not re.fullmatch(r"(rm|vs)-[0-9]{4,}", sid): raise Err("That song is not known.")
        if not is_member(u["id"]): raise Err("Premium is not active on this account.", 400, "42501")
        old = next((l for l in DB["licenses"] if l.get("user") == u["id"] and l["song_id"] == sid and l["type"] == "premium"), None)
        if not old and not song_title(sid): raise Err("That song is not known.")
        return lic_json(old or new_license("premium", sid, song_title(sid), u["name"], u["id"], u["email"]))
    if fn == "set_my_name":
        n = re.sub(r"[<>\x00-\x1f]", "", str(args.get("p_name") or "")).strip()[:80]
        if not n: raise Err("Write a name.")
        u["name"] = n; return n
    if fn == "delete_my_account":
        if u["role"] == "owner": raise Err("The owner account cannot be deleted from the site.", 400, "42501")
        if any(x["owner"] == u["id"] for x in DB["songs"].values()): raise Err("This account has uploaded songs, so it cannot be deleted from the site. Write to us and we close it for you.", 400, "42501")
        if is_member(u["id"]): raise Err("Premium is still running on this account. Cancel it first (Manage or cancel Premium). When the paid time has ended you can delete the account, or write to us and we do it for you.", 400, "42501")
        for r in DB["reports"]:
            if r.get("user") == u["id"]: r["user"] = None; r["contact"] = None      # the report stays, without the account and the address
        for k in [k for k, a in DB["artists"].items() if a["owner"] == u["id"]]: del DB["artists"][k]
        del DB["users"][u["email"]]; return "deleted"
    if fn == "my_artists": return [{"id": a["id"], "name": a["name"], "tagline": a.get("tagline"), "bio": a.get("bio"), "color": a.get("color"), "image": a.get("image_path"), "songs": sum(1 for s in DB["songs"].values() if s.get("artist_id") == a["id"] and s["status"] == "published")} for a in DB["artists"].values() if a["owner"] == u["id"]]
    if fn == "my_songs": return [{"id": s["id"], "status": s["status"], "title": s["title"] + (f" ({s['version']})" if s.get("version") else ""), "artist": DB["artists"][s["artist_id"]]["name"], "art": s["cover_path"], "duration": s["duration"], "published_at": s["published_at"], "explicit": s["explicit"], "adult": s["adult"], "record": 1} for s in DB["songs"].values() if s["owner"] == u["id"] and s["status"] != "draft"]
    if fn == "my_records": return [dict(r) for r in DB["records"] if r["song_id"] == args.get("p_song") and DB["songs"].get(r["song_id"], {}).get("owner") == u["id"]]
    if not can: raise Err("Only an uploader account can do this.", 400, "42501")
    if fn == "reserve_song":
        d = next((s for s in DB["songs"].values() if s["owner"] == u["id"] and s["status"] == "draft"), None)
        if d: return d["id"]
        sid = f"vs-{DB['next']:04d}"; DB["next"] += 1; DB["songs"][sid] = {"id": sid, "owner": u["id"], "status": "draft"}; return sid
    if fn == "save_artist":
        p = args.get("p") or {}; aid = (p.get("id") or "").strip().lower(); name = (p.get("name") or "").strip()
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,48}", aid): raise Err("The artist name needs letters or numbers.")
        if not 1 <= len(name) <= 80: raise Err("The artist name must have 1 to 80 characters.")
        img = p.get("image_path") or None
        if img and (not re.fullmatch(re.escape(u["id"]) + r"/artists/[a-z0-9-]{2,49}-[0-9a-f]{8,64}\.jpg", img) or img not in DB["files"]): raise Err("The artist photo was not found.")
        a = DB["artists"].get(aid)
        if a and a["owner"] != u["id"]: raise Err("This artist name is already taken.")
        if not a: a = DB["artists"][aid] = {"id": aid, "owner": u["id"]}
        a.update({"name": name, "tagline": (p.get("tagline") or "").strip() or None, "bio": (p.get("bio") or "").strip() or None})
        if img: a["image_path"] = img
        if re.fullmatch(r"#[0-9a-fA-F]{6}", p.get("color") or ""): a["color"] = p["color"]
        return {"id": a["id"], "name": a["name"], "tagline": a.get("tagline"), "bio": a.get("bio"), "color": a.get("color"), "image": a.get("image_path")}
    if fn == "publish_song":
        p = args.get("p") or {}; s = DB["songs"].get(p.get("id"))
        if not s or s["owner"] != u["id"]: raise Err("This draft was not found.")
        if s["status"] != "draft": raise Err("This song is already published.")
        title = (p.get("title") or "").strip()
        if not 1 <= len(title) <= 120: raise Err("The title must have 1 to 120 characters.")
        a = DB["artists"].get(p.get("artist_id"))
        if not a or a["owner"] != u["id"]: raise Err("Choose an artist name.")
        if not (p.get("genre") or "").strip(): raise Err("Choose a genre.")
        if not (p.get("language") or "").strip(): raise Err("Choose the language.")
        dur = float(p.get("duration") or 0)
        if dur < 20 or dur > 3600: raise Err("The song length is not valid.")
        if p.get("rights_confirmed") is not True: raise Err("Confirm that you own the rights.")
        ap, cp = p.get("audio_path") or "", p.get("cover_path") or ""
        if not re.fullmatch(re.escape(u["id"]) + "/" + re.escape(s["id"]) + r"/audio-[0-9a-f]{8,64}\.mp3", ap) or ap not in DB["files"]: raise Err("The song file was not found on the server.")
        if not re.fullmatch(re.escape(u["id"]) + "/" + re.escape(s["id"]) + r"/cover-[0-9a-f]{8,64}\.jpg", cp) or cp not in DB["files"]: raise Err("The cover was not found on the server.")
        moods = [m.strip() for m in (p.get("moods") or []) if isinstance(m, str) and m.strip()][:3]
        if not moods: raise Err("Choose at least one mood.")
        ly = p.get("lyrics") or None
        if ly and (len(ly) > 400 or any(not (isinstance(l, list) and len(l) == 2 and isinstance(l[0], (int, float)) and isinstance(l[1], str) and len(l[1]) <= 300) for l in ly)): raise Err("The lyrics are not in the right form.")
        s.update({"status": "published", "artist_id": a["id"], "title": title, "version": (p.get("version") or "").strip() or None, "genre": p["genre"], "subgenre": p.get("subgenre") or None, "moods": moods,
                  "language": p["language"], "explicit": bool(p.get("explicit")), "adult": bool(p.get("adult")) or bool(p.get("explicit")), "lyrics": ly, "lyrics_synced": p.get("lyrics_synced", True) is not False,
                  "sections": p.get("sections") or [], "best_part": max(0, min(float(p.get("best_part") or 0), dur)), "duration": dur, "audio_path": ap, "cover_path": cp,
                  "color": p.get("color") if re.fullmatch(r"#[0-9a-fA-F]{6}", p.get("color") or "") else None, "created_on": p.get("created_on") or None, "credits": p.get("credits") or [], "ai": p.get("ai") or {},
                  "mastered": bool(p.get("mastered")), "loudness": p.get("loudness"),
                  "release_info": p.get("release") if isinstance(p.get("release"), dict) and len(json.dumps(p.get("release"))) <= 1200 else {}, "holder": u["name"] or "The uploader", "published_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "payload": p})
        add_record(s["id"], "published", title + (f" ({s['version']})" if s["version"] else ""), a["name"], s["holder"], {k: p.get(k) for k in ("original_name", "original_bytes", "original_sha256", "audio_sha256", "cover_sha256", "lyrics_sha256") if p.get(k)})
        return song_json(s)
    if fn == "set_song_listed":
        s = DB["songs"].get(args.get("p_song"))
        if not s or s["owner"] != u["id"] or s["status"] == "draft": raise Err("This song was not found.")
        want = bool(args.get("p_listed"))
        if want and s["status"] == "unlisted":
            if u["role"] != "owner" and off_by_owner(s["id"]):   # the owner's take-off stays
                raise Err("The owner of the catalogue took this song off the list, so it stays off. Write to us if you think that is a mistake.", 403, "42501")
            s["status"] = "published"; add_record(s["id"], "relisted", s["title"], DB["artists"][s["artist_id"]]["name"], s["holder"], {})
        elif not want and s["status"] == "published": s["status"] = "unlisted"; add_record(s["id"], "unlisted", s["title"], DB["artists"][s["artist_id"]]["name"], s["holder"], {})
        return s["status"]
    raise Err("Could not find the function " + fn, 404, "PGRST202")

class Fake(H):
    def _send(self, status, body=b"", ctype="application/json", extra=None):
        if isinstance(body, (dict, list)) or body is None or isinstance(body, (str, bool, int, float)) and ctype == "application/json": body = json.dumps(body).encode()
        self.send_response(status); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        for k, v in (extra or {}).items(): self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD": self.wfile.write(body)
    def _user(self):
        a = self.headers.get("Authorization") or ""
        uid = DB["tokens"].get(a[7:]) if a.startswith("Bearer ") else None
        return by_id(uid) if uid else None
    def _body(self):
        n = int(self.headers.get("Content-Length") or 0); return self.rfile.read(n) if n else b""
    def do_OPTIONS(self):
        if not self.path.startswith(P): return self._send(204, b"", "text/plain")
        self.send_response(204)
        for k, v in (("Access-Control-Allow-Origin", "*"), ("Access-Control-Allow-Headers", "*"), ("Access-Control-Allow-Methods", "GET,POST,PUT,DELETE,OPTIONS")): self.send_header(k, v)
        self.end_headers()
    def do_GET(self):
        if not self.path.startswith(P): return super().do_GET()
        with LOCK: self._api("GET", b"")
    def do_HEAD(self):
        if not self.path.startswith(P): return super().do_HEAD()
        with LOCK: self._api("GET", b"")
    def do_POST(self):
        if not self.path.startswith(P): return self._send(405, {"message": "no"})
        raw = self._body()
        with LOCK: self._api("POST", raw)
    do_PUT = do_POST
    def do_DELETE(self):
        if self.path.startswith(P): self._body(); return self._send(400, {"statusCode": "403", "error": "Unauthorized", "message": "Access denied"})
        self._send(405, {"message": "no"})
    def _api(self, method, raw):
        url = urlparse(self.path); path = unquote(url.path[len(P):]); q = parse_qs(url.query); u = self._user()
        DB["log"].append((method, path, bool(u)))
        try:
            if path == "/functions/v1/owner-setup":
                b = json.loads(raw or b"{}")
                if DB["setup_used"]: return self._send(403, {"ok": False, "error": "The owner account already exists. Sign in instead."})
                if b.get("code") != SETUP_CODE: return self._send(403, {"ok": False, "error": "The setup code is not right."})
                if len(b.get("password") or "") < 12: return self._send(400, {"ok": False, "error": "Use a password of 12 characters or more."})
                add_user(b["email"], b["password"], "owner", (b.get("name") or "").strip()); DB["setup_used"] = True
                return self._send(200, {"ok": True})
            if path == "/functions/v1/checkout":             # the same answers as supabase/functions/checkout
                b = json.loads(raw or b"{}"); kind = str(b.get("kind") or ""); home = f"http://{self.headers.get('Host')}"
                if kind not in ("rent", "buy", "premium", "manage"): return self._send(400, {"ok": False, "error": "Choose rent, buy or Premium."})
                if not DB["shop"]["open"] and kind != "manage": return self._send(200, {"ok": False, "closed": True})
                if kind in ("rent", "buy"):
                    if not re.fullmatch(r"(rm|vs)-[0-9]{4,}", str(b.get("song_id") or "")): return self._send(400, {"ok": False, "error": "That song is not known."})
                    if b.get("consent") is not True: return self._send(400, {"ok": False, "error": "Tick the box about immediate delivery to continue."})
                    if not song_title(b["song_id"]): return self._send(400, {"ok": False, "error": "That song is not known."})
                    b["song_title"] = song_title(b["song_id"])          # the server's own title, whatever the browser sent
                back = urlparse(str(b.get("return_url") or ""))
                if f"{back.scheme}://{back.netloc}" != home: return self._send(400, {"ok": False, "error": "This site address is not set up for payments."})
                if kind in ("premium", "manage") and not u: return self._send(401, {"ok": False, "error": "Sign in or create an account first: Premium belongs to an account.", "needAccount": True})
                ret = home + back.path
                if kind == "manage":
                    if not DB["premium"].get(u["id"], {}).get("customer"): return self._send(404, {"ok": False, "error": "There is no Premium payment on this account."})
                    return self._send(200, {"ok": True, "url": f"{home}{P}/__portal?user={u['id']}&back={ret}"})
                sid = "cs_test_" + uuid.uuid4().hex + uuid.uuid4().hex
                DB["checkouts"][sid] = {"kind": kind, "song_id": b.get("song_id"), "song_title": b.get("song_title"), "buyer_name": re.sub(r"[<>\x00-\x1f]", "", str(b.get("buyer_name") or "")).strip()[:120],
                                        "user": u["id"] if u else None, "return": ret, "body": b, "signed_in": bool(u)}
                return self._send(200, {"ok": True, "url": f"{home}{P}/__pay?session={sid}"})
            if path == "/__pay":            # the provider's payment page
                sid = (q.get("session") or [""])[0]; c = DB["checkouts"].get(sid)
                if not c: return self._send(404, page("No such payment", "<p>No such payment.</p>"), "text/html")
                what = "Premium, every month" if c["kind"] == "premium" else ("Rent: " if c["kind"] == "rent" else "Usage rights: ") + (c["song_title"] or "")
                cancel = c["return"] + ("#/pricing" if c["kind"] == "premium" else "#/song/" + str(c["song_id"]))
                return self._send(200, page("Pay", f"<h1 id=what></h1><p id=sum>{DB['shop'][c['kind']] / 100:.2f} {DB['shop']['currency'].upper()}</p>"
                    f"<form method=get action='{P}/__paid'><input type=hidden name=session value='{sid}'><p><input name=email id=email value='buyer@example.test'></p><p><input name=name id=name value='Paying Name'></p>"
                    f"<button id=pay>Pay</button></form><p><a id=cancel href='{cancel}'>Cancel</a></p><script>document.getElementById('what').textContent={json.dumps(what)}</script>"), "text/html")
            if path == "/__paid":           # paid: the provider tells the server (after hook_delay seconds) and sends the buyer back
                sid = (q.get("session") or [""])[0]; c = DB["checkouts"].get(sid)
                if not c: return self._send(404, page("No such payment", "<p>No such payment.</p>"), "text/html")
                c["paid_email"] = (q.get("email") or [""])[0]; c["paid_name"] = (q.get("name") or [""])[0]
                if DB["hook_delay"] > 0:
                    def later():
                        with LOCK: settle(sid)
                    threading.Timer(DB["hook_delay"], later).start()
                else: settle(sid)
                return self._send(302, b"", "text/plain", {"Location": f"{c['return']}?paid={sid}&kind={c['kind']}#/thanks"})
            if path == "/__portal":         # the provider's page to manage or cancel Premium
                uid = (q.get("user") or [""])[0]; back = (q.get("back") or [""])[0]
                return self._send(200, page("Manage Premium", f"<h1>Premium</h1><p><a id=cancel href='{P}/__portal_cancel?user={uid}&back={back}'>Cancel Premium</a></p><p><a id=keep href='{back}#/account'>Back</a></p>"), "text/html")
            if path == "/__portal_cancel":
                uid = (q.get("user") or [""])[0]
                if uid in DB["premium"]: DB["premium"][uid]["until"] = 0
                return self._send(302, b"", "text/plain", {"Location": (q.get("back") or [""])[0] + "#/account"})
            if path == "/__shop":           # for the checks only: open or close the shop, change a price, delay the provider's message
                for k in ("rent", "buy", "premium", "rent_days"):
                    if k in q: DB["shop"][k] = int(q[k][0])
                if "open" in q: DB["shop"]["open"] = q["open"][0] == "1"
                if "delay" in q: DB["hook_delay"] = float(q["delay"][0])
                return self._send(200, dict(DB["shop"], delay=DB["hook_delay"]))
            if path == "/__refund":         # for the checks only: a payment was refunded
                l = next((x for x in DB["licenses"] if x["id"] == (q.get("id") or [""])[0]), None)
                if l: l["status"] = "refunded"
                return self._send(200, {"ok": bool(l)})
            if path == "/__premium":        # for the checks only: switch Premium on or off for an account
                usr = DB["users"].get((q.get("email") or [""])[0].lower())
                if not usr: return self._send(404, {"message": "no"})
                DB["premium"][usr["id"]] = {"until": time.time() + 30 * 86400 if (q.get("on") or ["1"])[0] == "1" else 0, "customer": "cus_test_" + usr["id"][:8]}
                return self._send(200, {"ok": True})
            if path == "/auth/v1/token":
                b = json.loads(raw or b"{}"); grant = (q.get("grant_type") or [""])[0]
                if grant == "password":
                    usr = DB["users"].get((b.get("email") or "").lower())
                    if not usr or usr["password"] != b.get("password"): return self._send(400, {"code": 400, "error_code": "invalid_credentials", "msg": "Invalid login credentials"})
                    if not usr.get("confirmed", True): return self._send(400, {"code": 400, "error_code": "email_not_confirmed", "msg": "Email not confirmed"})
                    usr["signed_at"] = time.time()            # when the password was typed: the admin console asks for it again after 30 minutes
                    return self._send(200, session(usr))
                if grant == "refresh_token":
                    usr = by_id((b.get("refresh_token") or "")[3:])
                    return self._send(200, session(usr)) if usr else self._send(400, {"code": 400, "error_code": "refresh_token_not_found", "msg": "Invalid Refresh Token"})
            if path == "/auth/v1/signup":                      # a new account: not confirmed until the email's link or code is used
                b = json.loads(raw or b"{}"); em = (b.get("email") or "").strip().lower(); pw = b.get("password") or ""
                if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", em): return self._send(400, {"code": 400, "error_code": "validation_failed", "msg": "Unable to validate email address: invalid format"})
                if len(pw) < 6: return self._send(422, {"code": 422, "error_code": "weak_password", "msg": "Password should be at least 6 characters."})
                old = DB["users"].get(em)
                if old and old.get("confirmed", True): return self._send(200, dict(user_json(old), identities=[]))       # like the real server: no hint, no email
                usr = old or add_user(em, pw, "listener", re.sub(r"[<>\x00-\x1f]", "", ((b.get("data") or {}).get("display_name") or "")).strip()[:80])
                meta = b.get("data") or {}                      # what the real server's trigger keeps: the agreed version with its own clock, and the news tick
                usr["terms_version"] = re.sub(r"[^0-9A-Za-z.-]", "", str(meta.get("terms_version") or ""))[:20] or None; usr["agreed_at"] = iso() if usr["terms_version"] else None; usr["news"] = meta.get("news") is True
                usr["password"] = pw; usr["confirmed"] = False; send_mail(usr, "signup", "code")
                return self._send(200, dict(user_json(usr), email_confirmed_at=None, confirmation_sent_at="2026-11-11T10:00:00Z", identities=[{"id": usr["id"], "provider": "email"}]))
            if path == "/auth/v1/verify":                      # the code from an email
                b = json.loads(raw or b"{}"); usr = DB["users"].get((b.get("email") or "").strip().lower()); kind = b.get("type"); key = "rcode" if kind == "recovery" else "code"
                if kind not in ("signup", "email", "recovery") or not usr or not usr.get(key) or usr[key] != str(b.get("token")):
                    return self._send(403, {"code": 403, "error_code": "otp_expired", "msg": "Token has expired or is invalid"})
                usr[key] = None; usr["confirmed"] = True; return self._send(200, session(usr))
            if path == "/auth/v1/resend":
                b = json.loads(raw or b"{}"); usr = DB["users"].get((b.get("email") or "").strip().lower())
                if usr and not usr.get("confirmed", True): send_mail(usr, "signup", "code")
                return self._send(200, {})
            if path == "/auth/v1/recover":
                b = json.loads(raw or b"{}"); usr = DB["users"].get((b.get("email") or "").strip().lower())
                if usr: send_mail(usr, "recovery", "rcode")
                return self._send(200, {})
            if path == "/auth/v1/user" and self.command == "PUT":
                if not u: return self._send(401, {"code": 401, "msg": "no session"})
                b = json.loads(raw or b"{}")
                if "password" in b:
                    if len(b["password"] or "") < 6: return self._send(422, {"code": 422, "error_code": "weak_password", "msg": "Password should be at least 6 characters."})
                    u["password"] = b["password"]
                return self._send(200, user_json(u))
            if path == "/auth/v1/user": return self._send(200, user_json(u)) if u else self._send(401, {"code": 401, "msg": "no session"})
            if path == "/auth/v1/logout": return self._send(204, b"", "text/plain")
            m = re.fullmatch(r"/rest/v1/rpc/([a-z_]+)", path)
            if m:
                args = json.loads(raw or b"{}") if method == "POST" else {k: v[0] for k, v in q.items()}
                return self._send(200, rpc(m.group(1), args, u))
            m = re.fullmatch(r"/storage/v1/object/media/(.+)", path)
            if m and method == "POST":
                name = m.group(1); ctype = self.headers.get("Content-Type") or ""; data = raw
                if ctype.startswith("multipart/form-data"):
                    msg = BytesParser().parsebytes(b"Content-Type: " + ctype.encode() + b"\r\n\r\n" + raw); data = None
                    for part in msg.walk():
                        if part.get_content_maintype() == "multipart": continue
                        if part.get_filename() is not None or part.get_content_type() in ("audio/mpeg", "image/jpeg", "image/png", "application/octet-stream"):
                            data = part.get_payload(decode=True); ctype = part.get_content_type()
                if not u or u["role"] not in ("owner", "creator") or name.split("/")[0] != u["id"]:
                    return self._send(400, {"statusCode": "403", "error": "Unauthorized", "message": "new row violates row-level security policy"})
                if ctype not in ("audio/mpeg", "image/jpeg"): return self._send(400, {"statusCode": "415", "error": "invalid_mime_type", "message": f"mime type {ctype} is not supported"})
                if data is None or len(data) > 52428800: return self._send(400, {"statusCode": "413", "error": "Payload too large", "message": "The object exceeded the maximum allowed size"})
                if name in DB["files"] and (self.headers.get("x-upsert") or "").lower() != "true":       # like the real storage: no silent replacing
                    return self._send(400, {"statusCode": "409", "error": "Duplicate", "message": "The resource already exists"})
                DB["files"][name] = (data, ctype)
                return self._send(200, {"Key": "media/" + name, "Id": str(uuid.uuid4())})
            m = re.fullmatch(r"/storage/v1/object/public/media/(.+)", path)
            if m:
                f = DB["files"].get(m.group(1))
                if not f: return self._send(404, {"statusCode": "404", "error": "not_found", "message": "Object not found"})
                data, ctype = f; rng = re.match(r"bytes=(\d*)-(\d*)", self.headers.get("Range") or "")
                if rng:
                    a = int(rng.group(1) or 0); b = min(int(rng.group(2)) if rng.group(2) else len(data) - 1, len(data) - 1)
                    return self._send(206, data[a:b + 1], ctype, {"Accept-Ranges": "bytes", "Content-Range": f"bytes {a}-{b}/{len(data)}"})
                return self._send(200, data, ctype, {"Accept-Ranges": "bytes"})
            if path == "/__state":       # for the checks only
                return self._send(200, {"songs": [{k: v for k, v in s.items() if k != "payload"} | {"payload": s.get("payload")} for s in DB["songs"].values()], "artists": list(DB["artists"].values()), "records": DB["records"],
                                        "files": {k: [len(v[0]), v[1]] for k, v in DB["files"].items()}, "users": [{"email": x["email"], "role": x["role"], "name": x["name"], "id": x["id"], "terms_version": x.get("terms_version"), "agreed_at": x.get("agreed_at"), "news": bool(x.get("news")), "paused": x.get("paused_until", 0) > time.time()} for x in DB["users"].values()],
                                        "reports": [{k: r[k] for k in ("id", "song_id", "reason", "details", "contact", "status")} for r in DB["reports"]], "hidden": sorted(DB["hidden"]), "admin_log": DB["admin_log"],
                                        "licenses": DB["licenses"], "checkouts": list(DB["checkouts"].values()), "premium": {k: v["until"] > time.time() for k, v in DB["premium"].items()}})
            if path == "/__file":
                f = DB["files"].get((q.get("name") or [""])[0]); return self._send(200, f[0], f[1]) if f else self._send(404, {"message": "no"})
            if path == "/__mail":           # the last email "sent" to an address (for the checks only)
                m = [x for x in DB["mail"] if x["to"] == (q.get("to") or [""])[0].lower()]; return self._send(200, m[-1] if m else {})
            if path == "/__link":           # what a link in an email brings back to the site (for the checks only)
                usr = DB["users"].get((q.get("email") or [""])[0].lower()); kind = (q.get("type") or ["signup"])[0]
                if not usr: return self._send(404, {"message": "no"})
                usr["confirmed"] = True; se = session(usr)
                return self._send(200, {"hash": f"#access_token={se['access_token']}&expires_in=3600&refresh_token={se['refresh_token']}&token_type=bearer&type={kind}"})
            if path == "/__add_user":       # for the checks only: an account that is already confirmed (news=1: on the news list)
                usr = add_user((q.get("email") or [""])[0], (q.get("password") or ["a-good-password"])[0], "listener", (q.get("name") or [""])[0])
                if (q.get("news") or [""])[0] == "1": usr["news"] = True; usr["news_at"] = iso()
                return self._send(200, {"ok": True})
            if path == "/__age_signin":     # for the checks only: as if the password had been typed two hours ago
                usr = DB["users"].get((q.get("email") or [""])[0].lower())
                if not usr: return self._send(404, {"message": "no"})
                usr["signed_at"] = time.time() - 7200; return self._send(200, {"ok": True})
            if path == "/__add_song":       # for the checks only: a published song uploaded by an account (which becomes a creator)
                usr = DB["users"].get((q.get("email") or [""])[0].lower())
                if not usr: return self._send(404, {"message": "no"})
                if usr["role"] == "listener": usr["role"] = "creator"
                sid = f"vs-{DB['next']:04d}"; DB["next"] += 1; title = (q.get("title") or ["A Test Song"])[0]; aid = "artist-" + sid[3:]
                DB["artists"][aid] = {"id": aid, "owner": usr["id"], "name": (q.get("artist") or ["Test Artist"])[0], "tagline": None, "bio": None}
                cover = f"{usr['id']}/{sid}/cover-{'0' * 16}.jpg"
                DB["files"][cover] = (open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "icons", "icon-192.png"), "rb").read(), "image/png")
                bad = (q.get("explicit") or [""])[0] == "1"
                DB["songs"][sid] = {"id": sid, "owner": usr["id"], "status": "published", "artist_id": aid, "title": title, "version": None, "genre": "Pop", "subgenre": None, "moods": ["Hopeful"], "language": "English",
                                    "explicit": bad, "adult": bad, "lyrics": None, "lyrics_synced": True, "sections": [], "best_part": 0, "duration": 120.0, "audio_path": f"{usr['id']}/{sid}/audio-{'0' * 16}.mp3",
                                    "cover_path": cover, "color": None, "created_on": None, "published_at": iso(), "credits": {}, "ai": {}, "holder": usr["name"] or "Test Holder", "release_info": {}}
                add_record(sid, "published", title, DB["artists"][aid]["name"], DB["songs"][sid]["holder"], {})
                return self._send(200, {"ok": True, "id": sid})
            if path == "/__add_listener":
                add_user("listener@example.test", "listener-pass-123", "listener", "A Listener"); return self._send(200, {"ok": True})
            return self._send(404, {"message": "not found: " + path})
        except Err as e:
            return self._send(e.status, {"code": e.code, "details": None, "hint": None, "message": e.msg})
        except Exception as e:                               # a mistake in the stand-in itself
            return self._send(500, {"message": "stand-in error: " + repr(e)})

def serve(root, port):
    os.chdir(root)
    srv = ThreadingHTTPServer(("127.0.0.1", port), Fake); srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv

if __name__ == "__main__":
    serve(sys.argv[1], int(sys.argv[2])); print("stand-in server on", sys.argv[2], flush=True)
    while True: time.sleep(3600)
