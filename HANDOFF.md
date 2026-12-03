# HANDOFF: publish readiness (Canzify, formerly "Velora")

This file is the memory of the publish-readiness work. A new session that knows nothing reads this first and
continues from the first stage that is not "done". Do not redo a finished stage.

- **The job:** Robert's "publish readiness" message (Notion page "Launch Pitfalls", whose title starts in Arabic; section 10 holds the full instructions).
  The app leaves this work 100% ready: a signed Android file (AAB) for Google Play, the iPhone version ready in code,
  the website ready for its domain on Hostinger. When Robert has the money he opens the accounts and uploads, nothing else.
- **Robert's answers** (Notion page "Velora: song library site", section "Publish readiness: Robert's answers (3 Dec 2026)"):
  name **Canzify**, domain **canzify.com**, package **com.canzify.app**, support **support@canzify.com**, ordinary
  Hostinger web hosting, Google Play on his personal account first, free at launch, payments built and switched off
  (he opens Stripe and taxes himself later). By voice on 3 Dec: explicit songs stay in the Play version with the "E"
  mark and the switch in Settings, like Spotify; the content rating is answered honestly.
- **Robert's rule for this session:** work without coming back to him until it is finished; settle obvious things
  yourself and write them in Notion; ask only a real decision that is in neither Notion nor the code.
- Started: 3 December 2026, 14:20 (Amsterdam). Session: Claude (cloud). Code at the start: `main` d27ec10.

## Where things are

| What | Where |
| --- | --- |
| Code | github.com/robertmonther/velora- , branch `main` (the repo keeps its old name; renaming it would break old links) |
| Project page | Notion "Velora: song library site" (child of "Music World") |
| Pitfalls page | Notion "Launch Pitfalls" (the title starts in Arabic): https://app.notion.com/p/425b248bc67f818da4a0e40809bd970d |
| Drive | folder "Velora" (id 1AIikZCO1OX5y8YV2HC1ZV5MoqSD2-99Y) |
| Server | Supabase project "velora" (jbnburfenipnpruhqyst, Frankfurt, free plan) |
| Preview | Vercel project "velora-preview" (team robertmonther) |

## What this machine can and cannot do (found on 3 Dec)

- It can: edit, run the checks (Chrome + Playwright are here), push to GitHub, call GitHub's REST API, download
  release files, use the Supabase, Vercel, Notion, Drive and Gmail connectors, sign files (JDK 21: keytool, jarsigner).
- It cannot: build Android here (Google's SDK host is blocked), download GitHub Actions *artifacts* (blob storage is
  blocked), run Docker or Strix, reach Hostinger (its connector needs Robert to sign in again).
- So: **GitHub builds the release bundle unsigned and attaches it to the pre-release `android-test`; this machine
  downloads it and signs it with the upload key.** The upload key never touches GitHub (Robert's rule).

## Stages

| # | Stage | Status |
| --- | --- | --- |
| 1 | Read everything, audit against the pitfalls page, write this map | **done** |
| 2 | Name and identity: Canzify everywhere a person sees it; `com.canzify.app`; canzify.com; support@canzify.com | not started |
| 3 | Pitfalls: everything that blocks publishing (list below) | not started |
| 4 | Website: built for Hostinger, static legal pages, SEO and share card, preview link | not started |
| 5 | Android: release bundle on GitHub, emulator checks, signed AAB | not started |
| 6 | iPhone: ready in code, builds on GitHub, list for upload day | not started |
| 7 | Store listing (icon, feature graphic, real screenshots, texts EN + NL, Data safety, rating) and the 12-tester kit | not started |
| 8 | Keys and secrets in Drive, Notion and email | not started |
| 9 | Final check (security, all screen sizes, every link), then GitHub + Notion + Drive in one version, delivery | not started |

## The audit (stage 1): what the pitfalls page asks, and where the app stands

**In order already**
- No payments inside the app (`config.js` `app.sales:false`); no third-party sign-in (email + password only), so
  "Sign in with Apple" is not required; account deletion inside the app (two steps); listening needs no account.
- Row rules on every table, no secret key in the front end, second-account test done (20 Nov). No tracking, no
  analytics, no advertising cookies, so no cookie banner is needed (written on the privacy page).
- Target API 36, compile SDK 36; no native libraries, so 16 KB page size is met by construction (to confirm on the AAB).
- English only on screen; one layout for phones, tablets and computers (70 checks pass here).
- No outside AI service receives personal data (voice uses the phone's own speech service), so no AI consent screen.

**Blocks publishing (stage 3)**
1. The site runs as a *demo shop* (`demo:true`: preview banner, example prices, a checkout that charges nothing).
   Launch is free with payments off, so the shop is hidden on the web too, not shown as a demo.
2. "Coming soon" wording in six places (lyrics, videos, shorts, accounts, uploads, licensing). The pitfalls page: remove.
3. The Upload button is shown to everyone but only the owner may upload ("creators come later"): a dead end for
   every other person and for a store reviewer. Shown only to accounts that can upload.
4. Legal pages exist only inside the app (`#/privacy`). Google Play needs real web addresses: privacy, terms,
   support, and a page to ask for account deletion. Built as static pages from the same text.
5. No support page, no working contact address on the pages (`business.email` empty).
6. No Report button on songs (AI-made content; and both stores ask for it once others upload).
7. No "take a break" next to "delete my account" (Robert's rule, section 4c of the pitfalls page).
8. Sign-up records no time and version of the agreement (legal list item 19).
9. Privacy page does not name every helper (the media CDN) or the retention of reports; no word on AI training.
10. Android: music can stop when the screen is off (no playback service). A music app needs one.
11. The app loads songs from a public CDN pinned to this repo; at launch it must load them from canzify.com.
12. The server (Supabase free plan) was found paused on 3 Dec after 13 days without visits. Restored; needs a keep-awake.

**Protects from loss / raises quality (after the blockers)**
- Speed list of 20 Nov: covers load only when on screen; skeleton loading.
- Share links that show the song's own cover and title when sent (a small static page per song).
- A written word before the phone asks for the microphone.

**Not applicable, and why**
- Restore purchases, In-App Purchase, subscription cancel link: nothing is sold in the app.
- Cookie banner: nothing is stored that needs consent.
- Withdrawal button (herroepingsknop), refund policy: the shop is closed; the texts come back with it.
- Block a user: people cannot post or talk; "hide this song on this device" and Report cover AI content.
- Daily limit per user and AI spend cap: no paid AI or SMS service is called.
- It is a wrapped website (WebView, Capacitor). Said plainly to Robert: Google Play accepts this for one's own
  content; Apple's guideline 4.2 is the risk for the iPhone later. Native parts: voice, share sheet, background
  playback with lock-screen controls.

## Decisions made alone (obvious ones), with the reason

See the Notion project page, section "Publish readiness: what Claude decided (3 Dec 2026)". Each is one switch in
`config.js` and can be turned back.

## Log

- 3 Dec 14:20 to 15:10: read both Notion pages, the Music World page, the repo, memory. Baseline: `tests/run.py` 70 of 70.
  Supabase project restored from pause. Map written.

## Next step, exactly

Stage 2: put the name and addresses in `config.js` (`siteName`, `siteUrl`, `support`), replace the visible "Velora"
in the site files, rename the Android and iPhone projects to `com.canzify.app`, update the checks, run them, push.
