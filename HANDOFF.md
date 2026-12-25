# HANDOFF: publish readiness (Canzify, formerly "Velora")

This file is the memory of the publish-readiness work. A session that knows nothing reads this first and goes on from
"The finishing pass of 22 Dec 2026" (the next section): it says what is done and what is next. Do not redo what is
listed under "Done". Last written: 25 Dec 2026, at noon (Amsterdam). Stages 1 to 9 are done, the open questions are
answered ("Robert's word of 25 Dec 2026", second part), the admin console's database part is live, and **build 14** is the
file for the store ("Done (25 Dec 2026): build 14"; read that section first). What is left needs Robert or money.

## The finishing pass of 22 Dec 2026 (read this first)

Robert sent his publish-readiness message again on 22 Dec 2026, with one new rule in it: **"if the project has
content for adults, it stays on the website only, and the Android file is a clean version without it."** That rule
replaces his answer of 3 Dec (explicit songs in the Play version with an "E" mark). The session first inspected
everything without changing a file (400 of 400 checks passed, the built site equal to the branch `site`, 98 pictures
on nine screen sizes clean, the server healthy, no secret in the code or its history, build 12 signed and correct but
carrying all 25 songs, 15 of them for adults). It gave Robert the result and a plan in eight stages; he answered
"finish everything, do not stop until every detail is done" and, a little later, "everything: website and app".
The inspection, the findings and the plan are on the Notion page
https://app.notion.com/p/43eb248bc67f8108841ad0621a973528 (inside the project page).

**The eight stages** (save after each one: this file, a push, Notion):

1. **The clean app, in code: DONE (22 Dec).** See "Done (22 Dec 2026)" below.
2. **Build 13: DONE (22 Dec),** but for one thing only Robert can allow: the signed file is in Drive and was sent
   to him, and is on the branch `store-files` since 25 Dec (with his OK). See "Done (22 Dec 2026): stages 2 to 4".
3. **Store page: DONE (22 Dec).** New real pictures from the clean app (phone, 7 and 10 inch, an opened foldable,
   iPhone, iPad), English and Dutch texts without the "E" line, every Play Console answer from the new code, the
   closed-test kit with a day-by-day plan and a feedback sheet. The Arabic invitation and questions go on the
   publish-day page (stage 6): this repo holds English only.
4. **iPhone in code: DONE (22 Dec).** The simulator build passed on GitHub with the clean pages inside; the list of
   what is left for the upload day is in `app/README.md` ("iPhone: what is left").
5. **Protection: DONE (22 Dec),** but for Strix, which waits for Robert's OK on its cost and for a machine with
   Docker. See "Done (22 Dec 2026): stage 5".
6. **Website and Hostinger: DONE (22 Dec).** See "Done (22 Dec 2026): stage 6".
7. **One version everywhere: DONE (22 Dec),** but for what only Robert can allow or do: the work on `main`, the
   signed file on GitHub, deleting old material, and two zips too big for the Drive connector. See "Done (22 Dec
   2026): stage 7".
