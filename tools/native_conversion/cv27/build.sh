#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
sdk="${ANDROID_HOME:?}"
bt="$sdk/build-tools/35.0.0"
ndk="$sdk/ndk/29.0.14206865/toolchains/llvm/prebuilt/linux-x86_64"
jar="$sdk/platforms/android-35/android.jar"
bundle="$(realpath "$1")"; out="$(realpath -m "$2")"
mkdir -p "$out"/{classes,dex,lib/arm64-v8a,assets/notices,delivery}
(cd "$bundle"; sha256sum -c SHA256SUMS)
echo '20f856501929eb27aa7a5832defaf67dba0919a36a4e1c65a995774e22525d6f  libofflinemod.so' | (cd "$bundle"; sha256sum -c -)
echo '572ef6335e09b7b64548d8d2afba22daa745fa41a58caa4c8fb7488830db56ab  libbfbridge.so' | (cd "$bundle"; sha256sum -c -)
echo '0c52cfab2df0d957d8b346a2bdc5ae8d71feca2591924d77e1cd724d5bf74352  libc++_shared.so' | (cd "$bundle"; sha256sum -c -)
echo '259e2f3d9f503621bb53072e99df58d0c26f9c30035959fc036adaf2fe32ece8  worker_transport.hpp' | (cd "$here/../cv19"; sha256sum -c -)
cp "$bundle"/{libofflinemod.so,libbfbridge.so,libc++_shared.so} "$out/lib/arm64-v8a/"
"$ndk/bin/aarch64-linux-android30-clang" -std=c11 -D_GNU_SOURCE -fPIC -O2 -Wall -Wextra -Werror -c "$here/../cv21/file_delivery.c" -o "$out/file_delivery.o"
"$ndk/bin/aarch64-linux-android30-clang++" -shared -fPIC -fvisibility=hidden -std=c++17 -O2 -Wall -Wextra -Werror -Wl,-z,defs,-z,max-page-size=16384 -L"$bundle" -Wl,-rpath-link,"$bundle" "$here/tablet.cpp" "$out/file_delivery.o" -lbfbridge -lGLESv2 -o "$out/lib/arm64-v8a/libcv27tablet.so"
javac -source 8 -target 8 -classpath "$jar" -d "$out/classes" "$here/TabletActivity.java"
"$bt/d8" --min-api 30 --lib "$jar" --output "$out/dex" $(find "$out/classes" -name '*.class')
"$bt/aapt2" link -I "$jar" --manifest "$here/AndroidManifest.xml" -o "$out/unsigned.apk"
cp "$bundle"/{LICENSE,source-pins.txt,CV05_compile_candidate.zip,upstream-changes.patch,cv08-capture.patch,cv09-tuning.patch,cv10-reflection.patch,bridge.cpp,bridge.h,embedded.hpp,native-conversion-compile.yml,cv14-native-bridge.yml} "$out/assets/notices/"
cp -a "$bundle/dependency-notices" "$out/assets/notices/"
cp "$here"/{TabletActivity.java,tablet.cpp,AndroidManifest.xml,build.sh} "$out/assets/notices/"
cp "$here/../cv19/worker_transport.hpp" "$here/../cv21/file_delivery.c" "$here/../cv21/file_delivery.h" "$out/assets/notices/"
(cd "$out"; cp dex/classes.dex .; zip -q -0 unsigned.apk classes.dex; zip -q -6 unsigned.apk lib/arm64-v8a/*.so; zip -q -r unsigned.apk assets)
"$bt/zipalign" -f 4 "$out/unsigned.apk" "$out/aligned.apk"
# Independent one-off diagnostic signature only; never production signing credentials.
keytool -genkeypair -keystore "$out/disposable.jks" -storepass cv27test -keypass cv27test -alias cv27 -keyalg RSA -keysize 2048 -validity 3650 -dname 'CN=Brave Frontier CV27 Independent Diagnostic'
"$bt/apksigner" sign --ks "$out/disposable.jks" --ks-pass pass:cv27test --key-pass pass:cv27test --out "$out/delivery/BF_CV27_Tablet_Diagnostic.apk" "$out/aligned.apk"
rm -f "$out/disposable.jks"
apk="$out/delivery/BF_CV27_Tablet_Diagnostic.apk"
"$bt/apksigner" verify --verbose --print-certs "$apk" > "$out/delivery/signature.txt"
"$bt/aapt" dump permissions "$apk" > "$out/delivery/permissions.txt"
! grep -q 'android.permission.INTERNET' "$out/delivery/permissions.txt"
"$bt/aapt" dump badging "$apk" > "$out/delivery/badging.txt"
grep -F "package: name='org.bravefrontier.cv27tablet'" "$out/delivery/badging.txt"
grep -F "native-code: 'arm64-v8a'" "$out/delivery/badging.txt"
"$ndk/bin/llvm-readelf" -h -d -l -W "$out/lib/arm64-v8a/libcv27tablet.so" > "$out/delivery/elf.txt"
grep -q AArch64 "$out/delivery/elf.txt"
grep -q libbfbridge.so "$out/delivery/elf.txt"
python3 - "$apk" <<'PY'
import hashlib,sys,zipfile
pins={'libofflinemod.so':'20f856501929eb27aa7a5832defaf67dba0919a36a4e1c65a995774e22525d6f','libbfbridge.so':'572ef6335e09b7b64548d8d2afba22daa745fa41a58caa4c8fb7488830db56ab','libc++_shared.so':'0c52cfab2df0d957d8b346a2bdc5ae8d71feca2591924d77e1cd724d5bf74352'}
with zipfile.ZipFile(sys.argv[1]) as z:
 assert z.testzip() is None
 assert len(z.namelist())==len(set(z.namelist()))
 for n,h in pins.items():assert hashlib.sha256(z.read('lib/arm64-v8a/'+n)).hexdigest()==h,n
 assert 'lib/arm64-v8a/libgame.so' not in z.namelist()
 assert not any(n.startswith('assets/game_content/') for n in z.namelist())
 print('Exact native server + bridge + runtime; no original game library or client assets.')
PY
(cd "$out/delivery"; sha256sum BF_CV27_Tablet_Diagnostic.apk > SHA256SUMS)
echo 'Signed separate diagnostic only; exact build validated; private data/device runtime not executed by this job.' > "$out/delivery/STATUS.txt"
