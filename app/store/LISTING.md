# Store listing: Canzify (ready to paste)

Last written: 10 December 2026. Nothing has been submitted. Every answer below was taken from the code as it is at
build 12 (`com.canzify.app`, version 1.0.0). Store rules change: read each form again on the day.
Checked on 10 Dec 2026: new apps target Android 16 (API 36) or higher (this one does: `targetSdkVersion = 36`), and a
personal developer account made after 13 Nov 2023 needs a closed test with 12 or more testers who stay in for 14
days in a row before it may apply for production.

Limits: app name 30 characters; Play short description 80; full description 4,000.

## Main store listing (Google Play)

| Field | English (default) | Dutch (nl-NL) |
| --- | --- | --- |
| App name (22) | Canzify: Songs & Radio | Canzify: Songs & Radio |
| Short description | Full songs, lyrics that move with the music, and a radio that never stops. (74) | Hele nummers, meebewegende songteksten en een radio die nooit stopt. (68) |

No "free", "best", "new" or "#1" in the name, and no other company's name in it: Play refuses those.

### Full description, English

Canzify is a catalogue of original songs, played whole and free.

LISTEN
- Every song from start to finish, never a clip.
- Lyrics that move with the music. Tap a line and the song jumps there.
- Jump to a song's parts: intro, verse, chorus.
- Genres, moods and collections: Pop, R&B / Soul, Romantic, Arena Anthems, Slowed and more.

RADIO
- One station that never stops. Everyone hears the same song at the same moment, like a radio in the car.
- A different mood for each part of the day.

ASK FOR A SONG
- Tap the microphone and say a title, a line of the lyrics or a mood ("something romantic"), in English or Arabic.

YOURS
- No account needed to listen. Nothing to buy.
- Share a song as a card, or pick the lyric lines you want to show.
- Songs with explicit lyrics carry an "E" mark, and one switch hides them on your device.
- Report any song from the player or its page.

ABOUT THE MUSIC
The lyrics, the ideas and the design of the songs are written by Canzify's creator. The music and the voices are made with AI (Suno). Every song says so in its credits.

### Full description, Dutch (translated with DeepL)

Canzify is een catalogus met originele nummers, die in hun geheel en gratis worden afgespeeld.

LUISTEREN
- Elk nummer van begin tot eind, nooit een fragment.
- Songteksten die meebewegen met de muziek. Tik op een regel en het nummer springt daarheen.
- Spring naar verschillende delen van een nummer: intro, couplet, refrein.
- Genres, sferen en verzamelingen: pop, R&B/soul, romantisch, arena-anthems, vertraagde nummers en meer.

RADIO
- Eén zender die nooit stopt. Iedereen hoort op hetzelfde moment hetzelfde nummer, net als bij de autoradio.
- Een andere sfeer voor elk moment van de dag.

