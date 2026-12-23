# The closed test: 12 testers for 14 days

Google Play asks a new personal developer account for a closed test before the app may go to everyone: at least 12
testers, opted in for 14 days in a row (checked on 22 Dec 2026). A tester who leaves and joins again starts their 14
days again, so invite 15 to 20 people. Testers must also really use the app, not only install it.

What they test is build 13, the clean edition: ten songs, none with explicit lyrics and none made for adults.

The kit has three parts: the invitation (Arabic, English, Dutch), the feedback questions (the same three languages)
and the sheet that collects the answers. The Arabic texts are on the Notion publish-day page and in its Drive twin
(this repo holds English text only; the Dutch below is the one exception, as store text).

## The 14 days, day by day

| Day | What Robert does |
| --- | --- |
| Before, once | The website, the mailbox and the sign-up emails must work first (`docs/GO-LIVE.md`, steps 1 to 6). Without them no code arrives when a tester makes an account, and the store page's privacy and delete-account links open nothing. Then, on one real Android phone: make an account, type the code from the email, delete the account. The reviewer account already exists and is confirmed (checked 23 Dec 2026). |
| Before | Collect 15 to 20 Gmail addresses (the ones on the testers' Android phones). Ask each person first. |
| 0 | Put the addresses on the tester list, roll the release out to the closed track, send the invitation with the link. |
| 1 to 2 | Play Console shows how many testers have joined. Remind the ones who have not. The 14 days count from the day the 12th has joined. |
| 4 to 5 | Send the feedback questions. Write each answer into the sheet. |
| 7 | One friendly reminder: open the app once more, try the radio and the microphone. |
| 10 | Read the sheet. If something must be fixed, a new build goes to the same track (the testers stay in). |
| 14 | Twelve or more testers stayed in for 14 days in a row: "Apply for production", with the answers in `LISTING.md`. |

## In Play Console (the publish-day page has the clicks)

1. Testing > Closed testing > Create track (or use "Alpha"). Countries: Netherlands and the testers' countries.
2. Testers: an email list with the testers' Gmail addresses (the ones on their Android phones). Feedback URL or email
   address: support@canzify.com.
3. Upload the signed bundle (`canzify-1.0.0-build13.aab` or newer), give the release a name, roll it out to the
   closed track.
4. Copy the "Join on Android" link and send it with the invitation below.
5. Count the days from the day the 12th tester has joined. After 14 days: Apply for production, with the answers in
   `LISTING.md`.

## Invitation, English

You are invited to test Canzify before it opens to everyone. Canzify plays original songs whole, with lyrics that
move with the music and one radio that never stops. It is free, with nothing to buy, and you need no account.

What I ask: join the test with the Gmail address you use on your Android phone, install the app from Google Play, and
keep it installed for 14 days. Google only lets a new app into the store after at least 12 people have tested it for
14 days in a row. Open it a few times: play a song, try the radio, tap the microphone and ask for a song. If
something is wrong or odd, tell me.

1. Tap this link and choose "Become a tester":
   [LINK TO THE TEST]
2. Install Canzify from the Google Play link on that page.
3. Please do not leave the test before the 14 days are over.

Thank you. Your help opens the door for this app.

## Uitnodiging, Nederlands (translated with DeepL)

Je bent van harte uitgenodigd om Canzify te testen voordat de app voor iedereen beschikbaar komt. Canzify speelt
originele nummers in hun geheel af, met songteksten die meebewegen met de muziek en één radiozender die nooit stopt.
Het is gratis, je hoeft niets te kopen en je hebt geen account nodig.

Wat ik van je vraag: doe mee aan de test met het Gmail-adres dat je op je Android-telefoon gebruikt, installeer de app
via Google Play en laat deze 14 dagen geïnstalleerd staan. Google laat een nieuwe app pas in de store toe nadat ten
minste 12 mensen deze 14 dagen achter elkaar hebben getest. Open de app een paar keer: speel een nummer af, probeer de
radio, tik op de microfoon en vraag om een nummer. Als er iets mis is of vreemd overkomt, laat het me dan weten.

1. Tik op deze link en kies 'Word tester':
   [LINK NAAR DE TEST]
2. Installeer Canzify via de Google Play-link op die pagina.
3. Verlaat de test alsjeblieft niet voordat de 14 dagen voorbij zijn.

Hartelijk dank. Jouw hulp maakt de weg vrij voor deze app.

## The feedback form: six questions (send after 4 or 5 days)

The form is one short message that a tester answers in the same chat, and one sheet where Robert keeps the answers:
the Google Sheet "Canzify · Testers feedback" in the project folder on Google Drive (one row for each tester, one
column for each question, and a last column for what was changed because of it). Play's production form asks
exactly that: what testers said and what was changed.

English:
1. Did the songs and the radio play without trouble? If not, on which screen?
2. Did anything look broken, cut off or hard to read? A screenshot helps.
3. Did the microphone understand what you asked for?
4. What did you like most?
5. What would make you open Canzify again tomorrow?
6. Did you see anything in the app that is not suitable for every age?
Your phone model and Android version help too.

Nederlands:
1. Werden de nummers en de radio zonder problemen afgespeeld? Zo niet, op welk scherm?
2. Zag iets er kapot, afgekapt of moeilijk leesbaar uit? Een screenshot helpt.
3. Begreep de microfoon wat je vroeg?
4. Wat vond je het leukst?
5. Wat zou ervoor zorgen dat je Canzify morgen weer zou openen?
6. Heb je in de app iets gezien dat niet voor alle leeftijden geschikt is?
Je telefoonmodel en Android-versie zijn ook handig.

Answers come back by reply, by email to support@canzify.com, or as private feedback in Google Play (testers can
leave it on the app's page). Every answer goes into the sheet, in the tester's own words.
