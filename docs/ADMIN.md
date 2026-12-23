# The owner's admin console

Last written: 23 December 2026.

The console is the back room of Canzify, for one person: the catalogue's owner. It is one page of the website,
`/admin/` (on the real site: `https://canzify.com/admin/`). It is **not** inside the store app: a back room for one
person inside a store app is a hidden feature for the stores' reviewers, and every change to it would need a new
build. On a phone it is added to the home screen and opens like an app.

## Open it

1. Open `/admin/` on the site, on a phone or a computer. The address also works without the last slash.
2. Sign in with the owner account: the same email address and password that upload songs on the site.
3. On a phone: the browser's menu, "Add to Home screen". The console then opens like an app, with the sign-in
   remembered.

Anyone else sees the sign-in form, or, when signed in with another account, "This page is for the owner". The page
tells search engines to stay out, and it is in neither the site map nor `robots.txt`.

## The five sections

| Section | What the owner sees | What the owner can do |
| --- | --- | --- |
| Today | Open reports, songs on the website, songs in the app, accounts, the news list, the shop's state; what needs the owner; whether the server, the song list, a cover and the pages the stores ask for all answer; the last five changes | Go to what needs a decision; "Check again" |
| Reports | Every report about a song: the song, the reason, the words, the contact if one was given | Take the song off everywhere; mark as dealt with, with a note; open again; copy the contact |
| Songs | Every song, with what the app carries, what is only on the website, what is taken off, what was uploaded | Take off (with a reason) and put back; find a song; go to the upload page |
| People | Accounts, newest first: name, role, confirmed or not, news or not | Make creator, back to listener; download a person's data; delete an account; copy the email; the news list as text or as a file; all accounts as a file |
| Tools | Shortcuts to the site, the upload page, the server, GitHub, the hosting, Play Console and App Store Connect; the shop's state and prices; the log | Read what was changed from this console (the newest 100 lines) |

A song that is taken off disappears from the website and from the app for everyone, the next time they open
Canzify, with no new app version. "Put back" brings it back.

**Who took a song off puts it back.** An uploaded song that the owner took off stays off: its uploader cannot put
it back. A song that its uploader took off shows as "Taken off by its uploader" and has no "Put back" here: the
uploader may have withdrawn it. If such a song comes back and should not be there, take it off then; that stays.

## The password, once more

Looking at other people's accounts, the news list, a person's data, a role change and deleting an account want the
password typed in the last 30 minutes. If it is older, the console asks for it and then goes on. Reports and songs do
not ask: they hold no other person's account. A report does show the email address its sender typed in for an
answer; that one address is shown without asking again (see `SECURITY.md`, the third look).

## What it does not do, on purpose

- **No switch for the shop.** Opening it needs a payment provider and the steps in `PAYMENTS.md`.
- **No site notice, footer links or upload switch.** Those live in files that are also inside the app, so they are
  a new app version, not a button.
- **An account with songs on record is not deleted.** Its ownership records cannot be removed. Take its songs off
  the list and set the account back to listener instead.
- **An account that still pays for Premium is not deleted.** Stop the payment at the provider first.
- **The owner account cannot be deleted or changed from here.**
- **Files of a deleted draft stay in storage** until they are removed in the Supabase dashboard (Storage).
- **"Download their data" is not everything that is kept.** It holds the account, the profile, the songs, the
  artist names and the reports the person sent. It leaves out the ownership records, payment references, stored
  files and the log lines about the account: for a full answer, add those from the Supabase dashboard.
- **A song its uploader took off cannot be held off from here.** See "Who took a song off puts it back" above.
- **New songs** go in through the site's upload page, with the same account. The console links to it.

## The database part (one time)

The console's server part is in `supabase/schema.sql` (the section "The owner's admin console"): a private log,
four private helpers and ten functions whose names begin with `admin_`. Each function checks on the server that the
caller is the owner; the page itself decides nothing.

**State on 23 December 2026: not on the live project yet.** The change waits, whole, in
`supabase/pending/admin_console.sql`, which also says what it does and how to check it. It only adds things; it
deletes no table, no column and no row. Until it is applied, the console lets the owner sign in and then says that
its server part is missing.

To apply it, one of:
- Claude applies that file as the migration `admin_console` with the Supabase tool; Supabase then asks Robert to
  confirm, and he presses approve.
- By hand: Supabase dashboard, project "velora", SQL Editor, paste the whole file, Run.

Afterwards: run the check at the end of that file (18 lines must match), delete the file, and write it in
`HANDOFF.md`.

The same file also carries one line for privacy (an account that is deleted no longer leaves the email address its
person typed into a report) and one check in the uploader's own switch (it cannot undo the owner's take-off).

## How it is protected

- The page holds no secret. It uses the site's public key, like every visitor's browser.
- Every function runs its own owner check in the database, so calling a function without the page gives the same
  refusal: "Only the owner can do this."
- The log (`private.admin_log`) can be read only through the console. It keeps what was done and when, and never an
  email address: a word that looks like one, in a reason or a title, is blanked before the line is kept.
- The reason typed when a song is taken off stays in that private log. It does not go into a song's public record.
- The page builds everything as text, so words typed by a visitor into a report cannot become part of the page. Its
  own content rule allows scripts and styles from the site only.
- `hosting/.htaccess` already forbids other sites to put Canzify's pages in a frame; that covers this page too.

## How it is checked

- `tests/admin.py`: a visitor, a listener and the owner; every section; the password asked again; phones of 320
  and 390 pixels, a wide screen, the keyboard; a server that was never given the database part; the page's own
  files are found from `/admin` as well as from `/admin/`; who took a song off puts it back; no address in the log.
- `tests/site_build.py`: the page is in the website's folder, closed to search engines, and not in the app's bundle.
- `tests/fake_backend.py` answers the admin functions the way the database does.
- On a local Postgres: the schema loads from nothing; 110 SQL checks for who is refused, the password rule and the log;
  the schema before the change plus the pending file gives exactly `supabase/schema.sql`.

## To take it away

Delete the folder `admin/` from the website's files (and its name from `FOLDERS` in `scripts/build_site.py`). The
database functions can stay: without the page they still refuse everyone but the owner.
