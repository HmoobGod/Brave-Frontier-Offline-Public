#!/usr/bin/env bash
# Validate the existing owner update identity; never create signing keys.
set +x
set -euo pipefail
: "${BF_REBORN_KEYSTORE_B64:?Existing owner-authorized keystore required}"
[[ -f "$BF_REBORN_KEYSTORE_B64" ]] || { echo 'Signing input missing; refusing build' >&2; exit 1; }
[[ $# -eq 1 && -d "$1" ]] || { echo 'Private temporary directory required' >&2; exit 2; }
umask 077
out="$1/sign.keystore"
[[ ! -e "$out" ]] || { echo 'Refuse to overwrite signing input' >&2; exit 1; }
trap 'rm -f -- "$out"' ERR
base64 -d "$BF_REBORN_KEYSTORE_B64" > "$out"
expected_bytes=d4f22ace6a0fe3712f68dff966a1d0f88091e03574746e68ba379a69d6372ec6
actual="$(sha256sum "$out" | cut -d' ' -f1)"
[[ "$actual" == "$expected_bytes" ]] || { rm -f -- "$out"; echo 'Wrong keystore bytes; refusing update' >&2; exit 1; }
export BF_REBORN_STORE_PASS="${BF_REBORN_STORE_PASS:-android}"
cert="$(keytool -exportcert -keystore "$out" -alias androiddebugkey -storepass:env BF_REBORN_STORE_PASS | sha256sum | cut -d' ' -f1)"
[[ "$cert" == a0920f3c9065cb5260e60b7c7f57f1d0a38b2cad05c6c69b73f33a593d25e660 ]] || { rm -f -- "$out"; echo 'Wrong certificate; refusing update' >&2; exit 1; }
echo 'Existing M3 signer verified'
