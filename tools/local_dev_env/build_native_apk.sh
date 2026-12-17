#!/usr/bin/env bash
# Repeatable local ARM64 build, host regression, alignment, signing, and verification pipeline
# for Brave Frontier Offline Native (org.bravefrontier.offlinenative).
# Works natively on Ubuntu 24.04 Linux and inside WSL2 targeting /mnt/e/BraveFrontierDevelopment.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="${REPO_DIR:-$(cd "$SCRIPT_DIR/../.." && pwd)}"
WORKSPACE="${WORKSPACE:-$(cd "$REPO_DIR/.." && pwd)}"
PRIVATE_DIR="${PRIVATE_DIR:-$WORKSPACE/private}"
BUILD_DIR="${BUILD_DIR:-$WORKSPACE/build/run}"
OUT_DIR="${OUT_DIR:-$WORKSPACE/out}"

PREPARE_SCRIPT="${PREPARE_SCRIPT:-tools/native_conversion/cv116/prepare.py}"
VERSION_CODE="${VERSION_CODE:-116001}"
VERSION_NAME="${VERSION_NAME:-CV116}"
EXPECTED_CERT_SHA256="${EXPECTED_CERT_SHA256:-c0898456a3343f86a34a2999ffab8e94696d3226428bb939dfc067428a143725}"
SIGN_KEY_ALIAS="${SIGN_KEY_ALIAS:-bf-native-offline}"

# Locate ANDROID_HOME
if [ -z "${ANDROID_HOME:-}" ]; then
  if [ -d "$HOME/android-sdk" ]; then
    export ANDROID_HOME="$HOME/android-sdk"
  elif [ -d "/opt/android-sdk" ]; then
    export ANDROID_HOME="/opt/android-sdk"
  else
    echo "ERROR: ANDROID_HOME is not set and no SDK found at \$HOME/android-sdk or /opt/android-sdk." >&2
    exit 1
  fi
fi

BT="$ANDROID_HOME/build-tools/35.0.0"
NDK="$ANDROID_HOME/ndk/29.0.14206865"
for req in "$ANDROID_HOME/platforms/android-35/android.jar" "$BT/zipalign" "$BT/apksigner" "$BT/aapt2" "$NDK/source.properties"; do
  if [ ! -e "$req" ]; then
    echo "ERROR: Missing required Android SDK/NDK component: $req" >&2
    exit 1
  fi
done

mkdir -p "$PRIVATE_DIR/retained" "$PRIVATE_DIR/assets" "$PRIVATE_DIR/signing" "$OUT_DIR"

# Protect the accepted resource baseline before compilation or signing.
python3 "$SCRIPT_DIR/test_check_supplement.py"
python3 "$SCRIPT_DIR/check_supplement.py" "$PRIVATE_DIR/assets/recovered.tsv" "$PRIVATE_DIR/assets/recovered.zip"
# 1. Ensure public retained bridge artifact cv14.zip is present and SHA-256 verified
CV14_ZIP="$PRIVATE_DIR/retained/cv14.zip"
CV14_SHA="3f22eab603f54e21a81c0cbd97b4f2fdbab5c580d3720bb6b8beec451a374d1b"
if [ ! -f "$CV14_ZIP" ]; then
  echo "Downloading public retained bridge artifact cv14.zip (15329430289) via gh..."
  gh api repos/HmoobGod/Brave-Frontier-Offline-Public/actions/artifacts/15329430289/zip > "$CV14_ZIP"
fi
echo "$CV14_SHA  $CV14_ZIP" | sha256sum -c -

# 2. Prepare fresh isolated source & build directories
rm -rf "$BUILD_DIR"
mkdir -p "$BUILD_DIR/retained" "$BUILD_DIR/tests"
unzip -q "$CV14_ZIP" -d "$BUILD_DIR/retained"

SRC_DIR="$BUILD_DIR/cv85-source"
echo "=== [1/5] Generating native conversion source via $PREPARE_SCRIPT ==="
(cd "$REPO_DIR" && python3 "$PREPARE_SCRIPT" "$SRC_DIR")

