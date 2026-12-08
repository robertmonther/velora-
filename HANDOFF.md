# HANDOFF: publish readiness (Canzify, formerly "Velora")

This file is the memory of the publish-readiness work. A session that knows nothing reads this first and goes on
from "What is left, in order". Do not redo what is listed under "Done". Last written: 8 Dec 2026, 22:15 (Amsterdam).

## The job, and the rules

- **The job:** Robert's "publish readiness" message (Notion page "Launch Pitfalls", whose title starts in Arabic:
  https://app.notion.com/p/425b248bc67f818da4a0e40809bd970d ; section 10 holds the full instructions, and every item
  of that page applies). The app leaves this work 100% ready: a signed Android file (AAB) for Google Play, the iPhone
  version ready in code, the website ready for canzify.com on Hostinger. When Robert has the money he only opens the
  accounts and uploads.
- **His seven deliverables:** (1) the AAB and the site link; (2) iPhone ready in code; (3) the website ready for its
  domain, with a step sheet that Claude in Chrome can carry out alone; (4) the store page ready, and everything for
  the 12-tester closed test; (5) keys and secrets saved in Drive, Notion and email, never in the code or on GitHub;
  (6) GitHub, Notion and Drive updated, one version, no drafts; (7) "publish-day steps": what he does by hand, every
  text he types in its own copy block.
- **His answers** (Notion "Velora: song library site", https://app.notion.com/p/413b248bc67f81ee9477c8d463737ffb ,
  section "Publish readiness: Robert's answers (3 Dec 2026)"): name **Canzify**, domain **canzify.com**, package
  **com.canzify.app**, support **support@canzify.com**, ordinary Hostinger web hosting, Google Play on his personal
  account first, free at launch, payments built and switched off. By voice on 3 Dec: explicit songs stay in the Play
  version with the "E" mark and the switch in Settings; the content rating is answered honestly.
- **Rules:** talk to Robert in Lebanese Arabic, short, one thing at a time. English only on screen and in this repo
  (the checks fail on Arabic text in files here, except data/voice-words.js). No key, password or setup code in this
  public repo, ever. Say the cost before spending anything; never publish, upload, register or pay without his OK.
  Settle obvious things yourself and write them in Notion; ask only a real decision that is in neither Notion nor code.
- **The order, Robert's decision of 8 Dec 2026 (by voice):** the WEBSITE first, finished and ready to be put on
  Hostinger at the first chance; the phone app is finished LAST. When the website part is done, tell Robert
  "finished" and stop: he decides himself whether the app part starts.
- **Models:** Robert chooses the model for each part and wants to be told which one fits. He put Fable (Max) on the
  website part on 8 Dec. He watches his usage: no waiting loops, no repeated polling of GitHub runs, no experiments
  beyond what a question needs.

## Where things are

| What | Where |
| --- | --- |
| Code | github.com/robertmonther/velora- , branch `main` (the repo keeps its old name). Clone here: `/home/claude/velora-` |
| Built app files | GitHub pre-release `android-test`: test APK, unsigned store bundle `canzify-<v>-build<n>-unsigned.aab`, `canzify-store-check.apk`, `facts.txt`, emulator pictures and notes `look-<run>-*`, `iphone-build-check.txt` |
| Built website | branch `site` (made by `.github/workflows/site.yml` on every push to main) |
| Preview link | https://canzify-preview-robertmonther.vercel.app (Vercel project `canzify-preview`, id prj_yLFEWIfjw9YbXaqKwfYzvagdSJ6e, team team_mzzdlIF4yhLwPBP1dA2UGaeu; build: `python3 scripts/build_site.py --preview --out dist/site`, output `dist/site`). Git pushes do NOT deploy it by themselves: after a push, call the Vercel connector's create_deployment (gitSource github robertmonther/velora- main, target production). |
| Project page | Notion "Velora: song library site" (link above) |
| Secrets | Notion page "Canzify · [Arabic: keys and secrets] · [do not delete]" inside the project page: https://app.notion.com/p/42bb248bc67f81d79a68f00da7e81d26 ; Drive folder of the same title, id 14TI6Hpeq-NSww5sgKza-lb03I5xIyBWf, inside the project folder "Velora" (id 1AIikZCO1OX5y8YV2HC1ZV5MoqSD2-99Y) |
| Server | Supabase project "velora" (jbnburfenipnpruhqyst, Frankfurt, free plan) |
| Pictures from the Safari-engine check | GitHub pre-release `site-look` (summary.txt and three sheets), made by `.github/workflows/safari-look.yml` |
| Publish-day steps for Robert | Notion page "Canzify · [Arabic: publish-day steps]" inside the project page (Arabic; part 1 is the website on Hostinger) |

