#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
ANDROID_DIR="$ROOT_DIR/android"
WEB_DIR="$ROOT_DIR/web"
ASSETS_SRC="${BF_ASSETS_DIR:-/tmp/bf_fresh_assets}"
KEYSTORE_B64="${BF_REBORN_KEYSTORE_B64:-/tmp/bf-development-debug.keystore.b64}"
OUT_APK="${1:-/tmp/BF_Unbound_Fresh_M1_signed.apk}"

ANDROID_SDK="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-/usr/lib/android-sdk}}"
if [ ! -d "$ANDROID_SDK" ]; then
  for cand in "$HOME/Android/Sdk" "/opt/android-sdk" "/usr/local/android-sdk"; do
    if [ -d "$cand" ]; then ANDROID_SDK="$cand"; break; fi
  done
fi

BUILD_TOOLS="$(ls -d "$ANDROID_SDK"/build-tools/* 2>/dev/null | sort -V | tail -n 1)"
PLATFORM_JAR="$(ls "$ANDROID_SDK"/platforms/android-*/android.jar 2>/dev/null | sort -V | tail -n 1)"

if [ -z "$BUILD_TOOLS" ] || [ -z "$PLATFORM_JAR" ]; then
  echo "ERROR: Android SDK build-tools or android.jar not found under $ANDROID_SDK" >&2
  exit 1
fi

if [ ! -d "$ASSETS_SRC" ]; then
  echo "ERROR: Staged assets directory not found at $ASSETS_SRC" >&2
  exit 1
fi

if [ ! -f "$KEYSTORE_B64" ]; then
  echo "ERROR: Keystore base64 file not found at $KEYSTORE_B64" >&2
  exit 1
fi

WORK_DIR="$(mktemp -d /tmp/bf_unbound_build.XXXXXX)"
trap 'rm -rf "$WORK_DIR"' EXIT

mkdir -p "$WORK_DIR/classes" "$WORK_DIR/dex" "$WORK_DIR/assets/web/assets"

# Copy source web files and staged private assets into temporary build directory
cp -r "$WEB_DIR/"* "$WORK_DIR/assets/web/"
cp -r "$ASSETS_SRC/"* "$WORK_DIR/assets/web/assets/"

# Compile Java sources
javac -source 1.8 -target 1.8 \
  -classpath "$PLATFORM_JAR" \
  -d "$WORK_DIR/classes" \
  "$ANDROID_DIR/src/org/bravefrontier/reborn/MainActivity.java"

# Convert to DEX
"$BUILD_TOOLS/d8" --lib "$PLATFORM_JAR" --output "$WORK_DIR/dex" "$WORK_DIR/classes/org/bravefrontier/reborn/MainActivity.class"

# Package APK with aapt
"$BUILD_TOOLS/aapt" package -f \
  -M "$ANDROID_DIR/AndroidManifest.xml" \
  -A "$WORK_DIR/assets" \
  -I "$PLATFORM_JAR" \
  -F "$WORK_DIR/unaligned.apk"

# Add classes.dex
(cd "$WORK_DIR/dex" && "$BUILD_TOOLS/aapt" add "$WORK_DIR/unaligned.apk" classes.dex >/dev/null)

# Align APK
"$BUILD_TOOLS/zipalign" -f 4 "$WORK_DIR/unaligned.apk" "$WORK_DIR/aligned.apk"

# Decode permanent M3 keystore and sign
base64 -d "$KEYSTORE_B64" > "$WORK_DIR/release.keystore"
"$BUILD_TOOLS/apksigner" sign \
  --ks "$WORK_DIR/release.keystore" \
  --ks-pass pass:android \
  --key-pass pass:android \
  --ks-key-alias androiddebugkey \
  --out "$OUT_APK" \
  "$WORK_DIR/aligned.apk"

"$BUILD_TOOLS/apksigner" verify --print-certs "$OUT_APK"
ls -lh "$OUT_APK"
