# Security checks: 12 November 2026, 22 and 23 December 2026

Robert's rule: every product gets a Strix security test before launch.

**What was done:** a review by hand of the whole site, the database rules, the two payment functions and the phone
app, along the OWASP Top 10 (2025). What it found is fixed and listed below.
**What was not done:** the Strix run itself. Strix needs either Docker plus a paid AI key, or an account on its
cloud service. Neither exists here, and both cost money or need a sign-up, so that step waits for Robert's OK. It
is the last line of this page.

## Second look, 22 December 2026 (the finishing pass)

A second review by hand, along the OWASP Top 10, of everything that changed since the first one, plus a fresh
look at the server and the secrets. Nothing serious was found. What was looked at:

- **Secrets.** A scan of all 63 commits and of the working files: the only key is the publishable Supabase key in
  `config.js`, which is meant to be public. The upload key and every password are outside the repo (Robert's
  secrets page in Notion, his secrets folder in Drive, his email).
- **Personal data in the repo.** Two lines of `HANDOFF.md` named Robert's Gmail addresses. They are out of the file.
  They remain in the history of two old commits: removing them from history would mean rewriting `main` by force,
  which is Robert's call (an address is not a secret; the risk is spam).
- **The server.** The project is healthy; every table has its row rules switched on; Supabase's advisor shows no
  error. The warnings are the ones that were already known (functions that are meant to be public; leaked-password
  protection, a paid-plan feature).
- **The clean app edition** (new). It is enforced where a user cannot reach it: at build time, in the app's own
  files, and again by the pages for songs that come from the server. A song for adults that the server sends is
  dropped before it reaches any list, player or search (`app.js`, `mergeRemote`). The build and the store-bundle
  check both stop when such a song is inside.
- **The app's build script** reads the site's data files by running them in an empty sandbox (`node:vm`) and writes
  them out again as plain data, so nothing but data can travel into the app's files that way.
- **The open-source notices page** shows a text file with `textContent`, never as HTML.
- **The lost-connection line** is fixed text in the page.
- **Packages.** The packages that are shipped inside the app: 0 known vulnerabilities (`npm audit --omit=dev`). The
  build tools had 15 findings; 5 are fixed by newer versions in `package-lock.json`. The 10 left (all from the
  `plist` reader inside Capacitor's command-line tool and its icon tool; "uncontrolled recursion" when reading a
  hostile file) have no fixed version yet. They run only on the build machine, on this repo's own files, and are
  not part of the app.
- **The owner set-up door** (`supabase/functions/owner-setup`) is shut: the owner account exists, so the function
  answers "the owner account already exists" to any code (looked at on the server, 22 Dec). It stays deployed and
  does nothing; its code is stored only as a fingerprint.
- **Rights.** The repository now says in plain words that it is not open source (`LICENSE`, and a line in
  `README.md`); the open parts by other people stay listed in `vendor/THIRD-PARTY-NOTICES.txt`.
- **The old name inside six song files.** The tags of `media/audio/song-06` to `song-11` named an album "Velora"
  and "a Velora license". They now say Canzify. Only those two tag fields changed: the sound is the same, byte for
  byte, and so is each file's size. The tags hold no private ID of the music tool (looked at, 22 Dec), only the
  sentence that the music was made with it.
- **The provenance stamp in five short films** (`media/shorts/song-01` to `song-05`) is left in place on purpose:
  it is the mark that says the music was made by an AI tool, and taking such marks off would be the wrong
  direction (EU AI Act, article 50). It names those songs on the tool's website, so Robert sets those five songs
  to private there (a step on the publish-day page).
- **Still open:** the table "Open, with an owner" below is unchanged, and the Strix run still waits for Robert's OK
  (Docker does not run in the cloud session; the command is at the end of this page).

## Third look, 23 December 2026 (the owner's admin console)

A separate review of the new page `/admin/` and its database part, by a second reviewer that had not written it,
with the skills `owasp-security`, `website-seo-performance` and `penetration-testing-with-strix` (a plan only).
How: the code was read; `supabase/schema.sql` was loaded into a private Postgres 16 and every function was called
as a visitor, a listener, a creator and the owner; the built console was walked in headless Chrome against the
stand-in server, filled with hostile text; Lighthouse ran twice. Nothing touched the real Supabase project or
canzify.com.