## Done (3 Dec 2026)

- **Name and identity:** Canzify everywhere a person sees it; `com.canzify.app` (test app `com.canzify.app.test`);
  version 1.0.0, build number from `app/BUILD`. Internal names (`VELORA_CONFIG`, `velora_*` keys, the repo) stay.
- **Launch face** (`config.js`: `sales:false`, `demo:false`, `upload.open:false`): no price, shop or "coming soon"
  anywhere; Upload only for an account that may upload; Report on every song, "hide on this device", the owner's desk
  and takedown switch (My songs); sign-up with two unticked boxes (16+, terms, privacy; news optional), the agreed
  terms version is recorded; news on/off; "take a break"; delete account; Help and contact; legal pages rewritten for
  the free launch ("Last updated", not "Draft"; the two shop pages stay drafts and are hidden).
- **Database:** migration `publish_readiness_consent_break_reports_takedown` applied and checked live;
  `supabase/schema.sql` mirrors it. Advisors read on 3 Dec: only expected notices (the public functions are the
  designed API; private tables have no policies on purpose) and "leaked password protection is off" (a dashboard
  switch, see the Supabase list below).
- **Android:** background playback (`@capgo/capacitor-media-session`); GitHub builds the store bundle **unsigned**;
  `app/ci/bundle_facts.py` checks it (package, target 36, permissions, no native code, no secret);
  `scripts/sign-aab.sh` signs it here. Build 9 on the Android 14 emulator: every playback check OK (music goes on in
  the background, media buttons work).
- **iPhone:** builds on GitHub with Xcode 26 (`macos-26`), privacy manifest inside, bundle id com.canzify.app,
  iPhone + iPad.
- **Website:** `scripts/build_site.py` + `scripts/site_pages.mjs`: a page for every bundled song (`/song/<id>/`, share
  card, lyrics without scripts), `/privacy/ /terms/ /support/ /delete-account/ /content/ /imprint/ /legal/`,
  `sitemap.xml`, `robots.txt`, `404.html`; `hosting/.htaccess` (https, headers, 404, CORS for media);
  share picture `assets/share/canzify-1200x630.jpg`. Preview deployed and read back (the privacy page).
- **Keep-awake:** `.github/workflows/keep-awake.yml` asks the database one public question a day (the free project was
  found paused on 3 Dec and restored).
- **Upload key:** made on 3 Dec (PKCS12, alias `upload`, valid to 2056). Saved on Drive (the file, checked byte for
  byte) and on the Notion secrets page (password, fingerprints, and the file as text; checked). On this machine:
  `/home/claude/keys/` (may be gone in a new container: then take the file from Drive, id
  1UB8MrDPLrtzQpaa0e9KIvUrBVVYIThDc, and the password from the Notion page).
- **Reviewer account** for the stores' "App access": made and confirmed in the database, sign-in tested from the
  server side; address and password are on the secrets page. If a reviewer deletes it, make it again the same way
  (insert into auth.users + auth.identities with a bcrypt hash; the profile row is made by the trigger).
- **Checks, all passing at commit bbfb1ed:** `python3 tests/run.py` 70, `tests/launch.py` 36, `tests/site_build.py`
  22, `tests/payments.py` 27, `node tests/payments_server.mjs` 32, `tests/accounts.py` 19, `tests/upload.py` 50,
  `tests/app_mode.py` 18, `tests/voice.py` 31, `node tests/voice.mjs` 48, `tests/upload_gallery.py` (24 pictures;
  run it alone, it shares a port with upload.py). `tests/modes.py` explains the two faces: launch.py and site_build.py
  walk through the site as published; the older suites switch the shop on so it stays checked.

