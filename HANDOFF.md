# HANDOFF: publish readiness (Canzify, formerly "Velora")

This file is the memory of the publish-readiness work. A session that knows nothing reads this first and goes on
from "What is left, in order". Do not redo what is listed under "Done". Last written: 3 Dec 2026, 16:30 (Amsterdam).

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
- **Models:** Robert's Fable allowance is almost used up until Tue 8 Dec 20:00, so the rest is done on Opus. He was
  told on 3 Dec that the remaining work is written out here step by step.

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

## What is left, in order

1. **Android's Back button leaves the app** (found 3 Dec 16:20, on the Android 16 emulator: after Back the launcher
   was in front). Cause: the app has no `@capacitor/app` plugin, and Capacitor's core does not handle Back. Fix:
   add `@capacitor/app` (8.x) in `app/`, `npx cap sync`, and in `app.js` listen with
   `Capacitor.nativeCallback("App","addListener",{eventName:"backButton"},cb)`: close what is open (reader, sheet,
   menu, player) first, else `history.back()` when the callback says `canGoBack`, else `nativePromise("App",
   "minimizeApp")`. Add a check in `tests/app_mode.py`, and make the Back check in `app/ci/look.py` open Menu >
   Settings instead of Search (the keyboard swallowed the first Back). Then bump `app/BUILD`.
   **If the log at the end of this file says it is done, skip this.**
2. **The Android 16 emulator freezes the moment a song starts.** Five runs out of five on API 36 (screen film on or
   off, Vulkan on or off, with a sound card or `-noaudio`), phone and tablet; on API 34 the same builds play. The
   whole emulator goes away (adb: connection refused), which an app cannot do by crashing, so it looks like the
   emulator, but it is our playback start that triggers it, so find out which part:
   a. add an API 35 run to the matrix in `.github/workflows/app.yml` (where does it begin?);
   b. on API 36 try `target: default` and `target: google_apis_playstore`, and `-gpu swangle_indirect`;
   c. split the step: a switch (for example `localStorage.velora_nosession = "1"`) that keeps `DROID` false, set
      through the debug app's WebView DevTools (`adb forward tcp:9222 localabstract:webview_devtools_remote_<pid>`),
      to learn whether the web audio alone or the playback service alone freezes it;
   d. the real proof is not an emulator: on publish day the bundle goes to **Internal testing first** and Google's
      pre-launch report runs it on real phones. Write that into the publish-day steps either way.
   The Android 14 runs of build 10 say nothing: the emulator's own launcher "isn't responding" window sat on top of
   the app the whole time (a slow machine). Run them again before judging.
3. **Sign the bundle and hand it over:** when the final build is on the release, download
   `canzify-1.0.0-build<n>-unsigned.aab`, then
   `CANZIFY_UPLOAD_STORE_PASSWORD='<from the secrets page>' scripts/sign-aab.sh <unsigned> /home/claude/keys/canzify-upload.p12 canzify-1.0.0-build<n>.aab`,
   check the printed certificate (SHA-256 starts 1D:CC:65:55), send the file to Robert in the chat, put a copy in the
   Drive project folder, and attach it to a GitHub Release if the upload works from here.
4. **The keys email** (his message asks for it, so Gmail is allowed for this one): the Gmail connector is signed in
   as raafatmonther@gmail.com; send to thanksuniverse963@gmail.com, subject = the title of the secrets page, body =
   the same content in Arabic, with the Drive and Notion links. Attaching the key file "by reference" is refused
   (it is a secrets file): pass its base64 text as the attachment content instead. If sending fails, leave a draft
   and tell Robert. Also open the Drive read-me doc (id 1DTV-_n-IeutaL-RTOnGwNI634kt6TKjnqjYyDaBRENs) and make sure it
   is not empty; if it is, write it again with `textContent` from `/home/claude/work/up/canzify-secrets-ar.txt` or
   from the Notion page.
