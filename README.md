# Canzify (formerly "Velora")

Robert Monther's song library: his songs as **full songs to listen to, like Spotify**, **one non-stop radio**, and,
later, **licenses for creators, like Artlist** (rent a song, buy the rights, or Premium for the whole library), with
**voice control in English and Arabic** and the owner's **upload studio**. One code base runs as a website
(canzify.com) and as a phone app (Android and iPhone). The repository keeps its old name, `velora-`.

**Status on 22 December 2026: the website and the phone app are finished in code and wait for Robert's accounts.**
The website is ready for its host (canzify.com on Hostinger). The Android app is ready for Google Play as the
**clean edition**: songs for adults stay on the website only (Robert's rule of 22 Dec 2026). The iPhone app is ready
in code and waits for an Apple account. `HANDOFF.md` is the memory of this work: a new session reads it first.

- **Live at launch, free:** listening, search, radio, lyrics, videos, sharing, voice, accounts (optional, 16+), a
  "break" and deleting an account, Report on every song, the owner's upload studio.
- **Built and switched off** (`config.js`): the shop (licenses, certificates, Premium) with `sales:false`, the demo,
  uploads by others (`upload.open:false`), ads.
- **Open before going live:** the Strix security run (a cost), a lawyer's read of the rules pages, the footer's
  channel links.

**Rights:** this repository is public so that the website can be built from it; it is not open source. The code, the
songs and the pictures belong to Robert Monther (`LICENSE`). Other people's open-source parts are listed in
`vendor/THIRD-PARTY-NOTICES.txt`.

## Where everything is (three copies)

| Place | What is there |
| --- | --- |
| **GitHub** (this repo) | The code, branch `main`. The branch `site` is the ready-to-host copy made from `main` by `site.yml` (never edit it); Hostinger pulls it on the publish day. The branch `store-files` holds the signed Android bundle for Google Play (build 14), the store pictures and the film. The branches `before-claude-player`, `upload-studio` and `ci-perm-test` are old and not used. The pre-release `site-look` holds the Safari-engine check's pictures; `android-test` the newest Android test file. |
| **Notion**, page "Canzify: song app and website (formerly Velora)" (under "Music World") | The status ("Where we are"), the audit against the launch pitfalls, the decisions, the links; and the page "Canzify · publish-day steps" (in Arabic) for the publish day. |
| **Google Drive**, folder "Velora" | The signed Android bundle for Google Play (build 14), the playback film for Google's form, the twin of the publish-day page, a copy of the Notion project page, the testers' answer sheet. Keys and passwords are only in the private secrets folder and the Notion secrets page, never here or in the code. |

- Test address (the same files as the branch `site`): https://canzify-preview-robertmonther.vercel.app (kept out of
  search engines; redeployed after each finished round).
- The website goes live by the publish-day page (`docs/GO-LIVE.md` is its English technical twin).

**Looking for something?** The code: here, `main`. How it works: `docs/`. What was changed and why, and what comes
next: `HANDOFF.md`. The files for Google Play: the branch `store-files`. The steps of the publish day:
`docs/GO-LIVE.md`. Old things: one old-copies folder on Drive and one on Notion.

## What it does

**Listening**
- Full songs, never snippets. Tap a song and Now Playing opens in the cover's colours: synced lyrics (tap a line to
  jump there), the song's parts (intro, verse, chorus) as jump buttons, a "best part" button, the video in sync,
  credits, the artist, Rent and Buy, Up next and similar songs. Mini player, lock-screen controls, bottom tab bar.
- Home like Spotify: Today's pick (with "Rent €9" next to the play button), recommended for today, recents,
  stations, a row per genre and mood, videos.
- Search like Spotify: titles, artists, genres, moods, lyrics, "explicit", "video"; Browse tiles for every genre and mood.
- Share in one tap: a song card, or a lyrics card with the lines you pick, to WhatsApp, Stories or a contact.
- On the website, explicit songs carry an "E" mark, like Spotify; one switch in Settings hides them on a device.
  The phone app has no explicit songs and no songs made for adults at all.
