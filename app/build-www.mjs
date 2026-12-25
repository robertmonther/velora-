// Copies the site into app/www for the phone app. Run from the app folder:  node build-www.mjs        (Android)
//                                                                            node build-www.mjs --ios  (iPhone)
// The two copies differ in one file, the open-source notices: each names what its own app carries.
// The app carries the pages, styles, scripts, fonts and catalogue. Songs, covers and videos are NOT copied:
// the app loads them from the same place as the website (config.js: mediaFrom, siteUrl), so the app stays small
// and a new song needs no new app version.
//
// THE APP IS THE CLEAN EDITION (Robert's rule, 22 Dec 2026): songs for adults stay on the website only.
// This step takes them out of the app's own files: their names, lyrics and covers, the adult categories, the words
// the microphone knows for them, the adult moods of the upload form and the website's night radio. Nothing is merely
// hidden. It then reads the finished folder back and stops if anything of a removed song is still in it.
// (The pages have a second lock for songs that arrive from the server: app.js, CLEAN.)
import { cpSync, mkdirSync, rmSync, readFileSync, writeFileSync, existsSync, readdirSync, statSync } from "node:fs";
import { dirname, join, relative, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import vm from "node:vm";

const here = dirname(fileURLToPath(import.meta.url)), root = join(here, ".."), out = join(here, "www");
const FILES = ["index.html", "styles.css", "studio.css", "app.js", "backend.js", "voice.js", "studio.js", "studio-audio.js", "encoder-worker.js", "legal.js", "manifest.json"];
const FOLDERS = ["vendor", "assets"];
const fail = why => { throw new Error("app/www was NOT built: " + why); };
// The iPhone's copy names no other phone and no other store on any page (Apple's review guideline 2.3.10).
const IOS = process.argv.includes("--ios"), OTHER_PHONE = /Android|Kotlin|Google Play/i;

// A settings or data file of the site, read the way a browser reads it: the file sets one thing on "window".
function load(file, name) {
  const box = { window: {} };
  vm.runInNewContext(readFileSync(resolve(root, file), "utf8"), box, { filename: file });
  const v = box.window[name];
  if (!v || typeof v !== "object") fail(file + " did not give " + name);
  return JSON.parse(JSON.stringify(v, (k, x) => {                    // plain data only: these files are written out again as data
    if (typeof x === "function" || x instanceof RegExp) fail(file + " holds something that is not plain data, at " + k);
    return x;
  }));
}
const save = (file, text) => { mkdirSync(dirname(join(out, file)), { recursive: true }); writeFileSync(join(out, file), text); };
const asScript = (name, v, note) => `/* ${note} Written by app/build-www.mjs: do not edit, change the site's file instead. */\nwindow.${name}=${JSON.stringify(v)};\n`;

rmSync(out, { recursive: true, force: true });
mkdirSync(out, { recursive: true });
for (const f of FILES) { if (!existsSync(join(root, f))) fail("missing " + f); cpSync(join(root, f), join(out, f)); }
for (const d of FOLDERS) cpSync(join(root, d), join(out, d), { recursive: true });

// ---- The catalogue, without the songs for adults ----
const data = load("data/catalogue.js", "VELORA_DATA");
const adultCats = new Set(data.categories.filter(c => c.adult).map(c => c.name));
// The same rule as app.js (forAdults): the song says so, or its genre, mood or a tag is an adult category.
const forAdults = s => !!(s.adult || s.explicit || [s.genre, s.mood, ...(Array.isArray(s.tags) ? s.tags : [])].some(n => adultCats.has(n)));
const removed = data.songs.filter(forAdults), songs = data.songs.filter(s => !forAdults(s));
if (!songs.length) fail("no song is left for the app");
const artists = (data.artists || []).filter(a => songs.some(s => s.artist === a.id));
const categories = data.categories.filter(c => !c.adult);
// adultCats: only the names, so the pages can refuse a song from the server that carries one of them.
save("data/catalogue.js", asScript("VELORA_DATA", { categories, artists, songs, adultCats: [...adultCats] }, "The catalogue as the phone app carries it: no songs for adults."));

// ---- The words the microphone understands: no mood that plays an adult category ----
const words = load("data/voice-words.js", "VELORA_VOICE_WORDS");
const moodsBefore = (words.moods || []).length;
words.moods = (words.moods || []).map(m => ({ ...m, play: (m.play || []).filter(n => !adultCats.has(n)) })).filter(m => m.play.length);
save("data/voice-words.js", asScript("VELORA_VOICE_WORDS", words, "The microphone's words as the phone app carries them."));

// ---- The upload form's lists: no adult mood ----
const tax = load("data/taxonomy.js", "VELORA_TAXONOMY");
if (Array.isArray(tax.moods)) tax.moods = tax.moods.filter(m => !(m && (m.adult || adultCats.has(m.name))));
save("data/taxonomy.js", asScript("VELORA_TAXONOMY", tax, "The upload form's lists as the phone app carries them."));

// ---- The settings: the app's own radio takes the place of the website's ----
const cfg = load("config.js", "VELORA_CONFIG");
const radio = cfg.app && cfg.app.radio;
if (!Array.isArray(radio) || !radio.length) fail("config.js has no app.radio (the app's own radio schedule)");
const inCat = (s, n) => s.genre === n || (s.tags || []).includes(n);
for (const r of radio) {
  const bad = (r.cats || []).filter(n => adultCats.has(n));
  if (bad.length) fail(`the app's radio slot "${r.name}" names a category for adults: ${bad.join(", ")}`);
  if (!songs.some(s => (r.cats || []).some(n => inCat(s, n)))) fail(`the app's radio slot "${r.name}" has no song`);
}
let covered = 0; for (const r of radio) covered += r.to - r.from;
if (covered !== 24) fail("the app's radio does not cover the 24 hours exactly once");
cfg.radio = radio;
cfg.ageGate = false;
save("config.js", asScript("VELORA_CONFIG", cfg, "Canzify settings as the phone app carries them."));

// ---- iPhone: the same version and build number as Android (app/VERSION, app/BUILD) ----
// Android reads the two files when it builds (android/app/build.gradle). Xcode cannot, so they are written into the
// Xcode project here; tests/app_mode.py checks that the project in the repo carries the same numbers.
const pbx = join(here, "ios", "App", "App.xcodeproj", "project.pbxproj");
if (existsSync(pbx)) {
  const version = readFileSync(join(here, "VERSION"), "utf8").trim(), build = readFileSync(join(here, "BUILD"), "utf8").trim();
  if (!/^\d+\.\d+\.\d+$/.test(version) || !/^\d+$/.test(build)) fail("app/VERSION or app/BUILD is not a plain number");
  const before = readFileSync(pbx, "utf8");
  const after = before.replace(/CURRENT_PROJECT_VERSION = [^;]+;/g, `CURRENT_PROJECT_VERSION = ${build};`).replace(/MARKETING_VERSION = [^;]+;/g, `MARKETING_VERSION = ${version};`);
  if (after !== before) { writeFileSync(pbx, after); console.log(`iPhone project: now version ${version}, build ${build}`); }
}

// When the site has its own address and serves the media itself, the app's page must be allowed to load from it.
const site = /^https:\/\/[^"\s]+$/.test(cfg.siteUrl || "") ? cfg.siteUrl : "";
if (site) {
  const origin = new URL(site).origin, p = join(out, "index.html");
  let html = readFileSync(p, "utf8");
  for (const part of ["img-src", "media-src", "connect-src"]) html = html.replace(new RegExp("(" + part + " [^;]*)"), (m) => m.split(" ").includes(origin) ? m : m + " " + origin);
  writeFileSync(p, html);
  console.log("media and links may use", origin);
}

// ---- Open-source notices: the app's own parts join the site's list ----
// The page "Open-source software and fonts" inside the app shows vendor/THIRD-PARTY-NOTICES.txt. The website's file
// lists what the pages carry; here the native shell's parts are added, with their versions and licence texts read
// from the installed packages (npm ci). Without the packages (a test run on a bare copy) the list is written and
// the texts are not: the store build is checked for them afterwards (app/ci/bundle_facts.py).
const mod = (...p) => join(here, "node_modules", ...p);
const ver = name => { try { return JSON.parse(readFileSync(mod(name, "package.json"), "utf8")).version; } catch (e) { return ""; } };
const text = (...p) => { try { return readFileSync(mod(...p), "utf8").replace(/\r/g, "").trim(); } catch (e) { return ""; } };
const gradle = existsSync(join(here, "android", "variables.gradle")) ? readFileSync(join(here, "android", "variables.gradle"), "utf8") : "";
const cordova = (gradle.match(/cordovaAndroidVersion\s*=\s*'([^']+)'/) || [])[1] || "";
const bar = "=".repeat(100), block = (title, body) => `\n\n${bar}\n${title}\n${bar}\n\n${body}\n`;
const v = (name, label) => ver(name) ? `${label} ${ver(name)}` : label;
const mit = text("@capacitor", "core", "LICENSE"), mitPlugins = text("@capacitor", "app", "LICENSE"), mpl = text("@capgo", "capacitor-media-session", "LICENSE");
const apache = ["xcode", "gradle-to-js"].map(n => text(n, "LICENSE")).find(t => /Apache License\s+Version 2\.0/.test(t) && /TERMS AND CONDITIONS/.test(t)) || "";
const haveTexts = !!(mit && mitPlugins && mpl && apache);
let notices = readFileSync(join(root, "vendor", "THIRD-PARTY-NOTICES.txt"), "utf8").replace(/\s+$/, "");
notices += block("THE PHONE APP", `The phone app is these same pages inside a small native shell. Besides the works listed above, the app carries the
works below in compiled form, unchanged.

5. ${v("@capacitor/core", "Capacitor")} (the shell: its core and its ${IOS ? "iPhone" : "Android"} part) and its plug-ins ${v("@capacitor/app", "App")} and ${v("@capacitor/share", "Share")}
   What it does here: it shows the pages inside the app${IOS ? " and hands a link to the phone's share sheet." : `, hands a link to the phone's share sheet, and tells the
   pages about the Back button and about a song link that was opened.`}
   Licence: MIT. Copyright (c) 2017-present Drifty Co. (Capacitor); Copyright 2020-present Ionic (the plug-ins).
   Source: https://github.com/ionic-team/capacitor and https://github.com/ionic-team/capacitor-plugins

6. Capgo plug-ins: ${v("@capgo/capacitor-media-session", "capacitor-media-session")} and ${v("@capgo/capacitor-speech-recognition", "capacitor-speech-recognition")}
   What they do here: the song in the phone's notifications and on the lock screen, with its buttons; and turning
   what you say to the microphone into text with the phone's own speech service.
   Licence: Mozilla Public License, version 2.0 (MPL-2.0). Used unchanged.
   Source code: https://github.com/Cap-go/capacitor-media-session and
   https://github.com/Cap-go/capacitor-speech-recognition (also inside the npm packages of the same names).

${IOS ? "" : `7. AndroidX libraries (activity, appcompat, coordinatorlayout, core, core-splashscreen, fragment, media,
   webkit) and the libraries they bring with them, among them the Kotlin standard library and kotlinx.coroutines
   Licence: Apache License, version 2.0. Copyright The Android Open Source Project; Kotlin: Copyright JetBrains
   s.r.o. and Kotlin Programming Language contributors.
   Source: https://android.googlesource.com/platform/frameworks/support and https://github.com/JetBrains/kotlin

`}${IOS ? "7. Apache Cordova (the parts of its iOS library that Capacitor carries for older plug-ins)" : "8. Apache Cordova" + (cordova ? " (the framework " + cordova + ", which Capacitor carries for older plug-ins)" : "")}
   Licence: Apache License, version 2.0.
   Notice: Apache Cordova. Copyright 2012 The Apache Software Foundation. This product includes software developed
   at The Apache Software Foundation (http://www.apache.org/).
   Source: https://github.com/apache/cordova-${IOS ? "ios" : "android"}`);
if (haveTexts) notices += block("MIT License: Capacitor", mit) + block("MIT License: the Capacitor plug-ins App and Share", mitPlugins)
  + block("Mozilla Public License, version 2.0: the Capgo plug-ins", mpl) + block("Apache License, version 2.0: " + (IOS ? "Apache Cordova" : "AndroidX, Kotlin, Apache Cordova"), apache);
else notices += block("Licence texts of the phone app's parts", "This copy was built without the installed packages, so the texts are not here. They are:\nMIT: https://opensource.org/license/mit  ·  MPL-2.0: https://www.mozilla.org/MPL/2.0/  ·  Apache-2.0: https://www.apache.org/licenses/LICENSE-2.0");
save("vendor/THIRD-PARTY-NOTICES.txt", notices.replace("open-source software and fonts on this website", "open-source software and fonts in the phone app").replace("The website also carries the works below", "The app also carries the works below") + "\n");
const namesOther = dir => { const m = readFileSync(join(dir, "vendor", "THIRD-PARTY-NOTICES.txt"), "utf8").match(OTHER_PHONE); if (IOS && m) fail(`the iPhone's open-source notices name another phone: "${m[0]}"`); };
namesOther(out);
if (!haveTexts) console.log("NOTE: built without app/node_modules (npm ci): the notices list the app's parts but do not carry their licence texts");

// ---- The last lock: read the finished folder back ----
// The same lock can be put on another copy of the folder:  node build-www.mjs --check <folder>
// (the iPhone build uses it, with --ios, on the "public" folder inside the finished app).
const walk = d => readdirSync(d).flatMap(n => { const p = join(d, n); return statSync(p).isDirectory() ? walk(p) : [p]; });
// What must be nowhere: each removed song's number, its files, its name (in the data files) and its words.
const marks = [];
for (const s of removed) {
  for (const v of [s.id, s.audio, s.art, s.video, s.poster, s.clip]) if (typeof v === "string" && v) marks.push([v, "everywhere"]);
  if (s.title && !songs.some(k => k.title === s.title)) marks.push([JSON.stringify(s.title).slice(1, -1), "data"]);
  const line = (Array.isArray(s.lyrics) ? s.lyrics : []).map(l => l && l[1]).find(t => typeof t === "string" && t.length >= 24 && !songs.some(k => (k.lyrics || []).some(x => x && x[1] === t)));
  if (line) marks.push([JSON.stringify(line).slice(1, -1), "everywhere"]);
}
function lock(dir) {
  const texts = walk(dir).filter(f => /\.(js|mjs|json|html|css|txt|webmanifest|svg|xml)$/i.test(f));
  for (const f of texts) {
    const t = readFileSync(f, "utf8"), isData = relative(dir, f).startsWith("data");
    for (const [mark, where] of marks) if ((where === "everywhere" || isData) && t.includes(mark)) fail(`something of a song for adults is still inside: "${mark.slice(0, 40)}" in ${relative(dir, f)}`);
  }
  const back = load(join(dir, "data", "catalogue.js"), "VELORA_DATA");
  if (back.songs.some(forAdults) || back.categories.some(c => c.adult || adultCats.has(c.name)) || back.songs.length !== songs.length) fail("the app's catalogue still holds something for adults");
  const wordsBack = load(join(dir, "data", "voice-words.js"), "VELORA_VOICE_WORDS"), cfgBack = load(join(dir, "config.js"), "VELORA_CONFIG");
  if ((wordsBack.moods || []).some(m => (m.play || []).some(n => adultCats.has(n)))) fail("the microphone still knows a mood for adults");
  if ((cfgBack.radio || []).some(r => (r.cats || []).some(n => adultCats.has(n))) || cfgBack.ageGate) fail("the app's settings still name a category for adults");
  if (existsSync(join(dir, "data", "catalogue.json"))) fail("the full catalogue file is inside the app");
  return back.songs.length;
}
lock(out);

console.log(`clean edition: ${songs.length} songs inside, ${removed.length} for adults left out` +
  (adultCats.size ? `; categories left out: ${[...adultCats].join(", ")}` : "") + `; voice moods left out: ${moodsBefore - words.moods.length}`);
console.log("app/www is ready");
const also = process.argv.indexOf("--check");
if (also > 0) {
  const dir = resolve(process.argv[also + 1] || "");
  if (!existsSync(join(dir, "data", "catalogue.js"))) fail("--check: no app pages in " + dir);
  namesOther(dir);
  console.log(`the same lock holds for ${dir}: ${lock(dir)} songs inside, none for adults` + (IOS ? "; its notices name only the iPhone's own parts" : ""));
}
