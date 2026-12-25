/* Canzify: the pages of rules and help (terms of use, privacy, content rules, help and contact, deleting an
   account, who we are; and, with the shop, license terms and terms of sale). Loaded only when one is opened.
   The same texts are written out as plain web pages when the site is built (scripts/build_site.py:
   /privacy/, /terms/, /support/, /delete-account/, ...), because the app stores ask for real web addresses.

   IMPORTANT: written by Claude, who is not a lawyer (first on 11 Nov 2026; for the free launch on 3 Dec 2026; one sentence about the sign-in on 8 Dec, the open-source part on 10 Dec;
   on 22 Dec what the phone app carries: no songs for adults).
   They follow Dutch and EU rules as far as we could check and say what the code really does. A lawyer has not
   read them yet: that is an open point in docs/LEGAL.md, and it must happen before the site sells anything.
   Business details come from config.js (business); prices from config.js (prices).
   When the terms of use or the privacy policy change in a way that matters: raise termsVersion in config.js. */
(function (root) {
  "use strict";
  const DATE = "22 December 2026";
  // [address, title, one line, belongs to the shop]
  const ALL = [
    ["/support", "Help and contact", "Questions, problems, and how to reach us.", false],
    ["/terms", "Terms of use", "The rules for listening and for accounts.", false],
    ["/privacy", "Privacy policy", "What we know about you, why, and your rights.", false],
    ["/delete-account", "Delete your account", "How to delete your account and your data, or take a break.", false],
    ["/content", "Content rules, AI and reports", "What is on the site, how AI is used, how to report a song.", false],
    ["/license", "License terms", "What you may do with a song you rent, buy or get with Premium.", true],
    ["/sales", "Terms of sale", "Paying, delivery, your right to withdraw, refunds.", true],
    ["/imprint", "Who we are", "Who is behind the site and how to reach them.", false]
  ];
  const NOTICES = "vendor/THIRD-PARTY-NOTICES.txt";      // the notices and licence texts of the open-source works we use
  const pagesFor = ctx => ALL.filter(p => !p[3] || (ctx && ctx.sales !== false));

  function build(ctx) {
    const C = ctx.CFG || {}, B = C.business || {}, P = C.prices || {}, name = C.siteName || "Canzify";
    const sales = ctx.sales !== false;
    // The phone app is the clean edition: it carries no song with explicit lyrics and no song made for adults.
    // Inside the app the pages say that; on the website they say how explicit songs are marked there.
    const app = ctx.native === true;
    // Which phone the app runs on ("android" or "ios"; "" on the website). An app speaks of its own phone and store only:
    // Apple turns down an iPhone app that names another one.
    const on = app ? ctx.platform || "" : "";
    const appClean = "The phone app has no songs with explicit lyrics and no songs made for adults.";
    const who = B.name || ctx.creator, mail = C.support || B.email || "", listed = "(listed here before sales open)";
    const contact = mail ? mail : "the contact address on the page “Who we are”";
    const price = k => (P[k] && P[k].price) || "";
    const minAge = (C.accounts && C.accounts.minAge) || 16;
    const country = B.country || "the Netherlands";
    // other people's open-source work on the site: named here, with its notices and licence texts one tap away
    const oss = ["Open-source software and fonts", [`${name} uses a few works that other people share under open licences: the Supabase client and lamejs (software), and the fonts Inter and Playfair Display.${app ? " The app itself is built with Capacitor and two plug-ins by Capgo, on " + (on === "ios" ? "" : "AndroidX and ") + "Apache Cordova." : ""} Thank you to their makers.`, ["file", "/notices", "vendor/THIRD-PARTY-NOTICES.txt", "Their notices and licence texts"]]];
    return {
      "/support": [
        ["Write to us", [mail ? ["mail", mail] : `Use the contact address on the page “Who we are”.`, "We answer within a few days, in English, Dutch or Arabic. If it is about one song, add the song's name."]],
        ["Is " + name + " free?", [`Yes. ${name} is in its launch period and everything in it is free: every song plays whole, the radio never stops, and there is nothing to buy.`, "Later, some features may become paid. If that happens we say so clearly, here and inside the app, before it starts. Nothing is ever charged unless you order it yourself."]],
        ["Do I need an account?", ["No. Listening needs no account. An account is optional: it lets you get news from us by email, if you ask for it."]],
        ["The microphone", ["Tap a microphone and say a song, a few words of its lyrics, a mood (“something romantic”) or a command (“next”, “play the radio”), in English or Arabic.", "Your phone or browser turns your voice into text with its own speech service. " + name + " gets only the text, uses it to find the song and keeps nothing. If the microphone is blocked, allow it for " + name + " in your phone's or browser's settings."]],
        ["Explicit songs", [app ? appClean : "Songs with explicit lyrics carry an “E” mark. To hide them on your device: Menu, Settings, “Hide explicit songs”. " + appClean]],
        ["Something is wrong with a song", ["Every song has a Report button, in the player and on the song's page. Choose what is wrong and send it; you can also hide the song on your device there. We read every report."]],
        ["Using a song in your own video", ["The songs are here for listening. Licenses to use them in videos, podcasts or ads are not sold at the moment. If you want to use a song, write to us first."]],
        ["The music stops, or does not start", [["Check your connection: the songs are played from the internet, not stored on your phone.", on === "ios" ? "The song keeps playing with the screen off; you can pause it and skip from the lock screen." : (app ? "The app" : "On Android, the app") + " shows the song in your notifications while it plays; it keeps playing with the screen off.", "If one song will not load, the player moves on to the next by itself. Tell us which song it was."]]],
        ["Your account: a break, or deleting it", ["Menu, then your account. “Take a break” stops every email from us until you come back; nothing is deleted. “Delete my account” removes your sign-in, your name and your email address for good, at once.", ["go", "/delete-account", "Delete your account: every way to do it"]]],
        ["About the music", [`The lyrics, the ideas and the design of each song are written by ${ctx.creator}. The music and the voices are made with AI (Suno). Every song says so under “Credits”.`]]
      ],
      "/terms": [
        ["1. Who we are", [`${name} is run by ${who}, ${country}. How to reach us: ${contact}. More on the page “Who we are”.`]],
        ["2. What " + name + " is", [`${name} is a music library and a radio. You can listen to whole songs.` + (sales ? " You can also get a license to use a song in your own content." : "") + " The songs are AI-assisted: see “Content rules, AI and reports”."]],
        ["3. The launch period", [`${name} is in its launch period. Everything in it is free, and there is nothing to buy.`, "Later, some features may become paid. If that happens we say so clearly, on this page and inside the app, before it starts. Nothing is ever charged unless you order it yourself."]],
        ["4. Listening", ["Listening is free and needs no account.", ["Listening is for your personal use.", "Do not download, record, copy or re-upload the songs, the covers or the lyrics, and do not get around the technical protection.", "Do not use the songs, lyrics or covers to train or test AI systems, or to copy a voice.", "Do not collect the catalogue with automated tools."], sales ? "To use a song in a video, a podcast, an ad or anything else you publish, you need a license: see “License terms”." : `To use a song in a video, a podcast, an ad or anything else you publish, you need our permission in writing first: write to ${contact}.`]],
        ["5. Explicit songs", [app ? appClean : "On the website, some songs have explicit lyrics. They carry an “E” mark. You can hide them on your device in Settings. " + appClean]],
        ["6. Your account", [`An account is optional. You can create one if you are ${minAge} or older.`, ["Give your real email address and keep your password to yourself.", "One account is for one person.", "News by email is sent only if you ask for it, and you can stop it at any time in your account.", "You can take a break (no email from us, nothing deleted) or delete your account at any time in “Your account”." + (sales ? " Licenses you bought stay valid." : "")], "We may pause or close an account that breaks these terms. We tell you why, and you can answer."]],
        ["7. Uploading songs", ["Uploading is only for accounts we have approved.", ["You upload only songs you made or own all rights to: the recording, the lyrics and the cover.", "No covers of other people's songs, no samples without permission, no imitation of a real person's voice.", "You say truthfully whether AI was used and what it made.", "You stay the owner. You give us the permission to store, stream, show and promote the song on " + name + (sales ? ", and to license it to others on the terms you choose," : "") + " for as long as it is listed.", "You are responsible for what you upload. If someone makes a justified claim against a song, we may take it off the list."], "On publishing we write a dated ownership record with fingerprints of your files. It is evidence of what was uploaded and when. It is not a copyright registration."]],
        ["8. What we promise, and what we do not", [`We run ${name} with care, but it can be unavailable for a while, and songs can be removed. We do not promise that it is always reachable.`, sales ? "We are liable for damage we cause on purpose or through gross negligence, and for what the law does not allow us to exclude. For other damage our liability is limited to what you paid us in the twelve months before." : "We are liable for damage we cause on purpose or through gross negligence, and for what the law does not allow us to exclude. For other damage we are not liable: the service is free.", "Nothing in these terms takes away rights that the law of your country gives you as a consumer."]],
        ["9. Changes", ["We may change these terms. For changes that matter we tell account holders by email at least 30 days before. If you do not agree you can delete your account."]],
        ["10. Law and complaints", [`Dutch law applies. If you are a consumer, you keep the protection of the mandatory rules of the country where you live, and you can go to the court there.`, `Complaints: write to ${contact}. We answer within 14 days.`]]
      ],
      "/license": [
        ["1. The idea", [`A license is our permission to use a song in content you publish. The song itself stays ours (or its creator's). Every license has a certificate with a number that anyone can check on the “Verify a license” page.`, "Unless it says “exclusive”, a license is not exclusive: other people can license the same song."]],
        ["2. The licenses", [[`Rent${price("rent") ? " (" + price("rent") + ")" : ""}: one song in one piece of content on one channel. You publish it within 30 days of paying. Once it is published in time, it may stay online for good.`, `Buy${price("buy") ? " (" + price("buy") + ")" : ""}: one song in as many pieces of content as you like, on all your own channels, for life. One buyer: one person or one business.`, `Premium${price("sub") ? " (" + price("sub") + " a month)" : ""}: every song in the library, in content you publish on your own channels while you are subscribed. What you published during the subscription stays licensed after it ends. New content needs an active subscription.`, "Exclusive: by written agreement only. The song then leaves the library."]]],
        ["3. What is included", [["Online use: social media, video platforms, podcasts, websites, online ads for your own brand, client work that you deliver once.", "Editing the song to fit: cutting, looping, fading, talking over it.", "Earning money with your content."]]],
        ["4. What is not included", [["Selling or sharing the song by itself, as a file or on a streaming service, also when edited.", "Sub-licensing, or putting the song in a library, template or product that others re-use.", "Registering the song, or content made mainly of it, with Content ID, a collecting society or any rights system, or claiming you wrote it.", "Television, cinema and radio broadcast, games and apps, physical products: ask us first.", "Training or testing AI systems, or copying the voice.", "Content that is unlawful, hateful, sexually explicit or defamatory, or that suggests the artist supports a political party, a religion or a product."]]],
        ["5. Credit", ["A credit is welcome and not required: “Music: [song] by [artist], licensed from " + name + "”."]],
        ["6. About the music", ["The songs are AI-assisted: the music and the voices are made with an AI music tool, and the lyrics and the song design are written by a person. We have the right to license the songs for commercial use. In many countries music made with AI has limited or no copyright protection, so we cannot promise that nobody else may use similar music."]],
        ["7. If something goes wrong", ["If you break this license it ends, and you take the content down. If we must withdraw a song for a legal reason, we tell you; you stop using it in new content and we give you another song or your money back for that license."]]
      ],
      "/sales": [
        ["1. Seller", [`${who}, ${country}. Trade register and VAT numbers: see “Who we are”.`]],
        ["2. Prices and paying", ["Prices are in euros and include VAT. You pay through our payment provider; we never see your card or bank details. You get a confirmation by email."]],
        ["3. Delivery", ["Licenses are digital. Right after payment you see the license certificate with its number and you can download the song file. If you have an account, or create one later with the email address you paid with, your licenses are listed there."]],
        ["4. Your right to withdraw (consumers in the EU)", ["For 14 days after an online purchase you can withdraw without giving a reason.", ["A song license with its file (digital content): we deliver at once. Before you pay we ask you to agree that delivery starts immediately and that you lose the right to withdraw once it has started. You tick that box yourself.", "Premium (a subscription): you can withdraw within 14 days of the first payment. If you asked us to start at once, you pay only for the days until you withdrew."], `To withdraw, write to ${contact} with your name, the date and what you bought. We confirm at once and pay back within 14 days, the way you paid.`]],
        ["5. Premium", ["Premium renews every month until you cancel. You can cancel at any time in your account; it then runs to the end of the month you paid for."]],
        ["6. If a file is faulty", ["If a file does not play or is not what was described, tell us. We fix or replace it, or pay you back. Your legal rights stay as they are."]],
        ["7. Complaints", [`Write to ${contact}. We answer within 14 days.`]]
      ],
      "/privacy": [
        ["1. Who is responsible", [`${who}, ${country}. Contact: ${contact}.`]],
        ["2. In short", [["Listening needs no account, and we do not track you.", "No advertising, no analytics, no tracking cookies, no selling of data.", "We keep only what an account or a report needs.", "We do not use anything about you to train AI."]]],
        ["3. What we keep, and why", [[
          "Without an account: nothing about you on our side. Your device remembers, for you only: the songs you played recently, your settings (" + (app ? "voice" : "explicit songs, voice") + "), the songs you hid" + (sales ? ", the numbers of licenses bought on it" : "") + ", and, in the app, whether our own server answered the last time. You can clear this in Settings; removing the app or clearing the browser removes it too. This is stored on your device, not in cookies, and none of it needs your consent because the site cannot work without it.",
          "When you open the site or the app: the computers that deliver the pages and the songs see your IP address and what kind of device asks, as every website does. This is needed to deliver them and to keep the service safe (our legitimate interest). They keep technical logs for a short time.",
          "Account: your email address, your name, a protected form of your password (we cannot read it), the time you agreed to these terms and which version, and your choice about news by email. Needed to run your account (contract). News is sent only with your consent, which you can take back in your account at any time. While you are signed in, your device keeps your sign-in, so that you do not have to enter it again; signing out removes it.",
          "A break: if you pause your account we keep the date until which it rests.",
          "Reports about songs: the song, what you chose and wrote, your email address if you give it, your account if you are signed in, and a scrambled form of your IP address, kept for 30 days, that only lets us stop floods of reports. Needed to deal with the report (our legitimate interest and legal duties for hosted content).",
          "Messages you send us: to answer you.",
          "Voice: when you tap a microphone, your browser or your phone turns your speech into text with its own speech service (" + (on === "ios" ? "Apple's, under Apple's terms" : "for example Google's" + (on === "android" ? "" : " or Apple's") + ", under that company's terms") + "). " + name + " receives only the text, uses it to find the song, and does not store it or send it anywhere. Nothing is recorded, and the microphone is only on while the listening window is open."
        ].concat(sales ? ["Purchases: your name, email, what you bought, the amount, the license number, a payment reference and the time you agreed to immediate delivery. Needed for the contract and for the tax records the law makes us keep for seven years."] : []).concat([
          "Uploads (approved accounts only): the song, cover, lyrics, credits, and the ownership record with the uploader's name, the time and file fingerprints. Needed to publish the song and to keep the record (contract and our legitimate interest in proof of origin)."
        ])]],
        ["4. Who helps us", [[
          "Supabase (Supabase Inc.): accounts, database and uploaded files, stored in the European Union (Frankfurt).",
          "Hostinger: our web host. It delivers the pages, the songs and the covers, and carries our email.",
          "jsDelivr: a public content network. Only when our own server cannot be reached, the app loads the songs and covers from there instead; it then sees your IP address.",
          on === "ios" ? "Apple's App Store, if you installed the app from there: it handles the download under its own terms."
            : on === "android" ? "Google Play, if you installed the app from there: it handles the download under its own terms."
            : "Google Play (and, later, Apple's App Store), if you install the app from there: they handle the download under their own terms."
        ].concat(sales ? ["Our payment provider: handles the payment and its own fraud checks."] : []), "They work on our instructions and under contract. Where one of them is based outside the European Union, the transfer is covered by the European Commission's standard contract clauses. We do not give your data to anyone else, unless the law makes us."]],
        ["5. How long", [["Account data: until you delete your account. Deleting is immediate.", "Reports: up to two years after we dealt with them; the scrambled IP address for 30 days.", "Messages to us: two years."].concat(sales ? ["Purchase records: seven years (tax law)."] : []).concat(["Ownership records of uploaded songs: as long as the song has been published, and after, as proof."])]],
        ["6. Your rights", ["You can ask what we hold about you, have it corrected or deleted, limit or object to its use, take back a consent, and get a copy to take elsewhere. Write to us; we answer within a month. You can also complain to the Dutch data protection authority (Autoriteit Persoonsgegevens) or the authority in your country.", ["go", "/delete-account", "How to delete your account and your data"]]],
        ["7. Age", [`Accounts are for people of ${minAge} and older. We do not knowingly keep data about children. If you think a child gave us data, write to us and we delete it.`]],
        ["8. AI, profiling and selling", ["We do not use your data to train AI systems, we do not build profiles, no decision about you is made by a machine, and we do not sell or rent data."]],
        ["9. Changes", ["When this policy changes in a way that matters we change the date above and tell account holders by email."]]
      ],
      "/delete-account": [
        ["In the app or on the website (at once)", [["steps", "Open the menu (the three lines, top left) and tap “Sign in”. Sign in.", "The page “Your account” opens. Go to “Leaving, or a break”.", "Tap “Delete my account”, then confirm."], `Your account is deleted right away. ${name} is published by ${who}.`, ["go", "/account", "Open your account"]]],
        ["If you cannot sign in", [mail ? ["mail", mail, "Delete my account"] : "Write to the contact address on the page “Who we are”.", "Write from the email address of the account and say “Delete my account”. We delete it within 30 days and confirm by email. We may ask one question to make sure the account is yours."]],
        ["What is deleted", [["Your sign-in: your email address and the protected form of your password.", "Your name.", "The record of when you agreed to the terms, and your choice about news by email."]]],
        ["What is kept", [["A report you sent about a song stays, without your account attached to it, for up to two years after we dealt with it. Ask us and we delete it sooner."].concat(sales ? ["Licenses you bought stay valid, and their records are kept for seven years because tax law requires it."] : []).concat(["On your own device: what the app or browser remembers (recently played songs, settings). Clear it in Settings, or remove the app."])]],
        ["Deleting less than everything", [["A break instead: “Take a break” in your account stops every email from us until you come back. Nothing is deleted.", "No more news by email: switch it off in your account.", "One report you sent: write to us and we delete it."]]]
      ],
      "/content": [
        ["1. AI and the music on " + name, ["The songs are AI-assisted, and we say so on every song: under “Credits” you see who wrote the lyrics, who produced the song and what the AI made (music, voice, lyrics or cover) and with which tool."]],
        ["2. Explicit songs", [app ? appClean + " Covers show no nudity." : "On the website, songs with explicit lyrics carry an “E” mark, and you can hide them on your device in Settings. Covers show no nudity. " + appClean]],
        ["3. What may not be on " + name, [["Songs, lyrics or covers that belong to someone else, including covers and samples without permission.", "Imitations of a real person's voice or likeness without that person's permission.", "Anything sexual that involves minors, in any form. We remove it and report it.", "Hate, threats, harassment, or calls for violence.", "Anything else that is against the law."]]],
        ["4. Report a song", [`Every song has a Report button, in the player and on the song's page. You can also write to ${contact}.`, "We read every report, decide without delay, and, if you gave an address, tell you what we decided and why. If the song was uploaded by someone else, we tell them too, and they can answer. Whoever keeps breaking the rules loses the right to upload."]],
        ["5. If a song uses your work (rights holders)", [`Write to ${contact} with: the address of the song's page; what your work is and where the original can be found; your name and email address; and a sentence that what you write is true and that you are the owner or act for the owner. We take a song off while we look at a claim that is clear, and we answer within 7 days.`]],
        ["6. The ownership record", ["Each uploaded song has a public record with the date and fingerprints of its files. It shows who published what and when. It does not decide who is right in a dispute."]]
      ],
      "/imprint": sales ? [
        ["The business", [[`Name: ${B.name || who + " " + listed}`, `Legal form: ${B.legalForm || listed}`, `Address: ${B.address || listed}`, `Trade register (KVK): ${B.kvk || listed}`, `VAT number: ${B.vat || listed}`, `Email: ${mail || listed}`]]],
        ["Reports and authorities", [`Reports about content, and messages from authorities, go to the same address. We answer in English, Dutch or Arabic.`]],
        oss
      ] : [
        ["Who is behind " + name, [`${name} is made and published by ${who}, ${country}: the lyrics, the ideas and the design of the songs are his; the music is made with AI (Suno).`, mail ? ["mail", mail] : "", `${name} is in its launch period: it is free and nothing is sold. When sales start, the registered business with its trade register and VAT numbers is listed on this page.`].filter(Boolean)],
        ["Reports and authorities", [`Reports about content, and messages from authorities, go to the same address. We answer in English, Dutch or Arabic.`]],
        oss
      ]
    };
  }

  // One page as HTML. A paragraph is a string; a list is an array of strings; ["steps", ...] is a numbered list;
  // ["mail", address, subject?] a mail link; ["go", page, words] a link to another page.
  // ["file", page, file, words] a link to a file of the site: the file itself on the plain web pages, the page that
  // shows it inside the app (there a tap on a bare file would leave the app's screen with no way back).
  // link(page): how another page is addressed ("#/privacy" inside the app, "/privacy/" on the plain web pages).
  function html(path, ctx, link) {
    const esc = ctx.esc, page = pagesFor(ctx).find(p => p[0] === path) || ALL.find(p => p[0] === path);
    if (!page) return "";
    const body = build(ctx)[path] || [], to = link || (p => "#" + p);
    const part = x => {
      if (Array.isArray(x) && x[0] === "mail") return `<p><a class="help-mail" href="mailto:${esc(x[1])}${x[2] ? "?subject=" + encodeURIComponent(x[2]) : ""}">${esc(x[1])}</a></p>`;
      if (Array.isArray(x) && x[0] === "go") return `<p><a href="${esc(to(x[1]))}">${esc(x[2])}</a></p>`;
      if (Array.isArray(x) && x[0] === "file") return `<p><a href="${esc(link ? "/" + x[2] : "#" + x[1])}">${esc(x[3])}</a></p>`;
      if (Array.isArray(x) && x[0] === "steps") return `<ol class="steps">${x.slice(1).map(li => `<li>${esc(li)}</li>`).join("")}</ol>`;
      return Array.isArray(x) ? `<ul>${x.map(li => `<li>${esc(li)}</li>`).join("")}</ul>` : `<p>${esc(x)}</p>`;
    };
    const note = page[3] ? `<p class="legalnote" role="note">Draft of ${DATE}. It becomes final when the business is registered and a lawyer has reviewed it.</p>` : `<p class="legalnote" role="note">Last updated: ${DATE}.</p>`;
    return `<article class="legal"><h1 class="pagetitle">${esc(page[1])}</h1>${note}
        ${body.map(s => `<section><h2>${esc(s[0])}</h2>${s[1].map(part).join("")}</section>`).join("")}</article>`;
  }

  root.VeloraLegal = {
    date: DATE,
    pages: pagesFor,
    html,
    open(path, ctx) {
      const esc = ctx.esc, m = ctx.main, name = (ctx.CFG && ctx.CFG.siteName) || "Canzify", pages = pagesFor(ctx);
      const nav = `<nav class="legalnav" aria-label="Rules and help">${pages.map(p => `<a href="#${p[0]}"${p[0] === path ? ' aria-current="page"' : ""}>${esc(p[1])}</a>`).join("")}</nav>`;
      if (path === "/notices") {      // the open-source notices: the file vendor/THIRD-PARTY-NOTICES.txt, shown as it is
        m.innerHTML = `<article class="legal"><h1 class="pagetitle">Open-source software and fonts</h1><p class="muted">The notices and licence texts of the open-source works ${esc(name)} uses.</p><pre class="notices" tabindex="0" aria-label="Notices and licence texts">One moment…</pre>${nav}</article>`;
        const show = t => { const box = m.querySelector(".notices"); if (box) box.textContent = t; };
        fetch(NOTICES).then(r => r.ok ? r.text() : Promise.reject(new Error("not found"))).then(show)
          .catch(() => show("The notices could not be loaded just now. Please try again, or write to us and we send them."));
        return;
      }
      if (path === "/legal" || !pages.some(p => p[0] === path)) {
        m.innerHTML = `<h1 class="pagetitle">Terms and privacy</h1><p class="muted">The rules of ${esc(name)}, in plain words, and how to reach us.</p>
          <div class="legallist">${pages.map(p => `<a class="panel legalcard" href="#${p[0]}"><b>${esc(p[1])}</b><span class="muted small">${esc(p[2])}</span></a>`).join("")}</div>`;
        return;
      }
      m.innerHTML = html(path, ctx).replace(/<\/article>$/, nav + "</article>");
    }
  };
})(typeof window !== "undefined" ? window : globalThis);