**Found and fixed the same day, before anything was applied to the live project:**

1. **An uploader could undo the owner's take-off.** `set_song_listed` put back any song of the caller that was off
   the list, and `admin_set_listed` only set that same status. A song removed after a justified report came back
   with one tap in "My songs". Now who took a song off puts it back: the uploader's switch refuses a song that
   the owner took off (`private.off_by_owner`), the owner's "Put back" refuses a song that its uploader took off,
   and the console says which of the two it is. The live project never had this flaw: it has no
   `admin_set_listed` yet.
2. **The log could keep an email address.** The code writes none by itself, but a reason typed by the owner, or a
   song's title, went in as typed. The log writer now blanks every word that looks like an address, wherever it
   sits in the line (`private.no_address`). It works on the texts themselves, not on the written form of the
   line: a first version did the second, and a song title with a line break and an address in it would then
   have stopped the owner from taking that song off. That was found and corrected before the commit.
3. **The 30-minute password rule had a way round that could not be reached.** A sign-in token without its list of
   steps was judged by the start of its session. Supabase's tokens always carry the list. The fallback is gone:
   such a token is refused.
4. The delete dialog now says that a draft's files stay in the storage until they are removed by hand.
5. The console's own files are found with or without the last slash in its address.

**Tested and true.** Only the owner gets in, on the server: the ten `admin_` functions, `my_reports`,
`close_report` and `set_bundled_hidden` cannot be called by a visitor; a listener, a creator and a token with
owner-looking claims are refused; the private helpers and tables are closed to every API role; every function pins
its `search_path`. The 30-minute rule held for 20 token shapes (a refresh, a recovery link, a magic link or an
invite does not count as the password). Hostile markup and `javascript:` text in every server field created no
element, handler or script, with 0 content-rule violations. The sheets start no cell with a formula character.
The page has no inline script or style and stays out of search engines, the site map and the app's bundle.
Deleting an account refuses the owner, an account with a published song, running Premium and a wrong email.

**Left as it is, on purpose:**

| What | Why it stays for now | Later |
| --- | --- | --- |
| Reports show the email address a person typed in for an answer, also when the owner's password is older than 30 minutes (`my_reports`). | The owner needs it to answer. The same list is on the site's own page (`studio.js`, a file that is also inside the phone app), and it has worked this way since 3 December. | Show the address only after the password is typed again. That changes `my_reports` on the live database (Supabase asks Robert himself), the console and `studio.js` (also inside the app). Build 14 did not take it in for that reason. |
| An owner sign-in left open for more than 30 minutes can still read the numbers, the songs and the reports, take a song off or put it back, and close a report. It cannot open people's accounts or the news list, change a role or delete an account. Every change is in the log. | The 30-minute rule guards other people's accounts, not the daily work. | A second sign-in step for the owner (the rule already counts one), and signing out after a quiet time. |
| The sign-in is kept in the browser storage of the site's address, shared with the public pages. | Both the site and the console forbid inline and foreign scripts. | An own address for the console, and the exact project host in its content rule instead of `https://*.supabase.co`. |
| A song its uploader took off cannot be held off by the owner. | If it comes back and should not be there, the owner takes it off then, and that stays. | Only if outside uploaders ever need it. |
| "Download their data" leaves out the ownership records, payment references, stored files and the log lines about the account. | No sales and no outside uploaders yet. For a full answer to a person, add those by hand from the Supabase dashboard. | Add them to `admin_person` before the shop opens. |
| `report_song` reads the caller's address from the first `X-Forwarded-For` entry, which a caller can set. The limit of 5 reports an hour can be dodged; the limit of 300 a day holds. The console shows the newest 200 reports. | Outside the console; seen in passing, not tested live. | Read `cf-connecting-ip` instead. |
| `/admin/` gets no `X-Robots-Tag` header of its own, and framing is stopped by the host's headers only. | The page itself says noindex, and `hosting/.htaccess` forbids frames for every page. | After go-live, check once that `/admin/` answers with `frame-ancestors 'none'` and `X-Frame-Options: DENY` (`GO-LIVE.md`, step 7). |

