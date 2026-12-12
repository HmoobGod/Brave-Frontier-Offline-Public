#!/usr/bin/env bash
set -euo pipefail
p="$(cd "$(dirname "$0")" && pwd)"
w="${1:?workspace}"
mkdir -p "$w"/{childclasses,childdex,classes,dex,evidence,fixture}
bt="$ANDROID_HOME/build-tools/35.0.0"; aj="$ANDROID_HOME/platforms/android-35/android.jar"
python3 "$p/prepare.py" "$w/generated"
# Record the exact production inputs before creating isolated fixture copies.
(cd "$w/generated"; sha256sum PrivateInputs.java OriginalProfile.java EmbeddedOriginal.java AccountBinding.java OfflineIdentity.java SessionHistory.java PrivatePath.java) > "$w/evidence/production-inputs.txt"
javac --release 8 -d "$w/childclasses" "$p/ChildMarker.java"
"$bt/d8" --min-api 33 --lib "$aj" --output "$w/childdex" $(find "$w/childclasses" -name '*.class')
"$bt/aapt2" link -I "$aj" --manifest "$p/ChildManifest.xml" -o "$w/child-shell.apk"
python3 "$p/probe_pack.py" child "$w/child-shell.apk" "$w/childdex/classes.dex" "$w/child-unsigned.apk"
pass=$(openssl rand -hex 20)
trap 'rm -f "$w/key.p12"' EXIT
keytool -genkeypair -alias probe -keyalg RSA -keysize 2048 -validity 2 -dname 'CN=CV85 synthetic fixture only' -storetype PKCS12 -keystore "$w/key.p12" -storepass "$pass" -keypass "$pass" >/dev/null
sign(){ "$bt/apksigner" sign --ks "$w/key.p12" --ks-pass "pass:$pass" --min-sdk-version 33 --v1-signing-enabled false --v2-signing-enabled true --v3-signing-enabled true --v4-signing-enabled false --out "$2" "$1"; }
sign "$w/child-unsigned.apk" "$w/child-signed.apk"
"$bt/apksigner" verify --verbose --print-certs "$w/child-signed.apk" > "$w/evidence/child-signature.txt"
cert=$(sed -n 's/^Signer #1 certificate SHA-256 digest: //p' "$w/evidence/child-signature.txt")
python3 "$p/probe_pack.py" pin "$w/generated" "$w/fixture" "$w/child-signed.apk" "$cert" | tee "$w/evidence/fixture-pins.txt"
javac --release 8 -cp "$aj" -d "$w/classes" "$p/ProvisionProbe.java" "$w/fixture/"*.java
"$bt/d8" --min-api 33 --lib "$aj" --output "$w/dex" $(find "$w/classes" -name '*.class')
"$bt/aapt2" link -I "$aj" --manifest "$p/ProbeManifest.xml" -o "$w/shell.apk"
python3 "$p/probe_pack.py" outer "$w/shell.apk" "$w/dex/classes.dex" "$w/child-signed.apk" "$w/unsigned.apk" | tee "$w/evidence/size.txt"
sign "$w/unsigned.apk" "$w/signed.apk"
"$bt/apksigner" verify --verbose --print-certs "$w/signed.apk" > "$w/evidence/signature.txt"
"$bt/aapt" dump permissions "$w/signed.apk" > "$w/evidence/permissions.txt"
! grep -q uses-permission "$w/evidence/permissions.txt"
rm -f "$w/unsigned.apk" "$w/child-unsigned.apk" "$w/key.p12"
