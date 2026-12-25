# The phone app (Android and iPhone)

Status on 25 December 2026: **ready for Google Play, not uploaded.** The website is wrapped with Capacitor 8 as
`com.canzify.app` ("Canzify"), version 1.0.0, build 14, target Android 16 (API 36). Build 14 is the **clean
edition**: no song for adults inside (below). The store bundle is built unsigned on GitHub and signed with the upload
key away from GitHub (below). Store texts, answers and pictures are in `store/LISTING.md` and `store/pictures/`; the
closed-test kit is `store/TESTERS.md`. No developer account exists yet. The iPhone project builds for the simulator
and carries the same clean pages; it waits for an Apple account ("iPhone: what is left", at the end).

## What is here

| Folder or file | What it is |
| --- | --- |
| `capacitor.config.json` | The app's name and ID, colours, status-bar behaviour. |
| `build-www.mjs` | Copies the site into `www/` for the app. Songs, covers and videos are not copied: the app loads them from the web, like the site does. A new song needs no new app version. |
| `android/`, `ios/` | The two native projects (open in Android Studio or Xcode). |
| `assets/` | The icon and splash sources. `npm run icons` makes every size from them. |
| `store/` | Store pictures, the three icon ideas, and the draft store texts (`LISTING.md`). |
| `BUILD` | The number of the test build. Raise it and push: GitHub builds a fresh Android test file, and the phone shows that number as the app's version (`test-5`, `test-6`, ...). |
| `android/test-signing/` | The test key that signs every Android test build (public on purpose, see its README). |
| `../.github/workflows/app.yml` | The free build on GitHub's machines. |

## What is different inside the app

- **The app is the clean edition** (Robert's rule, 22 December 2026): songs for adults stay on the website only.
  `build-www.mjs` writes the app's own catalogue, settings, microphone words and upload lists without them, so
  nothing is merely hidden: no song marked adult or explicit, no adult category, no artist left without a song, no
  mood words for them, and the app's own radio schedule (`config.js`: `app.radio`) in place of the website's. The
  build reads the finished folder back and stops if anything of a removed song is still inside. The pages have a
  second lock (`app.js`: `CLEAN`): inside the app they also refuse such a song when the server sends one later, and
  Settings has no "Explicit songs" switch. Checks: `python3 tests/app_clean.py`; and `ci/bundle_facts.py` stops the
  store build if a song for adults is inside the bundle. Today the app carries 10 of the 25 songs.
- **No shop.** No prices, no License buttons, no Premium, no pricing page (`config.js`: `app.sales`). People listen in the
  app and license on the website. Reason: both stores have their own payment rules for digital goods, and a web
  checkout inside the app is a common reason for rejection. Whether licenses for use outside the app may be sold in
  the app with the stores' own billing is a question for later.
- Songs load from the web (`config.js`: `mediaFrom`, `siteUrl`).
- Share uses the phone's share sheet. Links point to `siteUrl`; while that is empty, only the song's name is shared.
- **A song's link opens in the app** (Android, build 14). A tap on `https://canzify.com/song/<number>/` in a message
  opens that song here instead of in the browser. The phone allows it only when the website names the app's
  certificate (`hosting/.well-known/assetlinks.json`), and it asks when the app is installed: so the website goes
  online first. Google signs the store app with its own key, so on the publish day that key's fingerprint is added to
  the file (`docs/GO-LIVE.md`, "The Android app's song links"). Only `/song/` addresses, no other page. A song that is
  not in the app says "Not in the app" and offers the website.
- **Back** closes what is open, then goes one page back, and on the home page puts the app in the background while the
  song goes on. The app keeps that last Back for itself: left to the phone (which draws a nicer way out from Android 13
  on), it closed an app that was opened by a link, and the music stopped (Android 14, 15 and 16, found by `ci/look.py`).
  Swiping the app away from the recent apps ends the music and its notification (`MainActivity.java`). The icon has a
  one-colour layer for themed home screens.
- **The playback service is started once.** The page tells it each change once and leaves it alone in its first three
  seconds (`droidState` in `app.js`). Told twice while it starts ("play" and "playing" come together at the first song),
  the plugin starts it twice, and Android then never tells the service that nobody needs it any more: its session, or
  even its notification, stays after the app is gone. Seen on one of eight emulators on 25 Dec 2026; the plugin's
  newest version (9.0.4) has the same fault. `ci/look.py` reads Android's own record of it ("started once").
- **Voice** uses the phone's own speech service instead of the browser's (a web page inside an app has none). The
  plugin is `@capgo/capacitor-speech-recognition` (version pinned in `package.json`; MPL-2.0 licence, unchanged). The
  first tap opens the voice sheet, which says in one line what the microphone is for; the phone's own question comes
  after a tap on the mic there. Android: `RECORD_AUDIO` and the `<queries>` entry in
  `AndroidManifest.xml`. iPhone: the two usage texts in `Info.plist`. The site calls it through the app's bridge
  (`voice.js`, "hearNative"); see `docs/VOICE.md`.
- No preview banner. The page keeps clear of the status bar and the home indicator.
- The page "Open-source software and fonts" also lists the shell's own parts (Capacitor, the two Capgo plug-ins,
  Apache Cordova, on Android also AndroidX and Kotlin) with their licence texts; the build adds them from the installed
  packages. Each phone's app names only its own phone and store, on every page (Apple's rule 2.3.10).