# 3. Run all C (ASan/UBSan), Java, and Python host regression suites
echo "=== [2/5] Running inherited and CV114/CV115 C, Java + Python regression suites ==="
run_c() {
  local name="$1"; shift
  clang -std=c11 -Wall -Wextra -Werror -fsanitize=address,undefined \
    -I"$SRC_DIR" -I"$SRC_DIR/cv14" "$@" -o "$BUILD_DIR/tests/$name"
  "$BUILD_DIR/tests/$name"
}

(
  cd "$REPO_DIR"
  run_c cv95-return tools/native_conversion/cv95/test_return.c "$SRC_DIR/init_route.c" "$SRC_DIR/guest_route.c"
  run_c cv98-hint tools/native_conversion/cv98/test_hint.c "$SRC_DIR/init_route.c" "$SRC_DIR/guest_route.c"
  run_c cv99-update tools/native_conversion/cv101/test_update_compat.c "$SRC_DIR/init_route.c" "$SRC_DIR/guest_route.c"
  run_c cv101-time -O1 tools/native_conversion/cv101/test_time.c "$SRC_DIR/init_route.c" "$SRC_DIR/guest_route.c"
  run_c cv103-banner tools/native_conversion/cv103/test_banner.c
  run_c cv104-daily tools/native_conversion/cv104/test_daily.c "$SRC_DIR/init_route.c" "$SRC_DIR/guest_route.c"

  mkdir -p "$BUILD_DIR/tests/cv103-profile"
  javac --release 8 -d "$BUILD_DIR/tests/cv103-profile" "$SRC_DIR/OfflineArtworkProfile.java" tools/native_conversion/cv103/ArtworkProfileTest.java
  java -cp "$BUILD_DIR/tests/cv103-profile" org.bravefrontier.cv29activity.ArtworkProfileTest

  mkdir -p "$BUILD_DIR/tests/cv106-host"
  javac --release 8 -d "$BUILD_DIR/tests/cv106-host" "$SRC_DIR/PersistentResources.java" "$SRC_DIR/ResourcePins.java" tools/native_conversion/cv106/ResourceStoreTest.java
  java -cp "$BUILD_DIR/tests/cv106-host" org.bravefrontier.cv29activity.ResourceStoreTest

  run_c cv78-gameplay tools/native_conversion/cv78/test_gameplay.c "$SRC_DIR/init_route.c" "$SRC_DIR/guest_route.c"
  run_c cv79-errors tools/native_conversion/cv79/test_error.c "$SRC_DIR/init_route.c" "$SRC_DIR/guest_route.c"
  run_c cv80-progression tools/native_conversion/cv80/test_progression.c "$SRC_DIR/init_route.c" "$SRC_DIR/guest_route.c"
  run_c cv81-dbb tools/native_conversion/cv81/test_dbb.c "$SRC_DIR/init_route.c" "$SRC_DIR/guest_route.c"
  run_c cv87-enhancement tools/native_conversion/cv87/test_enhancement.c "$SRC_DIR/init_route.c" "$SRC_DIR/guest_route.c"
  run_c cv88-rewards tools/native_conversion/cv88/test_rewards.c "$SRC_DIR/init_route.c" "$SRC_DIR/guest_route.c"

  mkdir -p "$BUILD_DIR/tests/cv83-handoff"
  javac --release 8 -d "$BUILD_DIR/tests/cv83-handoff" "$SRC_DIR/ForegroundHandoff.java" tools/native_conversion/cv83/ForegroundHandoffTest.java
  java -cp "$BUILD_DIR/tests/cv83-handoff" org.bravefrontier.cv29activity.ForegroundHandoffTest

  mkdir -p "$BUILD_DIR/tests/cv85-paths"
  javac --release 8 -d "$BUILD_DIR/tests/cv85-paths" "$SRC_DIR/PrivatePath.java" tools/native_conversion/cv85/PrivatePathTest.java
  java -cp "$BUILD_DIR/tests/cv85-paths" org.bravefrontier.cv29activity.PrivatePathTest

  mkdir -p "$BUILD_DIR/tests/cv107-host"
  javac --release 8 -d "$BUILD_DIR/tests/cv107-host" "$SRC_DIR/ContentCatalog.java" "$SRC_DIR/BulkArchiveCatalog.java" "$SRC_DIR/DlcSupplement.java" "$SRC_DIR/RecoveredAssets.java" tools/native_conversion/cv107/RecoveredAssetsTest.java
  java -cp "$BUILD_DIR/tests/cv107-host" org.bravefrontier.cv29activity.RecoveredAssetsTest

  run_c cv108-large -D_DEFAULT_SOURCE -O1 tools/native_conversion/cv108/test_large.c "$SRC_DIR/init_route.c" "$SRC_DIR/guest_route.c" "$SRC_DIR/cv40/async_dls.c" -pthread

  mkdir -p "$BUILD_DIR/tests/cv109-host"
  javac --release 8 -d "$BUILD_DIR/tests/cv109-host" "$SRC_DIR/RetirementGate.java" "$SRC_DIR/LocalLeaseGate.java" tools/native_conversion/cv109/RetirementGateTest.java
  java -cp "$BUILD_DIR/tests/cv109-host" org.bravefrontier.cv29activity.RetirementGateTest

  run_c cv110-progression tools/native_conversion/cv110/test_progression.c "$SRC_DIR/init_route.c" "$SRC_DIR/guest_route.c"
  run_c cv111-world tools/native_conversion/cv111/test_world.c "$SRC_DIR/init_route.c" "$SRC_DIR/guest_route.c"
  run_c cv112-policy tools/native_conversion/cv112/test_policy.c
  run_c cv113-policy tools/native_conversion/cv113/test_policy.c
  python3 tools/native_conversion/cv113/test_permissions.py "$SRC_DIR"
  run_c cv114-progression tools/native_conversion/cv114/test_progression_autobattle.c "$SRC_DIR/init_route.c" "$SRC_DIR/guest_route.c"
  python3 tools/native_conversion/cv116/test_source.py "$SRC_DIR"
)