## Done (8 Dec 2026)

- **The keys email is sent** (from raafatmonther@gmail.com to thanksuniverse963@gmail.com, subject = the title of
  the secrets page, the key file and the Arabic text attached) and read back: both attachments are byte for byte the
  originals. The Notion secrets page says so. The Drive read-me doc was read back too: complete.
- **The website is finished for its host** (commits e757c25, c932c09). The final check went through the pitfalls page
  for the site, and found and fixed:
  - the built pages carried their text in `<noscript>`; it is plain HTML now (hidden by `plain.js` + one style rule
    while the app draws the page), so every reader gets it;
  - the switched-off shop's hidden links, buttons and demo banner are no longer in the built pages (the build leaves
    them out while `sales` is false);
  - the page jumped while loading (layout shift 0.25 -> 0.005); Lighthouse on a phone profile: speed 94 (home),
    98 (a song), 95 (privacy); accessibility 100 on eight pages (headings, button names, tile contrast fixed);
  - `hosting/.htaccess`: the `.git` folder and anything starting with a dot is not served, `www` goes to the bare
    address, no redirect loop behind a proxy, `/.well-known/` stays open; `tests/hosting.py` runs it on a real Apache
    (18 checks; `apt-get install apache2` works on this machine);
  - a real `favicon.ico`; one sentence in the privacy policy about the sign-in kept on the device (pages dated 8 Dec).
- **Checked and fine:** the built site talks to no host but itself and Supabase; no secret in it; every page at
  seven screen sizes in Chrome (pictures looked at); the legal pages read as a visitor gets them, against the 31
  legal items of the pitfalls page (verdicts in the Notion project page).
- **Safari's engine:** `tests/safari_look.py` on GitHub's Mac machines (workflow "Site look in Safari's engine").
  If the log below does not say its result was read, read `summary.txt` on the pre-release `site-look` first.
