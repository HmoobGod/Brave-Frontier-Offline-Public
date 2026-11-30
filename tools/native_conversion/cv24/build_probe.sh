#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
sdk="${ANDROID_HOME:?}"
bt="$sdk/build-tools/35.0.0"
ndk="$sdk/ndk/29.0.14206865/toolchains/llvm/prebuilt/linux-x86_64"
jar="$sdk/platforms/android-35/android.jar"
bundle="$(realpath "$1")"
out="$(realpath -m "$2")"
mkdir -p "$out/classes" "$out/dex" "$out/lib/arm64-v8a"
(cd "$bundle"; sha256sum -c SHA256SUMS)
echo '20f856501929eb27aa7a5832defaf67dba0919a36a4e1c65a995774e22525d6f  libofflinemod.so' | (cd "$bundle"; sha256sum -c -)
echo '572ef6335e09b7b64548d8d2afba22daa745fa41a58caa4c8fb7488830db56ab  libbfbridge.so' | (cd "$bundle"; sha256sum -c -)
echo '0c52cfab2df0d957d8b346a2bdc5ae8d71feca2591924d77e1cd724d5bf74352  libc++_shared.so' | (cd "$bundle"; sha256sum -c -)
cp "$bundle"/{libofflinemod.so,libbfbridge.so,libc++_shared.so} "$out/lib/arm64-v8a/"
"$ndk/bin/aarch64-linux-android30-clang" -shared -fPIC -O2 -Wall -Wextra -Werror -Wl,-z,defs,-z,max-page-size=16384 -L"$bundle" -Wl,-rpath-link,"$bundle" "$here/probe.c" -lbfbridge -lGLESv2 -o "$out/lib/arm64-v8a/libcv24probe.so"
javac -source 8 -target 8 -classpath "$jar" -d "$out/classes" "$here/ProbeActivity.java"
"$bt/d8" --min-api 30 --lib "$jar" --output "$out/dex" $(find "$out/classes" -name '*.class')
"$bt/aapt2" link -I "$jar" --manifest "$here/AndroidManifest.xml" -o "$out/unsigned.apk"
(cd "$out"; cp dex/classes.dex .; zip -q -0 unsigned.apk classes.dex lib/arm64-v8a/*.so)
"$bt/zipalign" -f 4 "$out/unsigned.apk" "$out/aligned.apk"
keytool -genkeypair -keystore "$out/temporary.jks" -storepass cv24test -keypass cv24test -alias cv24 -keyalg RSA -keysize 2048 -validity 2 -dname 'CN=Disposable CV24 Diagnostic'
"$bt/apksigner" sign --ks "$out/temporary.jks" --ks-pass pass:cv24test --key-pass pass:cv24test --out "$out/probe.apk" "$out/aligned.apk"
"$bt/apksigner" verify "$out/probe.apk"
"$bt/aapt" dump permissions "$out/probe.apk" > "$out/permissions.txt"
! grep -q 'android.permission.INTERNET' "$out/permissions.txt"
"$ndk/bin/llvm-readelf" -h "$out/lib/arm64-v8a/libcv24probe.so" | grep AArch64
rm -f "$out/temporary.jks"
