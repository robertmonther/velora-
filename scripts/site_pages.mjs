#!/usr/bin/env node
/* Canzify: writes the website's plain pages into a built site folder. scripts/build_site.py calls it.

     node scripts/site_pages.mjs <built site folder> [https://the-address] [--preview]

   Why plain pages. The site is one page that draws everything with its scripts, at addresses like /#/song/rm-0003.
   Three kinds of readers need more than that:
     - a chat or social app showing a shared link: it reads the page's own name, words and picture, and runs no script.
       So every bundled song gets /song/<id>/ with its own title, cover and words.
     - the app stores: they ask for real web addresses for the privacy policy, for help, and for deleting an account.
       So /privacy/, /terms/, /support/, /delete-account/, /content/, /imprint/ and /legal/ exist as pages.
     - search engines, and people without scripts: they get the text itself (inside <noscript>).
   Each of these pages is the same app as the home page with its own head and its own text; hosting/plain.js, loaded
   first, turns the plain address into the app's own, so the visitor lands on that song or that page inside the app.

   It also writes sitemap.xml, robots.txt and 404.html, and takes the "keep search engines out" line out of the pages
   (a test copy, --preview, keeps that line and a robots.txt that closes the door).
   It stops with an error when the home page no longer has a line it has to change: nothing is guessed. */
import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";
import { fileURLToPath } from "node:url";

const args = process.argv.slice(2);
const out = path.resolve(args[0] || ".");
const preview = args.includes("--preview");
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const fail = m => { console.error("site_pages: " + m); process.exit(1); };
if (!args[0] || !fs.existsSync(path.join(out, "index.html"))) fail("usage: node scripts/site_pages.mjs <built site folder> [https://the-address] [--preview]");
const read = f => fs.readFileSync(path.join(out, f), "utf8");
const write = (f, s) => { const p = path.join(out, f); fs.mkdirSync(path.dirname(p), { recursive: true }); fs.writeFileSync(p, s); };
const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

