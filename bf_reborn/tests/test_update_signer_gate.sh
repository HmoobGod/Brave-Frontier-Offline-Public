#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
if env -u BF_REBORN_KEYSTORE_B64 bash "$root/android/check_update_signer.sh" "$tmp" >"$tmp/log" 2>&1; then exit 1; fi
grep -q 'Existing owner-authorized keystore required' "$tmp/log"
echo 'PASS: absent signer rejected'
if BF_REBORN_KEYSTORE_B64="$tmp/missing" bash "$root/android/check_update_signer.sh" "$tmp" >"$tmp/log" 2>&1; then exit 1; fi
grep -q 'Signing input missing' "$tmp/log"
echo 'PASS: missing file rejected'
printf '!!!' > "$tmp/malformed"
if BF_REBORN_KEYSTORE_B64="$tmp/malformed" bash "$root/android/check_update_signer.sh" "$tmp" >"$tmp/log" 2>&1; then exit 1; fi
[[ ! -e "$tmp/sign.keystore" ]]
echo 'PASS: malformed input rejected and discarded'
printf 'non-key fixture' | base64 > "$tmp/wrong"
if BF_REBORN_KEYSTORE_B64="$tmp/wrong" bash "$root/android/check_update_signer.sh" "$tmp" >"$tmp/log" 2>&1; then exit 1; fi
grep -q 'Wrong keystore bytes' "$tmp/log"
[[ ! -e "$tmp/sign.keystore" ]]
echo 'PASS: wrong input rejected and discarded'
if bash "$root/android/build_reborn.sh" --out-dir "$tmp/output" >"$tmp/log" 2>&1; then exit 1; fi
grep -q 'Required private input unavailable' "$tmp/log"
[[ ! -e "$tmp/output" ]]
echo 'PASS: incomplete input cannot build or publish'
grep -q 'android:versionCode="24"' "$root/android/AndroidManifest.xml"
! grep -q '<uses-permission' "$root/android/AndroidManifest.xml"
! grep -q 'genkeypair' "$root/android/build_reborn.sh"
echo 'PASS: v13 source manifest, zero permissions, no key generation'