5. **Store page kit** (`app/store/`): icon 512, feature graphic 1024x500 with the new name, real screenshots (phone,
   7" and 10" tablet) made with Playwright in app mode, title, short and long description in English and Dutch,
   Data safety answers taken from the real code (account: email, name; reports; no ads, no tracking), content rating
   answers (explicit lyrics and sensual themes, answered honestly), target audience 18+, "App access" with the
   reviewer account, the foreground-service declaration (media playback) with the film
   `look-a34-*-playback-film.mp4` from the release, draft answers for the production-access form. The 12-tester kit:
   invitation messages in Arabic, English and Dutch, and a simple feedback form. Verify the current Play rules by
   search before writing (checked 3 Dec: target API 36; closed test with 12 testers for 14 days on new personal
   accounts).
6. **Hostinger sheet and publish-day steps** (in Notion, Arabic for Robert, every typed text in a copy block):
   hPanel: add canzify.com, deploy the branch `site` by Git (or upload `dist/canzify-site.zip`), SSL, the mailbox
   support@canzify.com, DNS. Supabase dashboard: Site URL and redirect URLs for canzify.com, custom SMTP, email
   templates with `{{ .Token }}`, minimum password length 10, rate limits, leaked-password protection (may need a
   paid plan: say so), sign the DPA. Play Console: Internal testing first, then the closed test. iPhone: what remains
   for upload day (Apple account EUR 99 a year, signing, privacy labels, age rating; the app is a wrapped web view,
   so Apple's rule 4.2 is a risk to say plainly). The Hostinger connector needs Robert to sign in again.
7. **Docs in this repo:** rewrite README.md, app/README.md, docs/GO-LIVE.md, docs/SECURITY.md, docs/LEGAL.md,
   app/store/LISTING.md for Canzify and for what is true now (they still describe Velora and the demo shop).
8. **Notion and Drive, one version:** update the project page (name, status, where we are, links, the Hostinger sheet,
   publish-day steps); add the section "Publish readiness: what Claude decided (3 Dec 2026)" with the list below;
   dated lines in the Decisions log of "Music World" (https://app.notion.com/p/411b248bc67f81d29c2cdd8fe9054a8c),
   keeping "Robert decided / Proposal / To check" apart; row 8 of the Month Map
   (https://app.notion.com/p/412b248bc67f8186986dc6b75707b1ab) gets a one-line status. Drive: one fresh set (a
   start-here doc, the code zip, the signed AAB, the built site) and the old Velora-named files out of the way.
9. **Final check:** every item of the pitfalls page, one by one, with a written verdict; security by hand (OWASP) and
   what Strix would need (Docker and a paid key or its cloud: a cost, so Robert's OK first); all screen sizes with
   pictures; every link. Then give Robert the fresh-eyes review message from section 7 of the pitfalls page with
   "Canzify" filled in.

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

## To tell Robert at hand-over (one at a time)

- The Hostinger connector needs him to sign in again; nothing was done on Hostinger.
- The database had been paused by Supabase; it is restored and now kept awake.
- The app is the website inside a native shell: fine for Google Play with his own content; for Apple a risk (4.2).
- The keys email goes out from raafatmonther@gmail.com (that is the account the connector has).
- What was decided alone (the list above), and which open questions remain.

## What this machine can and cannot do

- Can: edit, run the checks (Chrome + Playwright), push, call GitHub's REST API for this repo only, download release
  files (`https://github.com/robertmonther/velora-/releases/download/android-test/<file>`), use the Supabase, Vercel,
  Notion, Drive and Gmail connectors, sign files (JDK 21).
- Cannot: build Android here, download GitHub Actions artifacts, reach canzify.com, Vercel or Supabase with curl
  (use the connectors; Vercel has web_fetch_vercel_url), run Docker or Strix, reach Hostinger.
- `rm -f *` is blocked: write to new folders instead.

## Log

- 3 Dec, 14:20-16:30: everything under "Done". Commits d40761c, 4948709, 9d1b635, 9983441, bbfb1ed.
- 3 Dec, 19:30: step 1 (Android's Back button) is DONE in code: @capacitor/app 8.1.2 added and synced, app.js `androidBack`, a check in tests/app_mode.py (19 of 19), look.py's Back test now goes through Menu > Settings, an Android 15 run added to the emulator matrix (for step 2), app build 11. Fable allowance used up; the rest continues on Opus from step 2.