- Everything to tap is at least 48 px high and wide (`styles.css`, "room for fingers"; measured in `tests/app_mode.py`).
- iPhone: music keeps playing with the screen locked (background audio is switched on).

Checked in a phone-size browser with the app's bridge played by a stand-in: `python3 tests/app_mode.py`,
`python3 tests/app_clean.py` (the clean edition), and the voice part in `python3 tests/voice.py`.

**A look on a real Android, after every build.** GitHub opens the test file on an Android emulator (Android 14 and
16), first puts the build before on it and installs the new one on top (the way a phone that already has the app
gets it), then opens Search, taps the microphone in the search field, reads the line that says what it is for, taps the
mic, answers the phone's own "allow the microphone?" question, opens two song links as a message would, leaves the app
with Back while a song plays, and takes pictures (`ci/look.py`, job "android-look" in `../.github/workflows/app.yml`). The pictures and notes are attached to the
pre-release "android-test" (`look-a34-...`, `look-a36-...`). An emulator is a real Android, but not every phone:
a maker's own skin (Xiaomi, Samsung) and a newer system WebView can still differ. The emulators' WebView is older
than 140, so there the app pads the page itself; on a phone with WebView 140 or newer the page gets the status-bar
and gesture-bar areas and makes room with its own CSS (`html.native` in `styles.css`), which was looked at in a
desktop Chrome with those areas switched on, not on a phone.

**Found on Robert's phone on 15 November 2026 and fixed (build 4):** a stray native title bar above the page, with
the launch picture stretched inside it. Cause: `MainActivity` touched the window before Capacitor had left the
launch theme, and on Android 12 and newer that theme has a title bar. Now Capacitor starts first; the launch
theme has no title bar; the launch picture is the window's background only; the window behind the page is the
page's own dark colour, so the strips behind the status and navigation bars are dark on light phones too.
First try on a real phone: Robert, 15 November 2026 (voice worked; the title-bar fault above was found).
The fix was confirmed on both emulators the same day: no title bar, the page's own top bar with the name, dark
strips behind the phone's bars, the round icon on the launch screen.

## Building

- **Android test file:** every push that changes something in `app/` builds `canzify-android-test.apk` and attaches it
  to the pre-release "android-test" on GitHub. It is a debug build: fine for testing, not accepted by the Play Store.
  From build 5 (15 November 2026) every test build is signed with the same test key (`android/test-signing/`), so a
  new build installs over the one before it and the app keeps its sign-in and settings. Builds 1 to 4 each had their
  own throw-away key: a phone that still has one of those needs the old app removed once. The build stops if the
  finished file is not signed with that key.
