# Going live: Canzify on canzify.com (Hostinger)

Written on 8 December 2026. The website is finished and waits for its domain. This page is the technical list of
what happens on the day Robert puts it online. The same steps, in Arabic and with every typed text in its own copy
block, are in Notion: the page "Canzify · [Arabic: publish-day steps]" inside the project page, part 1. That sheet is written so that
Claude in Chrome can carry it out in Robert's browser; this page is for whoever works on the code.

Nothing here has been done yet: no domain is bought, nothing is on Hostinger. Every step that costs money stops for
Robert's OK.

## What is ready

- **The site as the host serves it**: the GitHub branch `site`. It holds only the site's own files: the page, its
  styles and scripts, the songs and covers (`media/`), the server settings (`.htaccess`), `plain.js`, `favicon.ico`,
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
| `python3 tests/site_build.py` (25) | The built folder: no stray file, no secret, every song's page, the share card, no word of the switched-off shop, the pages with and without scripts, a mistyped address |
| `python3 tests/hosting.py` (18) | `hosting/.htaccess` on a real Apache: https only, no www, safety headers, no folder listings, nothing hidden served (also not `.git`), file types, songs playable from the middle, the 404 page. Needs `apt-get install apache2`; without it, it says so |
| `python3 tests/launch.py` (36) | The site as visitors get it at launch: free, no shop, accounts, reports, the rules pages |
| `python3 tests/run.py` (70) | The player, the layout on phones, tablets and computers |

Measured on 8 Dec 2026 with Lighthouse (phone, slow network), on the built site behind Apache: home page 94 for
speed, a song's page 98, the privacy page 95; accessibility 100 on eight pages; the page no longer jumps while it
loads (layout shift 0.005).

## The day itself

### 1. The domain (costs money: Robert's OK at the checkout)

canzify.com was free to register on 8 Dec 2026. Hostinger showed on 4 Dec 2026: a .com renews at $19.99 a year;
the first year is cheaper (the price depends on the term chosen and is shown before paying). Register it in the
same Hostinger account as the hosting plan, so the name points to the plan without any DNS work.

### 2. The website on the hosting plan

hPanel > Websites > on the hosting plan: **Create site** > **Custom PHP/HTML website** > the domain `canzify.com` >
**Start empty**. (A plan that allows one website only has no room: that is a cost question for Robert.)

### 3. The files: Git

Websites > the site > **Manage site** > **Advanced** > **Git** > **Connect with GitHub**. Give Hostinger's GitHub
app access to **one repository only**: `robertmonther/velora-`. Choose the repository, then **Branch: `site`**
(not `main`: `main` is the workshop, with tests and notes), **Root directory: `public_html`**, **Deploy**.
Automatic deployment is on by default: every new build of the branch goes online by itself within minutes.

Without GitHub: upload `canzify-site.zip` in the File Manager into `public_html` and extract it there, so that
`index.html` and `.htaccess` sit directly in `public_html`.

No secret goes on Hostinger. The site is plain files; the only key in them is the public one in `config.js`.

### 4. https

Websites > the site > Security > SSL: wait for "Active" (minutes, sometimes hours after the domain was added).
The `.htaccess` sends plain http and `www.` to `https://canzify.com` by itself and leaves `/.well-known/` open for
the certificate.

### 5. The mailbox support@canzify.com

Emails > canzify.com: the free email that comes with the hosting plan (free for the first year; the number of
mailboxes depends on the plan) > Mailboxes > create `support`. Its password is a new secret: it goes to the three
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
account with a second email address, type the code from the email, delete the account again.

### 8. Search engines

Google Search Console: add the domain, confirm it with the TXT record it gives, submit
`https://canzify.com/sitemap.xml`. The pages are already open to search engines (`robots.txt`, no "noindex").

## After that

- The phone app loads songs and covers from canzify.com and makes its shared links with it: nothing to change.
- Changing the site: push to `main`; GitHub rebuilds `site`; Hostinger takes it.
- Opening the shop later: `docs/PAYMENTS.md`. The built pages leave the shop's links out while `sales` is false;
  switching it on builds them back in.
- Business details on the rules pages (`config.js`: `business`) once the business is registered; a lawyer reads the
  texts before anything is sold (`docs/LEGAL.md`).