EEN NUMMER AANVRAGEN
- Tik op de microfoon en zeg een titel, een regel uit de songtekst of een sfeer („iets romantisch"), in het Engels of Arabisch.

VAN JOU
- Geen account nodig om te luisteren. Je hoeft niets te kopen.
- Deel een nummer als een kaartje, of kies de regels uit de songtekst die je wilt laten zien.
- Nummers met expliciete teksten zijn gemarkeerd met een „E"-teken, en met één schakelaar kun je ze op je apparaat verbergen.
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
| (Apple, later) iPhone 6.9" and iPad 13" | `apple-iphone-6.9in-1320x2868/`, `apple-ipad-13in-2064x2752/` |

Real screens of the app (no shop, explicit songs hidden), made on 10 Dec 2026 with `python3 app/store/make_pictures.py`.

### Contact details and links

- Email: support@canzify.com (exists only after the publish day of the website; Play sends a check to it).
- Website: https://canzify.com
- Privacy policy: https://canzify.com/privacy/
- Account deletion (web link Play asks for): https://canzify.com/delete-account/

### App category

Category: **Music & Audio**. Tags: music player, radio, lyrics.

## App content (the "Policy" section of Play Console)

**Privacy policy:** https://canzify.com/privacy/

**Ads:** No, the app has no ads.

**App access:** Most of the app works without an account. To check the account pages, sign in with the reviewer
account: Menu > Sign in. Its email address and password are on the Notion page "Canzify · keys and secrets" (never in
this repo). Instructions for the reviewer:
"Listening needs no account. An account is optional (email address and password); its pages are under Menu, then
Account. The Upload button only appears for the catalogue's owner; the reviewer account is a listener. Nothing is sold
in the app."

**Content rating (IARC questionnaire), honest answers:**
- Category: "All other app types" (music streaming).
- Violence, blood, fear: none.
- Sexuality: song lyrics with sensual and suggestive themes, no nudity in pictures. Answer yes to suggestive or sexual
  references in the content.
- Language: some songs have explicit lyrics (marked "E"). Answer yes to strong language.
- Drugs, alcohol, tobacco, gambling: no gambling; mentions in lyrics, if the form asks, yes only where true.
- User interaction: users cannot talk to each other. Users cannot share content with each other in the app (Share
  hands a link to the phone's own share sheet). No location sharing. No purchases.
- Expected result: a mature rating (PEGI 16 or 18, "Mature 17+" in the US).

**Target audience and content:** 18 and over only. The app is not designed for children, and the store page shows
nothing that appeals to them. (The site lets people make an account from 16; the Play target audience is set to 18+
so the Families rules do not apply.)

**News app:** No.

**Data safety form:**
- Does the app collect or share user data? **Yes** (only when someone makes an account or sends a report).
- Is all data encrypted in transit? **Yes** (HTTPS only).
- Can users ask for their data to be deleted? **Yes**: in the app (Account > Delete my account) and at
  https://canzify.com/delete-account/.
- Collected, not shared, not processed in the background beyond the service:
  - **Personal info, Email address:** optional (account). Purpose: account management, app functionality, developer
    communications (news only with its own yes).
  - **Personal info, Name:** optional (account). Purpose: account management.
  - **App activity, Other user-generated content:** optional (a report about a song: the reason and the words the
    user writes). Purpose: app functionality (dealing with reports).
- Not collected: location, contacts, photos, files, health, financial info, device or other IDs, web history,
  messages, analytics, crash logs.
- Audio: the microphone is used only while the person taps it, to turn speech into text with the phone's own speech
  service (Android's speech recognition). The app itself does not record, keep or send the sound. Answer: audio not
  collected by the app. To check on the day: Google's form help on system speech recognition.
- Shared with third parties: **No** (Supabase and Hostinger are processors that work for us, which the form does not
  count as sharing).

**Government apps, Financial features, Health:** No, none.

**Foreground service (Android 14+ declaration):** The app uses a foreground service of type **media playback**, so
a song or the radio keeps playing when the screen is off or another app is open, with play, pause, next and previous
on the lock screen. The user starts it by pressing Play; it stops when playback stops. Video for the form: the film
`look-a34-store-playback-film.mp4` on the GitHub pre-release `android-test` (or record one: play a song, lock the
phone, show the controls).

**Permissions:** INTERNET; RECORD_AUDIO (voice search, asked the first time the microphone is tapped);
FOREGROUND_SERVICE and FOREGROUND_SERVICE_MEDIA_PLAYBACK (playback in the background).

**AI-generated content:** The songs are the developer's own catalogue, made with an AI music tool; users cannot make
AI content in the app. Every song has a Report button in the player and on its page.

## Production access (after the closed test; Play asks these)

Drafts, to be changed to what really happened in the 14 days:
- How did you recruit testers? Friends, family and followers of the creator's music, invited by message with the
  link to the closed test.
- How easy was it to recruit them? Fairly easy; they were invited one by one.
- How did testers use the app? They played songs, the radio and voice search over 14 days on their own phones.
- What feedback did you get, and what did you change? (Fill in from the testers' answers.)
- Who is the app for? Adults who listen to music on their phone and like full songs with lyrics.
- How is the app valuable to them? Full original songs with lyrics in sync, a radio that never stops, no account
  and nothing to buy.
- How many installs do you expect in the first year? (Robert's estimate.)
- What changes did you make for production? (Fill in.)

## iPhone (later, not now)

Apple asks EUR 99 a year for the developer account. The app is the website inside a native shell, so Apple's rule
4.2 (minimum functionality) is a real risk; its own features (lock-screen controls, voice search, sharing) must be
named in the review notes. Apple's age rating questions changed on 16 Nov 2026 and must be answered by 12 Jan 2027.
