#!/usr/bin/env bash
set -euo pipefail

# Reproducible offline Android build for Brave Frontier Reborn (org.bravefrontier.reborn).
# Optional: --private-art-apk <path> merges original portraits & dungeon backdrops locally (never committed to git).

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
WEB_DIR="$ROOT_DIR/web"

PRIVATE_ART_APK=""
OUT_DIR="${BF_REBORN_OUT:-/tmp/bf-reborn-build}"
APK_NAME="BF_Reborn_M1_signed.apk"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --private-art-apk) PRIVATE_ART_APK="$2"; shift 2 ;;
    --out-dir) OUT_DIR="$2"; shift 2 ;;
    --apk-name) APK_NAME="$2"; shift 2 ;;
    *) echo "Unknown arg: $1" >&2; exit 2 ;;
  esac
done

ANDROID_SDK="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-/opt/android-sdk}}"
BT="$ANDROID_SDK/build-tools/35.0.0"
PLATFORM_JAR="$ANDROID_SDK/platforms/android-35/android.jar"

WORK_DIR="$OUT_DIR/work"
ASSETS_DIR="$WORK_DIR/assets/reborn"
CLASSES_DIR="$WORK_DIR/classes"
DEX_DIR="$WORK_DIR/dex"
KEYSTORE="${BF_REBORN_KEYSTORE:-$OUT_DIR/bf-reborn-dev.jks}"
APK_OUT="$OUT_DIR/$APK_NAME"

rm -rf "$WORK_DIR"
mkdir -p "$ASSETS_DIR" "$CLASSES_DIR" "$DEX_DIR" "$OUT_DIR"

# 1. Copy public web app files
cp "$WEB_DIR"/{index.html,style.css,catalog.js,engine.js,store.js,app.js} "$ASSETS_DIR/"

# 2. Optionally merge private original Brave Frontier portraits & dungeon backdrops for all catalog IDs
if [[ -n "$PRIVATE_ART_APK" && -f "$PRIVATE_ART_APK" ]]; then
  python3 - "$PRIVATE_ART_APK" "$WEB_DIR/catalog.js" "$ASSETS_DIR/content" <<'PY'
import pathlib, re, sys, zipfile
apk = pathlib.Path(sys.argv[1])
cat = pathlib.Path(sys.argv[2]).read_text()
out = pathlib.Path(sys.argv[3])
(out / "unit_archive").mkdir(parents=True, exist_ok=True)
(out / "dungeon").mkdir(parents=True, exist_ok=True)

unit_ids = set(re.findall(r'\bid:\s*(\d+)\b', cat))
dungeons = set(re.findall(r'dungeon_battle_\d+\.jpg', cat))
ui_prefixes = (
    'assets/content/header/',
    'assets/content/footer/',
    'assets/content/home/',
    'assets/content/battle/',
    'assets/content/battle_actions/',
    'assets/content/area/',
    'assets/content/mission_select/',
    'assets/content/party_edit/',
    'assets/content/unit_top/',
)

copied_u = 0
copied_d = 0
copied_ui = 0
with zipfile.ZipFile(apk, 'r') as z:
    for name in z.namelist():
        base = name.rsplit('/', 1)[-1]
        if base.startswith('unit_ills_thum_') and base.endswith('.png'):
            uid = base[len('unit_ills_thum_'):-4]
            if uid in unit_ids:
                (out / "unit_archive" / base).write_bytes(z.read(name))
                copied_u += 1
        elif base in dungeons:
            (out / "dungeon" / base).write_bytes(z.read(name))
            copied_d += 1
        elif name.startswith(ui_prefixes) and not name.endswith('/'):
            rel = name[len('assets/content/'):]
            dest = out / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(z.read(name))
            copied_ui += 1
print(f"Merged private art: {copied_u} unit portraits, {copied_d} dungeon backdrops, {copied_ui} original BF UI sprites")
PY
fi

# 3. Compile resources & link assets
"$BT/aapt2" compile --dir "$SCRIPT_DIR/res" -o "$WORK_DIR/res.zip"
"$BT/aapt2" link \
  -I "$PLATFORM_JAR" \
  --manifest "$SCRIPT_DIR/AndroidManifest.xml" \
  -A "$WORK_DIR/assets" \
  -o "$WORK_DIR/unsigned.apk" \
  "$WORK_DIR/res.zip"

# 4. Compile Java & DEX
javac --release 8 -cp "$PLATFORM_JAR" -d "$CLASSES_DIR" \
  "$SCRIPT_DIR/src/org/bravefrontier/reborn/RebornActivity.java"
"$BT/d8" --min-api 26 --lib "$PLATFORM_JAR" --output "$DEX_DIR" \
  $(find "$CLASSES_DIR" -name '*.class' | sort)

python3 - "$WORK_DIR/unsigned.apk" "$DEX_DIR/classes.dex" <<'PY'
import sys, zipfile
with zipfile.ZipFile(sys.argv[1], 'a', compression=zipfile.ZIP_DEFLATED) as z:
    z.write(sys.argv[2], 'classes.dex')
PY

"$BT/zipalign" -f -p 4 "$WORK_DIR/unsigned.apk" "$WORK_DIR/aligned.apk"

if [[ -n "${BF_REBORN_KEYSTORE_B64:-}" && -f "${BF_REBORN_KEYSTORE_B64}" ]]; then
  base64 -d "$BF_REBORN_KEYSTORE_B64" > "$WORK_DIR/sign.keystore"
  "$BT/apksigner" sign \
    --ks "$WORK_DIR/sign.keystore" \
    --ks-pass pass:android \
    --key-pass pass:android \
    --ks-key-alias androiddebugkey \
    --out "$APK_OUT" \
    "$WORK_DIR/aligned.apk"
  rm -f "$WORK_DIR/sign.keystore"
else
  if [[ ! -f "$KEYSTORE" ]]; then
    keytool -genkeypair -noprompt \
      -keystore "$KEYSTORE" -storetype PKCS12 \
      -storepass bf-reborn-dev -keypass bf-reborn-dev \
      -alias bf-reborn-dev -keyalg RSA -keysize 2048 -validity 3650 \
      -dname "CN=Brave Frontier Reborn, OU=Offline, O=BFReborn, C=US" >/dev/null 2>&1
  fi
  "$BT/apksigner" sign \
    --ks "$KEYSTORE" \
    --ks-pass pass:bf-reborn-dev \
    --key-pass pass:bf-reborn-dev \
    --ks-key-alias bf-reborn-dev \
    --out "$APK_OUT" \
    "$WORK_DIR/aligned.apk"
fi

# 5. Verify alignment, signature, package, and zero permissions
"$BT/zipalign" -c -p 4 "$APK_OUT"
"$BT/apksigner" verify --verbose --print-certs "$APK_OUT" | grep -E "Verifies|Signer #1 certificate SHA-256"
BADGING="$("$BT/aapt2" dump badging "$APK_OUT")"
echo "$BADGING" | grep -F "package: name='org.bravefrontier.reborn'"
if echo "$BADGING" | grep -q "uses-permission:"; then
  echo "ERROR: Unexpected permissions found!" >&2
  exit 1
fi
echo "Permissions: 0 (100% offline, no INTERNET)"
sha256sum "$APK_OUT"
ls -lh "$APK_OUT"