// ---------- what the site says about itself ----------
const win = {}; vm.runInNewContext(read("config.js"), { window: win });
const CFG = win.VELORA_CONFIG || fail("config.js did not give the settings");
const BASE = ((args.find(a => /^https:\/\//.test(a)) || CFG.siteUrl || "").replace(/\/+$/, "")) || fail("no address: give one, or set siteUrl in config.js");
const NAME = CFG.siteName || "Canzify";
const lg = {}; vm.runInNewContext(read("legal.js"), { window: lg });
const Legal = lg.VeloraLegal || fail("legal.js did not give the pages");
const CREATOR = (fs.readFileSync(path.join(ROOT, "app.js"), "utf8").match(/const CREATOR = "([^"]+)"/) || [])[1] || fail("app.js: the rights holder's name was not found");
const ctx = { CFG, esc, creator: CREATOR, sales: CFG.sales !== false, native: false };
const cat = JSON.parse(read("data/catalogue.json"));
const songs = cat.songs || [], artists = new Map((cat.artists || []).map(a => [a.id, a]));
const hasMedia = fs.existsSync(path.join(out, "media"));
// where a song's files are read from by other sites: this site's own folder, or the CDN copy when the build has no media
const mediaUrl = p => hasMedia ? `${BASE}/${p}` : `https://cdn.jsdelivr.net/gh/${CFG.mediaRepo}@${CFG.mediaRev}/${p}`;
const mediaHere = p => hasMedia ? "/" + p : mediaUrl(p);
function jpegSize(rel) {
  let b; try { b = fs.readFileSync(path.join(hasMedia ? out : ROOT, rel)); } catch (e) { return null; }
  let i = 2;
  while (i + 9 < b.length) {
    if (b[i] !== 0xFF) { i++; continue; }
    const m = b[i + 1];
    if (m >= 0xC0 && m <= 0xCF && m !== 0xC4 && m !== 0xC8 && m !== 0xCC) return { h: b.readUInt16BE(i + 5), w: b.readUInt16BE(i + 7) };
    i += 2 + b.readUInt16BE(i + 2);
  }
  return null;
}
const SHARE = "assets/share/canzify-1200x630.jpg";
if (!fs.existsSync(path.join(out, SHARE))) fail("the share picture is missing: " + SHARE);

// ---------- the home page, made ready ----------
let home = read("index.html");
function once(s, re, to, what) {
  let n = 0; const r = s.replace(re, (...m) => { n++; return typeof to === "function" ? to(...m) : to; });
  if (n !== 1) fail(`index.html: expected exactly one ${what}, found ${n}`);
  return r;
}
if (!preview) home = once(home, /<meta name="robots" content="noindex">(?:<!--[\s\S]*?-->)?\n/, "", "line that keeps search engines out");
// The shop is switched off (config.js: sales false): its links and buttons, which the page keeps hidden, are taken
// out of the built pages altogether, and so is the banner of the demo. A reader of the plain file (a search engine,
// a chat app, an AI assistant) then meets no word of a shop that is not there. Switching the shop on builds them back.
if (CFG.sales === false) home = home.replace(/<(a|button)\b[^>]*\sdata-shop\b[^>]*>[\s\S]*?<\/\1>/g, "");
if (CFG.demo === false) home = home.replace(/<div class="demo-banner"[^>]*>[\s\S]*?<\/div>\n?/, "");
if (CFG.sales === false && CFG.demo === false) {
  const left = home.replace(/<symbol\b[\s\S]*?<\/symbol>/g, "").match(/data-shop|Pricing|Verify a license|License this song|Prototype preview|Checkout/);
  if (left) fail("index.html still carries a word of the switched-off shop: " + left[0]);
}
// A real icon file beside the drawn one: search engines and older browsers ask for a file.
if (fs.existsSync(path.join(out, "favicon.ico"))) home = once(home, /<link rel="icon" href="data:/, `<link rel="icon" href="/favicon.ico" sizes="48x48">\n<link rel="icon" type="image/png" sizes="192x192" href="/assets/icons/icon-192.png">\n<link rel="icon" href="data:`, "icon line");
const HOME_TITLE = (home.match(/<title>([^<]*)<\/title>/) || [])[1] || fail("index.html has no title");
const HOME_DESC = (home.match(/<meta name="description" content="([^"]*)">/) || [])[1] || fail("index.html has no description");

/* One page of the site: the home page's own file with another head and its own text.
   o: { at: "/song/x/" or "/", title, description, type, image: {url,w,h,alt}, card, text (HTML for <noscript>), data (for search engines), extra (more head lines) } */
function page(o) {
  let s = home; const url = BASE + o.at, deep = o.at !== "/";
  s = once(s, /<title>[^<]*<\/title>/, `<title>${esc(o.title)}</title>`, "title");
  s = once(s, /<meta name="description" content="[^"]*">/, `<meta name="description" content="${esc(o.description)}">\n<link rel="canonical" href="${esc(url)}">`, "description");
  s = once(s, /<meta property="og:title" content="[^"]*">/, `<meta property="og:title" content="${esc(o.ogTitle || o.title)}">`, "og:title");
  s = once(s, /<meta property="og:description" content="[^"]*">/, `<meta property="og:description" content="${esc(o.ogDescription || o.description)}">`, "og:description");
  s = once(s, /<meta property="og:type" content="[^"]*">/, `<meta property="og:type" content="${esc(o.type || "website")}">`, "og:type");
  s = once(s, /<meta property="og:url" content="[^"]*">/, `<meta property="og:url" content="${esc(url)}">`, "og:url");
  s = once(s, /<meta property="og:image" content="[^"]*">/, `<meta property="og:image" content="${esc(o.image.url)}">`, "og:image");
  s = once(s, /<meta property="og:image:width" content="[^"]*">\n/, o.image.w ? `<meta property="og:image:width" content="${o.image.w}">\n` : "", "og:image:width");
  s = once(s, /<meta property="og:image:height" content="[^"]*">\n/, o.image.h ? `<meta property="og:image:height" content="${o.image.h}">\n` : "", "og:image:height");
  s = once(s, /<meta property="og:image:alt" content="[^"]*">/, `<meta property="og:image:alt" content="${esc(o.image.alt)}">`, "og:image:alt");
  s = once(s, /<meta name="twitter:card" content="[^"]*">/, `<meta name="twitter:card" content="${o.card || "summary_large_image"}">` + (o.extra ? "\n" + o.extra : ""), "twitter:card");
  if (o.data) s = once(s, /<\/head>/, `<script type="application/ld+json">${JSON.stringify(o.data).replace(/</g, "\\u003c")}</script>\n</head>`, "end of the head");
  // The page's own text, as plain HTML inside the main part: every reader gets it, with or without scripts.
  // With scripts on, plain.js (first in the head) marks the page and the style sheet hides this copy until the app
  // has drawn the same page itself.
  s = once(s, /<main id="main" tabindex="-1"><\/main>/, `<main id="main" tabindex="-1"><div class="plain">${o.text}</div></main>`, "empty main part");
  // if this page sits in a folder, every file it names is at the top of the site
  if (deep) s = s.replace(/\b(src|href)="(?![a-z][a-z0-9+.-]*:|#|\/)([^"]+)"/g, '$1="/$2"');
  s = once(s, /<meta name="referrer"/, `<script src="/plain.js"></script>\n<meta name="referrer"`, "referrer line");
  return s;
}
// How a page of the app is addressed from a plain page: the help and rules pages have plain addresses of their own;
// every other page of the app (the account, a search) is reached through the app's own address.
const PLAIN = new Set(["/legal", ...Legal.pages(ctx).map(p => p[0])]);
const plainLink = p => p === "/" ? "/" : PLAIN.has(p) ? p + "/" : "/#" + p;
const shareImage = { url: `${BASE}/${SHARE}`, w: 1200, h: 630, alt: `${NAME}: every song, whole` };
const made = [];      // [address, last change (yyyy-mm-dd) or ""]

// ---------- the songs ----------
const LANG = { english: "en", arabic: "ar", dutch: "nl", french: "fr", spanish: "es", italian: "it", german: "de" };
const clock = n => { n = Math.max(0, Math.round(+n || 0)); return Math.floor(n / 60) + ":" + String(n % 60).padStart(2, "0"); };
const iso8601 = n => { n = Math.max(0, Math.round(+n || 0)); return "PT" + Math.floor(n / 60) + "M" + (n % 60) + "S"; };
function lyricsHtml(s) {
  const L = s.lyrics; if (!L || !L.length) return "";
  if (typeof L === "string") return L.split(/\n{2,}/).map(p => `<p>${p.split("\n").map(esc).join("<br>")}</p>`).join("");
  const starts = (s.sections || []).map(x => +x.start).filter(x => x > 0).sort((a, b) => a - b);
  const parts = [[]]; let k = 0;
  for (const row of L) {
    const t = Array.isArray(row) ? +row[0] : NaN, line = Array.isArray(row) ? row[1] : row;
    while (k < starts.length && t >= starts[k]) { if (parts[parts.length - 1].length) parts.push([]); k++; }
    if (line) parts[parts.length - 1].push(esc(line));
  }
  return parts.filter(p => p.length).map(p => `<p>${p.join("<br>")}</p>`).join("");
}
for (const s of songs) {
  if (!/^[a-z0-9-]+$/.test(s.id || "")) fail("a song's id cannot be an address: " + s.id);
  const a = artists.get(s.artist), by = a ? a.name : "", facts = [s.genre, s.mood && s.mood !== s.genre ? s.mood : "", s.duration ? clock(s.duration) : ""].filter(Boolean).join(" · ");
  const size = s.art ? jpegSize(s.art) : null, at = `/song/${s.id}/`;
  const image = s.art ? { url: mediaUrl(s.art), w: size && size.w, h: size && size.h, alt: `Cover of ${s.title}` } : shareImage;
  const words = lyricsHtml(s);
  const text = `<article class="legal"><h1 class="pagetitle">${esc(s.title)}</h1><p>${esc([by, facts].filter(Boolean).join(" · "))}${s.explicit ? " · Explicit lyrics" : ""}</p>
${s.art ? `<p><img src="${esc(mediaHere(s.art))}" alt="Cover of ${esc(s.title)}" width="300" height="300"></p>` : ""}
${s.audio ? `<p><audio controls preload="none" src="${esc(mediaHere(s.audio))}"></audio></p>` : ""}
${words ? `<section><h2>Lyrics</h2>${words}${s.lyricsNote ? `<p>${esc(s.lyricsNote)}</p>` : ""}</section>` : ""}
<p>Lyrics, concept and song design by ${esc(CREATOR)}. Music made with Suno (AI-assisted).</p>
<p><a href="/">All songs on ${esc(NAME)}</a></p></article>`;
  const description = `Listen to “${s.title}”${by ? " by " + by : ""} on ${NAME}: the whole song, free, with lyrics that move with the music.${facts ? " " + [s.genre, s.mood && s.mood !== s.genre ? s.mood : ""].filter(Boolean).join(", ") + "." : ""}`;
  const data = { "@context": "https://schema.org", "@type": "MusicRecording", name: s.title, url: BASE + at, image: image.url, genre: s.genre || undefined, inLanguage: LANG[String(s.language || "").toLowerCase()] || s.language || undefined,
    duration: s.duration ? iso8601(s.duration) : undefined, datePublished: s.published || undefined, isFamilyFriendly: !(s.explicit || s.adult),
    byArtist: by ? { "@type": "MusicGroup", name: by } : undefined,
    recordingOf: { "@type": "MusicComposition", name: s.title, lyricist: { "@type": "Person", name: CREATOR } },
    audio: s.audio ? { "@type": "AudioObject", contentUrl: mediaUrl(s.audio), encodingFormat: "audio/mpeg" } : undefined };
  const extra = [s.audio ? `<meta property="og:audio" content="${esc(mediaUrl(s.audio))}">\n<meta property="og:audio:type" content="audio/mpeg">` : "", s.duration ? `<meta property="music:duration" content="${Math.round(s.duration)}">` : ""].filter(Boolean).join("\n");
  write(`song/${s.id}/index.html`, page({ at, title: `${s.title}${by ? " · " + by : ""} · ${NAME}`, ogTitle: s.title + (by ? " · " + by : ""), description, ogDescription: `${facts ? facts + ". " : ""}The whole song, free, on ${NAME}.`, type: "music.song", image, card: "summary", text, data, extra }));
  made.push([at, /^\d{4}-\d\d-\d\d$/.test(s.published || "") ? s.published : ""]);
}

// ---------- help and the rules ----------
const MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
const legalDay = (() => { const m = String(Legal.date || "").match(/^(\d{1,2}) (\w+) (\d{4})$/), i = m ? MONTHS.indexOf(m[2]) : -1; return i < 0 ? "" : `${m[3]}-${String(i + 1).padStart(2, "0")}-${String(m[1]).padStart(2, "0")}`; })();
const legalPages = Legal.pages(ctx);
const legalNav = `<nav aria-label="Rules and help"><ul>${legalPages.map(p => `<li><a href="${plainLink(p[0])}">${esc(p[1])}</a></li>`).join("")}<li><a href="/">${esc(NAME)}: the songs</a></li></ul></nav>`;
for (const p of legalPages) {
  const body = Legal.html(p[0], ctx, plainLink) || fail("no text for " + p[0]);
  write(`${p[0].slice(1)}/index.html`, page({ at: plainLink(p[0]), title: `${p[1]} · ${NAME}`, description: `${p[2]} ${NAME}: original songs, played whole and free.`, image: shareImage, text: body + legalNav }));
  made.push([plainLink(p[0]), legalDay]);
}
write("legal/index.html", page({ at: "/legal/", title: `Terms and privacy · ${NAME}`, description: `The rules of ${NAME}, in plain words, and how to reach us.`, image: shareImage,
  text: `<article class="legal"><h1 class="pagetitle">Terms and privacy</h1><p>The rules of ${esc(NAME)}, in plain words, and how to reach us.</p><ul>${legalPages.map(p => `<li><a href="${plainLink(p[0])}">${esc(p[1])}</a>: ${esc(p[2])}</li>`).join("")}</ul></article>` }));
made.push(["/legal/", legalDay]);

// ---------- the home page itself ----------
const homeText = `<article class="legal"><h1 class="pagetitle">${esc(NAME)}</h1><p>${esc(HOME_DESC)}</p><noscript><p>The player needs JavaScript. Without it, every song still has its own page here, with its lyrics and a plain player.</p></noscript>
<section><h2>Songs</h2><ul>${songs.map(s => `<li><a href="/song/${esc(s.id)}/">${esc(s.title)}</a>${s.genre ? " · " + esc(s.genre) : ""}</li>`).join("")}</ul></section>
<section><h2>Help and rules</h2>${legalNav}</section></article>`;
write("index.html", page({ at: "/", title: HOME_TITLE, description: HOME_DESC, image: shareImage, text: homeText,
  data: { "@context": "https://schema.org", "@type": "WebSite", name: NAME, url: BASE + "/", description: HOME_DESC, inLanguage: "en", publisher: { "@type": "Person", name: CREATOR } } }));

// ---------- an address that does not exist ----------
write("404.html", `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<meta name="color-scheme" content="dark">
<title>Page not found · ${esc(NAME)}</title>
<link rel="stylesheet" href="/styles.css">
</head>
<body>
<main style="max-width:560px;margin:0 auto;padding:18vh 22px 40px">
<h1 class="pagetitle">This page is not here</h1>
<p class="muted">The address may be old or mistyped. The songs are all on the home page.</p>
<p><a class="btn primary" href="/">Go to ${esc(NAME)}</a></p>
</main>
</body>
</html>
`);

// ---------- for search engines ----------
write("sitemap.xml", `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n` +
  [["/", ""], ...made].map(([at, day]) => `  <url><loc>${esc(BASE + at)}</loc>${day ? `<lastmod>${day}</lastmod>` : ""}</url>`).join("\n") + `\n</urlset>\n`);
write("robots.txt", preview
  ? "# A test copy of Canzify: search engines stay out.\nUser-agent: *\nDisallow: /\n"
  : `# ${NAME}. Everything here is public and may be read by search engines.\nUser-agent: *\nAllow: /\nSitemap: ${BASE}/sitemap.xml\n`);

// ---------- nothing a page names may be missing ----------
const missing = new Set();
const pages = ["index.html", "404.html", ...made.map(([at]) => at.slice(1) + "index.html")];
for (const f of pages) {
  const html = read(f);
  if (!preview && /name="robots" content="noindex"/.test(html) && f !== "404.html") fail(f + " still keeps search engines out");
  for (const m of html.matchAll(/\b(?:src|href)="(\/[^"#?]*)(?:[?#][^"]*)?"/g)) {
    const rel = decodeURI(m[1]).replace(/^\//, ""), target = rel === "" || rel.endsWith("/") ? rel + "index.html" : rel;
    if (!fs.existsSync(path.join(out, target))) missing.add(`${f}: ${m[1]}`);
  }
}
if (missing.size) fail("pages name files that are not in the build:\n  " + [...missing].slice(0, 20).join("\n  "));
console.log(`plain pages written for ${BASE}${preview ? " (test copy: search engines stay out)" : ""}: ${songs.length} songs, ${legalPages.length + 1} help and rules pages, sitemap.xml with ${made.length + 1} addresses, robots.txt, 404.html`);