8. **Final check and hand-over: DONE (22 and 23 Dec).** On 22 Dec, on commit `b862f7c`: all eight picture sheets
   looked at (112 pictures, none flagged), 439 of 439 checks, gitleaks clean, build 13 equal to the code (no
   bundled file changed since `abadf95`), the secrets in their three places. On 23 Dec, with the admin console and
   the security fixes in: 490 of 490 checks in 13 suites, and 110 SQL checks on a local Postgres. Both reviews
   with the skills the pitfalls page names are DONE and taken in ("The stores review" and "The web and security
   review" below). The hand-over, 23 Dec: the Notion project page, the publish-day page and the inspection page
   are up to date; the screens report, the publish-day page's twin and a copy of the project page are in Drive
   ("Where things are"); the preview is deployed from commit `4bc79ac` (what came after it changes this file
   only) and its `/admin/` answers 200 with the two no-framing headers; the short report with the open questions
   and the fresh-eyes message went to Robert in the chat. Nothing of the plan is left for Claude; what is left
   needs Robert ("To tell Robert").
9. **The owner's admin console (Robert asked on 22 Dec, in the evening): DONE. Its database part is on the live
   project since 25 Dec, with his approval.** Not tried yet: his own sign-in. See "Stage 9" below.

**Rules of this session that a later session must know:**

- Robert gave his word on 25 Dec: the work is on `main` (plain fast-forward), and `store-files` holds build 14. The
  branch `site` is built from `main` by GitHub, never by hand. A later session follows its own branch rules.
- No pull request unless he asks. No force-push. Deleting anything on Drive or GitHub needs his OK.
- Nothing that costs money without his OK: the domain, the two developer accounts, Strix.

**Decided by Claude on 22 Dec (Robert can change any of them; all of them are on the Notion project page):**

- The clean app leaves out all 15 songs marked adult (7 of them also explicit), not only the explicit ones: 10
  songs stay (about 32 minutes). Reason: Google Play's policy of 9 Dec 2026 allows no sexual content or profanity and
  has no exception for music; "sensual" songs and their covers are a risk too. Robert was asked (all 15, or only the
  7 explicit) and answered "everything"; the safer reading was taken.
- The iPhone app is the same clean edition (Apple: no hidden or dormant features, an honest age rating).
- VOLUPTRA stays in the app (one song that is not for adults, a face-and-candle picture); LUCID LAVA has only songs
  for adults and is not in the app.
- The app has its own radio schedule (`config.js`: `app.radio`): same names by day, "Night Drive" instead of "After
  Dark" at night. The website's schedule is unchanged.
- When fewer than four categories have three songs (the app's small catalogue), categories with two songs join the
  home page's shelves and stations. The website is not affected.
- A lost connection is said in one quiet line above the player, on the website and in the app, and the song that was
  waiting starts again by itself.
- The terms and the privacy policy got one sentence about what the app carries; `termsVersion` is now 2026-12-22.
- The Suno provenance stamp inside five short films (`media/shorts/song-01` to `song-05`) is left in place: it is
  the AI provenance mark of the tool that made the music, and taking such marks off is the wrong direction (EU AI
  Act, article 50). It names the content on Suno, so the rule "no Suno song IDs in the public repo" is kept the
  other way round: Robert sets those five songs to private on Suno (a step on the publish-day page).
- The website's age question stays off (Robert's decision of 11 Nov), and the public test key stays (it is the
  debug key of the test app, public on purpose).
- No Google billing library in the app: nothing is sold there (`app.sales` false, checked by the build).
- Build 13 was started by hand from the session branch; that replaced the test files of the pre-release
  `android-test` (the workflow's own way). The older files there belonged to build 12.
- Store form, target audience: "18 and over" stays (the careful choice: no Families rules, nothing aimed at
  children), while the content rating is answered for what the app carries, which gives the lowest rating.
- Trader or not (EU law): not decided for Robert. `app/store/LISTING.md` gives him the facts; at launch nothing is
  sold and there are no ads.
- The Arabic texts for testers are kept on the Notion publish-day page and its Drive twin, not in this repo.
- Six song files (`media/audio/song-06` to `song-11`) carried the old name in their tags (album "Velora", and a
  copyright line naming a "Velora license"). The tags now say Canzify; the artist tag and the sound are untouched.
- The repo has a `LICENSE` file: all rights reserved, with the open-source parts under their own licences. The repo
  is public so the site can be built from it; that is not a grant to reuse the songs, lyrics, pictures or code.
- The server's `owner-setup` function stays deployed: its one-time code is used up (`private.owner_setup`: used,
  an owner exists), so it answers nothing useful. Removing it is not needed.
- The two Android 14 emulator lines that did not finish (see "stages 2 to 4") are judged to be the emulator, and
  `app/android-emulator/look.py` was left as it is.
- The Android 16 playback film from the emulator run was copied to Drive under a plain name: Google's form for the
  playback service asks for a film, and Robert should not have to look for it on GitHub.
- The preview was deployed from the session branch, not from `main`: it is a test address closed to search engines,
  and `main` may not be touched without Robert's word.
- The publish-day page was written again as one sheet that stands by itself, instead of patching the sheet of 10
  Dec: half of that one described build 12 and the old store answers.
- The Drive folder and the repo keep the name "Velora": renaming them breaks links, and no visitor sees them.
- Two old Drive documents were renamed "old" (the connector cannot change a document's text, and nothing is
  deleted without Robert's word).
- The Suno song records stay on the Notion project page only: the Drive copy of that page leaves them out.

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
- **His answers** (Notion "Canzify: song app and website (formerly Velora)", https://app.notion.com/p/413b248bc67f81ee9477c8d463737ffb ,
  section "Publish readiness: Robert's answers (3 Dec 2026)"): name **Canzify**, domain **canzify.com**, package
  **com.canzify.app**, support **support@canzify.com**, ordinary Hostinger web hosting, Google Play on his personal
  account first, free at launch, payments built and switched off. By voice on 3 Dec: explicit songs stay in the Play
  version with the "E" mark and the switch in Settings. **Replaced on 22 Dec 2026** by the rule in his message: content
  for adults stays on the website only, and the app is a clean version without it. The content rating is answered
  honestly, for what the app carries.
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
| Code | github.com/robertmonther/velora- (the repo keeps its old name). `main` holds everything since 25 Dec; the branch of the sessions, `claude/laughing-meitner-bisunz`, stands at the same commit. Clone in the session of 22 to 25 Dec: `/home/user/velora-` |
| Built app files | GitHub pre-release `android-test`: test APK, unsigned store bundle `canzify-<v>-build<n>-unsigned.aab`, `canzify-store-check.apk`, `store-bundle-facts.txt`, emulator pictures and notes `look-<run>-*`, `iphone-build-check.txt` |
| Built website | branch `site` (made by `.github/workflows/site.yml` on every push to main) |
| Preview link | https://canzify-preview-robertmonther.vercel.app (Vercel project `canzify-preview`, id prj_yLFEWIfjw9YbXaqKwfYzvagdSJ6e, team team_mzzdlIF4yhLwPBP1dA2UGaeu; build: `python3 scripts/build_site.py --preview --out dist/site`, output `dist/site`). Git pushes do NOT deploy it by themselves: after a push, call the Vercel connector's create_deployment (gitSource github robertmonther/velora-, `main` as ref with the commit as sha, target production). On 25 Dec it shows `main` at `996907e` (build 14's pages). |
| Project page | Notion "Canzify: song app and website (formerly Velora)" (link above; renamed on 22 Dec). The inspection of 22 Dec, the plan and what happened to each finding: its sub-page, https://app.notion.com/p/43eb248bc67f8108841ad0621a973528 |
| Secrets | Notion page "Canzify · [Arabic: keys and secrets] · [do not delete]" inside the project page: https://app.notion.com/p/42bb248bc67f81d79a68f00da7e81d26 ; Drive folder of the same title, id 14TI6Hpeq-NSww5sgKza-lb03I5xIyBWf, inside the project folder "Velora" (id 1AIikZCO1OX5y8YV2HC1ZV5MoqSD2-99Y) |
| Server | Supabase project "velora" (jbnburfenipnpruhqyst, Frankfurt, free plan) |
| Pictures from the Safari-engine check | GitHub pre-release `site-look` (summary.txt and three sheets), made by `.github/workflows/safari-look.yml` |
| Publish-day steps for Robert | Notion page "Canzify · [Arabic: publish-day steps]" inside the project page (Arabic; written again on 22 Dec: before the day, part 1 the website, part 2 Google Play, part 3 the iPhone): https://app.notion.com/p/430b248bc67f8142825bf970cd863b4e ; its twin is a Google Doc of the same title in the Drive folder "Velora" |
| Signed store bundle, build 14 | Drive folder "Velora": `canzify-1.0.0-build14.aab` (id 13hdfuf_isiDmGEGmutJi-enA4QD7ss8m) and the branch `store-files`. 4,222,213 bytes, sha256 `509f12ed9c0efe245ed97b119cba90f8f2ce60fa1827580231f12410fae9eb26`, made from commit `a8dd35b`; what came after that commit changes only documents and store pictures, no file of the app |
| Drive folder "Velora", what is current | the signed bundle; `canzify-playback-film-build14.mp4` (id 1uMd_c_7Fu8uoWqBvKWTgVmcy5rosvr8s); the twin of the publish-day page (Google Doc of the same title, made again on 25 Dec after build 14, id 1wRebmyTOx8ItM6zsW2WnODCmN2aP-dlKqob2uql-rvA); the report with the pictures of every screen size (PDF, id 1qKitWB2NR4jW75kPbon6xGkdKnJi2nPb); the testers' answer sheet (id 1dZkHiTK19Qtjk8DzYRWqih5qBTIceh51Si7wWxpRGEk); the copy of the Notion project page (Google Doc of the same title, made on 25 Dec after build 14, id 12SEoHjjMeV6LSnb0IO_jXdg0tW-Bexhl7gW_m7hL6TM; it leaves the song records out on purpose); the sub-folder for big files (`1mosPkd20O5Fj2nFJgvs4iDeeO0w3z0CQ`): `canzify-pictures-google-play.zip` (id 179hFsFhCH0ScCQfPlMmrRL3HL41Iyg39), `canzify-pictures-apple.zip` (id 1GLT8l_bpFufOGJBHLGjrAqtD4airpdXv) and the page with the one-click download of the site; the secrets folder |
| Drive folder "Velora", what is old (moved on 25 Dec to the old-copies folder in Drive's Archive; look again on 25 Jan 2027) | the twins of 10 Dec and 22 Dec, both renamed "old, do not use" (ids 1-IpuLNcFeYllpE5Bzo0fa7FcjeN-vHhAdMtV-45Yr70 and 1-E8g6gjvt98iTnH0EW9rdvT1mQnfWUGKbzHunly_D44); the start-here document of 15 Nov, renamed "old" (id 1qcygz_0_b7xIS4qxhj2NhqNJP8Xj7tRVz8QfxmfvPFw); folder `velora-full-2026-11-15`; `velora-screens-2026-11-15.jpg`; `velora-code-2026-11-15.zip`. Later the same day: build 13 with its film, its picture zips and the copies of the two Notion pages that named it |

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

- **The keys email is sent** (from Robert's second Gmail account to his main one; the addresses are not written here because this repo is public, subject = the title of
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

## Done (10 Dec 2026): the website's last fixes (the hard part, on Fable Max)

Robert's rule of 10 Dec: the hard work is done on Fable Max; the writing-up (Notion, Drive, README) is left for the end
and done on a lighter model. Commit ee36a0f.

- **Safari, small iPhones:** the browse page was 22px wider than a 375px screen (7px at 390px), in Safari's engine
  only. Cause: Safari makes a one-column grid as wide as its longest row (a `button` row with a long song title);
  Chrome does not. Fix: such lists take the width of their box (`grid-template-columns:minmax(0,1fr)` on `.rows`,
  `.schedule`, `.opts`, `.field`, `.legallist`, `.footer`, and the studio's lists).
- **Open-source notices** (pitfalls page, 4d point 27): `vendor/THIRD-PARTY-NOTICES.txt` carries the notices and licence
  texts of what the site ships from other people: the Supabase client 2.119.0 (MIT; with iceberg-js, @supabase/phoenix
  and tslib inside it), lamejs 1.2.1 (LGPL-3.0, with the GPL-3.0 text it builds on) and the fonts Inter and Playfair
  Display (OFL-1.1). Both library files are byte-for-byte the npm originals. "Who we are" names them and links to the
  texts (the file on the plain pages; the page `#/notices` in the app, so a tap never leaves the app's screen).
  The app's own libraries (Capacitor MIT, the two Capgo plug-ins MPL-2.0, AndroidX Apache-2.0) are NOT in that file
  yet: add them in the app part.
- **The Safari-engine look** (`tests/safari_look.py`, GitHub's Mac machines) now also checks the full player and nine
  more pages on each of the seven screen sizes: 43 checks. Result for ee36a0f, read once: 43 of 43 passed in Safari's
  engine (run 48453389408; pictures on the release `site-look`); a dry run with Chrome passes 43 of 43 too.
- **Links:** 34 built pages point to 98 different addresses of the site: none is dead; the sitemap's 33 addresses exist.
- **Keyboard alone:** "Skip to content" comes first, every stop shows a ring, Enter on a song plays it and opens the
  player with the focus inside, Tab stays inside, Escape closes it and gives the focus back to the song.
- The branch `site` was rebuilt from ee36a0f (e65d9c2) and holds the notices file; the preview
  (https://canzify-preview-robertmonther.vercel.app) is READY from ee36a0f (dpl_8TsRySn3bPvEccWMNHxJb1covbn9).
- Legal pages dated 10 December 2026 (`termsVersion` unchanged: only "Who we are" gained a part). Files tagged
  `?v=20261210a`.
- All suites pass at ee36a0f: run 70, launch 36, site_build 25, hosting 18, accounts 19, app_mode 19, upload 50
  (voice and payments were not touched).

## Done (22 Dec 2026): stage 1 of the finishing pass, the clean app in code

- **The clean edition, two locks.** (1) `app/build-www.mjs` writes the app's own catalogue, settings, microphone
  words and upload lists without anything for adults: every song marked `adult` or `explicit`, or whose genre, mood
  or a tag is a category marked `adult`; the adult categories; artists left without a song; the mood words; the
  website's radio (the app carries its own, `config.js` `app.radio`). It reads the finished folder back and stops if
  a removed song's number, name, lyric line or media address is still in any file. (2) `app.js`, `CLEAN` (= inside
  the app): the pages drop such songs themselves, also the ones the server sends later, show no "Explicit songs"
  switch and never ask an age. Today: 10 songs inside, 15 left out, the category "Sensual" and one voice mood out.
- **Checks:** `tests/app_clean.py` (36 checks: the built folder, the built app in a phone-size browser, the second
  lock alone, and that the website still has everything). `app/ci/bundle_facts.py` now also reads the finished store
  bundle and stops the build if a song for adults is inside, or if the open-source notices of the app's parts are
  missing. `tests/run.py` has a check for the lost-connection line; `tests/app_mode.py` two iPhone checks.
- **Rules pages:** inside the app they say "The phone app has no songs with explicit lyrics and no songs made for
  adults."; on the website they say how explicit songs are marked there, and the same sentence about the app.
  `legal.js` date 22 December 2026; `config.js` `termsVersion` 2026-12-22.
- **Open-source notices of the app's own parts** (Capacitor MIT, the two Capgo plug-ins MPL-2.0, AndroidX and
  Apache Cordova Apache-2.0): the build adds them, with versions and licence texts from the installed packages, to
  the app's page "Open-source software and fonts"; Settings > About names them and links to that page.
- **A lost connection:** one line above the player (`#offline`), no skipping from song to song, the waiting song
  starts again when the connection is back. Website and app.
- **iPhone:** `build-www.mjs` writes `app/VERSION` and `app/BUILD` into the Xcode project (it stood at build 1);
  `Info.plist` asks for `arm64` instead of the old `armv7`.
- **Small catalogue:** categories with two songs join the home shelves when fewer than four have three.
- `app/BUILD` was 13 and the page files carried `?v=20261222a` (since 25 Dec: 14 and `20261225c`; that stamp stands
  twice for each script now, in the preload line of the head and in the script tag, and a check compares the two).
- No personal email address is in this file any more (two lines named Robert's Gmail accounts; they are still in
  the history of the commits 46c5f9d and cc4039a: taking them out of history would need a forced rewrite of `main`,
  which is Robert's call).

## Done (22 Dec 2026): stages 2 to 4 (build 13, the store kit, iPhone)

- **Build 13 on GitHub:** run 18 of "App builds" (id 51069275711), started by hand on the session branch at commit
  `abadf95`. The Android job passed and its facts are right: `com.canzify.app`, 1.0.0, build 13, API 24 and newer,
  made for API 36, four permissions, no native library, **10 songs inside, none for adults, no adult category, radio
  slot or voice mood**, the open-source notices complete. The run replaced the files of the pre-release
  `android-test` (that is how the workflow is made): the unsigned bundle, the test app, the store-check app, the
  facts, and each emulator's notes, pictures and film.
- **Emulators (the same run):** Android 14 with the newer drawing mode 12 of 12; Android 15 12 of 12; Android 16
  phone 12 of 12, with the Play image 12 of 12, the test app 12 of 12, the tablet 13 of 13. Two lines on Android 14
  with the old drawing mode are the emulator, not the app, exactly as on 10 Dec: on `a34-store` the Back check
  failed because the tap that opens Settings missed (11 of 12; the same check passed on `a34-swangle`, the same
  Android 14 image and the same file), and on `a34-test` the emulator's own process ended while the app opened (the
  update over build 12 was checked first and is fine; nothing in the phone's log; the same test app passed on
  Android 16).
- **The signed bundle:** `canzify-1.0.0-build13.aab`, 4,216,175 bytes, SHA-256
  `cb03d055e207365dad2eedb22d816722a4238039c456c5e72f90161d621b3a0f`. Signed here with `scripts/sign-aab.sh` and the
  upload key from the Drive secrets folder ("jar verified", certificate SHA-256 `1D:CC:65:55...`); signing added only
  the three signature files. Read again after signing: the ten songs, no song for adults, the app's own radio, no
  shop. The key was deleted from this machine afterwards (one copy of it, which the Drive connector had saved in the
  session's own folder, was missed then; it was found and deleted on 25 Dec). The password never went into a file of
  the project.
- **Where the signed bundle is:** in the Drive folder "Velora" (file id `1gVtdqXzxrmdaPjswlUajCQq5d6Lx0C35`) and sent
  to Robert in the chat. **Not on GitHub:** creating a release answered "not permitted for this session type" (a
  deliberate limit, not worked around). Since 25 Dec it is also on the branch `store-files`, with the new pictures,
  facts and film, in place of build 12 (Robert's OK). Build 12 carries all 25 songs: never upload it to a store. Later
  on 25 Dec build 14 took its place everywhere, and this file went to the old copies.
- **iPhone:** the same run built the Xcode project for the simulator with Xcode 26.6; the build's note says "the
  privacy manifest is inside the app", "10 songs inside, none for adults", `com.canzify.app`, "Canzify", 1.0.0,
  build 13, iPhone and iPad. What is left for the upload day: `app/README.md`, "iPhone: what is left".
- **Store kit (commit `4f2cdb0`):** `app/store/pictures/` made again from the app's own built pages by
  `app/store/make_pictures.py` (six sizes, six pictures each, the icon and the feature graphic; every sheet looked
  at: only the ten songs are in them); `app/store/LISTING.md` rewritten (texts, content rating answered for what the
  app carries, 18 and over as the audience, Data safety from the code, the trader statement as facts for Robert's
  decision, the forms that must be filled in even when the answer is "none", the film for the foreground-service
  form); `app/store/TESTERS.md` (the 14 days day by day, six questions, the answer sheet). The sheet for the
  testers' answers is a Google Sheet in the Drive folder "Velora" (id `1dZkHiTK19Qtjk8DzYRWqih5qBTIceh51Si7wWxpRGEk`).
- **To do the signing again** (a later build): download the unsigned bundle from the pre-release, take
  `canzify-upload.p12` from the Drive secrets folder and the password from the Notion secrets page, run
  `scripts/sign-aab.sh`, then delete the key and the password from the machine. Never type the password into a file
  of this repo or into a command that is saved.

## Done (22 Dec 2026): stage 5 (protection)

- **Personal data:** no personal email address, phone number or street address in any tracked text file (searched
  on 22 Dec). The two Gmail addresses remain only in the history of two old commits (a question for Robert).
- **Suno:** no Suno link or song ID in any text file. The five short films keep their provenance stamp (decision
  above). The song files' tags say only that the music was made with Suno.
- **The old name:** "Velora" is left only in names the visitor never sees (the repo, `window.VELORA_CONFIG`,
  storage keys). Pictures and films were scanned: none carries it. Six song files had it in their tags: fixed (same
  tag frames as before, the sound byte for byte the same, file sizes unchanged).
- **Rights:** `LICENSE` at the root and a "Rights" paragraph in `README.md`. `vendor/THIRD-PARTY-NOTICES.txt`
  lists every open-source part the site and the app carry.
- **The server, looked at again through the connector:** the security adviser shows what it showed on 10 Dec, all
  known and written down in `docs/SECURITY.md` (private tables locked by row-level security with no policy, on
  purpose; functions that are meant to be public; leaked-password protection is a paid feature). The owner set-up
  door is shut.
- **Secrets scan:** gitleaks over every commit of the branch: only the publishable key, which is public by design.
- **All checks again after these changes:** 439 of 439 in the twelve suites (accounts 19, app 21, clean edition 36,
  launch 36, payments 27, payment server 32, the main run 71, Safari-engine dry run 43, site build 25, upload 50,
  voice 31, voice understanding 48).
- **Not done here: Strix.** It needs Docker and a paid AI key (cap USD 10). It is a step on the publish-day page.

## Done (22 Dec 2026): stage 6 (the website, the preview, the publish-day sheet)

- **Built again** with `scripts/build_site.py --media --zip`: 129 files, 136 MB, the zip 134 MB; 25 song pages,
  7 help and rules pages, `sitemap.xml` with 33 addresses, `robots.txt`, `404.html`.
- **Every link:** 2,136 addresses in the 34 built pages lead somewhere inside the folder (none broken); the 33
  sitemap addresses exist; the 48 inside addresses named in the scripts exist. The pages link to no outside site
  (the footer's channel links are empty, so they are not shown).
- **The preview** https://canzify-preview-robertmonther.vercel.app was deployed again from the session branch at
  commit `9d6bf78` (Vercel deployment `dpl_5RnQmy4BkedxxfeaF9kfKEy2mXxz`, READY). Read back: `robots.txt` keeps
  search engines out, `config.js` carries `termsVersion: "2026-12-22"` and the app's own radio.
- **`docs/GO-LIVE.md`** brought up to date: a "Before the day" part (the work on `main`, the name search, five
  songs private on Suno, Strix), the prices of 22 Dec, the mailbox as a one-year trial, the new check.
- **The publish-day sheet** (Notion page "Canzify · [Arabic: publish-day steps]") was written again as one version:
  what to have ready and what it costs; before the day; part 1 the website (steps 1 to 8); part 2 Google Play (steps
  9 to 15, with build 13, the trader facts, the content-rating answers for the ten songs, the forms that must be
  filled in, the 14 days day by day, the invitation and the six questions in Arabic, English and Dutch, drafts for
  the production request); part 3 the iPhone; a short list of what Robert does by hand. 79 copy blocks. The English
  and Dutch texts on it were compared with `app/store/LISTING.md` and `app/store/TESTERS.md`: the same.
- **Drive:** the sheet's twin is a new Google Doc in the folder "Velora" (id
  `1-E8g6gjvt98iTnH0EW9rdvT1mQnfWUGKbzHunly_D44`; replaced on 23 Dec, see "Where things are"). The twin of 10 Dec (id
  `1-IpuLNcFeYllpE5Bzo0fa7FcjeN-vHhAdMtV-45Yr70`) could not be changed in place (the connector changes names, not
  text), so it was renamed "old, do not use" with a note that it names build 12; deleting it waits for Robert.
  The playback film for the foreground-service form was there too (`canzify-playback-film-build13.mp4`, id
  `1Mrgiv2_8sseZ_I6oZtvhTOC8AIfUUt9Y`; in the old copies since build 14). **Not in Drive:** the zip of the store pictures (10 MB) and the zip of the
  built site (134 MB): the connector takes about 7.5 MB a call and said not to try another way. Robert was told.

## Done (22 Dec 2026): stage 7 (one version everywhere)

- **GitHub:** the branch `claude/laughing-meitner-bisunz` holds everything: the code, `README.md`, this file, the
  store kit, the docs. Both changed on 25 Dec with Robert's OK: the work is on `main`, and the signed bundle is on
  the branch `store-files` (one version only: build 14 now).
- **Notion, the project page** was renamed "Canzify: song app and website (formerly Velora)" and brought up to
  date: a short note in Arabic at the top for Robert, "Where we are (22 Dec 2026)", what Canzify is today, the
  links, "The app against the pitfalls page (22 Dec 2026)", the decisions of 22 Dec, the day log. Its sub-pages: the
  inspection page (renamed; it now says what happened to each finding), the secrets page, the publish-day page.
- **Drive, the folder "Velora":** what is current and what is old is in the table "Where things are". Two old
  documents could not be rewritten in place (the connector changes names, not text), so they were renamed and now
  say in their name and description that they are old. Nothing was deleted.
- **The copy of the project page for Drive** was made at the very end of stage 8 (23 Dec, id in "Where things
  are"). A Drive document cannot be changed after it is made: when the Notion page changes again, make a new copy
  under the same title and rename the old one "old", as was done for the publish-day page. How:
  the Notion page is fetched, turned into HTML without the song records, and created in Drive as a Google Doc.
- **The secrets, their three places, checked on 22 Dec without reading a value:** the Drive secrets folder holds
  the read-me document and `canzify-upload.p12`; the Notion secrets page is a sub-page of the project page; the
  email of 8 Dec is in Robert's main mailbox. No secret is in the code or its history (gitleaks).
- **The store pictures as one zip** (44 files, 10 MB) went to Robert in the chat: Drive did not take it. The same
  pictures are in `app/store/pictures`.

## Stage 9 (22 and 23 Dec 2026): the owner's admin console

Robert, 22 Dec, evening (his words, in English): "do not forget to build the whole foundation, website and app, so
that I can be the admin and do everything, and have tools that make it easy. Go on."

- **What it is:** one page of the website, `/admin/` (the folder `admin/`: `index.html`, `admin.js`, `admin.css`,
  `manifest.json`). It opens only for the owner account; everybody else sees a sign-in form, or "This page is for
  the owner". Five sections: Today (numbers, what needs the owner, a health check of the server, the song list, a
  cover and the four pages the stores ask for), Reports (read, take the song off everywhere, close with a note,
  open again), Songs (all songs, which ones the app carries, take off and put back), People (find, make creator,
  save a person's data, delete an account, the news list, all accounts as a sheet), Tools (shortcuts, the shop's
  state, the log of what was changed from here).
- **It is not in the store app.** `app/build-www.mjs` does not bundle the folder, so the app's file does not change with it.
  Reason: a back room for one person inside a store app is a hidden feature for the reviewers, and every change to
  it would need a new build. On a phone the page is added to the home screen and opens like an app.
- **The server part** is in `supabase/schema.sql` (section "The owner's admin console"): ten functions `admin_...`,
  the helpers `private.need_owner`, `private.admin_note`, `private.no_address` and `private.off_by_owner`, the log
  `private.admin_log`,
  and a log line in `close_report` and `set_bundled_hidden`. Each function checks on the server that the caller is
  the owner. The ones that show or change other people's accounts also want the password typed in the last 30
  minutes; a sign-in token that does not say when the password was typed is refused.
- **Who took a song off puts it back (23 Dec, after the security review).** An uploaded song that the owner took
  off stays off: `set_song_listed` (the uploader's own switch) refuses it. A song its uploader took off shows as
  "Taken off by its uploader" in the console and has no "Put back" there.
- **On the live project since 25 Dec 2026, 06:44 UTC.** Robert approved Supabase's question; applied as the migration
  `admin_console`. Checked right after, on the live database: 18 fingerprints equal; a visitor and a signed-in
  account that is not the owner are refused; the helpers and the log are closed to both; 25 bundled songs, 0 hidden,
  2 accounts, as before; the security advisor shows nothing unexpected (the ten functions are callable by signed-in
  accounts on purpose, each checks for the owner). The waiting file was deleted from `supabase/pending` (it is in the
  history, and its content is in `supabase/schema.sql`). **Not tried yet:** Robert's own sign-in on `/admin/`.
- **Checked:** `tests/admin.py` (48 checks: visitor, listener, owner, every section, the password asked again,
  320 and 390 pixel screens, a wide screen, the keyboard, a server without the database part, the page found with
  or without the last slash, who puts a song back, no address in the log); two more checks in
  `tests/site_build.py`; `tests/fake_backend.py` answers the admin functions the way the database does. On a local
  Postgres 16: the new schema loads from nothing, 110 SQL checks pass (who is refused, the password rule, who puts
  a song back, the log without any email address), and the old schema plus the change gives exactly the new
  schema (dump compared, no difference; 18 fingerprints equal). An accessibility scan (axe-core, 14 views, phone and wide): no finding. The pictures of every
  section were looked at; the phone layout was corrected after the first look.
- **Decided by Claude (Robert can change any of them):** the console is a website page, not part of the app; the
  30-minute password rule for other people's data; the reason for taking a song off stays in the private log and
  never goes into a song's public record; an account with songs on record cannot be deleted (its songs are taken
  off the list and the account set back to listener); the console has no switch for the shop (opening it is the
  steps in `docs/PAYMENTS.md`) and none for a site notice, the footer links or uploads (those live in files of the
  app bundle, so they are a new app version, not a button); `hosting/.htaccess` was not changed (the page keeps
  search engines out by itself).
- **Written on 23 Dec:** `docs/ADMIN.md` (how to open it, the five sections, what it does not do on purpose, the
  one-time database step, how it is protected and checked), the lines in `README.md` and `docs/GO-LIVE.md`.
- **Also done on 23 Dec:** the page opens with or without the last slash in its address (commit `40abf00`: the
  preview host serves `/admin` without a redirect, so the console names its own files through `../admin/`); the
  security lines in `docs/SECURITY.md` ("Third look"); the Notion project page, the publish-day page (steps A2,
  7.8 and 7.9) and the inspection page; the preview deployed again with `/admin/` in it.
- **A fact for the owner:** the live server has one owner account (made 11 Nov, confirmed) and one listener (the
  stores' reviewer account, confirmed). The console opens with that owner account.

## The stores review (23 Dec 2026)

A second pair of eyes read the app and the store kit with four of the skills the pitfalls page names
(app-launch-kit, android-design-guidelines, apple-hig, onboarding-and-paywall-design). **Result: 18 findings, none
of them needs a new build for Google Play.** Build 13 stays. (It still never ran on a real phone: Google's
pre-launch report in the internal test is that proof.) Each finding was checked in the code before anything was
changed.

- **Corrected in the store kit (no file of the app's bundle was touched):** `app/store/LISTING.md` (the collections
  the app really shows; sharing is a title and a link on Android, not a card; the real path to the account page and
  to deleting the account; lyrics that mention violence in words; the Data safety lines about reports; when the
  playback service ends), `app/store/TESTERS.md` (a "Before, once" row: the website, the mailbox and the sign-up
  emails must work before testers can make accounts), `app/README.md` (the store bundle is build 13 in Drive, and
  build 12, with all 25 songs, must never be uploaded; the iPhone privacy answers; more fields and tests
  for the iPhone upload day; a list for the next Android build), `app/ios/App/App/PrivacyInfo.xcprivacy` (a report
  counts as linked to the person; the email address is also used for news, with a yes).
- **Corrected on the server side (live since 25 Dec):** deleting an account now also clears the email
  address typed into that person's reports (`supabase/schema.sql`: `delete_my_account` and `admin_delete_account`;
  the stand-in server and one check each in `tests/accounts.py` and `tests/admin.py`).
- **Open, Robert decides (question 10 in the list below):** five of the app's ten songs follow the shape of a
  well-known song, "The Hanging Tree": Count to Three, If We Burn, The Skeleton Key, Lose Our Fear (named in
  `docs/LEGAL.md`, question 3) and Those Billions (same verse shape). The store text says "original songs" and the
  screenshots show The Skeleton Key. Keep them and get the lawyer's answer for store publishing too, or take them
  off from the admin console until then (five songs stay; pictures made again). Nothing was hidden: it is his call.
- **For later builds (written in `app/README.md`):** names of the other platform inside the iPhone app (Apple's
  rule 2.3.10), small touch targets, the sound switched on at launch on the iPhone, predictive back, App Links, a
  themed icon, a reason line before the microphone question, a reason to make an account.

## The web and security review (23 Dec 2026)

A second reviewer that had not written the admin console read it with the skills `owasp-security`,
`website-seo-performance` and `penetration-testing-with-strix` (a plan only: Strix needs Docker and a paid key).
It loaded the schema into a private Postgres, called every function as a visitor, a listener, a creator and the
owner, walked the built console in headless Chrome with hostile text, and ran Lighthouse. Nothing touched the live
project. Each finding was checked in the code before anything was changed. The full account is in
`docs/SECURITY.md` ("Third look, 23 December 2026").

- **Fixed, before anything reached the live project:** (1) an uploader could put back a song the owner had taken
  off, with the own switch in "My songs": now who took a song off puts it back, and the owner's take-off stays;
  (2) a reason typed by the owner, or a song's title, could carry an email address into the log: the log writer now
  blanks every word that looks like an address, working on the texts and not on the written JSON (a first version
  did the second; a title with a line break and an address would then have blocked the owner's take-off); (3) the 30-minute password rule judged a token without its list of
  steps by the start of its session: such a token is now refused; (4) the delete dialog says that a draft's files
  stay in the storage; (5) the page's files are found with or without the last slash.
- **Left as it is, on purpose (the table in `docs/SECURITY.md`):** a report shows the email address its sender typed,
  also when the owner's password is older than 30 minutes (changing that needs `studio.js`, a file of the app's
  bundle); an owner sign-in left open can still do the daily work (songs, reports), never other people's accounts;
  the sign-in shares the browser storage of the site's address; a song its uploader took off cannot be held off by
  the owner; "Download their data" leaves out ownership records, payment references, files and log lines;
  `report_song` trusts a header the caller can set for its hourly limit.
- **For the next app build (`app/README.md`):** the home page's first cover shows late on a slow phone connection
  (Lighthouse, phone: Performance 78, the other three 100; measured on a server without compression); the home
  description is 167 characters: **both done in build 14 (25 Dec).** Still open: the reports list should show a
  sender's address only after the password is typed again (it changes the live database: Robert's own yes).
- **Not tested by anyone:** the live Supabase project with real tokens, the real host's headers, Strix. The two
  checks for the day the site is live are in `docs/GO-LIVE.md` (step 7) and on the publish-day page (step 7.9).
- **Strix, the cost said plainly:** the tool's own examples cap a code-only run at 10 USD and the code plus the
  live site at 20 to 30 USD. The older notes said "a cap of 10 USD" for everything; the publish-day page and
  `docs/SECURITY.md` now say both numbers. Nothing was spent.

## Done (25 Dec 2026): build 14, the "next build" lists taken in

Robert went to sleep with the words "go on, do not stop until the work is done". What was left without him and without
money were the lists for "the next build" that the two reviews of 23 Dec had left. They are in build 14 now
(commits `a29bf3e`, `69fa601`, `891c10e`, `8661005`, `52dba5f`, `996907e`, `a8dd35b`), and build 14 is the file for the
store.

- **Faster first screen (website and app).** Lighthouse's calculated number moves with the moment of measuring (the old
  site gave 97, 94 to 98 and 91 on different days), so the old and the new page were measured side by side on a phone
  line that is really slowed (`--throttling-method=devtools`): Performance 70 before and 88 now, the first cover after
  7.3 seconds before and 3.5 now. Two causes: covers were set by script (now real pictures, the first ones with a high
  priority), and the content rule in the page's head switches off Chrome's look-ahead, so each script was asked for
  only after the one before it (now four "preload" lines in the head). The voice files load last.
  **The stamp `?v=20261225c` stands in nine places of `index.html`** (one style sheet, four preload lines, four script
  tags): change all of them together; `tests/site_build.py` compares preload and script addresses.
- **Room for fingers:** everything to tap is 48 by 48 px or more; `tests/app_mode.py` measures it on the app's pages.
- **A reason before the microphone:** the voice sheet says in one line what it is for; the phone's own question comes
  after a tap on the mic there (`docs/VOICE.md`, "The first time").
- **Song links open in the Android app** (`/song/<number>/` only): the app side is in the manifest, the website side is
  `hosting/.well-known/assetlinks.json` with our upload certificate. **On the publish day Google's own fingerprint must be
  added** (`docs/GO-LIVE.md`, step 8; publish-day page, step 13.5). A song that is not in the clean app says "Not in the
  app" and offers the website.
- **An icon for themed home screens** (one colour, drawn inside the safe middle).
- **A fault that never left the workshop:** the first try of build 14 (`52dba5f`) left Back on the home page to the
  phone, for the gesture's preview. The new emulator check "Back on the home page" showed what that does on Android 14,
  15 and 16: an app opened by a link is closed, and the music stops. `996907e` takes Back into the app's own hands
  again, everywhere. That first file was never signed, uploaded or given to anyone, so the number stayed 14.
- **Closing the app** (swiped away from the recent apps) ends the music, the playback service and its notification
  (`MainActivity.java`, `onDestroy`); the emulators try that too, on every build. The first run of that check failed on
  one phone of eight, and the reason was real, not the emulator: at the first song the page said "playing" twice within a
  hundredth of a second, the plugin started its service twice, and Android then never tells the service that nobody
  needs it any more. `a8dd35b` tells it each change once and nothing in its first three seconds (`droidState` in
  `app.js`, `app/README.md`). Builds 12 and 13 have this fault; it is one more reason to use 14 only.
- **iPhone, in code:** no other phone's or store's name on any page (each phone gets its own list of open-source parts:
  `node build-www.mjs --ios`, `npm run sync:ios`; the build checks the finished app), a dark launch screen, and opening the
  app no longer stops music from another app. Not tried on a real iPhone.
- **Checks on this code:** 530 of 530 in fourteen suites: run 71, launch 36, site_build 30, hosting 19, accounts 20,
  admin 48, app_mode 32, app_clean 37, voice 37 and 48, upload 50, payments 27 and 32, the dry run of the Safari-engine
  look 43; and the 24 pictures of the upload, looked at.
- **GitHub's build:** run 51756280681 at `a8dd35b`: the Android job, the iPhone build for the
  simulator (Xcode 26.6) and all eight emulators passed: seven phones on Android 14, 15 and 16 with 17 checks each and
  a tablet on Android 16 with 18, 137 of 137, none left out. The test app of build 14 installed over the one of build
  13 on Android 14 and 16 (seen in the run of the first try).
- **The signed bundle:** `canzify-1.0.0-build14.aab`, 4,222,213 bytes, SHA-256
  `509f12ed9c0efe245ed97b119cba90f8f2ce60fa1827580231f12410fae9eb26`, signed here with the upload key (certificate
  `1D:CC:65:55...`), read back after signing (511 entries, all equal to GitHub's file; only the signature was added).
  The key's files were deleted from this machine afterwards; the password went only through the
  environment of the signing script, never into a file of the project.
  The bundle is in the Drive folder "Velora" and on the branch `store-files`; build 13 went to the old copies.
- **Store pictures** made again (`app/store/make_pictures.py`): the look changed a little (more room). All six sizes
  looked at.
- **Left for later, with the reason** (`app/README.md`, "For a later build"): the reports' sender address behind the
  password (changes the live database, so it needs Robert's own yes on Supabase's question), a reason to make an account
  (a product question for after the launch), smaller covers for small places, iPhone song links (they need Apple's team
  ID), the test list for a real iPhone.

## What was left on 10 Dec (kept for the record; the list above replaces it)

### Part 1: the website (Robert's first priority): only the writing-up is left (a lighter model is enough)

The code is finished. Do not change site files in this part. One thing each, in this order:

1. **Notion, the project page** (https://app.notion.com/p/413b248bc67f81ee9477c8d463737ffb, English only): insert a
   section `## Where we are (10 Dec 2026)` before the line that starts `<b>Status on 15 November 2026, evening`. In it:
   the name; Robert's order of 8 Dec (website first, app last, only when he says so); the website is finished in code,
   with the test address, the publish-day page, what was checked (from "Done (8 Dec)" and "Done (10 Dec)"), the costs
   of the publish day; the app's state (build 11 signed, a build 12 is needed first); where the keys are (three places,
   no values); "to continue: HANDOFF.md". Under it a section `## The website against the pitfalls page (10 Dec 2026)`:
   copy the section of that name from this file. And a short list "Decided by Claude (Robert can change any of them)":
   the two lists "Decided by Claude" below.
2. **Notion, the publish-day page** (https://app.notion.com/p/430b248bc67f8142825bf970cd863b4e, Arabic, every typed
   text in a code block): fetch it; at the start of part 1 add "before you publish": (a) the fresh-eyes review, with
   the message of section 7 of the pitfalls page copied word for word and "Canzify" in the place of the project's
   name, in a code block; (b) the Strix run needs Robert's OK for its cost. Check that the page says no secret is
   put on Hostinger; add the sentence if it is missing.
3. **Notion, "Music World"** (https://app.notion.com/p/411b248bc67f81d29c2cdd8fe9054a8c): add these rows at the end
   of the Decisions log (the last row today is the name session of 2026-12-03), and bring the "Status" paragraph at
   the top up to date in two sentences:
   - `| 2026-12-03 | Robert | Publish-readiness answers: the name is Canzify, the domain canzify.com, the Android package com.canzify.app, support@canzify.com for the public; ordinary Hostinger web hosting; Google Play on his personal account first; free at launch, with payments built and switched off |`
   - `| 2026-12-03 | Robert (by voice) | Explicit songs stay in the Google Play version, marked "E", with the optional switch that hides them |`
   - `| 2026-12-08 | Robert (by voice) | New order: the website is finished first and made ready to go on hosting at the first chance; the app is finished last, and only when he says so |`
   - `| 2026-12-08 | Claude (decided by the plan; Robert can change it) | The website goes to Hostinger by Git from the branch "site" (a zip from GitHub is the other way); www goes to the bare domain; no secret is stored on the host; the built pages carry their text as plain HTML and leave the switched-off shop out; one Notion page for the publish day |`
   - `| 2026-12-10 | Robert | The hard work is done on Fable Max first; the writing-up is left for the end, on a lighter model |`
   - `| 2026-12-10 | Claude (decided by the plan) | The site names the open-source work it uses and carries its licence texts ("Who we are"; vendor/THIRD-PARTY-NOTICES.txt) |`
   - `| 2026-12-10 | Claude (To check) | Before going live: the Strix security run (a cost, Robert's OK); a lawyer's read of the rules pages, with one more question: must a free site without ads already show a postal address, given "no address under his own name"; Supabase's data-processing agreement on publish day; a one-tap unsubscribe link in the first news email |`
   - `| 2026-12-10 | Claude (Proposal) | Count visits with Hostinger's own statistics (no cookies, no script) instead of an analytics tool |`
4. **Notion, the Month Map** (https://app.notion.com/p/412b248bc67f8186986dc6b75707b1ab): in row 8 of the English
   table add one sentence before "Clips: texts ready." (2026-12-10: the name, the website finished in code and
   waiting for its publish day, the app next when Robert says so); in the Arabic table on top, the same in one
   Lebanese Arabic sentence at the end of the song site's row, and the row's name becomes Canzify.
5. **Drive:** a Google Doc with the same title and text as the publish-day page, in the folder "Velora"
   (id `1AIikZCO1OX5y8YV2HC1ZV5MoqSD2-99Y`); first search the folder for that title, so there are never two.
6. **README.md** still describes Velora on 15 Nov: rewrite it for Canzify and what is true now (this file has the
   facts). Add the log line below, commit, push. No site file changes, so the preview needs no new deployment.
7. **Tell Robert the website is finished** (Lebanese Arabic, short): the test address, the publish-day page, what the
   publish day needs from him and what it costs, one picture sheet from the Safari-engine run
   (https://github.com/robertmonther/velora-/releases/download/site-look/sheet-iphone.jpg), and ONE open point.
   Then stop: he decides about part 2.

Open points for Robert, one at a time, when he asks: the footer's channel links are empty (`config.js`: `channels`;
his Spotify, YouTube, Instagram, TikTok and X addresses are needed); the Hostinger connector needs him to sign in
again (then the plan's website limit can be read and the steps done with him); a lawyer has not read the rules pages;
the Strix run costs money.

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

## The website against the pitfalls page (10 Dec 2026)

Read against every section of the Notion page of pitfalls (https://app.notion.com/p/425b248bc67f818da4a0e40809bd970d),
for the website only. OK = in place and checked. N/A = cannot happen on this website today, with the reason.
OPEN = waits for Robert, for money or for a lawyer.

**Section 1, Apple's twelve reasons (read for the website)**
- 1, 11, 12 (payments, restore, paid features shown as free): N/A, nothing is sold (`sales:false`); back with the shop.
- 2 (sign-in with Google only): N/A, sign-in is an email address and a code.
- 3 (deleting the account): OK, Account > Delete in two steps, and the web page /delete-account/.
- 4, 5, 7 (wrapped website, reviewer account, store pictures): the app part.
- 6 (iPad): OK for the website, 820 and 1180 wide, in Chrome and in Safari's engine.
- 8 ("coming soon"): OK, none; tests/launch.py looks for it on every page a visitor can open.
- 9 (dead support or privacy link): OK, no dead address in the built site.
- 10 (report and block): OK for what exists. Every song has Report (the server allows 5 an hour from one place and
  300 a day). Nobody else can upload or write yet, so there is no one to block.

**Sections 2 and 3, Apple and Google Play:** the app part. From the website they need two real addresses, and both
exist: /privacy/ and /delete-account/. No personal data goes to an AI service: voice search uses the browser's own
speech service, and the privacy policy says so.

**Section 4, websites in the EU and the Netherlands**
- AI Act, article 50: there is no chatbot. The songs are AI-assisted and say so on every song's page, on "Content
  rules, AI and reports" and on "Who we are". OPEN (lawyer, question 8): is that label enough for sung AI voices.
- "Nudify" tools: N/A.
- Business details: "Who we are" names Robert Monther, the Netherlands, and the support address. The business block
  (name, legal form, address, KVK, VAT) fills itself from `config.js` (`business`) when the company exists. OPEN
  (lawyer): must a free site without ads already show a postal address, given "no address under his own name".
- Withdrawal button: N/A while nothing is sold; it is built with the shop.
- Cookies: OK. No analytics, no advertising or tracking cookie; only what the site needs (the sign-in, settings on
  the device), and the privacy policy says so. No banner is needed.
- Stripe and adult content: N/A today. OPEN for the shop: the provider's written answer on explicit lyrics.
- Accessibility: OK as built (the small-business exemption applies anyway): names for pictures and buttons, contrast
  of 4.5 to 1 on every browse tile, headings in order, the whole site by keyboard.
- Security: OK. Row-level rules on every table, only the publishable key in the code, a second account blocked 35 of
  35 times (20 Nov), the host's settings tested on a real Apache (tests/hosting.py). OPEN: the Strix run (a cost).

**4b, keys and bills:** OK. No secret key in the built files. Nothing on the site costs money per request (no AI, no
SMS). Sign-up emails are capped by Supabase (30 an hour, set on the publish day), reports are capped, uploads are
closed. No paid API, so there is no spending cap to set.

**4c, easy in and easy out:** OK. Listening needs no account; an account is an email address and a code; deleting takes
two steps and says what goes and when; "Take a break" sits beside it; no pressure wording. Subscriptions: N/A (off).
OPEN, when the first news email is sent: a one-tap unsubscribe link in it (today the yes to news is its own tick box
and can be taken back in the account).

**4d, the 31 legal points**
- OK: 1 privacy policy; 2 terms of use; 4 cookies (a part of the privacy policy); 6 tick boxes start empty; 7 other
  companies named for what they do (Supabase, Hostinger, jsDelivr as the app's spare, the stores; the browser's speech
  service), no analytics, pixels, maps or chat widgets; 8 no dark patterns; 10 no reviews at all; 11 alt texts;
  12 contrast; 13 keyboard; 16 deletion on request; 17 how long things are kept; 18 only an email address and a name;
  19 the yes to the terms is stored with its time and the text's version; 20 news has its own yes; 22 both libraries
  read; 24 no AI training on users' data; 26 no one's logo; 27 licences (new on 10 Dec: the notices file and "Who we
  are"; songs and covers are Robert's own); 28 no claim we cannot show; 29 accounts from 16; 30 a route for rights
  holders; 31 no uptime promise.
- N/A: 3 refunds and 9 fees and 25 renewals (nothing is sold); 5 cookie banner and 21 blocking trackers (there are none).
- OPEN: 14 business details (above); 15 unsubscribe link (above); 23 Supabase's data-processing agreement, signed on
  the publish day (it is a step of the publish-day page), and Hostinger's; 30 the takedown wording once other people
  upload (lawyer).

**Section 5, for everything we launch:** OK. Real pages for privacy, terms, help and deleting an account; the site
looked at on seven screen sizes, in Chrome and in Safari's engine (pictures on the GitHub release `site-look`); the
terms call it the launch period; nothing unfinished is shown. Payments and other people's posts: N/A today.

**Section 7, the order before publishing:** speed and security were checked (20 Nov; on 8 Dec Lighthouse gave speed
94 to 98 and a layout shift of 0.005). Strix: OPEN. The fresh-eyes review by a new Claude Code session: its message
goes on the publish-day page, and Robert pastes it before he publishes.

**Section 8, free first:** OK. Free, payments built and switched off, the terms say that some features may become
paid later, Share on every song. Proposal: count visits with Hostinger's own statistics (no cookies), since the site
itself measures nothing.

**Sections 9 and 10, the website's lines:** OK. Built for Hostinger with a working test address; real pages on the
domain; search-engine basics and the share card (title, text, a 1200 by 630 picture); the step sheet for Claude in
Chrome; no secret goes on the host.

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

## Decided by Claude on 10 Dec (to be written in Notion)

- The site carries the notices and licence texts of the open-source work it uses, and "Who we are" names it.
- The Safari-engine look is the website's check for iPhone, iPad and Mac: 43 checks on GitHub's Mac machines.

## Robert's word of 25 Dec 2026: publish first, content after

In his words (from Arabic, typed): the content in there now was a trial; it does not matter if the app has one or two
songs, or none, if that makes Google Play easier; "after we publish we put in all the content". The songs are put in
by him, not by the public. He also thinks ahead to hundreds of thousands of people listening.

- **So the number of songs never holds the launch back.** (Build 13 was the file for the store that day; build 14 is now.)
- **Few, but not empty** (Claude's advice): an app that opens with nothing to play can be refused.
- **New songs need no new app version:** what he uploads in the studio reaches the website and the app by itself, and
  the app refuses a song marked for adults (`app.js`, CLEAN).
- **The five songs shaped like "The Hanging Tree":** his word makes taking them off easy (five songs stay). It is not
  done: it is his button in the admin console (Songs > Take off), which works since 25 Dec. Then make the store
  pictures again, because they show The Skeleton Key.
- **Many listeners:** the free server plan carries about 1,000 full plays of uploaded songs a month
  (`docs/UPLOAD-STUDIO.md`, section 7). Before real traffic: a paid plan, or file storage next to it. Not decided.
- Passed on to his Pastelle session and written on the Notion page "Pastelle", as he asked.

### Second part, the same morning: settle it all, no more questions, nothing old in the way

Robert said: do everything necessary without asking him, he gives the authority for it; he wants the big things now,
not the small ones; the products are being made ready to show and to update later, marketing and backers come next;
and he gets lost in disorder, so there must be one clear place for each thing, and everything old goes into one
folder for old copies, on Notion and on Drive, to be looked at after a month and then thrown away if nobody needed it.
What that settled:

| Question | Settled |
| --- | --- |
| Bring the work to `main` | Done, plain fast-forward. |
| The signed bundle on `store-files` | Done: build 13 in place of build 12, and the same day build 14 in place of build 13. |
| Old Velora material on Drive | Moved to the old-copies folder in Drive's Archive. Nothing deleted. |
| Old branches (`before-claude-player`, `upload-studio`, `ci-perm-test`) | Kept where they are (this kind of session may not rename a branch). The first two hold nothing that `main` lacks; the third is one old test commit. |
| The five songs shaped like "The Hanging Tree" | They stay; not important to him now. The advice and the button (Songs > Take off) stay written down. |
| The two addresses in the history of two old commits | Left alone: taking them out means rewriting `main` by force. |
| Channel links in the footer | After the site is online (his word): then the work goes on from Chrome, as updates; the same for the app. Do not ask before. |
| Trader or not, five songs private on Suno | Publish-day matters; on the publish-day page. |
| Strix (it costs money), the lawyer | Later, when there is money. Paying always needs his own yes. |
| The two zips Drive did not take | In the Drive folder "Velora", sub-folder for big files (`1mosPkd20O5Fj2nFJgvs4iDeeO0w3z0CQ`): the pictures as two zips (Google Play, Apple), and a page with the one-click download of the whole site (https://github.com/robertmonther/velora-/archive/refs/heads/site.zip, 136 MB, always the newest). |

His rule for all work, the same day: a thing that is really too big to manage goes last; it never stops the rest and
it is not dropped.

**Still needs his own yes, always:** paying, publishing or uploading to a store, deleting for good.
**Look at the old copies again on 25 Jan 2027.** Ask him once, then throw away what nobody used.

## To tell Robert at hand-over (one at a time)

- The Hostinger connector needs him to sign in again; nothing was done on Hostinger.
- The database had been paused by Supabase; it is restored and now kept awake.
- The app is the website inside a native shell: fine for Google Play with his own content; for Apple a risk (4.2).
- The keys email went out on 8 Dec from Robert's second Gmail account (the one the connector has) to his main one.
- What was decided alone (the list above), and which open questions remain.
- The questions of 22 and 23 Dec are all settled: see "Robert's word of 25 Dec 2026", second part.

## What this machine can and cannot do

- Can: edit, run the checks (Chrome + Playwright), push, call GitHub's REST API for this repo only, download release
  files (`https://github.com/robertmonther/velora-/releases/download/android-test/<file>`), use the Supabase, Vercel,
  Notion, Drive and Gmail connectors, sign files (JDK 21).
- Cannot: build Android here, download GitHub Actions artifacts, reach canzify.com, Vercel or Supabase with curl
  (use the connectors; Vercel has web_fetch_vercel_url: it returns the whole page, so ask for small pages), run
  Docker or Strix, reach Hostinger, install Playwright's WebKit (the Safari-engine check runs on GitHub), create,
  change or delete a GitHub release (refused for this kind of session, 22 Dec).
- Drive takes a file when the upload names the file instead of carrying its text, up to about 7.5 MB a call
  (22 Dec: the 4 MB bundle and the playback film went; a 10 MB zip of the store pictures was refused, and the
  134 MB site zip cannot go that way).
- Lighthouse runs here: `npx -y lighthouse http://localhost:<port>/ --extra-headers '{"X-Forwarded-Proto":"https"}' --chrome-flags="--headless=new --no-sandbox"` against a local Apache that serves `dist/site` (the config used on 8 Dec is in tests/hosting.py).
- `rm -f *` is blocked: write to new folders instead.

## Log

- 3 Dec, 14:20-16:30: everything under "Done". Commits d40761c, 4948709, 9d1b635, 9983441, bbfb1ed.
- 3 Dec, 19:30: step 1 (Android's Back button) is DONE in code: @capacitor/app 8.1.2 added and synced, app.js `androidBack`, a check in tests/app_mode.py (19 of 19), look.py's Back test now goes through Menu > Settings, an Android 15 run added to the emulator matrix (for step 2), app build 11. Fable allowance used up; the rest continues on Opus from step 2.
- 8 Dec, 20:20-22:15: the keys email sent and verified; the Android 16 question answered (the emulator's drawing mode;
  commits fe0f840, f6ffa87); Robert changed the order by voice: website first, app last; the website's final check and
  fixes (e757c25), the Safari-engine check (c932c09), docs/GO-LIVE.md, the preview redeployed. Next: "What is left",
  part 1, from step 1.
- 10 Dec, 02:40-03:30: Robert sent his order again (finish the website by the pitfalls page), then a rule: the hard work
  first, on Fable Max; the writing-up last, on a lighter model. Done: the website's last fixes (ee36a0f), the audit
  against the pitfalls page (in this file), the Safari-engine result read (43 of 43), the preview redeployed and READY.
  Next: "What is left", part 1: writing-up only (Notion, Drive, README, then tell Robert the website is finished).
- 10 Dec, 03:25-03:45 (Opus 5.5, Robert's choice for the writing-up): Notion project page ("Where we are (10 Dec)",
  the audit, the decisions), the publish-day page ("before you publish": the fresh-eyes message and Strix), the
  Music World decisions log and status, the Month Map row 8, the Drive twin of the publish-day page
  (replaced on 10 Dec, 08:50, by 1-IpuLNcFeYllpE5Bzo0fa7FcjeN-vHhAdMtV-45Yr70, with part 2), README rewritten. Part 1 is done; Robert was told the website is
  finished. Next: part 2, only when Robert says so.
- 10 Dec, 03:50-09:00 (Opus 5.5): Robert said, before closing the chat, "finish everything you can, so on publish day we
  only put it on Google Play and Hostinger". Part 2 done: build 12 built on GitHub (all 9 emulator lines passed on
  Android 14, 15 and 16, phone and tablet; the experiment lines dropped), signed with the upload key (certificate
  1D:CC:65:55), put with the store pictures (zip), the facts and a playback film on the branch
  `store-files` (https://github.com/robertmonther/velora-/tree/store-files; releases cannot be created from this
  session). Store pictures made again with the new name (phone, 7" and 10" tablets, iPhone, iPad).
  `app/store/LISTING.md` (texts in English and Dutch, every Play Console form answered from the code, production-access
  drafts) and `app/store/TESTERS.md` (closed-test kit, invitations in English and Dutch, five feedback questions; the
  Arabic invitation is on the Notion page). Publish-day page part 2 written (steps 9 to 15, in Arabic, every typed
  text in a code block). Docs renamed to Canzify; app/README.md up to date. app.yml no longer builds for changes
  under app/store or Markdown files.
  Left for Robert, one at a time: the Google Play account ($25, identity check), his 15 to 20 testers, his channel
  links, and the publish day of the website first. iPhone: waits for an Apple account (EUR 99 a year).
- 22 Dec, 11:00-14:50 (Amsterdam time is one hour later; times here are UTC): Robert sent the publish-readiness
  message again with the new rule (content for adults stays on the website; the Android file is clean). Inspection
  without changes, then the plan; his answer: finish everything. Stage 1 (commit `abadf95`): the clean edition with
  two locks, 10 songs in the app. Stage 2: build 13 on GitHub, signed here, checked, in Drive and sent to Robert.
  Stage 3 (commit `4f2cdb0`): pictures, listing, testers kit. Stage 4: the iPhone build passed with the clean pages.
  Releases cannot be made from this kind of session; `store-files` and `main` wait for Robert's word.
- 22 Dec, 18:00-19:55 and 23 Dec, 03:50-04:00 (UTC): stage 8's checks done on `b862f7c` (439 of 439, pictures,
  gitleaks, build 13 equal to the code). Robert asked for an admin console; built as the page `/admin/` of the
  website with its server part in `supabase/schema.sql` (stage 9 above). All 13 suites: 485 of 485. The database
  part is NOT on the live project: Supabase's own question to Robert got no answer twice; the change waits in
  `supabase/pending/admin_console.sql`. The stores-side review (app-launch-kit, android-design-guidelines,
  apple-hig, onboarding-and-paywall-design) was cut off by the usage limit on 22 Dec and taken up again on 23 Dec.
- 23 Dec, 04:00-04:15 (UTC): the stores review came back (18 findings, no new build needed) and was taken in: the
  listing, the testers kit, the app's read-me and the iPhone privacy file corrected; account deletion now clears
  the address typed into a report (schema, stand-in, checks, the waiting database change with 15 fingerprints,
  checked again on a local Postgres: 82 SQL checks, the two dumps equal). `docs/ADMIN.md` written. Checks after
  that: accounts 20 of 20, admin 45 of 45, launch 36 of 36, site build 27 of 27. The web and security review is
  still running.
- 23 Dec, 12:05-12:34 (UTC): Robert wrote "go on". The Notion publish-day and inspection pages were brought up to
  date; the screens report went to Drive; the console's address without the last slash was fixed (`40abf00`). The
  web and security review came back and was taken in (see its section): the rule "who took a song off puts it
  back", the log without addresses, the password rule that fails closed. The waiting database change was built
  again (18 fingerprints) and checked on a local Postgres (110 SQL checks on the new schema and on the old schema
  plus the change; dumps equal). All 13 suites: 490 of 490. The publish-day twin in Drive was made again. The
  database part still waits for Robert's yes.
- 23 Dec, 17:30-17:50 (UTC): reading the diff before the commit showed a weak spot in the new log writer (it
  blanked addresses in the written JSON, so a song title with a line break and an address would have stopped the
  owner's take-off). Fixed with `private.no_address`, which works on the texts; five SQL checks added (110 in all,
  on the new schema and on the old schema plus the change; 18 fingerprints and the dumps equal). Commit `4bc79ac`
  pushed; the preview deployed from it and `/admin/` fetched (200, `X-Frame-Options: DENY`, `frame-ancestors
  'none'`). The Notion project page got its last touch and its copy went to Drive; the inspection page and the
  descriptions of the old Drive documents were brought up to date. Stage 8 closed. The database part still waits
  for Robert's yes on Supabase's own question: a third try (17:45 UTC, with the corrected file) got no answer
  within the time limit, and a read of the live database right after shows it unchanged (no `admin_` function, no
  log table). Do not try again until Robert says he is at the screen.
- 25 Dec, 06:35-07:00 (UTC): Robert's word "publish first, content after" written down and passed on to Pastelle. He
  approved the admin console's database change; applied and checked on the live project (see "Stage 9").
- 25 Dec, 06:47 (UTC): the two Drive copies made again after the Notion pages changed (and once more after build 14,
  see "Where things are"). Made then: the publish-day page
  `1BMQsPIy_1YP0ai4MTkjPIYJj0hAt7TMyXu8tnnVTNDI`, the project page `1vDJm1w0fi2l6GxMi2lnWK7EYANo94bpgBqBNMLQJ1xc`.
  The copies of 23 Dec were renamed "old, do not use"; nothing was deleted. All older copies are in the Drive folder
  `1GZLwHbsHUGLKxkbagVDZURFlrY4uGlUC` (Archive, old copies, Canzify); the Notion page for old things is
  https://app.notion.com/p/441b248bc67f8133ac57c45b2cbd4f2d .
- 25 Dec, 06:48-07:00 (UTC): Robert gave the authority to settle everything necessary without asking. `main` moved
  forward to this work (four suites run just before: 27, 36, 48 and 36 checks, all passed; no secrets found),
  `store-files` got build 13, the old Drive files moved to the old-copies folder, the Notion page got a "where
  everything is" table on top, and the rule for old things was written on the Notion page "Read first" for all chats.
- 25 Dec, 07:00-11:15 (UTC): build 14, three tries (`52dba5f`, `996907e`, `a8dd35b`), because the emulators' two new
  checks (Back at home, swiping the app away) each found a real fault; the third passed everything. Signed, put on Drive
  and `store-files` in place of build 13, whose files went to the old copies the same day; the Notion pages, their Drive
  copies and the preview made new.