- Without a connection the page says so in one quiet line; the music starts again when the connection is back.

**Canzify Radio**
- One non-stop station for everyone: the schedule comes from the station clock (Amsterdam), so every listener hears
  the same song at the same moment, like a radio in the car. Coming up, today's programme, back to live after a pause,
  no skipping. Every genre and mood also has its own station.

**Voice**
- Tap the microphone in the search field or in the player and say a song, part of a title, a line of the lyrics, a
  mood ("something romantic", "classy music"), an artist, or a command (pause, next, play the radio, louder, the
  chorus, lyrics, more like this), in English or Arabic. English titles are found even when the phone writes them in
  Arabic letters. When it is not sure it shows the closest songs to tap; it never plays a guess.
- It starts in the phone's own language (English or Arabic), offers the other one in one tap after a miss, and
  remembers the language that worked. Free: the browser's or the phone's own speech service hears it; nothing is
  recorded or kept. `docs/VOICE.md`.

**Licenses for creators (the money; switched off at launch)**
- Rent a track: €9, 30 days, one channel. Buy usage rights: €49, lifetime, non-exclusive (exclusive on request).
  Premium: €14 a month, every song for the content published while a member, and what was published stays licensed.
  (Example prices, in `config.js`.)
- Two taps and one tick from hearing a song to paying. A dated certificate with a number, a public page where anyone
  can check a license number, licenses in the account, Premium cancelled from the account. The Premium tab leads the
  way Spotify's does: a wall of covers, one sentence, one white button, "Why join Premium?".
- Payment at the provider (Stripe Checkout), checked against Stripe's own test account. `docs/PAYMENTS.md`.

**Accounts**
- Sign up with an email confirmation (link or code), sign in, forgotten password, change name and password, delete
  the account. New accounts are listeners; only the owner uploads.

