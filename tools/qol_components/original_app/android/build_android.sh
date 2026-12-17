#!/usr/bin/env bash
set -euo pipefail

# Reproducible offline build for Haven Collection independent Android APK (org.havencollection.app).
# Uses only the installed Android SDK (aapt2, d8, zipalign, apksigner) and JDK — zero network access.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
QOL_DIR="$(cd "$APP_DIR/.." && pwd)"

ANDROID_SDK="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-/opt/android-sdk}}"
if [[ ! -d "$ANDROID_SDK" ]]; then
  echo "Android SDK not found at $ANDROID_SDK" >&2
  exit 1
fi

BUILD_TOOLS_DIR="${ANDROID_BUILD_TOOLS:-}"
if [[ -z "$BUILD_TOOLS_DIR" ]]; then
  if [[ -d "$ANDROID_SDK/build-tools/35.0.0" ]]; then
    BUILD_TOOLS_DIR="$ANDROID_SDK/build-tools/35.0.0"
  else
    BUILD_TOOLS_DIR="$(find "$ANDROID_SDK/build-tools" -mindepth 1 -maxdepth 1 -type d | sort -V | tail -n 1)"
  fi
fi

PLATFORM_JAR="${ANDROID_PLATFORM_JAR:-}"
if [[ -z "$PLATFORM_JAR" ]]; then
  if [[ -f "$ANDROID_SDK/platforms/android-35/android.jar" ]]; then
    PLATFORM_JAR="$ANDROID_SDK/platforms/android-35/android.jar"
  else
    PLATFORM_JAR="$(find "$ANDROID_SDK/platforms" -mindepth 2 -maxdepth 2 -name android.jar | sort -V | tail -n 1)"
  fi
fi

OUT_DIR="${HAVEN_ANDROID_OUT:-/tmp/haven-android-build}"
WORK_DIR="$OUT_DIR/work"
ASSETS_DIR="$WORK_DIR/assets/haven"
RES_ZIP="$WORK_DIR/res.zip"
CLASSES_DIR="$WORK_DIR/classes"
DEX_DIR="$WORK_DIR/dex"
KEYSTORE="${HAVEN_DEBUG_KEYSTORE:-$OUT_DIR/haven-dev-debug.jks}"
APK_OUT="$OUT_DIR/HavenCollection-debug.apk"

rm -rf "$WORK_DIR"
mkdir -p "$ASSETS_DIR" "$CLASSES_DIR" "$DEX_DIR" "$OUT_DIR"

# 1. Stage local web assets (rewrite ../qol_model.js -> qol_model.js for flat offline bundle)
cp "$QOL_DIR/qol_model.js" "$ASSETS_DIR/qol_model.js"
cp "$APP_DIR/style.css" "$ASSETS_DIR/style.css"
cp "$APP_DIR/model.js" "$ASSETS_DIR/model.js"
cp "$APP_DIR/store.js" "$ASSETS_DIR/store.js"
cp "$APP_DIR/app.js" "$ASSETS_DIR/app.js"
sed 's|src="\.\./qol_model\.js"|src="qol_model.js"|g' "$APP_DIR/index.html" > "$ASSETS_DIR/index.html"

# 2. Compile & link Android resources + assets
"$BUILD_TOOLS_DIR/aapt2" compile --dir "$SCRIPT_DIR/res" -o "$RES_ZIP"
"$BUILD_TOOLS_DIR/aapt2" link \
  -I "$PLATFORM_JAR" \
  --manifest "$SCRIPT_DIR/AndroidManifest.xml" \
  -A "$WORK_DIR/assets" \
  -o "$WORK_DIR/unsigned.apk" \
  "$RES_ZIP"

# 3. Compile Java activity & convert to DEX
javac --release 8 -cp "$PLATFORM_JAR" -d "$CLASSES_DIR" \
  "$SCRIPT_DIR/src/org/havencollection/app/HavenActivity.java"
"$BUILD_TOOLS_DIR/d8" \
  --min-api 26 \
  --lib "$PLATFORM_JAR" \
  --output "$DEX_DIR" \
  $(find "$CLASSES_DIR" -name '*.class' | sort)

# 4. Add classes.dex into APK, zipalign, and sign with distinct dev/debug key
python3 - "$WORK_DIR/unsigned.apk" "$DEX_DIR/classes.dex" <<'PY'
import sys, zipfile
with zipfile.ZipFile(sys.argv[1], 'a', compression=zipfile.ZIP_DEFLATED) as zf:
    zf.write(sys.argv[2], 'classes.dex')
PY

"$BUILD_TOOLS_DIR/zipalign" -f -p 4 "$WORK_DIR/unsigned.apk" "$WORK_DIR/aligned.apk"

if [[ ! -f "$KEYSTORE" ]]; then
  keytool -genkeypair -noprompt \
    -keystore "$KEYSTORE" \
    -storetype PKCS12 \
    -storepass haven-dev-debug \
    -keypass haven-dev-debug \
    -alias haven-dev-debug \
    -keyalg RSA -keysize 2048 -validity 3650 \
    -dname "CN=Haven Collection Dev, OU=Original App, O=Haven, C=US" >/dev/null 2>&1
fi

"$BUILD_TOOLS_DIR/apksigner" sign \
  --ks "$KEYSTORE" \
  --ks-pass pass:haven-dev-debug \
  --key-pass pass:haven-dev-debug \
  --ks-key-alias haven-dev-debug \
  --out "$APK_OUT" \
  "$WORK_DIR/aligned.apk"

# 5. Run automated APK & manifest verification
python3 "$SCRIPT_DIR/verify_android_apk.py" "$APK_OUT" "$BUILD_TOOLS_DIR"
