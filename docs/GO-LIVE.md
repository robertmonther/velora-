# Going live: Canzify on canzify.com (Hostinger)

Written on 8 December 2026, brought up to date on 25 December 2026. The website is finished and waits for its
domain. This page is the technical list of
what happens on the day Robert puts it online. The same steps, in Arabic and with every typed text in its own copy
block, are in Notion: the page "Canzify · [Arabic: publish-day steps]" inside the project page, part 1 (part 2 is
the Android app on Google Play, part 3 the iPhone). That sheet is written so that Claude in Chrome can carry it out in
Robert's browser; this page is for whoever works on the code.

Nothing here has been done yet: no domain is bought, nothing is on Hostinger. Every step that costs money stops for
Robert's OK.

## What is ready

- **The site as the host serves it**: the GitHub branch `site`. It holds only the site's own files: the page, its
  styles and scripts, the songs and covers (`media/`), the server settings (`.htaccess`), `plain.js`, `favicon.ico`, the
  file that lets the Android app open song links (`.well-known/assetlinks.json`),
  a plain page for every song and every help and rules page, `sitemap.xml`, `robots.txt`, `404.html`. GitHub rebuilds
  it after every change on `main` (`.github/workflows/site.yml`, which runs `scripts/build_site.py --media`).
- **By hand**: `python3 scripts/build_site.py --media --zip` gives `dist/canzify-site.zip` (about 134 MB).
- **A test copy that is online now**: https://canzify-preview-robertmonther.vercel.app (search engines are kept out
  of it). It does not update by itself: see HANDOFF.md.
- **The server** (Supabase, project "velora", Frankfurt): accounts, reports, uploads for the owner; the shop is
  there and switched off. A daily request keeps the free project awake (`.github/workflows/keep-awake.yml`).
- `config.js` already names the address: `siteUrl: "https://canzify.com"`.

## What the checks cover (run them before a change goes online)

| Check | What it looks at |
| --- | --- |
| `python3 tests/site_build.py` (30) | The built folder: no stray file, no secret, every song's page, the share card, no word of the switched-off shop, the pages with and without scripts, a mistyped address |
| `python3 tests/hosting.py` (19) | `hosting/.htaccess` on a real Apache: https only, no www, safety headers, no folder listings, nothing hidden served (also not `.git`), file types, songs playable from the middle, the 404 page. Needs `apt-get install apache2`; without it, it says so |
| `python3 tests/launch.py` (36) | The site as visitors get it at launch: free, no shop, accounts, reports, the rules pages |
| `python3 tests/admin.py` (48) | The owner's console at `/admin/`: who gets in, every section, the password asked again, small and wide screens |
| `python3 tests/run.py` (71) | The player, the layout on phones, tablets and computers |
| `python3 tests/app_clean.py` (37) | The phone app's edition: no song for adults reaches it, by two locks; the website still shows all of them |

Measured on 8 Dec 2026 with Lighthouse (phone, slow network), on the built site behind Apache: home page 94 for
speed, a song's page 98, the privacy page 95; accessibility 100 on eight pages; the page no longer jumps while it
loads (layout shift 0.005). On 25 Dec 2026 the page learned to ask for its files side by side: on a phone line that is
really slowed, the first cover shows after 3.5 seconds instead of 7.3 (`SECURITY.md`, "Speed after the fix").

## Before the day

