#!/usr/bin/env bash
# Signs the store bundle (AAB) with the UPLOAD KEY for Google Play.
#
#   scripts/sign-aab.sh <unsigned .aab> <the upload keystore (.p12)> [<signed .aab to write>]
#
# The upload key is never in this repo and never on GitHub. It lives in three places of Robert's own:
# Google Drive, Notion and his email, each under a title that starts with "Canzify" and says, in Arabic,
# "keys and secrets, do not delete".
# The password is read from CANZIFY_UPLOAD_STORE_PASSWORD, or asked for. Needs a JDK (jarsigner, keytool).
#
# Where the unsigned bundle comes from: GitHub builds it on every change in app/ and attaches it to the
# pre-release "android-test" (canzify-<version>-build<number>-unsigned.aab). See app/README.md, "Signing".
set -euo pipefail
in="${1:?the unsigned .aab}"; ks="${2:?the upload keystore (.p12)}"
out="${3:-$(dirname "$in")/$(basename "$in" | sed 's/-unsigned\.aab$/.aab/; t; s/\.aab$/-signed.aab/')}"
alias_name="${CANZIFY_UPLOAD_KEY_ALIAS:-upload}"
if [ -z "${CANZIFY_UPLOAD_STORE_PASSWORD:-}" ]; then read -r -s -p "Keystore password: " CANZIFY_UPLOAD_STORE_PASSWORD; echo; fi
export CANZIFY_UPLOAD_STORE_PASSWORD
[ "$in" = "$out" ] && { echo "the signed file needs its own name"; exit 1; }
if unzip -l "$in" | grep -qE 'META-INF/.*\.(RSA|DSA|EC)$'; then echo "this bundle is already signed"; exit 1; fi
cp "$in" "$out"
jarsigner -keystore "$ks" -storetype PKCS12 -storepass:env CANZIFY_UPLOAD_STORE_PASSWORD \
  -sigalg SHA256withRSA -digestalg SHA-256 "$out" "$alias_name" > /dev/null
echo "--- verifying"
jarsigner -verify "$out" | grep -E "jar verified|unsigned|error" || true
jarsigner -verify "$out" | grep -q "jar verified" || { echo "the signature did not verify"; rm -f "$out"; exit 1; }
echo "--- signed with the certificate:"
keytool -printcert -jarfile "$out" | grep -E "Owner:|SHA256:|Valid from" | sed 's/^[[:space:]]*//'
echo "--- written: $out ($(du -h "$out" | cut -f1))"
echo "This is the file for Google Play (Play Console > the app > Testing > Closed testing > Create new release)."