**Upload studio (the owner's account)**
- Eight short steps modelled on LANDR's release form: the song file, details, credits and what the AI made, lyrics
  synced by tapping along, the cover checked, optional mastering, rights, the artist profile and Publish. The song is
  live at once, with a dated ownership record (file fingerprints) that cannot be changed. `docs/UPLOAD-STUDIO.md`.

**Phone app**
- The same pages in a native shell for Android and iPhone (Capacitor 8), without the shop (store rules) and without
  any song for adults: the app's build writes its own catalogue, radio schedule and microphone words without them,
  and stops if anything of such a song is still inside (`app/build-www.mjs`, `tests/app_clean.py`). Voice uses the
  phone's own speech service. Every Android build is opened on Android 14, 15 and 16 emulators (phone and tablet)
  on GitHub before it reaches a phone. `app/README.md`.
- One layout for every screen: phones, tablets (iPad and Android, upright or sideways) and computers. Upright tablets
  use the phone layout with the song cover beside its details; sideways tablets get the computer layout with a
  one-line header.

**Trust**
- English only on screen (Robert's rule for all his apps; the voice dictionary is the one file with Arabic).
- A strict content-security policy, no third-party scripts, every visitor's text escaped, a security review by hand
  (`docs/SECURITY.md`). The legal pages: terms of use, license terms, terms of sale, privacy, content rules, who we are
  (`docs/LEGAL.md`).
- Honest about AI: the music is made with Suno; lyrics and song design are Robert's. Uploads record what the AI made,
  and the song page shows it.

## What comes next

1. **The website's publish day** (Robert, when the money is there): the domain canzify.com, the site on Hostinger
   from the branch `site`, the mailbox support@canzify.com, Supabase's email settings, Search Console. Step by step on
   the Notion page "Canzify · publish-day steps"; before it, a fresh-eyes review and the Strix run.
2. **Google Play** (Robert, $25 once): the developer account, the signed bundle, the store page from
   `app/store/LISTING.md`, the closed test with 12 testers for 14 days (`app/store/TESTERS.md`), then production.
3. **The iPhone app** (Apple Developer Program, EUR 99 a year): signing and upload from a Mac or a cloud Mac; what is
   left is listed in `app/README.md`.
4. Later: the company, real payments (`docs/PAYMENTS.md`), other people's uploads, the presentation, funders.

Before other people may upload songs: blocking an uploader and a takedown route for rights holders (both stores
require this; Report on every song and the owner's switch that hides a song already exist).

## What is in the box

| Path | What it is |
| --- | --- |
| `index.html` | The page shell: top bar with the menu and the Upload button, tab bar, mini player, Now Playing, windows |
| `styles.css` | All styles of the site (dark theme; pink is kept for what is chosen or playing) |
| `config.js` | **Settings**: media version and where media comes from, prices shown while the shop is closed, radio schedule, ads, voice, channels, accounts, business details, upload limits, the server's address and public key |
| `app.js` | The app: search, player, radio, pages, accounts, the license window and certificates, menu, router. No framework, no build step |
| `backend.js` | Accounts, server calls and the shop calls (Supabase). The account library loads only when someone signs in or uploads |
| `studio.js`, `studio-audio.js`, `encoder-worker.js`, `studio.css` | The upload pages and their sound tools. Loaded only when someone opens them |
| `legal.js` | The rules and help pages (terms, privacy, content rules, help, deleting an account, who we are, the open-source notices; with the shop: license terms and terms of sale), loaded when one is opened. The build writes them out as plain pages too |
| `voice.js`, `data/voice-words.js` | Voice. The second file is the dictionary (the one site file with Arabic text) |
| `data/catalogue.js` / `.json` | The bundled songs: genres, moods, collections, artists, lyrics with times, song parts, covers |
| `data/taxonomy.js` | The genre, sub-genre, mood and language lists of the upload form |
| `media/` | Bundled songs (`audio/`), covers (`covers/`), artist pictures (`artists/`), vertical videos (`shorts/`) |
| `assets/` | Fonts (Inter, Playfair Display, served from the site) and app icons |
| `manifest.json` | Lets phones install the site as an app (name, icons, colours) |
| `supabase/schema.sql` | The whole database: accounts, artists, songs, ownership records, file storage rules, the shop, licenses, Premium. **Applied** to the project "velora" |
| `supabase/functions/` | `owner-setup` (the owner's one-time setup), `checkout` and `payment-webhook` (payments). All three are deployed |
| `vendor/` | Self-hosted, unchanged libraries: `supabase.js` (MIT), `lame.min.js` (lamejs, LGPL-3.0), and `THIRD-PARTY-NOTICES.txt` with their notices and licence texts and those of the fonts (shown at `#/notices` and linked from "Who we are") |
| `app/` | The phone app: Android and iOS projects, icon, store pictures, draft store texts, the emulator check (`ci/look.py`) and the public test-signing key |
| `hosting/`, `scripts/build_site.py`, `scripts/site_pages.mjs` | Server settings for Hostinger (`.htaccess`), and the scripts that build the folder to host, with a plain page for every song and every rule, the sitemap and the 404 page |
| `.github/workflows/` | Free builds on GitHub: the Android files with emulator pictures (`app.yml`), the ready-to-host copy on the branch `site` (`site.yml`), the Safari-engine look on a Mac (`safari-look.yml`), and a daily call that keeps the free database awake (`keep-awake.yml`) |
| `tests/` | The checks (below) and the stand-in servers they use |
| `admin/` | The owner's admin console: one page of the website (`/admin/`), not inside the phone app. `docs/ADMIN.md` |
| `docs/` | `GO-LIVE.md` (what is left for the website, in order), `ADMIN.md` (the owner's console), `ARCHITECTURE.md`, `UPLOAD-STUDIO.md`, `PAYMENTS.md`, `LEGAL.md` (the lawyer's questions), `SECURITY.md`, `VOICE.md`, `ADDING-SONGS.md`, `upload-flow/` (pictures of the upload) |

## Run it

```bash
python3 tests/server.py . 4173      # then open http://localhost:4173
python3 tests/run.py                # the site on phone, tablet and desktop sizes: 71 checks (needs playwright, pillow, Chrome)
python3 tests/upload.py             # the upload: 50 (also needs ffmpeg)
python3 tests/accounts.py           # accounts: 20
python3 tests/payments.py           # payments, with a stand-in payment page: 27
node --experimental-strip-types tests/payments_server.mjs   # the payment functions' own code: 32
python3 tests/app_mode.py           # the site inside the phone app, the Android shell, the iPhone project: 32
python3 tests/app_clean.py          # the phone app is the clean edition, no song for adults inside (needs node): 37
python3 tests/launch.py             # what a store reviewer and a first visitor meet: 36
python3 tests/site_build.py         # the built folder for the host, with and without scripts: 30
python3 tests/admin.py              # the owner's admin console (/admin/), on phones and a wide screen: 48
python3 tests/hosting.py            # the host's settings on a real Apache (needs apache2): 19
LOOK_ENGINE=chromium python3 tests/safari_look.py   # a dry run of the Safari-engine look (43); the real one runs on GitHub's Macs
node tests/voice.mjs                # voice: what the sentences mean, English and Arabic: 48
python3 tests/voice.py              # voice: the microphone in the page and in the app: 37
```

All lines must say PASS.

## Pages

`#/` Home · `#/search` Search · `#/genre/<id>` Genre, mood or collection · `#/song/<id>` Song page · `#/artist/<id>`
Artist page · `#/radio` Radio · `#/stream` Stream · `#/videos` Music videos and shorts · `#/pricing` Premium (the
three ways to use the music) · `#/verify` Verify a license · `#/thanks` After paying · `#/upload` Upload a song · `#/studio` My songs (the owner's
songs) · `#/account` Account · `#/settings` Settings · `#/legal` Terms and privacy, with `#/terms`, `#/privacy`, `#/content`, `#/support`,
`#/delete-account`, `#/imprint`, `#/notices`. The built site also has plain pages: `/song/<id>/`, `/privacy/`, `/terms/`,
`/support/`, `/delete-account/`, `/content/`, `/imprint/`, `/legal/`

## Working on it (Claude and Grok take turns)

1. One at a time. Pull `main` before starting; work on `main`; GitHub keeps every earlier version in its history.
   (A cloud session that may only push to its own branch says so in `HANDOFF.md`; its work goes to `main` when
   Robert says so.)
2. Run the checks under "Run it" before pushing.
3. After changing a script or style file, raise the `?v=` number in `index.html`, so phones don't keep an old copy. It
   stands in nine places there (each script twice: "preload" at the top, `<script>` at the end); change them all
   together. For a new Android test build, raise the number in `app/BUILD`.
4. New or changed bundled media: push them first, then set `mediaRev` in `config.js` to that commit's full ID and push again.
5. A change to the database goes into `supabase/schema.sql` **and** is applied to the project as a migration.
6. When a round of changes is finished: update `HANDOFF.md`, the Notion page and the Google Drive folder (Robert's
   rule: the newest version in all three places, nothing old beside it).
7. Never put Suno song IDs, secret keys, the setup code or personal data in this public repo. The publishable key in
   `config.js` is the only key that belongs here.

## Known limits

- The repo is public and the bundled songs sit in it, so they can be downloaded. Uploaded songs sit in the server's
  storage, where files open by address; real protection needs private storage with signed links.
- Payments are closed until a business is registered and the provider account is set up (`docs/PAYMENTS.md`). A
  license holder downloads the same MP3 that plays on the site; voice-tagged previews are not built.
- A lawyer has not read the rules pages yet; the shop's two pages stay drafts until then. The Strix security run has
  not happened yet (it costs money: Robert's OK).
- A browser listens in one language at a time, so voice needs one tap to change language (it then remembers).
- The server runs on a free plan: about 150 to 230 uploaded songs fit, and it pauses after a week without visits.
- The lyrics of the bundled songs were written down from the recordings; some words may be wrong. Genres, moods and
  artist names of the bundled songs are proposals until Robert confirms them.
