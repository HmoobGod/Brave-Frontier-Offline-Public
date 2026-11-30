#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
sdk="${ANDROID_HOME:?}"
bt="$sdk/build-tools/35.0.0"
ndk="$sdk/ndk/29.0.14206865/toolchains/llvm/prebuilt/linux-x86_64"
jar="$sdk/platforms/android-35/android.jar"
out="$(realpath -m "$1")"
mkdir -p "$out"/{classes,stub,adapter,adapterdex,dex,lib/arm64-v8a,assets/source,delivery}
# Compiler-only superclass stub. Never package stub or original classes.
javac -source 8 -target 8 -classpath "$jar" -d "$out/classes" "$here"/*.java
javac -source 8 -target 8 -classpath "$jar" -d "$out/stub" "$here/compile-stub/sg/gumi/bravefrontier/BraveFrontier.java" "$here/compile-stub/org/cocos2dx/lib/Cocos2dxActivity.java"
jar cf "$out/stub.jar" -C "$out/stub" .
jar cf "$out/host.jar" -C "$out/classes" .
javac -source 8 -target 8 -classpath "$jar:$out/host.jar:$out/stub.jar" -d "$out/adapter" "$here/adapter/org/bravefrontier/cv29adapter/"*.java
"$bt/d8" --min-api 30 --lib "$jar" --classpath "$out/stub.jar" --classpath "$out/host.jar" --output "$out/adapterdex" $(find "$out/adapter" -name '*.class')
cp "$out/adapterdex/classes.dex" "$out/assets/cv29-adapter.dex"
"$bt/d8" --min-api 30 --lib "$jar" --output "$out/dex" "$out/host.jar"
"$ndk/bin/aarch64-linux-android30-clang" -shared -fPIC -O2 -Wall -Wextra -Werror -Wl,-z,defs,-z,max-page-size=16384 "$here/marker.c" -o "$out/lib/arm64-v8a/libcv29marker.so"
"$bt/aapt2" link -I "$jar" --manifest "$here/AndroidManifest.xml" -o "$out/unsigned.apk"
cp "$here"/{*.java,AndroidManifest.xml,build.sh,marker.c} "$out/assets/source/"
cp -a "$here/adapter" "$here/compile-stub" "$out/assets/source/"
(cd "$out"; cp dex/classes.dex .; zip -q -0 unsigned.apk classes.dex; zip -q -6 unsigned.apk lib/arm64-v8a/*.so; zip -q -r unsigned.apk assets)
"$bt/zipalign" -f 4 "$out/unsigned.apk" "$out/aligned.apk"
keytool -genkeypair -keystore "$out/disposable.jks" -storepass cv29test -keypass cv29test -alias cv29 -keyalg RSA -keysize 2048 -validity 3650 -dname 'CN=CV29 Independent Activity Diagnostic'
apk="$out/delivery/BF_CV29_Original_Activity_Test.apk"
"$bt/apksigner" sign --ks "$out/disposable.jks" --ks-pass pass:cv29test --key-pass pass:cv29test --out "$apk" "$out/aligned.apk"
rm -f "$out/disposable.jks"
"$bt/apksigner" verify --verbose --print-certs "$apk" > "$out/delivery/signature.txt"
"$bt/aapt" dump permissions "$apk" > "$out/delivery/permissions.txt"
! grep -q 'uses-permission' "$out/delivery/permissions.txt"
"$bt/aapt" dump badging "$apk" > "$out/delivery/badging.txt"
grep -F "package: name='org.bravefrontier.cv29activity'" "$out/delivery/badging.txt"
grep -F "native-code: 'arm64-v8a'" "$out/delivery/badging.txt"
python3 - "$apk" <<'PY'
import struct,sys,zipfile

def classes(b):
 u=lambda o:struct.unpack_from('<I',b,o)[0]
 strings=[]
 for i in range(u(56)):
  off=u(u(60)+i*4)
  while b[off]&128:off+=1
  off+=1;strings.append(b[off:b.index(0,off)].decode('utf8','replace'))
 types=[strings[u(u(68)+i*4)] for i in range(u(64))]
 return {types[u(u(100)+32*i)] for i in range(u(96))}
with zipfile.ZipFile(sys.argv[1]) as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
 host=classes(z.read('classes.dex')); adapter=classes(z.read('assets/cv29-adapter.dex'))
 assert all(x.startswith('Lorg/bravefrontier/cv29activity/') for x in host),host
 assert adapter=={'Lorg/bravefrontier/cv29adapter/OriginalActivity;','Lorg/bravefrontier/cv29adapter/EngineActivity;'},adapter
 assert [n for n in z.namelist() if n.startswith('lib/') and n.endswith('.so')]==['lib/arm64-v8a/libcv29marker.so']
 print('Only independent host/adapter classes and ARM64 marker packaged. No original game bytes or superclass stub dex.')
PY
(cd "$out/delivery"; sha256sum BF_CV29_Original_Activity_Test.apk > SHA256SUMS)
echo 'Signed independent original Activity diagnostic only; original input imported privately on tablet. No original Activity runtime proof yet.' > "$out/delivery/STATUS.txt"