1. **The work on `main`: done** (Robert's word of 25 Dec). The branch `site` is built from `main`; look once that the last
   "Site build" run is green.
2. **The name.** A web search on 22 Dec found no app, company or trademark called Canzify; the official registers
   could not be reached from the build machine. Before the domain is paid for, Robert searches the name in TMview,
   EUIPO, BOIP and USPTO (free; the addresses are on the Notion sheet). `kanzify.com` was registered on 18 Oct 2026
   and shows no website.
3. **Five songs on Suno.** The short films of songs 1 to 5 carry Suno's provenance stamp, which names the song's
   page there. The stamp stays (it is the mark that says the music is AI-made); Robert sets those five songs to
   private in his Suno account.
4. **Strix** (optional, costs money: a paid AI key, cap USD 10, and a machine with Docker). Not run so far.

## The day itself

### 1. The domain (costs money: Robert's OK at the checkout)

canzify.com was free to register on 22 Dec 2026 (so was canzify.app). Hostinger showed on 22 Dec 2026, in US
dollars and before tax: a .com costs $9.99 for the first year plus a $0.20 fee, and renews at $19.99 plus $0.20 a
year. The final price is shown before paying. Register it in the same Hostinger account as the hosting plan, so the
name points to the plan without any DNS work.

### 2. The website on the hosting plan

hPanel > Websites > on the hosting plan: **Create site** > **Custom PHP/HTML website** > the domain `canzify.com` >
**Start empty**. (A plan that allows one website only has no room: that is a cost question for Robert.)

### 3. The files: Git

Websites > the site > **Manage site** > **Advanced** > **Git** > **Connect with GitHub**. Give Hostinger's GitHub
app access to **one repository only**: `robertmonther/velora-`. Choose the repository, then **Branch: `site`**
(not `main`: `main` is the workshop, with tests and notes), **Root directory: `public_html`**, **Deploy**.
Automatic deployment is on by default: every new build of the branch goes online by itself within minutes.

Without GitHub: upload `canzify-site.zip` in the File Manager into `public_html` and extract it there, so that
`index.html`, `.htaccess` and the hidden folder `.well-known` sit directly in `public_html`.

No secret goes on Hostinger. The site is plain files; the only key in them is the public one in `config.js`.

### 4. https

Websites > the site > Security > SSL: wait for "Active" (minutes, sometimes hours after the domain was added).
The `.htaccess` sends plain http and `www.` to `https://canzify.com` by itself and leaves `/.well-known/` open for
the certificate.

### 5. The mailbox support@canzify.com

Emails > canzify.com: the free email that comes with the hosting plan (a one-year trial with a 1 GB mailbox;
after that year it is paid) > Mailboxes > create `support`. Its password is a new secret: it goes to the three
places for secrets (Notion, Drive, email), never into this repo. Domain settings: MX, SPF and DKIM connected
(Custom DKIM > Generate). Add a DMARC record (TXT, name `_dmarc`, value `v=DMARC1; p=none; rua=mailto:support@canzify.com`).
The free mailbox sends about 100 emails a day: enough for sign-up codes at the start; more than that needs a paid
mailbox or a sending service.

### 6. Supabase dashboard (project "velora")

1. Authentication > URL Configuration: **Site URL** `https://canzify.com`; **Redirect URLs** `https://canzify.com/**`
   (keep the preview address there while it is used for testing).
2. Authentication > Emails > SMTP Settings > Enable custom SMTP: host `smtp.hostinger.com`, port `465`, user and
   sender `support@canzify.com`, sender name `Canzify`, the mailbox's password. Without this step sign-up does not
   work for the public: Supabase's own sender only reaches the project's team and sends a few emails an hour.
3. Authentication > Emails > Templates: "Confirm signup" and "Reset password" carry the code, `{{ .Token }}`. The
   site asks for that code (`backend.js`: `verifyOtp`). The texts are in the Notion sheet.
4. Authentication > Sign In / Providers > Email: minimum password length 10 (`config.js`: `accounts.minPassword`).
5. Authentication > Rate Limits: emails per hour not above what the mailbox may send.
6. Organization > Legal documents: sign the data processing agreement (free).
7. "Leaked password protection" belongs to the paid plan: left off, and said here so nobody looks for it.

### 7. Look at it

On a phone and a computer: `https://canzify.com` (a song plays, the radio plays), `/privacy/`, `/terms/`,
`/support/`, `/delete-account/`, a song's own address, `http://` and `www.` end on `https://canzify.com`. Create an
account with a second email address, type the code from the email, delete the account again. Then open
`https://canzify.com/admin/` and sign in with the owner account: the console's first screen must show its numbers
(`ADMIN.md`; if it says that its server part is missing, the one-time database step there is still open). Two
things to check once on the real site (`SECURITY.md`, the third look): open People 31 minutes after signing in, it
must ask for the password again; and the answer for `/admin/` must carry `frame-ancestors 'none'` and
`X-Frame-Options: DENY` (the browser's developer tools, Network, the page's response headers). And
`https://canzify.com/.well-known/assetlinks.json` must open and name `com.canzify.app`: the phone reads it when the app is
installed. If it is missing, the hidden folder `.well-known` was left behind on the way to `public_html`.

### 8. The Android app's song links (after the app is on Google Play)

A song's link opens in the app only when the website names the certificate the installed app is signed with. Our own
upload certificate is already in `hosting/.well-known/assetlinks.json`. Google signs what people install with **its own**
key, which exists only after the first upload:

1. Play Console > the app > the page **Play app signing** (Google moves it: in 2026 its help says Protected with Play > Play
   Store distribution; older guides say App integrity): copy the **SHA-256** of the "App signing key certificate" (public
   information, no secret).
2. Add it as a second line under `sha256_cert_fingerprints` in `hosting/.well-known/assetlinks.json`, push to `main`; GitHub
   builds `site`, Hostinger takes it. `python3 tests/site_build.py` checks the form of the line.
3. `https://canzify.com/.well-known/assetlinks.json` must show both lines, without a redirect.
4. A phone asks the website when it installs the app. A tester who had the app before step 2 gets it with the next update,
   or after installing it again. Until then the link simply opens in the browser: nothing is broken.

The same page in Play Console (Grow users > Deep links) shows whether Google found the file.

### 9. Search engines

Google Search Console: add the domain, confirm it with the TXT record it gives, submit
`https://canzify.com/sitemap.xml`. The pages are already open to search engines (`robots.txt`, no "noindex").

## After that

- The phone app loads songs and covers from canzify.com as soon as `https://canzify.com/media/ok.png` answers
  (until then from a pinned copy on a public file network), and makes its shared links with it: nothing to change.
- The phone app itself: `app/README.md` (builds, signing, what is left for the iPhone) and `app/store/LISTING.md`
  (every text and answer for Google Play). The file for the store is build 14, the clean edition with ten songs.
  Build 12 carries all 25 songs and must never be uploaded to a store.
- Changing the site: push to `main`; GitHub rebuilds `site`; Hostinger takes it.
- Opening the shop later: `docs/PAYMENTS.md`. The built pages leave the shop's links out while `sales` is false;
  switching it on builds them back in.
- Business details on the rules pages (`config.js`: `business`) once the business is registered; a lawyer reads the
  texts before anything is sold (`docs/LEGAL.md`).