# 4. Apply requested versionCode / versionName and compile ARM64 native engine + DEX + aligned shell
echo "=== [3/5] Compiling ARM64 native engine + DEX + aligned APK shell ($VERSION_NAME / $VERSION_CODE) ==="
python3 - "$SRC_DIR/AndroidManifest.xml" "$VERSION_CODE" "$VERSION_NAME" <<'EOF'
import pathlib, re, sys
p = pathlib.Path(sys.argv[1])
vc, vn = sys.argv[2], sys.argv[3]
s = p.read_text()
generated = re.search(r'android:versionCode="([0-9]+)"', s)
assert generated and int(generated.group(1)) >= 116001, "stale generated source"
assert int(vc) >= int(generated.group(1)), "requested version would downgrade source"
s2 = re.sub(r'android:versionCode="[0-9]+"', f'android:versionCode="{vc}"', s, count=1)
s2 = re.sub(r'android:versionName="[^"]+"', f'android:versionName="{vn}"', s2, count=1)
assert s2 != s or (f'versionCode="{vc}"' in s and f'versionName="{vn}"' in s)
p.write_text(s2)
EOF

bash "$SRC_DIR/build.sh" "$BUILD_DIR/cv85-build" "$BUILD_DIR/retained"
SHELL_APK="$(find "$BUILD_DIR/cv85-build/delivery" -maxdepth 1 -name '*_source_only_aligned.apk' | head -n 1)"
test -f "$SHELL_APK"

# 5. Attach mandatory pinned CV107-R1 supplement, align with zipalign -f -p 4, and sign (v3)
echo "=== [4/5] Assembling, aligning, and signing lightweight APK ==="
UNSIGNED_RAW="$BUILD_DIR/unsigned_raw.apk"
UNSIGNED_ALIGNED="$BUILD_DIR/unsigned_aligned.apk"
cp "$SHELL_APK" "$UNSIGNED_RAW"