- **iPhone:** GitHub only checks that the Xcode project builds for the simulator. A file that installs on a real
  iPhone needs an Apple developer account and its signing keys.
- On a computer: `npm ci`, then `npm run sync` and open `android/` in Android Studio, or `npm run sync:ios` and open
  `ios/App/App.xcodeproj` in Xcode. (The two copies of the pages differ in one file: each app's own list of
  open-source parts.)

## Signing the store bundle

GitHub builds `canzify-<version>-build<number>-unsigned.aab` and attaches it to the pre-release "android-test". It is
signed with the upload key where the key is (never on GitHub, never in this repo):

```bash
CANZIFY_UPLOAD_STORE_PASSWORD='<from the secrets page>' scripts/sign-aab.sh canzify-1.0.0-build14-unsigned.aab canzify-upload.p12 canzify-1.0.0-build14.aab
```

The certificate's SHA-256 starts with `1D:CC:65:55`. The store bundle is build 14: `canzify-1.0.0-build14.aab` in
the Drive folder "Velora" (its own SHA-256 starts with `509f12ed`), with the playback film beside it; the store
pictures are in `store/pictures/`. The same files are on the branch `store-files`. Build 12 is old and carries all 25
songs: never upload that one. With Play App Signing, Google keeps the app signing key; we keep the upload key. If the upload
key is lost, the account owner asks Play Console for an upload-key reset (it takes a few days).

## Before a store release

1. **Done:** the name and the permanent app ID (`com.canzify.app`); the clean edition; background play with
   lock-screen controls (a media-playback foreground service); account deletion inside the app and on the web; a
   plain line when the connection is lost; the open-source notices of the app's own parts; store texts, pictures
   and form answers (`store/LISTING.md`); the closed-test kit (`store/TESTERS.md`); emulator checks on Android 14,
   15 and 16, phone and tablet.
2. **Developer accounts (cost, Robert's OK first):** Google Play Console $25 once; Apple Developer Program EUR 99 a
   year (check both before paying).
3. **Google Play's closed test** for new personal accounts: 12 testers opted in for 14 days in a row, then an
   application for production access. Google's pre-launch report runs the bundle on real phones during testing.
4. **Apple may see a wrapped website** (guideline 4.2, "minimum functionality"). Name the native parts in the review
   notes (lock-screen controls, background play, voice search, sharing). No promise can be made here.
5. **Age rating:** the app is the clean edition, so the questionnaire is answered for the 10 songs it carries: no
   sexual content, no strong language. The exact answers are in `store/LISTING.md`. The website is not part of
   the app's rating.

## iPhone: what is left

Ready in code (22 December 2026): the Xcode project builds for the simulator on GitHub with the current Xcode; it
carries the same clean pages as Android, and the build checks that inside the finished app; version and build number
come from `VERSION` and `BUILD`; iPhone upright, iPad in every direction; iOS 15 or newer; the two permission texts
(microphone, speech recognition); music goes on with the screen locked; the privacy manifest
(`ios/App/App/PrivacyInfo.xcprivacy`); "no special encryption" declared; account deletion inside the app; no
sign-in with other companies' accounts (so "Sign in with Apple" is not required); nothing sold inside the app;
screenshots for the 6.9 inch iPhone and the 13 inch iPad in `store/pictures/`.

Left for the upload day, in order. Each needs Robert's account or his OK:

1. **Apple Developer Program:** EUR 99 a year, as a person. Apple checks the identity.
2. **The app's record:** register the app ID `com.canzify.app` and make the app in App Store Connect (name "Canzify",
   primary language English).
3. **Signing and upload need a Mac with Xcode,** or Apple's own Xcode Cloud. Signing keys stay off GitHub, as for
   Android. There: `npm ci`, `npm run sync:ios`, open `ios/App/App.xcodeproj`, choose the team, Archive, upload.
