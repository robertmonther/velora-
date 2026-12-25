/* Canzify settings. Everything a non-programmer may want to change lives here.
   After changing this file, raise the ?v= number on its line in index.html. */
window.VELORA_CONFIG = {
  /* The name people see. (Names inside the code, such as VELORA_CONFIG, are from the working name "Velora";
     nobody sees them.) */
  siteName: "Canzify",

  /* Where people write to us. Shown on the Help page, on the legal pages and in the store listings. */
  support: "support@canzify.com",

  /* Media (songs, covers, videos) is served from this GitHub repo through the jsDelivr CDN.
     mediaRev pins it to one commit, because an "@main" link can stay cached for hours.
     After pushing new or changed media, put that commit's full ID here (git rev-parse HEAD). */
  mediaRepo: "robertmonther/velora-",
  mediaRev: "782d21f7c4ec31fae8e351f8639d25903e9a243e",

  /* Where the songs, covers and videos are loaded from.
     "" (today) = this GitHub repo through the jsDelivr CDN.
     "site" = the site's own media folder (after the move to our own hosting, once the media folder is uploaded there). */
  mediaFrom: "site",

  /* The site's public address. The phone app uses it for the links people share, and loads the songs, covers
     and videos from it (falling back to the CDN copy above when the site cannot be reached). */
  siteUrl: "https://canzify.com",

  /* THE SHOP SWITCH. false = launch mode (Robert's decision, 27 Nov 2026: everything is free for the first
     months). No prices, no License buttons, no Premium tab and no "Verify a license", on the website and in the app.
     The whole shop stays in the code and on the server, switched off. To open it: docs/PAYMENTS.md, then true. */
  sales: false,

  /* The phone app (the app/ folder). sales:false = licensing and Premium are never offered inside the app, also
     when the website's shop is open. The stores have their own payment rules: see app/README.md.
     THE APP IS THE CLEAN EDITION (Robert's rule, 22 Dec 2026): songs for adults stay on the website only. The app's
     build leaves every song marked adult or explicit, and the adult categories, out of the app's files
     (app/build-www.mjs), and the app refuses such a song from the server as well (app.js: CLEAN).
     radio: the app's own radio schedule, written like "radio" further down. It may only name categories that are
     not for adults; the build stops if a slot names one or would have no song. about: the words shown beside the
     slot (without it, the categories are listed). */
  app: {
    sales: false,
    radio: [
      { from: 6,  to: 10, name: "Morning Light",  cats: ["Pop"], about: "Pop to start the day" },
      { from: 10, to: 14, name: "Rise Up",        cats: ["Arena Anthems", "Empowering"] },
      { from: 14, to: 18, name: "Afternoon Fire", cats: ["Arena Anthems", "Pop"] },
      { from: 18, to: 22, name: "Golden Evening", cats: ["Romantic", "Hopeful", "Dramatic", "Epic", "Uplifting"], about: "Romantic and hopeful" },
      { from: 22, to: 26, name: "Night Drive",    cats: ["Arena Anthems", "Defiant", "Energetic", "Playful"], about: "Anthems for the road" },
      { from: 2,  to: 6,  name: "Late Night",     cats: ["Slowed", "Tender", "Melancholic", "Romantic", "Hopeful", "Dramatic", "Epic"], about: "Slow and quiet" }
    ]
  },

  /* true = prices and checkout are examples: a preview banner and "(demo)" labels, and a checkout that charges
     nothing. Only for trying the shop before it opens; it needs sales:true as well. */
  demo: false,

  /* EXAMPLE prices: Robert decides the real ones. */
  prices: {
    rent: { label: "Rent a track", price: "€9", per: "30 days, one channel" },
    buy:  { label: "Buy usage rights", price: "€49", per: "one-time, lifetime use" },
    excl: { label: "Exclusive rights", price: "On request", per: "negotiated" },
    sub:  { label: "Premium", price: "€14", per: "per month, whole library" }
  },

  /* Canzify Radio: one station, the same for every listener. It follows the clock of stationTimeZone.
     Each slot plays songs from the listed categories (a genre, a mood or a collection from data/catalogue.json).
     adult: false leaves out adult (sensual) songs in that slot; explicit: false leaves out explicit lyrics.
     Hours run 2 to 26 (26 = 2 at night). This is the WEBSITE's schedule; the phone app has its own (app.radio, above). */
  stationTimeZone: "Europe/Amsterdam",
  radio: [
    { from: 6,  to: 10, name: "Morning Light",  cats: ["Pop", "R&B / Soul"], adult: false },
    { from: 10, to: 14, name: "Rise Up",        cats: ["Arena Anthems", "Empowering"], adult: false },
    { from: 14, to: 18, name: "Afternoon Fire", cats: ["Arena Anthems", "Pop"], adult: false },
    { from: 18, to: 22, name: "Golden Evening", cats: ["Romantic", "Sensual"], explicit: false },
    { from: 22, to: 26, name: "After Dark",     cats: ["Sensual"] },
    { from: 2,  to: 6,  name: "Late Night",     cats: ["Sensual", "Slowed"] }
  ],

  /* Ads: OFF. Nothing is shown or played until enabled is true AND a spot or banner is listed.
     Premium members never get ads.
     - audio spots play between songs: after every radioEvery songs on the radio,
       and every streamEvery songs when listening Spotify-style.
       { id: "house-1", title: "Use this music in your videos", audio: "media/ads/house-1.mp3", link: "#/pricing" }
     - banners are quiet text or image cards. Slots: "home" (home page) and "player" (Now Playing).
       home: { text: "Follow the YouTube radio", link: "https://…" }   or   { image: "media/ads/x.jpg", alt: "…", link: "https://…" } */
  ads: {
    enabled: false,
    radioEvery: 3,
    streamEvery: 4,
    audio: [],
    banners: {}
  },

  /* Voice: the microphone. People tap it and say a song, a mood or a command ("next", "play the radio"),
     in English or in Arabic. enabled: false takes every microphone off the site.
     place: the floating microphone button. "off" = none (Robert's choice, 15 Nov 2026: it covered the pages, and the
            search field and the player already have a microphone); "fab" = a round button, bottom right; "pill" = a wide
            button, bottom centre; "top" = a small icon in the top bar. A visitor can change it for their own device in Settings.
            The search field and the player always keep their own microphone.
     langs: what the browser or phone is asked to listen for (Arabic: "ar-LB" is Lebanese; "ar-SA", "ar-EG" also exist).
            A browser listens in one language at a time. The first time, Canzify picks English or Arabic from the phone's
            own list of languages; after a miss it offers the other one in one tap; the language that worked is remembered.
     words: your own words. say = what people say, separated by commas; play = the categories it plays;
            clean: true leaves out explicit lyrics; name = what the player shows. Example:
            { say: "sunday morning, lazy sunday", play: ["Tender", "Dreamy"], clean: true, name: "Sunday morning" }
     The built-in dictionary (commands, moods, Arabic) is in data/voice-words.js. */
  voice: { enabled: true, place: "off", langs: { en: "en-US", ar: "ar-LB" }, words: [] },

  /* Channels shown in the footer. Only the ones with a real https address appear. */
  channels: [
    { name: "Spotify", url: "" },
    { name: "Apple Music", url: "" },
    { name: "YouTube Radio", url: "" },
    { name: "Instagram", url: "" },
    { name: "TikTok", url: "" },
    { name: "X", url: "" }
  ],

  /* Explicit and sensual songs.
     false (Robert's choice, 11 Nov 2026): like Spotify. Explicit songs carry an E badge and play like every other song;
     Settings has one switch to hide them on a device.
     true = sensual and explicit songs ask the visitor's age the first time one is opened; until then they carry an
     "18+" mark and never start by themselves, and after "No" they are hidden.
     This is about the WEBSITE. The phone app carries no such song at all (see "app" above), so it never asks. */
  ageGate: false,

  /* Accounts for visitors (Menu → Sign in). signup false = nobody new can create an account from the site
     (the owner's account still signs in). minPassword is what the forms ask for. Before opening sign-up to
     everyone, the server needs its own email sender: see docs/GO-LIVE.md. */
  accounts: { signup: true, minPassword: 10, minAge: 16 },

  /* The date of the terms of use and privacy policy a new account agrees to. The server keeps it with the time of
     the agreement. Change it whenever those two texts change in a way that matters (legal.js). */
  termsVersion: "2026-12-22",

  /* The business behind the site, shown on the legal pages (Menu → Terms and privacy). Fill these in when the
     business is registered; until then the pages say "listed here before sales open". */
  business: { name: "", legalForm: "", address: "", kvk: "", vat: "", email: "support@canzify.com", country: "the Netherlands" },

  /* Upload page (Menu → Upload a song). The numbers below are what the form checks.
     Cover: the same rule as LANDR (square, JPG or PNG, 1500 to 6000 px). coverMinOwn is the smallest cover
     the site itself accepts when the uploader chooses "use it on Canzify anyway". */
  upload: {
    open: false,               /* false = the Upload button and menu line show only for an account that may upload
                                  (today: the owner). true = everyone sees them, once creators' accounts exist. */
    maxFileMB: 250,            /* biggest song file the browser will open */
    minSeconds: 30, maxSeconds: 1200,
    mp3Kbps: 192,              /* quality of the file that is stored and streamed */
    coverMin: 1500, coverMax: 6000, coverMinOwn: 600, coverStore: 1200,
    masterLufs: -14, masterPeakDb: -1,
    tapDelay: 0.18             /* seconds taken off each tap when syncing lyrics (people tap a little late) */
  },

  /* Accounts and uploads: a Supabase project. Put its address and its public (anon / publishable) key here.
     The public key is safe to publish; the database rules in supabase/schema.sql protect the data.
     Never put the service_role (secret) key in this file. Empty = accounts and uploads are off.
     Project "velora" (Frankfurt), free plan, created 11 Nov 2026. */
  supabase: { url: "https://jbnburfenipnpruhqyst.supabase.co", anonKey: "sb_publishable_vnOMaRS-CgPd3ccliksCfw_Yn_kfCN5" }
};