**Not tested:** the live project and its real tokens (check once live: open People 31 minutes after signing in; it
must ask for the password), the real host's headers, Strix.

**Speed (Lighthouse 13.9.1, phone, slow network simulated, served locally).** Home page: Performance 78,
Accessibility 100, Best Practices 100, SEO 100. The largest picture shows after 5.2 seconds: the first cover is set
by script, so the browser finds it late. `/admin/`: 86, 100, 100, 54; the low last number is wanted, the page tells
search engines to stay out.

**Speed after the fix, 25 December 2026 (build 14).** The 78 came from a small server that sent the files uncompressed;
the host compresses them. Measured again with compression, the old page and the new one at the same moment. On a phone
line that is really slowed (Lighthouse, "devtools" throttling, 1.6 Mbit/s): Performance 70 before and 88 now, the first
cover after 7.3 seconds before and 3.5 now. With the calculated method, the one Google's PageSpeed page uses, both lie
between 90 and 97 from run to run. The cause was not only the covers: the content rule stands in the page itself, and
Chrome then asks for each script only after the one before it. Now all are asked for at once, in the head
(`index.html`), the covers are real pictures, and the voice files come last. Two checks in `tests/site_build.py` keep it
that way.

**Checked after the fixes:** `tests/admin.py` (48 checks), 110 SQL checks on a local Postgres 16, on the schema
loaded from nothing and on the schema before the change plus the migration `admin_console`; both give the
same 18 function fingerprints and the same schema dump. The live project was only read: the ten tables and three
helpers the change relies on are the same there as in the schema before the change.

**On the live project since 25 December 2026** (Robert approved it): the 18 fingerprints are equal, `admin_overview`
refuses a visitor ("permission denied") and a signed-in account that is not the owner ("Only the owner can do this."),
the four helpers and the log are closed to both. Supabase's security advisor names the ten new functions as callable
by signed-in accounts: that is intended, each one checks for the owner itself.

## Found and fixed

