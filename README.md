# Canzify: the files for Google Play (build 14)

This branch only holds finished files; the code is on `main`.

- `canzify-1.0.0-build14.aab`: the signed Android App Bundle (com.canzify.app, version 1.0.0, build 14, targets
  Android 16 / API 36), signed with the upload key (certificate SHA-256 starts 1D:CC:65:55). The clean edition: ten
  songs inside, none for adults. The file's SHA-256 starts 509f12ed. Upload it in Play Console: Testing > Internal or
  Closed testing > Create new release. Play App Signing keeps the app signing key; after the first upload its
  fingerprint goes into the website's file `.well-known/assetlinks.json` (`docs/GO-LIVE.md` on main, step 8), so that
  song links open in the app.
- `canzify-store-pictures.zip`: icon, feature graphic, screenshots for phone, tablets, an opened foldable, iPhone, iPad.
- `playback-film.mp4`: for the foreground-service (media playback) declaration.
- `store-bundle-facts.txt`: what is inside the bundle (read before signing; the signed file holds the same entries).

Texts and form answers: `app/store/LISTING.md` on main. The closed test: `app/store/TESTERS.md`.
A newer build replaces these files (one version only).
