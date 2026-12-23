/* Canzify admin console: the page /admin/ of the website, for the owner only.

   What it is: five sections (Today, Reports, Songs, People, Tools) on top of the same sign-in as the site.
   It is a website page on purpose: it is not inside the phone app, and none of the app's files know about it.

   What keeps it safe:
   - This file decides nothing. Every number, list and change comes from a server function in supabase/schema.sql
     (admin_..., my_reports, close_report, set_bundled_hidden), and each of those lets only the owner through.
     A visitor who opens this page gets a sign-in form; another account gets "this page is for the owner".
   - Everything about other people's accounts (the list, a person's data, roles, deleting, the news list) also needs
     the password typed in the last 30 minutes. When the server says so, the page asks for it and tries once more.
   - What people typed (names, reports, reasons) is put on the page as text only, never as HTML.
   - No key or password is in this file. It uses the public address and key from config.js, like the site. */
(function () {
  "use strict";
  const CFG = window.VELORA_CONFIG || {}, B = window.VeloraBackend, D = window.VELORA_DATA || { songs: [], categories: [] };
  const app = document.getElementById("app");
  const DOT = " \u00b7 ";

  /* ---------- small helpers ---------- */
  // Build an element. Children that are strings become text.
  function h(tag, attrs) {
    const el = document.createElement(tag);
    for (const k in attrs || {}) {
      const v = attrs[k];
      if (v == null || v === false) continue;
      if (k.slice(0, 2) === "on" && typeof v === "function") el.addEventListener(k.slice(2), v);
      else el.setAttribute(k, v === true ? "" : String(v));
    }
    add(el, Array.prototype.slice.call(arguments, 2));
    return el;
  }
  function add(el, kids) {
    for (const c of kids) {
      if (Array.isArray(c)) add(el, c);
      else if (c != null && c !== false && c !== "") el.appendChild(c.nodeType ? c : document.createTextNode(String(c)));
    }
  }
  const SVG = "http://www.w3.org/2000/svg";
  function icon(name) {
    const s = document.createElementNS(SVG, "svg"), u = document.createElementNS(SVG, "use");
    s.setAttribute("class", "ic"); s.setAttribute("aria-hidden", "true"); s.setAttribute("focusable", "false");
    u.setAttribute("href", "#i-" + name); s.appendChild(u); return s;
  }
  const put = (el, ...kids) => { el.replaceChildren(); add(el, kids); };
  const paint = node => put(app, node);
  const plural = (n, one, many) => n + " " + (n === 1 ? one : many);
  const good = v => { const d = new Date(v); return v && !isNaN(d) ? d : null; };
  const when = v => { const d = good(v); return d ? d.toLocaleString("en-GB", { day: "numeric", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit" }) : "never"; };
  const day = v => { const d = good(v); return d ? d.toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" }) : "never"; };
  const stamp = (v, short) => (good(v) ? h("time", { datetime: String(v) }, short ? day(v) : when(v)) : "never");
  const money = (cents, cur) => {
    try { return new Intl.NumberFormat("en-GB", { style: "currency", currency: String(cur || "eur").toUpperCase() }).format((+cents || 0) / 100); }
    catch (e) { return ((+cents || 0) / 100).toFixed(2); }
  };
  const badge = (text, kind) => h("span", { class: "badge" + (kind ? " " + kind : "") }, text);
  const out = (href, text) => h("a", { href, target: "_blank", rel: "noopener noreferrer" }, text);

  let toastT = 0;
  function toast(msg, bad) {
    const t = document.getElementById("toast");
    t.textContent = msg; t.className = "toast show" + (bad ? " bad" : "");
    clearTimeout(toastT); toastT = setTimeout(() => { t.className = "toast"; }, bad ? 7000 : 3500);
  }
  async function copy(text, done) {
    try { await navigator.clipboard.writeText(text); }
    catch (e) {
      const a = h("textarea", { class: "vh", readonly: true, "aria-hidden": "true", tabindex: "-1" });
      a.value = text; document.body.appendChild(a); a.select();
      let ok = false; try { ok = document.execCommand("copy"); } catch (x) {}
      a.remove();
      if (!ok) { toast("Copying is blocked in this browser.", true); return; }
    }
    toast(done || "Copied.");
  }
  function download(name, text, type) {
    const a = h("a", { href: URL.createObjectURL(new Blob([text], { type })), download: name });
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 10000);
  }
  // A spreadsheet reads a cell that starts with = + - or @ as a formula. A leading ' keeps what a person typed as text.
  const cell = v => { let s = v == null ? "" : String(v); if (/^[=+\-@\t\r]/.test(s)) s = "'" + s; return '"' + s.replace(/"/g, '""') + '"'; };
  const csv = (head, rows) => "\ufeff" + [head].concat(rows).map(r => r.map(cell).join(",")).join("\r\n") + "\r\n";
  const fileDay = () => new Date().toISOString().slice(0, 10);

  // Run what a button does: once at a time, the button says it is busy, and a problem shows as a short message.
  async function run(btn, job) {
    if (btn && btn.getAttribute("aria-busy") === "true") return;
    if (btn) { btn.setAttribute("aria-busy", "true"); btn.setAttribute("aria-disabled", "true"); }
    try { await job(); }
    catch (e) { if (!e || !e.stopped) toast((e && e.message) || "That did not work. Try again.", true); }
    finally { if (btn) { btn.removeAttribute("aria-busy"); btn.removeAttribute("aria-disabled"); } }
  }
  const button = (text, job, kind) => h("button", { type: "button", class: "btn sm" + (kind ? " " + kind : ""), onclick: e => run(e.currentTarget, job) }, text);

  /* ---------- questions ----------
     ask(o) opens a dialog and answers what was typed, or null when the person backs out.
     o: title, text (one string or several), fields [{ name, label, type, value, hint, rows, max, auto, readonly }],
        tick { name, label, on }, ok, danger, check(values) -> a message when something is missing,
        work(values) -> the change itself; while it runs the dialog stays open, and a refusal from the server shows in it. */
  let askN = 0;
  function ask(o) {
    return new Promise(resolve => {
      const id = "q" + (++askN) + "-", err = h("p", { class: "err", role: "alert", id: id + "err" });
      const inputs = {};
      let focusFirst = true;
      const fields = (o.fields || []).map(f => {
        const fid = id + f.name;
        const box = f.rows
          ? h("textarea", { id: fid, rows: f.rows, maxlength: f.max || 500 })
          : h("input", { id: fid, type: f.type || "text", autocomplete: f.auto || "off", maxlength: f.max || 254, readonly: !!f.readonly, autocapitalize: "none", spellcheck: "false" });
        if (f.value) box.value = f.value;
        box.setAttribute("aria-describedby", (f.hint ? fid + "-hint " : "") + id + "err");
        if (!f.readonly && focusFirst) { box.setAttribute("autofocus", ""); focusFirst = false; }
        inputs[f.name] = box;
        return h("div", { class: "field" }, h("label", { for: fid }, f.label), box, f.hint && h("p", { class: "hint", id: fid + "-hint" }, f.hint));
      });
      let tick = null;
      if (o.tick) { tick = h("input", { type: "checkbox", id: id + "tick" }); tick.checked = o.tick.on !== false; }
      const okBtn = h("button", { type: "submit", class: "btn " + (o.danger ? "danger" : "primary") }, o.ok || "OK");
      let answer = null, busy = false;
      const dlg = h("dialog", { "aria-labelledby": id + "title" },
        h("h2", { id: id + "title" }, o.title),
        [].concat(o.text || []).filter(Boolean).map(t => h("p", null, t)),
        h("form", { novalidate: true, onsubmit: async e => {
          e.preventDefault();
          if (busy) return;
          const v = {};
          for (const k in inputs) v[k] = inputs[k].type === "password" ? inputs[k].value : inputs[k].value.trim();
          if (tick) v[o.tick.name] = tick.checked;
          for (const k in inputs) inputs[k].removeAttribute("aria-invalid");
          const wrong = o.check ? o.check(v) : "";
          if (wrong) { err.textContent = wrong; const f = Object.values(inputs).find(i => !i.readOnly); if (f) { f.setAttribute("aria-invalid", "true"); f.focus(); } return; }
          err.textContent = "";
          if (o.work) {
            busy = true; okBtn.setAttribute("aria-busy", "true");
            try { v.result = await o.work(v); }
            catch (x) { if (!x || !x.stopped) err.textContent = (x && x.message) || "That did not work. Try again."; return; }
            finally { busy = false; okBtn.removeAttribute("aria-busy"); }
          }
          answer = v; dlg.close();
        } },
          fields,
          tick && h("label", { class: "tick", for: id + "tick" }, tick, h("span", null, o.tick.label)),
          err,
          h("div", { class: "btns" }, h("button", { type: "button", class: "btn ghost", onclick: () => { if (!busy) dlg.close(); } }, o.cancel || "Cancel"), okBtn)));
      dlg.addEventListener("cancel", e => { if (busy) e.preventDefault(); });
      dlg.addEventListener("close", () => { dlg.remove(); resolve(answer); });
      document.body.appendChild(dlg); dlg.showModal();
    });
  }

  /* ---------- the server ---------- */
  const stopped = () => { const e = new Error("Stopped."); e.stopped = true; return e; };
  let pwP = null;
  // The server wants the password typed again (accounts are personal data). One dialog, however many calls wait for it.
  function askPassword() {
    if (!pwP) pwP = ask({
      title: "Type your password again",
      text: "This part shows other people's accounts, so the server asks for your password again. After that it stays open for 30 minutes.",
      fields: [{ name: "email", label: "Account", type: "email", auto: "username", value: B.user ? B.user.email : "", readonly: true },
               { name: "pw", label: "Password", type: "password", auto: "current-password", max: 200 }],
      ok: "Go on",
      check: v => (v.pw ? "" : "Type your password."),
      work: v => B.signIn(B.user.email, v.pw)
    }).then(v => { pwP = null; if (!v) throw stopped(); }, e => { pwP = null; throw e; });
    return pwP;
  }
  async function call(fn, args) {
    try { return await B.rpc(fn, args); }
    catch (e) {
      if (!/^Type your password again/i.test((e && e.message) || "")) throw e;
      await askPassword();
      return B.rpc(fn, args);
    }
  }

  /* ---------- songs: the same rule the app uses for "not in the app" (app.js: forAdults) ---------- */
  const CATS = Array.isArray(D.categories) ? D.categories : [];
  const ADULT_CATS = new Set((Array.isArray(D.adultCats) ? D.adultCats : []).concat(CATS.filter(c => c && c.adult).map(c => c.name)));
  const isAdult = s => !!(s && (s.adult || s.explicit));
  const forAdults = s => isAdult(s) || [s.genre, s.mood].concat(Array.isArray(s.tags) ? s.tags : []).some(n => ADULT_CATS.has(n));
  const BUNDLED = new Map((Array.isArray(D.songs) ? D.songs : []).map(s => [s.id, s]));
  // Where the covers of the bundled songs live: the site's own media folder, or the public copy on the CDN.
  const LOCAL = /^(localhost|127\.0\.0\.1)$/.test(location.hostname);
  const CDN = "https://cdn.jsdelivr.net/gh/" + CFG.mediaRepo + "@" + CFG.mediaRev + "/";
  const HOME = CFG.mediaFrom === "site" || LOCAL ? ["../", CDN] : [CDN, "../"];
  function cover(src, path) {
    const img = h("img", { class: "cover", alt: "", width: 48, height: 48, loading: "lazy", decoding: "async" });
    if (path) { img.addEventListener("error", () => { if (!img.dataset.second) { img.dataset.second = "1"; img.src = HOME[1] + path; } }); img.src = HOME[0] + path; }
    else if (src) img.src = src;
    return img;
  }
  const artPath = s => String((s && s.art) || "").replace(/^\/+/, "");
  // One list of every song: the uploaded ones first (newest first), then the bundled ones in the catalogue's order.
  function songRows(s) {
    const state = new Map((s.bundled || []).map(x => [x.id, x])), rows = [];
    (s.uploaded || []).forEach(x => rows.push({ id: x.id, title: x.title || x.id, bundled: false, src: x.art ? B.mediaUrl(x.art) : "", sub: [x.artist, x.genre].filter(Boolean).join(", "),
      explicit: !!x.explicit, adult: forAdults(x), off: x.status !== "published", theirs: x.off_by === "uploader", by: x.by || "", known: true }));
    BUNDLED.forEach(x => { const st = state.get(x.id); rows.push({ id: x.id, title: x.title || x.id, bundled: true, path: artPath(x), sub: x.genre || "",
      explicit: !!x.explicit, adult: forAdults(x), off: !!(st && st.hidden), reason: (st && st.reason) || "", known: !!st }); });
    return rows;
  }
  const songLink = (id, text) => out("../#/song/" + encodeURIComponent(id), text);

  async function takeOff(song, again, report) {
    const v = await ask({
      title: 'Take "' + song.title + '" off every screen?',
      text: ["It disappears from the website and the app for everyone, the next time they open Canzify. You can put it back any time (Songs, Put back).",
             song.bundled ? "" : "The song's record gets a line saying the catalogue owner took it off the list. Its uploader cannot put it back."],
      fields: [{ name: "reason", label: "Why (only you see this, in the log)", rows: 2, max: 500 }],
      tick: report ? { name: "close", label: "Also mark this report as dealt with", on: true } : null,
      ok: "Take it off", danger: true,
      work: async x => {
        if (song.bundled) await call("set_bundled_hidden", { p_song: song.id, p_hidden: true, p_reason: x.reason });
        else await call("admin_set_listed", { p_song: song.id, p_listed: false, p_reason: x.reason });
        if (report && x.close) await call("close_report", { p_id: report.id, p_note: ("Song taken off. " + x.reason).trim() });
      }
    });
    if (v) { toast('"' + song.title + '" is off every screen.'); await again(); }
  }
  async function putBack(song, again) {
    const v = await ask({
      title: 'Put "' + song.title + '" back?',
      text: "It shows again for everyone on the website" + (song.adult ? "." : " and in the app."),
      ok: "Put it back",
      work: () => (song.bundled ? call("set_bundled_hidden", { p_song: song.id, p_hidden: false, p_reason: "" }) : call("admin_set_listed", { p_song: song.id, p_listed: true, p_reason: "" }))
    });
    if (v) { toast('"' + song.title + '" is back.'); await again(); }
  }

  /* ---------- who is here: the sign-in form, "not for you", or the console ---------- */
  const brand = () => h("span", null, h("span", { class: "word" }, CFG.siteName || "Canzify"), h("span", { class: "tag" }, "Admin"));
  let seen = null, main = null, tab = "";
  function onAuth() {
    const now = B.user ? B.user.id + "/" + B.role : "";
    if (now === seen) return;
    seen = now; main = null;
    document.querySelectorAll("dialog").forEach(d => d.close());
    if (!B.user) signInPage();
    else if (B.role !== "owner") otherPage();
    else shell();
  }
  function gate() {
    document.title = "Admin" + DOT + "Canzify";
    return h("main", { class: "gate", id: "main" }, h("div", { class: "card" }, brand(), Array.prototype.slice.call(arguments)));
  }
  function signInPage() {
    const err = h("p", { class: "err", role: "alert", id: "siErr" });
    const em = h("input", { id: "siEmail", type: "email", autocomplete: "username", inputmode: "email", autocapitalize: "none", spellcheck: "false", "aria-describedby": "siErr" });
    const pw = h("input", { id: "siPw", type: "password", autocomplete: "current-password", "aria-describedby": "siErr" });
    const go = h("button", { type: "submit", class: "btn primary" }, "Sign in");
    paint(gate(
      h("h1", null, "Sign in"),
      h("p", { class: "muted small" }, "This console is for the owner of Canzify."),
      h("form", { novalidate: true, onsubmit: e => {
        e.preventDefault(); err.textContent = "";
        if (!em.value.trim() || !pw.value) { err.textContent = "Type your email and your password."; (em.value.trim() ? pw : em).focus(); return; }
        run(go, async () => { try { await B.signIn(em.value, pw.value); } catch (x) { err.textContent = x.message || "That did not work. Try again."; pw.focus(); } });
      } },
        h("div", { class: "field" }, h("label", { for: "siEmail" }, "Email"), em),
        h("div", { class: "field" }, h("label", { for: "siPw" }, "Password"), pw),
        err, go),
      h("p", { class: "foot" }, h("a", { href: "../#/account" }, "Forgot the password? Reset it on the site"))));
  }
  function otherPage() {
    paint(gate(
      h("h1", null, "This page is for the owner"),
      h("p", { class: "muted small" }, B.role
        ? "You are signed in as " + B.user.email + ". This account is not the owner of Canzify, so there is nothing to show here."
        : "You are signed in as " + B.user.email + ", but the server did not say which kind of account this is. Check your connection and try again."),
      h("div", { class: "btns foot" },
        !B.role && button("Try again", () => B.reload(), "primary"),
        button("Sign out", () => B.signOut()),
        h("a", { class: "btn sm ghost", href: "../" }, "Back to the site"))));
  }

  const TABS = [["today", "Today"], ["reports", "Reports"], ["songs", "Songs"], ["people", "People"], ["tools", "Tools"]];
  function shell() {
    main = h("main", { id: "main", tabindex: "-1" });
    paint(h("div", { class: "shell" },
      h("header", { class: "top" },
        h("a", { class: "brand", href: "#/today" }, brand()),
        h("div", { class: "who" }, h("span", { class: "who-mail" }, B.user.email), button("Sign out", () => B.signOut(), "ghost"))),
      h("nav", { class: "nav", "aria-label": "Sections" }, TABS.map(t => h("a", { href: "#/" + t[0], "data-tab": t[0] }, icon(t[0]), h("span", null, t[1]),
        t[0] === "reports" && h("span", { class: "count", id: "navCount", hidden: true })))),
      main));
    route(false);
  }
  function setCount(n) {
    const c = document.getElementById("navCount"); if (!c) return;
    c.hidden = !(n > 0); put(c, h("span", { class: "vh" }, ", "), String(n), h("span", { class: "vh" }, " open"));
  }
  function route(moveFocus) {
    if (!main) return;
    const want = (location.hash.match(/^#\/([a-z]+)/) || [])[1];
    tab = TABS.some(t => t[0] === want) ? want : "today";
    document.querySelectorAll(".nav a").forEach(a => { if (a.dataset.tab === tab) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current"); });
    document.title = TABS.find(t => t[0] === tab)[1] + DOT + "Admin" + DOT + "Canzify";
    window.scrollTo(0, 0);
    VIEWS[tab](moveFocus);
  }
  window.addEventListener("hashchange", () => route(true));

  /* Open a section: its title at once, its content when the server has answered. An answer that arrives after the
     person moved on to another section is dropped. draw(data, box, sub, again): again() loads and draws it anew. */
  let viewN = 0;
  function open(title, load, draw, moveFocus) {
    const my = ++viewN, h1 = h("h1", { tabindex: "-1" }, title), sub = h("p"), box = h("div", null, h("p", { class: "boot", role: "status" }, "Loading\u2026"));
    put(main, h("div", { class: "head" }, h1, sub), box);
    if (moveFocus) h1.focus();
    const again = async () => {
      let d;
      try { d = await load(); }
      catch (e) { if (my === viewN) put(box, problem(e, again)); return; }
      if (my !== viewN) return;
      put(box); draw(d, box, sub, again);
    };
    return again();
  }
  function problem(e, again) {
    if (e && e.stopped) return h("div", { class: "note" }, h("p", null, "This part opens after you type your password."), h("p", { class: "foot" }, button("Type the password", again, "primary")));
    // The page is on the web host but its server part was never installed: say that, not the server's own words.
    const said = /could not find the function/i.test((e && e.message) || "")
      ? "The server does not know this console yet. Its database part (the change named admin_console in supabase/schema.sql) has to be installed once: see docs/ADMIN.md."
      : (e && e.message) || "The server did not answer.";
    return h("div", { class: "note bad", role: "alert" }, h("p", null, said), h("p", { class: "foot" }, button("Try again", again)));
  }
  const empty = text => h("p", { class: "note" }, text);

  /* ---------- Today ---------- */
  const STORE_PAGES = [["privacy", "Privacy policy"], ["terms", "Terms of use"], ["support", "Help and contact"], ["delete-account", "Delete your account"]];
  function tile(href, num, label, more, alert) {
    return h("a", { class: "tile" + (alert ? " alert" : ""), href }, h("div", { class: "num" }, String(num)), h("div", { class: "lbl" }, label), more && h("div", { class: "more" }, more));
  }
  function checks(ms, rows) {
    const ul = h("ul", { class: "checks" });
    const line = name => {
      const li = h("li", { class: "wait" }, icon("ok"), h("div", { class: "what" }, name, h("span", null, "checking\u2026")));
      ul.appendChild(li);
      return (ok, more) => { li.className = ok ? "good" : "bad"; put(li, icon(ok ? "ok" : "bad"), h("div", { class: "what" }, name, h("span", null, (ok ? "OK" : "Problem") + (more ? ": " + more : "")))); };
    };
    const took = t0 => Math.round(performance.now() - t0) + " ms";
    line("The server answers")(true, ms + " ms");
    const cat = line("The public list of songs answers"), t0 = performance.now();
    B.catalogue().then(d => cat(!!d && Array.isArray(d.songs), took(t0)), () => cat(false, "no answer"));
    const first = rows.find(r => r.bundled && !r.off && r.path) || rows.find(r => r.bundled && r.path);
    if (first) {
      const pic = line("A cover picture loads"), im = new Image();
      im.onload = () => pic(true, ""); im.onerror = () => pic(false, "the picture did not load");
      im.src = HOME[0] + first.path;
    }
    STORE_PAGES.forEach(p => {
      const say = line("A page the stores ask for: " + p[1]);
      fetch("../" + p[0] + "/", { cache: "no-store", credentials: "omit" }).then(r => say(r.ok, r.ok ? "" : "not found (" + r.status + ")"), () => say(false, "no answer"));
    });
    return ul;
  }
  function todayView(moveFocus) {
    return open("Today", async () => {
      const t0 = performance.now(), got = await Promise.all([call("admin_overview"), call("admin_songs")]);
      return { o: got[0], rows: songRows(got[1]), ms: Math.round(performance.now() - t0) };
    }, (d, box, sub, again) => {
      const o = d.o, on = d.rows.filter(r => !r.off), inApp = on.filter(r => !r.adult).length;
      sub.textContent = new Date().toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long", year: "numeric" });
      setCount(o.reports.open);
      const needs = [];
      if (o.reports.open > 0) needs.push(h("li", null, h("div", { class: "body" }, h("div", { class: "ttl" }, plural(o.reports.open, "report is", "reports are") + " waiting for you"),
        h("div", { class: "meta" }, "Someone flagged a song. Read it and decide.")), h("a", { class: "btn sm primary", href: "#/reports" }, "Open reports")));
      const lost = d.rows.filter(r => r.bundled && !r.known).length;
      if (lost > 0) needs.push(h("li", null, h("div", { class: "body" }, h("div", { class: "ttl" }, plural(lost, "song is", "songs are") + " not on the server's list"),
        h("div", { class: "meta" }, "A bundled song the server does not know cannot be reported or taken off. See docs/ADDING-SONGS.md.")), h("a", { class: "btn sm", href: "#/songs" }, "Open songs")));
      put(box,
        h("section", { "aria-label": "Numbers" }, h("div", { class: "tiles" },
          tile("#/reports", o.reports.open, o.reports.open === 1 ? "Open report" : "Open reports", o.reports.handled + " dealt with", o.reports.open > 0),
          tile("#/songs", on.length, "Songs on the website", o.songs.hidden + o.songs.unlisted > 0 ? (o.songs.hidden + o.songs.unlisted) + " taken off" : "none taken off"),
          tile("#/songs", inApp, "Songs in the app", "the clean ones"),
          tile("#/people", o.people.all, o.people.all === 1 ? "Account" : "Accounts", "+" + o.people.week + " this week"),
          tile("#/people", o.people.news, "On the news list", plural(o.people.creators, "creator", "creators")),
          tile("#/tools", o.shop.open ? "Open" : "Closed", "The shop", o.shop.open ? plural(o.money.members, "member", "members") : "nobody can pay yet"))),
        h("section", null, h("h2", null, "Needs you"), needs.length ? h("div", { class: "card" }, h("ul", { class: "rows" }, needs)) : empty("Nothing is waiting for you.")),
        h("section", null, h("h2", null, "Is everything up?"), h("div", { class: "card" }, checks(d.ms, d.rows)), h("p", { class: "foot" }, button("Check again", again))),
        h("section", null, h("h2", null, "Last changes"), o.last && o.last.length ? h("div", { class: "card" }, logList(o.last)) : empty("Nothing has been changed from this console yet."),
          h("p", { class: "foot small" }, h("a", { href: "#/tools" }, "The whole log is under Tools"))));
    }, moveFocus);
  }

  /* ---------- Reports ---------- */
  const WHY = { rights: "Someone else's song, words or voice", explicit: "Not marked explicit, or the cover", hateful: "Hateful, threatening or harassing", misleading: "Misleading about who made it", other: "Something else" };
  const S = { rf: "open", sf: "all", sq: "", pq: "", pf: "all", prows: [], ptotal: 0, popen: "" };
  function chips(list, now, pick) {
    return h("div", { class: "chips", role: "group", "aria-label": "Show" }, list.map(c => h("button", { type: "button", class: "chip", "aria-pressed": String(c[0] === now), onclick: () => pick(c[0]) }, c[1])));
  }
  function reportsView(moveFocus) {
    return open("Reports", async () => { const got = await Promise.all([call("my_reports"), call("admin_songs")]); return { r: got[0] || {}, rows: songRows(got[1]) }; }, function draw(d, box, sub, again) {
      const all = Array.isArray(d.r.reports) ? d.r.reports : [], openN = all.filter(x => x.status === "open").length, songs = new Map(d.rows.map(r => [r.id, r]));
      setCount(openN);
      sub.textContent = all.length ? plural(openN, "open", "open") + ", " + (all.length - openN) + " dealt with" : "";
      const shown = all.filter(x => S.rf === "all" || (S.rf === "open") === (x.status === "open"));
      put(box,
        h("div", { class: "bar" }, chips([["open", "Open (" + openN + ")"], ["done", "Dealt with (" + (all.length - openN) + ")"], ["all", "All (" + all.length + ")"]], S.rf, v => { S.rf = v; draw(d, box, sub, again); })),
        !all.length ? empty("No report has come in. When a listener flags a song (Report, on the song's page), it shows here.")
          : !shown.length ? empty(S.rf === "open" ? "No open report. Well done." : "Nothing here.")
          : h("div", null, shown.map(x => reportCard(x, songs.get(x.song_id), again))));
    }, moveFocus);
  }
  function mailTo(addr) { const at = addr.lastIndexOf("@"); return "mailto:" + encodeURIComponent(addr.slice(0, at)) + "@" + encodeURIComponent(addr.slice(at + 1)); }
  function reportCard(x, song, again) {
    const isOpen = x.status === "open", title = x.song_title || (song && song.title) || x.song_id;
    return h("article", { class: "report", "data-report": x.id },
      h("div", { class: "badges" }, badge(isOpen ? "Open" : "Dealt with", isOpen ? "new" : ""), song && song.off && badge("The song is off every screen", "off")),
      h("h2", { class: "ttl" }, WHY[x.reason] || WHY.other),
      h("p", { class: "meta small" }, "About ", songLink(x.song_id, title), " (" + x.song_id + ")"),
      x.details && h("p", { class: "said" }, x.details),
      h("dl", null,
        h("dt", null, "Sent"), h("dd", null, stamp(x.at)),
        h("dt", null, "Contact"), h("dd", null, x.contact ? h("a", { href: mailTo(x.contact) }, x.contact) : "none given"),
        x.note && [h("dt", null, "Your note"), h("dd", null, x.note)]),
      h("div", { class: "act" },
        isOpen && song && !song.off && song.known && button("Take the song off everywhere", () => takeOff(song, again, x), "danger"),
        isOpen && button("Mark as dealt with", async () => {
          const v = await ask({ title: "Mark this report as dealt with?", text: "It moves to the list of handled reports. The song stays as it is.",
            fields: [{ name: "note", label: "A note for yourself (optional)", rows: 2, max: 1000 }], ok: "Mark as dealt with",
            work: v2 => call("close_report", { p_id: x.id, p_note: v2.note }) });
          if (v) { toast("Marked as dealt with."); await again(); }
        }, "primary"),
        !isOpen && button("Open again", async () => { await call("admin_reopen_report", { p_id: x.id }); toast("The report is open again."); await again(); }),
        x.contact && button("Copy the contact", () => copy(x.contact, "Contact copied."))));
  }

  /* ---------- Songs ---------- */
  function songsView(moveFocus) {
    return open("Songs", () => call("admin_songs"), function draw(s, box, sub, again) {
      const rows = songRows(s), on = rows.filter(r => !r.off);
      const n = { all: rows.length, app: on.filter(r => !r.adult).length, web: on.filter(r => r.adult).length, off: rows.length - on.length, up: rows.filter(r => !r.bundled).length };
      sub.textContent = plural(rows.length, "song", "songs") + ": " + n.app + " in the app, " + n.web + " on the website only, " + n.off + " taken off";
      const pick = { all: () => true, app: r => !r.off && !r.adult, web: r => !r.off && r.adult, off: r => r.off, up: r => !r.bundled }[S.sf] || (() => true);
      const find = h("input", { id: "songFind", type: "search", autocomplete: "off", maxlength: 80, enterkeyhint: "search" }); find.value = S.sq;
      const list = h("div");
      const fill = () => {
        const q = S.sq.trim().toLowerCase(), now = rows.filter(r => pick(r) && (!q || [r.title, r.sub, r.id, r.by].join(" ").toLowerCase().indexOf(q) >= 0));
        put(list, now.length ? h("div", { class: "card" }, h("ul", { class: "rows", id: "songList" }, now.map(r => songRow(r, again)))) : empty("No song matches."));
      };
      find.addEventListener("input", () => { S.sq = find.value; fill(); });
      put(box,
        h("div", { class: "bar" }, h("div", { class: "field" }, h("label", { for: "songFind" }, "Find a song"), find)),
        h("div", { class: "bar" }, chips([["all", "All (" + n.all + ")"], ["app", "In the app (" + n.app + ")"], ["web", "Website only (" + n.web + ")"], ["off", "Taken off (" + n.off + ")"], ["up", "Uploaded (" + n.up + ")"]], S.sf, v => { S.sf = v; draw(s, box, sub, again); })),
        list,
        h("section", null, h("h2", null, "Add a song"),
          h("p", { class: "muted small" }, "New songs go in through the upload page of the site, with this same account. A song marked explicit or 18+ stays on the website and out of the app."),
          h("p", { class: "foot btns" }, h("a", { class: "btn sm primary", href: "../#/upload", target: "_blank", rel: "noopener noreferrer" }, "Upload a song"), h("a", { class: "btn sm", href: "../#/studio", target: "_blank", rel: "noopener noreferrer" }, "My songs on the site"))));
      fill();
    }, moveFocus);
  }
  function songRow(r, again) {
    return h("li", { "data-song": r.id }, cover(r.src, r.path),
      h("div", { class: "body" },
        h("div", { class: "ttl" }, songLink(r.id, r.title)),
        h("div", { class: "meta" }, [r.sub, r.id, r.by && "by " + r.by].filter(Boolean).join(DOT)),
        h("div", { class: "badges" },
          r.off ? badge(r.theirs ? "Taken off by its uploader" : "Taken off", "off") : r.adult ? badge("Website only", "adult") : badge("In the app", "app"),
          r.explicit && badge("Explicit"), !r.bundled && badge("Uploaded"), !r.known && badge("Not on the server's list", "new")),
        r.off && r.reason && h("div", { class: "meta" }, "Why: " + r.reason),
        r.theirs && h("div", { class: "meta" }, "Only its uploader puts it back. If it comes back and should not be there, take it off then: that stays.")),
      h("div", { class: "act" }, !r.known || r.theirs ? null : r.off ? button("Put back", () => putBack(r, again)) : button("Take off", () => takeOff(r, again))));
  }

  /* ---------- People ---------- */
  const PAGE = 50;
  async function loadPeople(fresh) {
    if (fresh) S.prows = [];
    const d = await call("admin_people", { p_search: S.pq || null, p_filter: S.pf, p_limit: PAGE, p_offset: S.prows.length }) || {};
    S.ptotal = +d.total || 0; S.prows = S.prows.concat(Array.isArray(d.rows) ? d.rows : []);
  }
  function peopleView(moveFocus) {
    return open("People", () => loadPeople(true), function draw(_, box, sub, again) {
      sub.textContent = plural(S.ptotal, "account", "accounts") + (S.pq || S.pf !== "all" ? " match" : "");
      const find = h("input", { id: "peopleFind", type: "search", autocomplete: "off", maxlength: 80, enterkeyhint: "search" }); find.value = S.pq;
      put(box,
        h("form", { class: "bar", role: "search", onsubmit: e => { e.preventDefault(); S.pq = find.value.trim(); again(); } },
          h("div", { class: "field" }, h("label", { for: "peopleFind" }, "Find by email or name"), find), h("button", { type: "submit", class: "btn sm" }, "Find")),
        h("div", { class: "bar" }, chips([["all", "All"], ["creators", "Creators"], ["news", "News list"], ["paused", "On a break"], ["unconfirmed", "Email not confirmed"]], S.pf, v => { S.pf = v; again(); })),
        S.prows.length ? h("div", { class: "card", id: "peopleList" }, S.prows.map(p => personRow(p, again))) : empty(S.pq || S.pf !== "all" ? "No account matches." : "No account yet."),
        S.prows.length < S.ptotal && h("p", { class: "foot" }, button("Show more (" + (S.ptotal - S.prows.length) + " left)", async () => { await loadPeople(false); draw(_, box, sub, again); })),
        h("section", null, h("h2", null, "Lists"),
          h("div", { class: "btns" },
            button("Copy the news list", async () => { const l = await call("admin_news_list") || []; if (!l.length) return toast("Nobody is on the news list yet."); await copy(l.map(x => x.email).join(", "), plural(l.length, "address", "addresses") + " copied."); }),
            button("News list as a file", async () => { const l = await call("admin_news_list") || []; if (!l.length) return toast("Nobody is on the news list yet.");
              download("canzify-news-list-" + fileDay() + ".csv", csv(["email", "name", "on the list since"], l.map(x => [x.email, x.name, x.since])), "text/csv;charset=utf-8"); }),
            button("All accounts as a file", allAccounts)),
          h("p", { class: "hint" }, "Send news only to the news list: these people asked for it, confirmed their address and are not on a break. Each time a list or a person's data is taken, a line goes into the log (Tools).")));
    }, moveFocus);
  }
  async function allAccounts() {
    const rows = [];
    for (;;) {
      const d = await call("admin_people", { p_search: null, p_filter: "all", p_limit: 200, p_offset: rows.length }) || {}, got = Array.isArray(d.rows) ? d.rows : [];
      got.forEach(p => rows.push([p.email, p.name, p.role, p.joined, p.confirmed ? "yes" : "no", p.seen, p.news ? "yes" : "no", p.paused ? "yes" : "no", p.terms, p.songs, p.premium ? "yes" : "no", p.licenses]));
      if (!got.length || rows.length >= (+d.total || 0)) break;
    }
    download("canzify-accounts-" + fileDay() + ".csv", csv(["email", "name", "role", "joined", "email confirmed", "last seen", "news", "on a break", "terms agreed", "songs", "premium", "licenses"], rows), "text/csv;charset=utf-8");
    toast(plural(rows.length, "account", "accounts") + " saved as a file.");
  }
  function personRow(p, again) {
    const me = B.user && p.id === B.user.id, who = p.email + (p.name ? " (" + p.name + ")" : "");
    const d = h("details", { class: "person", "data-person": p.email },
      h("summary", null, h("span", { class: "mail" }, p.email),
        h("span", { class: "badges" }, p.role === "owner" && badge("Owner", "you"), p.role === "creator" && badge("Creator", "app"), me && badge("You"), !p.confirmed && badge("Email not confirmed", "new"),
          p.news && badge("News"), p.paused && badge("On a break"), p.premium && badge("Premium"), p.songs > 0 && badge(plural(p.songs, "song", "songs")))),
      h("div", { class: "inside" },
        h("dl", null,
          h("dt", null, "Name"), h("dd", null, p.name || "none"),
          h("dt", null, "Joined"), h("dd", null, stamp(p.joined, true)),
          h("dt", null, "Last sign-in"), h("dd", null, stamp(p.seen)),
          h("dt", null, "Agreed to"), h("dd", null, p.terms ? "terms of " + p.terms : "no record"),
          h("dt", null, "Licenses"), h("dd", null, String(p.licenses || 0))),
        h("div", { class: "act" },
          button("Copy the email", () => copy(p.email, "Email copied.")),
          p.role === "listener" && button("Make creator", async () => {
            const v = await ask({ title: "Let this account upload songs?", text: [who, "A creator can publish songs on Canzify under artist names of their own. You can take this back any time."], ok: "Make creator",
              work: () => call("admin_set_role", { p_user: p.id, p_role: "creator" }) });
            if (v) { toast("This account can upload now."); await again(); }
          }),
          p.role === "creator" && button("Back to listener", async () => {
            const v = await ask({ title: "Stop this account's uploads?", text: [who, "The account goes back to listening only. Songs it already published stay where they are: take those off under Songs."], ok: "Back to listener",
              work: () => call("admin_set_role", { p_user: p.id, p_role: "listener" }) });
            if (v) { toast("This account is a listener again."); await again(); }
          }),
          button("Download their data", async () => {
            const data = await call("admin_person", { p_user: p.id });
            download("canzify-account-" + String(p.id).slice(0, 8) + "-" + fileDay() + ".json", JSON.stringify(data, null, 2), "application/json");
            toast("Saved as a file. Send it only to the person themselves.");
          }),
          p.role !== "owner" && button("Delete the account", async () => {
            const v = await ask({ title: "Delete this account for good?",
              text: [who, "This removes the sign-in, the name, the record of what the person agreed to and the news choice. Drafts and artist names go too (a draft's files stay in the storage until they are removed in Supabase, Storage). A report the person sent stays, without the account, and paid licenses stay for the tax records.", "It cannot be undone."],
              fields: [{ name: "email", label: "Type the account's email to confirm", type: "email" }], ok: "Delete the account", danger: true,
              check: x => (x.email.toLowerCase() === String(p.email).toLowerCase() ? "" : "That is not this account's email."),
              work: x => call("admin_delete_account", { p_user: p.id, p_email: x.email }) });
            if (v) { toast("The account is deleted."); await again(); }
          }, "danger"))));
    d.open = S.popen === p.id;
    d.addEventListener("toggle", () => { if (d.open) S.popen = p.id; else if (S.popen === p.id) S.popen = ""; });
    return d;
  }

  /* ---------- Tools ---------- */
  const ACT = { report_closed: "Report marked as dealt with", report_reopened: "Report opened again", song_hidden: "Song taken off every screen", song_shown: "Song put back",
    song_unlisted: "Uploaded song taken off the list", song_listed: "Uploaded song put back on the list", role_changed: "Account role changed", account_deleted: "Account deleted",
    news_list_taken: "News list copied or saved", person_data_taken: "A person's data saved" };
  function logMore(r) {
    const d = r.details || {}, t = String(r.target || ""), bits = [];
    if (/^(rm|vs)-\d+$/.test(t)) bits.push('"' + (d.title || (BUNDLED.get(t) || {}).title || t) + '" (' + t + ")");
    else if (/^[0-9a-f]{8}-/.test(t)) bits.push("account " + t.slice(0, 8));
    else if (/^\d+$/.test(t)) bits.push("report " + t + (d.song ? " about " + d.song : ""));
    if (d.from && d.to) bits.push(d.from + " to " + d.to);
    if (d.count != null) bits.push(plural(+d.count, "address", "addresses"));
    if (d.reason) bits.push("why: " + d.reason);
    return bits.join(DOT);
  }
  function logList(rows) {
    return h("ul", { class: "log" }, rows.map(r => h("li", null, stamp(r.at), h("div", null, ACT[r.action] || r.action, logMore(r) && h("div", { class: "more" }, logMore(r))))));
  }
  function links() {
    const ref = (String((CFG.supabase || {}).url || "").match(/^https:\/\/([a-z0-9]+)\.supabase\.co$/) || [])[1];
    const repo = /^[\w.-]+\/[\w.-]+$/.test(CFG.mediaRepo || "") ? CFG.mediaRepo : "";
    return [
      ["../", "The website", "Canzify as a visitor sees it"],
      ["../#/upload", "Upload a song", "The upload page of the site"],
      ["../#/studio", "My songs", "What you published, on the site"],
      ref && ["https://supabase.com/dashboard/project/" + ref, "Server", "Supabase: database, files, logs"],
      ref && ["https://supabase.com/dashboard/project/" + ref + "/auth/users", "Sign-ins", "Supabase: confirm an email, send a new password"],
      repo && ["https://github.com/" + repo, "Code", "GitHub: the project's files"],
      repo && ["https://github.com/" + repo + "/actions", "Builds", "GitHub: the site and the app file, built on each change"],
      ["https://hpanel.hostinger.com/", "Web hosting", "Hostinger: the domain and the site's files"],
      ["https://play.google.com/console", "Google Play Console", "The Android app, the testers, the store page"],
      ["https://appstoreconnect.apple.com/", "App Store Connect", "The iPhone app, when it goes up"]
    ].filter(Boolean);
  }
  function toolsView(moveFocus) {
    return open("Tools", async () => { const got = await Promise.all([call("admin_overview"), call("admin_history", { p_limit: 100 })]); return { o: got[0], log: Array.isArray(got[1]) ? got[1] : [] }; }, (d, box, sub) => {
      const shop = d.o.shop || {}, m = d.o.money || {};
      sub.textContent = "Shortcuts, the shop, and what was changed from here";
      setCount(d.o.reports.open);
      put(box,
        h("section", null, h("h2", null, "Shortcuts"),
          h("div", { class: "links" }, links().map(l => h("a", { href: l[0], target: "_blank", rel: "noopener noreferrer" }, h("span", null, l[1], h("span", null, l[2])), icon("out"))))),
        h("section", null, h("h2", null, "The shop"), h("div", { class: "card" },
          h("p", null, shop.open ? "The shop is open on the server." : "The shop is closed: nobody can pay, and the site shows no prices."),
          h("p", { class: "hint" }, "Prices kept on the server: rent " + money(shop.rent, shop.currency) + " for " + (shop.rent_days || 30) + " days, buy " + money(shop.buy, shop.currency) + ", Premium " + money(shop.premium, shop.currency) + " a month."
            + (m.licenses || m.members ? " So far: " + plural(+m.licenses || 0, "license", "licenses") + ", " + plural(+m.members || 0, "member", "members") + "." : "")),
          h("p", { class: "hint" }, "Opening the shop needs a payment provider and the steps in docs/PAYMENTS.md, so it is not a switch here."))),
        h("section", null, h("h2", null, "On your phone"), h("p", { class: "note" }, "Open this page in the phone's browser and choose \"Add to Home screen\". The console then opens like an app, with your sign-in remembered.")),
        h("section", null, h("h2", null, "What was changed from here"),
          d.log.length ? h("div", { class: "card", id: "logList" }, logList(d.log)) : empty("Nothing has been changed from this console yet."),
          h("p", { class: "hint" }, "The newest 100 lines. The log keeps what was done and when; it never keeps an email address.")));
    }, moveFocus);
  }
  const VIEWS = { today: todayView, reports: reportsView, songs: songsView, people: peopleView, tools: toolsView };

  /* ---------- start ---------- */
  if (!B || !B.enabled) {
    paint(gate(h("h1", null, "The server is not connected"), h("p", { class: "muted small" }, "config.js has no server address, so there is nothing to manage from here.")));
    return;
  }
  B.onChange(onAuth);
  B.init().then(onAuth, e => {
    paint(gate(h("h1", null, "The console could not start"), h("p", { class: "muted small" }, (e && e.message) || "The server did not answer."),
      h("p", { class: "foot" }, h("button", { type: "button", class: "btn sm primary", onclick: () => location.reload() }, "Try again"))));
  });
})();
