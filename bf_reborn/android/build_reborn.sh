#!/usr/bin/env bash
set -euo pipefail

# Reproducible offline Android build for Brave Frontier Reborn (org.bravefrontier.reborn).
# Optional: --private-art-apk <path> merges original portraits & dungeon backdrops locally (never committed to git).

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
WEB_DIR="$ROOT_DIR/web"

PRIVATE_ART_APK=""
OUT_DIR="${BF_REBORN_OUT:-/tmp/bf-reborn-build}"
APK_NAME="BF_Unbound_M16_1_signed.apk"
EXTRA_ART_DIR=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --private-art-apk) PRIVATE_ART_APK="$2"; shift 2 ;;
    --out-dir) OUT_DIR="$2"; shift 2 ;;
    --apk-name) APK_NAME="$2"; shift 2 ;;
    --extra-art-dir) EXTRA_ART_DIR="$2"; shift 2 ;;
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
APK_OUT="$OUT_DIR/$APK_NAME"

# Security gate only: no fallback key generation and no placeholder delivery.
set +x
umask 077
[[ "$APK_NAME" == "$(basename "$APK_NAME")" && ! -e "$APK_OUT" ]] || { echo 'Invalid or existing APK output' >&2; exit 1; }
[[ -n "$PRIVATE_ART_APK" && -f "$PRIVATE_ART_APK" ]] || { echo 'Required private input unavailable; stopping before build' >&2; exit 1; }
SIGN_DIR="$(mktemp -d)"
trap 'rm -rf -- "$SIGN_DIR"' EXIT
export BF_REBORN_STORE_PASS="${BF_REBORN_STORE_PASS:-android}"
export BF_REBORN_KEY_PASS="${BF_REBORN_KEY_PASS:-android}"
bash "$SCRIPT_DIR/check_update_signer.sh" "$SIGN_DIR"

rm -rf "$WORK_DIR"
mkdir -p "$ASSETS_DIR" "$CLASSES_DIR" "$DEX_DIR" "$OUT_DIR"

# 1. Copy public web app files
cp "$WEB_DIR"/{index.html,style.css,catalog.js,engine.js,store.js,app.js} "$ASSETS_DIR/"

# 2. Optionally merge private original Brave Frontier portraits, sprite atlases, audio & dungeon backdrops for all catalog IDs
if [[ -n "$PRIVATE_ART_APK" && -f "$PRIVATE_ART_APK" ]]; then
  python3 - "$PRIVATE_ART_APK" "$WEB_DIR/catalog.js" "$ASSETS_DIR/content" <<'PY'
import pathlib, re, sys, zipfile
apk = pathlib.Path(sys.argv[1])
cat = pathlib.Path(sys.argv[2]).read_text()
out = pathlib.Path(sys.argv[3])
(out / "unit_archive").mkdir(parents=True, exist_ok=True)
(out / "dungeon").mkdir(parents=True, exist_ok=True)
(out / "sprite_atlas").mkdir(parents=True, exist_ok=True)
(out / "sound").mkdir(parents=True, exist_ok=True)
(out / "event").mkdir(parents=True, exist_ok=True)

unit_ids = set(re.findall(r'\bid:\s*(\d+)\b', cat))
atlas_ids = set(re.findall(r'\batlasId:\s*(\d+)\b', cat))
dungeons = set(re.findall(r'dungeon_battle_[\w]+\.jpg', cat))
sounds = set(re.findall(r'content/sound/([\w.-]+\.mp3)', cat))
npc_files = {'assets/content/event/navi_chara1_0.png'}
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