- **The preview is redeployed** from e757c25 and read back (a song's page: plain text, icon, no shop word).
- **canzify.com was free to register on 8 Dec** (registry lookup). Nothing is bought, nothing is on Hostinger.
- **docs/GO-LIVE.md** is rewritten for canzify.com on Hostinger (the English, technical twin of the Notion page).
- **Android 16 emulator, the question of 3 Dec is answered:** it is the emulator's drawing mode, not the app. With
  `-gpu swiftshader_indirect` (what the emulator action picks by itself) the Android 15 and 16 emulators stopped
  answering in 9 runs of 9 while a song played with the app in front (the emulator's render thread hangs waiting on
  the disk, then its watchdog ends it); a plain test tone or no sound at all was fine. With `-gpu swangle_indirect`
  (run 48146086552, commit f6ffa87): Android 15 phone 12 of 12, Android 16 phone with the Play image 12 of 12,
  Android 16 tablet 13 of 13, Android 16 test app 12 of 12, three long experiments 8 of 8 each: music in front,
  in the background, media buttons, all OK. Left over from that run, for the app part: the job `a36-store` failed
  before it wrote notes (look at its log), and on `a34-store` the Back check failed because the emulator's launcher
  was in front (the same check passed on `a34-test` and `a34-swangle`).
- **A signed bundle of build 11 exists** on this machine (`/home/claude/work/sign11/canzify-1.0.0-build11.aab`,
  certificate SHA-256 1D:CC:65:55..., "jar verified"). It is NOT the final one: the site's files changed on 8 Dec and
  the app carries a copy of them, so the app part starts with a new build (below).
- All suites pass at e757c25: run 70, launch 36, site_build 25, hosting 18, accounts 19, app_mode 19, voice 31 and
  48, payments 27 and 32, upload 50.

## What is left, in order

### Part 1: the website (Robert's first priority)

1. **Read the Safari-engine result** if the log does not say it was read; fix what it shows.
2. **Notion:** the page "Canzify · [Arabic: publish-day steps]" (part 1: the website on Hostinger, in Arabic, every typed text in
   a copy block, written for Claude in Chrome); on the project page: the top note, "Where we are", the links; dated
   lines in the Decisions log of "Music World" (https://app.notion.com/p/411b248bc67f81d29c2cdd8fe9054a8c), keeping
   "Robert decided / Proposal / To check" apart; row 8 of the Month Map
   (https://app.notion.com/p/412b248bc67f8186986dc6b75707b1ab).
3. **Drive:** a twin of the publish-day page in the project folder. Files over about 3 MB cannot be uploaded from
   here (connector limit): the whole built site is taken from GitHub instead
   (https://github.com/robertmonther/velora-/archive/refs/heads/site.zip).
4. **README.md** still describes Velora on 15 Nov: rewrite it for Canzify and what is true now.
5. **Tell Robert the website is finished** (Lebanese Arabic, short): the preview link, what the publish day needs
   from him and what it costs, and one open point at a time. Then stop: he decides about part 2.

Open points for Robert, one at a time, when he asks: the footer's channel links are empty (`config.js`: `channels`;
his Spotify, YouTube, Instagram, TikTok and X addresses are needed); the Hostinger connector needs him to sign in
again (then the plan's website limit can be read and the steps done with him); a lawyer has not read the rules pages.

### Part 2: the phone app (only when Robert says so)

1. **A new build:** the site's files changed, so raise `app/BUILD` to 12 and push. In `.github/workflows/app.yml`
   keep the lines that passed (`swangle_indirect` for Android 15 and 16) and drop the three `old-` lines and the
   `x-` experiments: they answered their question. One run, read once at the end.
2. **Sign it:** download `canzify-1.0.0-build12-unsigned.aab` from the pre-release `android-test`, then
   `CANZIFY_UPLOAD_STORE_PASSWORD='<from the secrets page>' scripts/sign-aab.sh <unsigned> /home/claude/keys/canzify-upload.p12 canzify-1.0.0-build12.aab`,
   check the printed certificate (SHA-256 starts 1D:CC:65:55), send the file to Robert in the chat. Drive takes
   files up to about 3 MB from here, and the bundle is about 4.3 MB: say so, and attach it to a GitHub Release
   instead if that works. (`/home/claude/keys/` may be gone in a new container: the key file is on Drive, id
   1UB8MrDPLrtzQpaa0e9KIvUrBVVYIThDc, and the password on the Notion secrets page.)
3. **Store page kit** (`app/store/`): icon 512, feature graphic 1024x500 with the new name, real screenshots (phone,
   7" and 10" tablet) made with Playwright in app mode, title, short and long description in English and Dutch,
   Data safety answers taken from the real code (account: email, name; reports; no ads, no tracking), content rating
   answers (explicit lyrics and sensual themes, answered honestly), target audience 18+, "App access" with the
   reviewer account, the foreground-service declaration (media playback) with the film
   `look-a34-*-playback-film.mp4` from the release, draft answers for the production-access form. The 12-tester kit:
   invitation messages in Arabic, English and Dutch, and a simple feedback form. Verify the current Play rules by
   search before writing (checked 3 Dec: target API 36; closed test with 12 testers for 14 days on new personal
   accounts).
4. **Publish-day steps, part 2** (the same Notion page): Play Console, Internal testing first (Google's pre-launch
   report runs the bundle on real phones: that is the real-device proof), then the closed test. iPhone: what remains
   for upload day (Apple account EUR 99 a year, signing, privacy labels, age rating; the app is a wrapped web view,
   so Apple's rule 4.2 is a risk to say plainly).
5. **Docs in this repo:** app/README.md, docs/SECURITY.md, docs/LEGAL.md, app/store/LISTING.md for Canzify.
6. **Notion and Drive, one version:** the whole project page rewritten for Canzify (it still tells the story of 15
   Nov below its top part), the section "Publish readiness: what Claude decided" with the lists below; Drive: one
   fresh set (a start-here doc, the code zip) and the old Velora-named files out of the way.
7. **Final check:** every item of the pitfalls page for the app, with a written verdict; security by hand (OWASP)
   and what Strix would need (Docker and a paid key or its cloud: a cost, so Robert's OK first). Then give Robert the
   fresh-eyes review message from section 7 of the pitfalls page with "Canzify" filled in.

## Decided by Claude on 3 Dec (to be written in Notion, step 8)

- Robert decided (voice): explicit songs stay in the Play version, marked "E", with the optional hide switch.
- The shop is hidden on the website too while the launch is free: one switch (`sales`); the demo is off.
- Upload shows only for an account that may upload (`upload.open`).
- Public legal pages carry "Last updated"; a lawyer's review stays an open point (docs/LEGAL.md). Accounts: 16+.
- Sign-up stays open, with an optional yes to news by email (the email list starts on day one), and a "break".
- Report on every song, hide on this device, and an owner's switch that takes a song off every screen.
- The app plays from canzify.com and falls back to the pinned CDN copy.
- Phones upright only; tablets turn. iPhone and iPad in one app.
- The upload key never touches GitHub: GitHub builds unsigned, the bundle is signed where the key is.
- The website has a plain page for every song and every policy; the preview stays out of search engines.
- Play, Share and Report sit right under a song's title. The shop's links are hidden in the page itself.
- A reviewer test account (listener) exists for the stores. A daily request keeps the free database awake.
- The Vercel preview project is now `canzify-preview`. Icon A stays. No code minification.

## Decided by Claude on 8 Dec (to be written in Notion)

- The built website carries each page's text as plain HTML (not in `<noscript>`), and leaves the switched-off shop's
  links out of the files.
- `www.canzify.com` goes to `canzify.com`; nothing that starts with a dot is served.
- Hosting by Git from the branch `site` (Hostinger's GitHub app, access to this one repository only), with a zip from
  GitHub as the way without it. No secret goes on Hostinger.
- The emulator checks for Android 15 and 16 run with `swangle_indirect`.
- One Notion page for the publish day ("Canzify · [Arabic: publish-day steps]"): part 1 the website, part 2 the app.

## To tell Robert at hand-over (one at a time)

- The Hostinger connector needs him to sign in again; nothing was done on Hostinger.
- The database had been paused by Supabase; it is restored and now kept awake.
- The app is the website inside a native shell: fine for Google Play with his own content; for Apple a risk (4.2).
- The keys email went out on 8 Dec from raafatmonther@gmail.com (that is the account the connector has).
- What was decided alone (the list above), and which open questions remain.

## What this machine can and cannot do

- Can: edit, run the checks (Chrome + Playwright), push, call GitHub's REST API for this repo only, download release
  files (`https://github.com/robertmonther/velora-/releases/download/android-test/<file>`), use the Supabase, Vercel,
  Notion, Drive and Gmail connectors, sign files (JDK 21).
- Cannot: build Android here, download GitHub Actions artifacts, reach canzify.com, Vercel or Supabase with curl
  (use the connectors; Vercel has web_fetch_vercel_url: it returns the whole page, so ask for small pages), run
  Docker or Strix, reach Hostinger, install Playwright's WebKit (the Safari-engine check runs on GitHub), upload
  files over about 3 MB to Drive.
- Lighthouse runs here: `npx -y lighthouse http://localhost:<port>/ --extra-headers '{"X-Forwarded-Proto":"https"}' --chrome-flags="--headless=new --no-sandbox"` against a local Apache that serves `dist/site` (the config used on 8 Dec is in tests/hosting.py).
- `rm -f *` is blocked: write to new folders instead.

## Log

- 3 Dec, 14:20-16:30: everything under "Done". Commits d40761c, 4948709, 9d1b635, 9983441, bbfb1ed.
- 3 Dec, 19:30: step 1 (Android's Back button) is DONE in code: @capacitor/app 8.1.2 added and synced, app.js `androidBack`, a check in tests/app_mode.py (19 of 19), look.py's Back test now goes through Menu > Settings, an Android 15 run added to the emulator matrix (for step 2), app build 11. Fable allowance used up; the rest continues on Opus from step 2.
- 8 Dec, 20:20-22:15: the keys email sent and verified; the Android 16 question answered (the emulator's drawing mode;
  commits fe0f840, f6ffa87); Robert changed the order by voice: website first, app last; the website's final check and
  fixes (e757c25), the Safari-engine check (c932c09), docs/GO-LIVE.md, the preview redeployed. Next: "What is left",
  part 1, from step 1.