SUPP_TSV="$PRIVATE_DIR/assets/recovered.tsv"
SUPP_ZIP="$PRIVATE_DIR/assets/recovered.zip"
HAS_SUPP="false"
if [ -f "$SUPP_TSV" ] && [ -f "$SUPP_ZIP" ]; then
  HAS_SUPP="true"
  python3 "$SCRIPT_DIR/check_supplement.py" "$SUPP_TSV" "$SUPP_ZIP"
  python3 - "$UNSIGNED_RAW" "$SUPP_TSV" "$SUPP_ZIP" <<'EOF'
import pathlib, sys, zipfile
apk, tsv, pack = map(pathlib.Path, sys.argv[1:4])
with zipfile.ZipFile(apk, "a") as z:
    for name, src in (("assets/offline-extra/recovered.tsv", tsv), ("assets/offline-extra/recovered.zip", pack)):
        zi = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
        zi.compress_type = zipfile.ZIP_STORED
        z.writestr(zi, src.read_bytes())
EOF
else
  echo "ERROR: Required accepted resource supplement missing; refusing signed delivery." >&2
  exit 1
fi

"$BT/zipalign" -f -p 4 "$UNSIGNED_RAW" "$UNSIGNED_ALIGNED"

KEYSTORE="$PRIVATE_DIR/signing/BF_native_signing.p12"
PASSFILE="$PRIVATE_DIR/signing/BF_native_signing_recovery.txt"
SAFE_VER="$(echo "$VERSION_NAME" | tr '.' '_')"
FINAL_APK="$OUT_DIR/BF_${SAFE_VER}_signed.apk"
RECEIPT_JSON="$OUT_DIR/BF_${SAFE_VER}_delivery_receipt.json"

if [ ! -f "$KEYSTORE" ] || [ ! -f "$PASSFILE" ]; then
  echo "ERROR: Private permanent signing files not found in $PRIVATE_DIR/signing/" >&2
  echo "Expected:" >&2
  echo "  $KEYSTORE" >&2
  echo "  $PASSFILE" >&2
  echo "Aligned unsigned APK saved at: $UNSIGNED_ALIGNED" >&2
  exit 2
fi

"$BT/apksigner" sign \
  --v1-signing-enabled false \
  --v2-signing-enabled false \
  --v3-signing-enabled true \
  --v4-signing-enabled false \
  --ks "$KEYSTORE" \
  --ks-type PKCS12 \
  --ks-key-alias "$SIGN_KEY_ALIAS" \
  --ks-pass "file:$PASSFILE" \
  --out "$FINAL_APK" \
  "$UNSIGNED_ALIGNED"

# 6. Verify alignment, v3 signature, manifest, permissions, and payloads
echo "=== [5/5] Verifying alignment, v3 signature, manifest, and payloads ==="
"$BT/zipalign" -c -p 4 "$FINAL_APK"
VERIFY_OUT="$("$BT/apksigner" verify --verbose --print-certs "$FINAL_APK")"
echo "$VERIFY_OUT"
echo "$VERIFY_OUT" | grep -q "Verified using v3 scheme (APK Signature Scheme v3): true"
echo "$VERIFY_OUT" | grep -Fxq "Signer #1 certificate SHA-256 digest: $EXPECTED_CERT_SHA256"
echo "$VERIFY_OUT" | grep -Fxq "Number of signers: 1"

"$BT/aapt2" dump permissions "$FINAL_APK"
python3 "$SCRIPT_DIR/verify_apk.py" \
  --signed "$FINAL_APK" \
  --unsigned "$UNSIGNED_ALIGNED" \
  --expected-version-code "$VERSION_CODE" \
  --expected-version-name "$VERSION_NAME" \
  --expected-cert-sha256 "$EXPECTED_CERT_SHA256" \
  --require-supplement "$HAS_SUPP" \
  --receipt "$RECEIPT_JSON"

echo "PASS: Local build complete -> $FINAL_APK"