| # | What | Risk | Fix |
| --- | --- | --- | --- |
| 1 | The server sold any song ID that looked right, under the title the browser sent. Someone could pay for a made-up song and get a real-looking certificate with any title on it. | Medium | The server now knows every song it may sell (the uploaded ones and a list of the bundled ones). An unknown song is refused, and certificates always carry the catalogue's own title. |
| 2 | An account with Premium running could be deleted, and the monthly payment would have gone on without an account. | Medium | Deleting is refused while Premium is running, with a plain message (cancel first, or write to us). |
| 3 | The "delete my account" window threw a script error when the server said no, and the button stayed dead. | Low | Fixed. Found by the new check for point 2. |
| 4 | Another site could have shown Canzify inside a frame and tricked clicks onto Pay or Publish. | Medium | The host now sends "nobody may frame this site" (`hosting/.htaccess`, `vercel.json`). This cannot be set from the page itself, so the githack test link does not have it. |
| 5 | The payment window moved under the finger when an error line appeared, so a tap could miss the tick box. | Low | The window no longer redraws while it is being used. |
| 6 | The two payment functions failed silently. | Low | They now write a line to the server log (never a key, never a buyer's details). |
| 7 | The demo banner could have stayed up while real payments were on. | Low | The banner and every "(demo)" label disappear as soon as the server says the shop is open. |
| 8 | The Android app allowed phone backups of its storage, which holds the sign-in. | Low | Backups are switched off for the app. |

## Checked and in order

- **Who may do what (database).** Every table has row rules. Browsers cannot write to any table directly; everything
  goes through functions that check the caller. Money and rights are written only with the server's own key.
  Checked on the real database in tests that were rolled back: a visitor and a signed-in user were each refused for
  every write they should not make. Supabase's own advisor shows no errors; its warnings list the functions that
  are meant to be public.
- **Payments.** Prices never come from the browser. The buyer can only be sent back to the site's own addresses. A
  payment message needs a valid signature and must be fresh; the same message twice gives one license.
- **Text from people** (names, titles, lyrics, license fields) is escaped before it is shown. The page's content rules
  allow scripts only from the site itself, so a stolen sign-in through injected script is unlikely.
- **Secrets.** None in the repo (scanned). The publishable key in `config.js` is meant to be public. The owner setup
  code is stored only as a fingerprint, and ten wrong tries lock it.
- **Files.** Uploads are limited by type, size and folder, and a published song's files cannot be replaced.
- **Libraries.** The site ships its own copies (no scripts from other servers). The phone app's packages: 0 known
  vulnerabilities (`npm audit`, 12 November 2026).
- **The phone app.** No shop inside. Web debugging is off in release builds. Only https.

## Open, with an owner

| What | Who | When |
| --- | --- | --- |
| Password rules on the server: the site asks for 10 characters, but the server's own minimum is still its default. Set it to 10 in Supabase (Authentication, Sign In / Providers, Email). | Robert, in the dashboard (step 2) | Before accounts open to the public |
| "Leaked password protection" is off. It is a paid-plan feature of Supabase. | Money Map decision | With the paid plan |
| No limit on how often one visitor may call the server (sign-up emails are limited by Supabase; the rest is not). | To watch | After launch; a limit at the host or in front of it if misuse shows |
| Sign-up says "this email already has an account". It helps honest users and tells a curious person that an address is registered. | Robert decides | Before launch |
| The build workflows use GitHub's own actions by version name, not by exact fingerprint. | Later | When the repo goes private |
| **The Strix run.** | Robert's OK for the cost | Before the real launch |

## The Strix run, when Robert says go

The plan, written on 23 December 2026. Not run: it needs Docker and a paid AI key.

1. **When and where.** On publish day, when the site is on its address. On Robert's laptop with Docker and an AI key (the open-source tool), or on Strix's cloud (no Docker; it
   first asks for a DNS record that proves the address is his).
2. **Targets.** A fresh copy of this repo at the release commit (Strix may write into the folder) and the site's
   address, which includes `/admin/`.
3. **In scope.** This project's own doors at Supabase: the database functions, sign-in, the `media` storage bucket,
   the `checkout` and `owner-setup` functions, all with the publishable key from `config.js`. Supabase's platform
   itself is out.
4. **Hand it** two test accounts made beforehand on an address Robert owns (one listener, one creator), with their
   passwords in a file outside the repo. Never the owner's password.
5. **Focus.** The `admin_` functions, `my_reports`, `close_report`, `set_bundled_hidden` and `set_song_listed` as a
   visitor, a listener and a creator; the 30-minute rule with refreshed and recovery tokens; the storage rules;
   stored script through names, song fields and report text into the site and `/admin/`; checkout and payment
   messages; the frame headers on `/admin/`.
6. **Out of scope, written into the instruction file.** No denial of service or load. No password guessing beyond
   a few tries. No mass sign-ups or emails. No reading, changing or deleting real people's data: only the two test
   accounts and their test songs. No real payments. A handful of test reports at most. No attack on Supabase, the
   web host, the CDN, GitHub, the payment provider or the stores.

```bash
pipx install strix-agent
export STRIX_LLM="<model id>"; export LLM_API_KEY="<key>"
# the code and the live site together; the scope file lives outside the repo
strix -n -t ./ -t https://canzify.com --scan-mode standard --max-budget 25 --instruction-file ../strix-scope.txt
```

**The cost, said plainly.** The tool is free. The cost is the AI usage of the run, capped by `--max-budget`. The
tool's own examples cap a code-only run at 10 USD, one live site at 20 and several targets at 30. So with a cap of
10 USD, scan the code only (`-t ./`). The code and the live site together need 20 to 30 USD. A run that stops at
its cap is not full coverage; `run.json` says whether it did.

**After.** Read `strix_runs/<run>/penetration_test_report.md` (exit code 2 means findings). Fix, run again, note
the result here, and delete the two test accounts and their uploads. Only the site's own address and this repo may
be scanned.