4. **From April 2027 Apple takes only uploads built with Xcode 27 (the iOS 27 kit).** Capacitor 8 is fine until then.
   After that the project moves to Capacitor 9 first (it needs Xcode 27 and iOS 16 or newer): a small, known step,
   to be done only when the upload day is near.
5. **App Privacy answers** (the same facts as Play's Data safety form in `store/LISTING.md`, and the same as
   `ios/App/App/PrivacyInfo.xcprivacy`): email address (with an account, or typed into a report), linked to the
   person, for the app's own function and, only with its own yes, for news from us (Apple calls that "Developer's
   Advertising or Marketing"); name, only with an account, linked, for the app's own function; a report about a song
   (other user content), linked, because a report sent while signed in is kept with the account; no tracking;
   nothing else.
6. **Age rating questions:** answered for the ten songs the app carries: nothing to declare. Apple changed these
   questions in 2026; read them again on the day.
7. **Trader statement for the European Union** (the same decision as on Google Play, see `store/LISTING.md`).
8. **Review notes** (rule 4.2, "minimum functionality", is a real risk for a website in a native shell; no promise
   can be made). Say plainly what the app is and name its native parts: lock-screen and Control Centre controls,
   music in the background, voice search with the phone's own speech service, the share sheet, pages that are inside
   the app and open without a connection. Give the reviewer account (Notion secrets page) and say: "Listening needs
   no account. Nothing is sold in the app. The Upload button appears only for the catalogue's owner."
9. **TestFlight first:** a few testers on real iPhones before sending the app to review.
10. **Fields App Store Connect asks for that Play does not:** Support URL `https://canzify.com/support/` and Privacy
    Policy URL `https://canzify.com/privacy/` (both need the live website); the content-rights question ("does your
    app contain, show or access third-party content?"): the songs are our own catalogue, made with an AI tool under
    its paid plan, and the question about five songs in `store/LISTING.md` ("Open before the listing is sent") must
    be answered first; Apple's text limits are shorter than Play's (name 30, subtitle 30, keywords 100 characters,
    no other company's name such as Suno in the keywords, no prices).

Done in build 14 (found by the stores review of 23 Dec 2026): no other phone's name on any page of the iPhone app
(`npm run sync:ios` also writes its own list of open-source parts; the build checks the finished app); the reason line
before the microphone question; a dark launch screen with Canzify's own picture; room for fingers; opening the app no
longer stops music from another app (the sound is switched on by the first Play).

Still open, both need the Apple account or a real iPhone:

- **Song links that open in the iPhone app** ("universal links"): the website names the app with Apple's team ID, which
  exists only with the account. Then: the file `/.well-known/apple-app-site-association`, and "Associated Domains" in
  Xcode. The pages are ready for it (`app.js`: `openLink`).
- **A real-iPhone test list:** music from another app goes on when Canzify opens and stops at the first Play; voice
  search gives the sound back to the player; play with the screen locked, the Control Centre buttons, a phone call in the middle
  of a song, headphones pulled out, voice search (allow and refuse), the share sheet, the app opened with no
  connection, account made and deleted, the pages on the smallest and the largest iPhone.

## For a later build (nothing here holds a launch back)

The two reviews of 23 Dec 2026 left a list for "the next build". Build 14 took everything in that needed neither Robert
nor money: room for fingers, the reason line before the microphone, the themed icon, song
links, the first cover on a slow line (3.5 seconds instead of 7.3), the shorter description. What stays, and why:

- **A reason to make an account:** at launch an account gives a listener only the news by email. What it should give
  (own playlists, a listening history on every device) is a product question for after the launch.
- **Smaller covers for small places** (320 px instead of 600): less to load on a slow line. It means a second file for
  every cover, on the website and in the studio's upload.
- In the reports list, show the email address a person typed in only after the owner's password is typed again
  (`my_reports` in the database, the console, and the list in `studio.js`). It changes the live database, and
  Supabase asks Robert himself for that.
