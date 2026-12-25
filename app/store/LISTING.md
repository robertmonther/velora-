# Store listing: Canzify (ready to paste)

Last written: 25 December 2026 (brought to build 14; the store answers stay the same). Nothing has been submitted. Every answer below was taken from the code as it is at
build 14 (`com.canzify.app`, version 1.0.0), which is the **clean edition**: the app carries no song with explicit
lyrics and no song made for adults (Robert's rule of 22 Dec 2026; those songs stay on the website). Today the app
carries 10 songs. Store rules change: read each form again on the day.

Checked on 22 Dec 2026:
- New apps must target Android 16 (API 36). This one does (`targetSdkVersion = 36`).
- A personal developer account made after 13 Nov 2023 needs a closed test with 12 or more testers who stay opted in
  for 14 days in a row before it may apply for production (`TESTERS.md`).
- Google Play's policy on sexual content and profanity (in force since 9 Dec 2026) allows neither in the app nor on
  the store page, and makes no exception for music. That is why the app is the clean edition, and why the texts and
  pictures below show nothing else.
- The developer account costs $25 once.

Limits: app name 30 characters; Play short description 80; full description 4,000.

## Main store listing (Google Play)

| Field | English (default) | Dutch (nl-NL) |
| --- | --- | --- |
| App name (22) | Canzify: Songs & Radio | Canzify: Songs & Radio |
| Short description | Full songs, lyrics that move with the music, and a radio that never stops. (74) | Hele nummers, meebewegende songteksten en een radio die nooit stopt. (68) |

No "free", "best", "new" or "#1" in the name, and no other company's name in it: Play refuses those.

### Full description, English

Canzify is a growing catalogue of original songs, played whole and free.

LISTEN
- Every song from start to finish, never a clip.
- Lyrics that move with the music. Tap a line and the song jumps there.
- Jump to a song's parts: intro, verse, chorus.
- Collections by mood: Arena Anthems, Romantic, Defiant.

RADIO
- One station that never stops. Everyone hears the same song at the same moment, like a radio in the car.
- A different mood for each part of the day.

ASK FOR A SONG
- Tap the microphone and say a title, a line of the lyrics or a mood ("something romantic"), in English or Arabic.

YOURS
- No account needed to listen. Nothing to buy. No ads.
- Share a song with a link.
- Report any song from the player or its page.

ABOUT THE MUSIC
The lyrics, the ideas and the design of the songs are written by Canzify's creator. The music and the voices are made with AI (Suno). Every song says so in its credits.

### Full description, Dutch (translated with DeepL)

Canzify is een steeds groter wordende catalogus met originele nummers, die in hun geheel en gratis te beluisteren zijn.

LUISTEREN
- Elk nummer van begin tot eind, nooit een fragment.
- Songteksten die meebewegen met de muziek. Tik op een regel en het nummer springt daarheen.
- Spring naar verschillende delen van een nummer: intro, couplet, refrein.
- Verzamelingen per sfeer: arena-anthems, romantisch, uitdagend.

RADIO
- Eén zender die nooit stopt. Iedereen hoort op hetzelfde moment hetzelfde nummer, net als bij de autoradio.
- Een andere sfeer voor elk moment van de dag.

EEN NUMMER AANVRAGEN
- Tik op de microfoon en zeg een titel, een regel uit de songtekst of een sfeer („iets romantisch"), in het Engels of Arabisch.

VAN JOU
- Geen account nodig om te luisteren. Je hoeft niets te kopen. Geen advertenties.
- Deel een nummer via een link.
- Meld elk nummer vanuit de speler of via de bijbehorende pagina.

OVER DE MUZIEK
De songteksten, de ideeën en het ontwerp van de nummers zijn geschreven door de maker van Canzify. De muziek en de stemmen zijn gemaakt met AI (Suno). Dit wordt bij elk nummer vermeld in de credits.

### Graphics (in `pictures/`)

| Play asks for | File |
| --- | --- |
| App icon, 512 x 512 PNG | `play-icon-512.png` |
| Feature graphic, 1024 x 500 | `play-feature-graphic-1024x500.png` |
| Phone screenshots (2 to 8) | `play-phone-1080x1920/` (6) |
| 7-inch tablet screenshots | `play-tablet-7in-1200x1920/` (6) |
| 10-inch tablet screenshots | `play-tablet-10in-1600x2560/` (6) |
| Foldable screenshots (an opened fold, upright; Play asks for 3 from April 2027) | `play-foldable-1840x2208/` (6) |
| (Apple, later) iPhone 6.9" and iPad 13" | `apple-iphone-6.9in-1320x2868/`, `apple-ipad-13in-2064x2752/` |

Real screens, made on 25 Dec 2026 with `python3 app/store/make_pictures.py`: the script builds the app's own pages
and photographs exactly that folder, so the pictures show what is inside build 14 (the ten songs, the app's own radio
schedule, no shop). In each folder: 1 home, 2 the player, 3 lyrics, 4 radio, 5 search and browse, 6 a song's page.

If the form asks whether the store pictures were made with AI: the icon and the feature graphic are drawn by a small
script (`make_icons.py`), not by an image generator; the screenshots are real screens, and the song covers that are
visible in them were made with AI tools. Answer what the form asks, truthfully: yes, AI-made covers are visible.

### Contact details and links

- Email: support@canzify.com (exists only after the publish day of the website; Play sends a check to it).
- Website: https://canzify.com
- Privacy policy: https://canzify.com/privacy/
- Account deletion (web link Play asks for): https://canzify.com/delete-account/

The website must be live before the store page is sent in: Play opens these three addresses.

### App category

Category: **Music & Audio**. Tags: music player, radio, lyrics.

## The developer account (before anything else)

- **Account type:** personal (Robert's answer of 3 Dec 2026). Identity check with a passport or ID card, and a phone
  with Android to confirm the account.
- **Trader or not (EU law, asked when the account is made).** Robert decides; this page only gives the facts. A
  "trader" is someone who offers the app as part of a business or a profession. A person who gives away a free app
  with no ads and no sales, as a private project, is "not a trader". For a personal account that says "trader",
  Google shows the address and the phone number on the store page (for everyone, from 1 March 2027); for "not a
  trader" it shows the email address and the country only. A wrong statement can get the app removed. At launch the
  app is free, without ads, and nothing is sold in it, and no business is registered; the day licenses are sold on
  the website, or a business is registered, the statement must be changed to "trader" (and an organisation account
  becomes the better home for the app).

## App content (the "Policy" section of Play Console)

**Privacy policy:** https://canzify.com/privacy/

**Ads:** No, the app has no ads.

**App access:** Most of the app works without an account. To check the account pages, sign in with the reviewer
account: Menu > Sign in. Its email address and password are on the Notion page "Canzify · keys and secrets" (never in
this repo). Instructions for the reviewer:
"Listening needs no account. An account is optional (email address and password). To sign in: Menu, then Sign in.
When signed in, the account page is at Menu, then Settings, then Open my account. Deleting the account is on that
page, under 'Leaving, or a break'. The Upload button only appears for the catalogue's owner; the reviewer account is
a listener. Nothing is sold in the app."

The reviewer account exists on the server and is confirmed (checked 23 Dec 2026).

**Content rating (IARC questionnaire), honest answers for what the app carries:**
- Category: "All other app types" (a music player with its own catalogue). If the form offers a closer one for
  music streaming, take that and answer the same.
- Violence, blood, fear: no pictures and no sounds of violence. A few lyrics mention it in words, not graphic
  ("Where they burned up a man" in If We Burn, "Where the guns got fed first" in Those Billions). If the form asks
  about violence that is only mentioned or described in words, answer yes, mild.
- Sexuality and nudity: none. The app has no song made for adults; covers show no nudity.
- Language: none. The app has no song with explicit lyrics (checked: no profanity in the lyrics of the ten songs).
- Drugs, alcohol, tobacco: none. Gambling: none.
- User interaction: users cannot talk to each other. Users cannot share content with each other in the app (Share
  hands a link to the phone's own share sheet). No location sharing. No purchases.
- Does the app give unrestricted access to the internet? No: it shows only its own catalogue.
- Expected result: the lowest rating (PEGI 3, "Everyone" in the US), or one step above it if the form counts
  violence that is only mentioned in lyrics. If the result is higher than that, read the questions again before
  accepting it.
- The rating is for the app. The website is not part of it.

**Target audience and content:** 18 and over only. The app is not designed for children, and the store page shows
nothing that appeals to them. (Accounts are for people of 16 and older; listening needs no account. With no age group
under 13 chosen, the Families rules do not apply.) "Could the store page appeal to children by mistake?": No.

**News app:** No.

**Data safety form:**
- Does the app collect or share user data? **Yes** (only when someone makes an account or sends a report).
- Is all data encrypted in transit? **Yes** (HTTPS only).
- Can users ask for their data to be deleted? **Yes**: in the app (Menu > Settings > Open my account > Delete my
  account) and at https://canzify.com/delete-account/.
- Collected, not shared, not processed in the background beyond the service:
  - **Personal info, Email address:** optional (an account; or typed into a report by someone who wants an
    answer). Purpose: account management, app functionality, developer communications (news only with its own yes).
  - **Personal info, Name:** optional (account). Purpose: account management.
  - **App activity, Other user-generated content:** optional (a report about a song: the reason and the words the
    user writes; a report sent while signed in is kept with the account until the account is deleted). Purpose: app
    functionality (dealing with reports).
- Not collected: location, contacts, photos, files, health, financial info, device or other IDs, web history,
  messages, analytics, crash logs.
- Audio: the microphone is used only while the person taps it, to turn speech into text with the phone's own speech
  service (Android's speech recognition). The app itself does not record, keep or send the sound. Answer: audio not
  collected by the app. To check on the day: Google's form help on system speech recognition.
- Shared with third parties: **No** (Supabase and Hostinger are processors that work for us, which the form does not
  count as sharing).
- What stays on the phone only (not "collected"): the songs played recently, hidden songs, the voice language.

**Government apps:** No. **Financial features:** none (the form must be filled in even so: "My app doesn't provide
any financial features"). **Health:** none (the form must be filled in even so: no health features).

**Foreground service (Android 14+ declaration):** The app uses a foreground service of type **media playback**, so
a song or the radio keeps playing when the screen is off or another app is open, with play, pause, next and previous
on the lock screen. The user starts it by pressing Play. It stays while a song is playing or paused, so the
lock-screen controls can start the song again, and it ends when the app is closed. The form asks for a
description (the sentences above) and a link to a video: the film `look-a36-store-playback-film.mp4`, made by
the emulator check of build 14 on Android 16 (20 seconds: a song plays, the notification shade shows the media
controls, the song goes on), is among the files of the GitHub pre-release "android-test"; a copy named
`canzify-playback-film-build14.mp4` is in the Drive folder "Velora". Robert shares that Drive file by link on the day
and pastes the link into the form (or records one on a phone: play a song, lock the phone, show the controls).

**Permissions:** INTERNET; RECORD_AUDIO (voice search: the app first says in one line what the microphone is for, and
the phone asks after a tap on the mic there);
FOREGROUND_SERVICE and FOREGROUND_SERVICE_MEDIA_PLAYBACK (playback in the background). Nothing else: no location, no
contacts, no storage, no notifications permission, no advertising ID.

**AI-generated content:** The songs are the developer's own catalogue, made with an AI music tool; users cannot make
AI content in the app. Every song has a Report button in the player and on its page, and its credits say what the AI
made.

**App signing:** Play App Signing (Google keeps the app signing key). The bundle is signed with our upload key; its
certificate's SHA-256 starts with `1D:CC:65:55`.

## Open before the listing is sent (from the stores review of 23 Dec 2026)

1. **Robert decides: five songs shaped like a well-known song.** `docs/LEGAL.md` (question 3 for the lawyer) names
   Count to Three, If We Burn, The Skeleton Key and Lose Our Fear as following the shape and some phrases of "The
   Hanging Tree". Those Billions has the same verse shape. All five are among the ten songs of the app, the text
   above says "original songs", and the screenshots show The Skeleton Key. Google Play removes apps on a rights
   complaint. Two ways, both without a new build: get the lawyer's answer for store publishing too and keep them; or
   take them off for everyone from the owner's admin console (Songs > Take off, see `docs/ADMIN.md`; they come back
   with Put back), which leaves five songs, and then make the screenshots again (`make_pictures.py`).
2. **The links on the store page need the live website.** The privacy policy, the delete-account page and
   support@canzify.com work only after `docs/GO-LIVE.md`, steps 1 to 6.
3. **Optional, later: a caption on each screenshot.** Suggested: "Every song, whole." / "Tap play. No account." /
   "Lyrics that move with the music." / "A radio that never stops." / "Ask for a song by voice." / "Share any song
   with a link."

What the review corrected in this file: the collections the app really shows (a collection appears from two songs
up), sharing (the Android app shares a title and a link, not a card), the path to the account page and to deleting
the account, the words about violence in lyrics, the Data safety lines about reports, and when the playback service
ends.

## Production access (after the closed test; Play asks these)

Drafts, to be changed to what really happened in the 14 days:
- How did you recruit testers? Friends, family and followers of the creator's music, invited by message with the
  link to the closed test.
- How easy was it to recruit them? Fairly easy; they were invited one by one.
- How did testers use the app? They played songs, the radio and voice search over 14 days on their own phones.
- What feedback did you get, and what did you change? (Fill in from the testers' answers, `TESTERS.md`.)
- Who is the app for? Adults who listen to music on their phone and like full songs with lyrics.
- How is the app valuable to them? Full original songs with lyrics in sync, a radio that never stops, no account
  and nothing to buy.
- How many installs do you expect in the first year? (Robert's estimate.)
- What changes did you make for production? (Fill in.)

## iPhone (later, not now)

The iPhone app is ready in code and is the same clean edition. What is left for its upload day is listed in
`../README.md` ("iPhone: what is left"). In short: the Apple Developer Program (EUR 99 a year), signing and upload
from a Mac or a cloud Mac, the App Privacy answers (the same facts as the Data safety form above), the age rating
questions (answered for the ten songs: nothing to declare), the trader statement for the EU, and review notes that
name the native parts (lock-screen controls, background play, voice search, sharing), because the app is the website
inside a native shell and Apple's rule 4.2 (minimum functionality) is a real risk.