copied_u = set()
copied_d = set()
copied_a = set()
copied_s = set()
copied_ui = 0
with zipfile.ZipFile(apk, 'r') as z:
    for name in z.namelist():
        base = name.rsplit('/', 1)[-1]
        if base.startswith('unit_ills_thum_') and base.endswith('.png'):
            uid = base[len('unit_ills_thum_'):-4]
            if uid in unit_ids:
                (out / "unit_archive" / base).write_bytes(z.read(name))
                copied_u.add(uid)
        elif base.startswith('unit_anime_atlas_') and base.endswith('.png'):
            aid = base[len('unit_anime_atlas_'):-4]
            if aid in atlas_ids:
                (out / "sprite_atlas" / base).write_bytes(z.read(name))
                copied_a.add(aid)
        elif base in dungeons:
            (out / "dungeon" / base).write_bytes(z.read(name))
            copied_d.add(base)
        elif name.startswith('assets/content/sound/') and base in sounds:
            (out / "sound" / base).write_bytes(z.read(name))
            copied_s.add(base)
        elif name in npc_files:
            (out / "event" / base).write_bytes(z.read(name))
            copied_ui += 1
        elif name.startswith(ui_prefixes) and not name.endswith('/'):
            rel = name[len('assets/content/'):]
            dest = out / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(z.read(name))
            copied_ui += 1
assert copied_u == unit_ids, f"Missing portraits: {sorted(unit_ids - copied_u)}"
assert copied_d == dungeons, f"Missing dungeons: {sorted(dungeons - copied_d)}"
assert copied_a == atlas_ids, f"Missing atlases: {sorted(atlas_ids - copied_a)}"
assert copied_s == sounds, f"Missing sounds: {sorted(sounds - copied_s)}"
print(f"Merged private art: {len(copied_u)} unit portraits, {len(copied_d)} dungeon backdrops, {len(copied_a)} sprite atlases, {len(copied_s)} BGM tracks, {copied_ui} original BF UI sprites")
PY
fi

# 2b. Optionally merge private M7 art staged outside git (content/logincampaign, content/battle)
if [[ -n "$EXTRA_ART_DIR" ]]; then
  [[ -d "$EXTRA_ART_DIR/content" ]] || { echo 'Extra art dir must contain content/' >&2; exit 1; }
  mkdir -p "$ASSETS_DIR/content"
  cp -R "$EXTRA_ART_DIR/content/." "$ASSETS_DIR/content/"
  echo "Merged extra private art: $(find "$EXTRA_ART_DIR/content" -type f | wc -l) files"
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

# Stage privately and verify before publishing.
CANDIDATE="$WORK_DIR/candidate.apk"
"$BT/apksigner" sign \
  --ks "$SIGN_DIR/sign.keystore" \
  --ks-pass env:BF_REBORN_STORE_PASS \
  --key-pass env:BF_REBORN_KEY_PASS \
  --ks-key-alias androiddebugkey \
  --out "$CANDIDATE" \
  "$WORK_DIR/aligned.apk"
rm -f "$SIGN_DIR/sign.keystore"
unset BF_REBORN_STORE_PASS BF_REBORN_KEY_PASS

# 5. Verify alignment, signature, package, and zero permissions
"$BT/zipalign" -c -p 4 "$CANDIDATE"
"$BT/apksigner" verify --verbose --print-certs "$CANDIDATE" > "$WORK_DIR/signature.txt"
[[ "$(grep -E '^Signer #[0-9]+ certificate SHA-256 digest:' "$WORK_DIR/signature.txt")" == 'Signer #1 certificate SHA-256 digest: a0920f3c9065cb5260e60b7c7f57f1d0a38b2cad05c6c69b73f33a593d25e660' ]] || { echo 'Unexpected APK signer' >&2; exit 1; }
BADGING="$("$BT/aapt2" dump badging "$CANDIDATE")"
echo "$BADGING" | grep -F "package: name='org.bravefrontier.reborn'"
if echo "$BADGING" | grep -q "uses-permission"; then
  echo "ERROR: Unexpected permissions found!" >&2
  exit 1
fi
echo "Permissions: 0 (100% offline, no INTERNET)"
echo "$BADGING" | grep -F "versionCode='22'"
ln "$CANDIDATE" "$APK_OUT"
sha256sum "$APK_OUT"
ls -lh "$APK_OUT"
