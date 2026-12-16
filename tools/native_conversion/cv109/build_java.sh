#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
shell="$(realpath "$1")"
out="$(realpath -m "$2")"
sdk="$ANDROID_HOME"
bt="$sdk/build-tools/35.0.0"
jar="$sdk/platforms/android-35/android.jar"
echo "236c382920c7f70f2b8eac7a78efca53e1aaa0bfc9e4d8712df6cb8664e1a66c  $shell" | sha256sum -c -
mkdir -p "$out"/{classes,stub,adapter,adapterdex,dex,delivery,host-test}
unzip -q "$shell" 'assets/source/*' -d "$out"
src="$out/assets/source"
python3 "$here/prepare.py" "$src" --existing
javac --release 8 -d "$out/host-test" "$src/LocalLeaseGate.java" "$here/RetirementTest.java"
java -cp "$out/host-test" org.bravefrontier.cv29activity.RetirementTest | tee "$out/delivery/host.log"
javac -source 8 -target 8 -classpath "$jar" -d "$out/classes" "$src"/*.java
javac -source 8 -target 8 -classpath "$jar" -d "$out/stub" $(find "$src/compile-stub" -name '*.java')
jar cf "$out/stub.jar" -C "$out/stub" .
jar cf "$out/host.jar" -C "$out/classes" .
javac -source 8 -target 8 -classpath "$jar:$out/host.jar:$out/stub.jar" -d "$out/adapter" $(find "$src/adapter" -name '*.java')
"$bt/d8" --min-api 33 --lib "$jar" --classpath "$out/stub.jar" --classpath "$out/host.jar" --output "$out/adapterdex" $(find "$out/adapter" -name '*.class')
"$bt/d8" --min-api 33 --lib "$jar" --output "$out/dex" "$out/host.jar"
"$bt/aapt2" link -I "$jar" --manifest "$src/AndroidManifest.xml" -o "$out/manifest.apk"
python3 - "$shell" "$out" <<'PY'
import pathlib,sys,zipfile,hashlib
base=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2])
src=out/'assets/source'
changed={'LocalLeaseGate.java','RuntimeSupport.java','WorkerEntry.java','MainActivity.java','AndroidManifest.xml','build.sh','adapter/org/bravefrontier/cv29adapter/EngineActivity.java','adapter/sg/gumi/util/Cv47LocalDownloadManager.java'}
replacements={'assets/source/'+p:(src/p).read_bytes() for p in changed}
replacements.update({'classes.dex':(out/'dex/classes.dex').read_bytes(),'assets/cv29-adapter.dex':(out/'adapterdex/classes.dex').read_bytes()})
with zipfile.ZipFile(out/'manifest.apk') as z:replacements['AndroidManifest.xml']=z.read('AndroidManifest.xml')
with zipfile.ZipFile(base) as old,zipfile.ZipFile(out/'unsigned.apk','w') as new:
 assert old.testzip() is None and len(old.namelist())==len(set(old.namelist()))
 assert replacements.keys()<=set(old.namelist())
 for e in old.infolist():
  data=old.read(e);replacement=replacements.get(e.filename,data)
  if e.filename in replacements:assert data!=replacement,e.filename
  elif e.filename.startswith('assets/source/') and not e.is_dir():assert data==(out/e.filename).read_bytes(),e.filename
  new.writestr(e,replacement)
with zipfile.ZipFile(base) as old,zipfile.ZipFile(out/'unsigned.apk') as new:
 assert old.namelist()==new.namelist() and new.testzip() is None
 actual={n for n in old.namelist() if old.read(n)!=new.read(n)}
 assert actual==replacements.keys(),actual
 libs=[n for n in old.namelist() if n.startswith('lib/') and n.endswith('.so')]
 assert len(libs)==6
 for n in libs:print(hashlib.sha256(new.read(n)).hexdigest(),n)
 print('Exact CV108 shell member set retained; only 11 expected Java/manifest/source entries changed; six native libraries byte-identical.')
PY
"$bt/zipalign" -f 4 "$out/unsigned.apk" "$out/delivery/CV109_source_only_aligned.apk"
"$bt/zipalign" -c 4 "$out/delivery/CV109_source_only_aligned.apk"
keytool -genkeypair -keystore "$out/disposable.jks" -storepass cv29test -keypass cv29test -alias cv29 -keyalg RSA -keysize 2048 -validity 3650 -dname 'CN=CV109 CI Only'
apk="$out/delivery/BF_CV109_Source_Only.apk"
"$bt/apksigner" sign --ks "$out/disposable.jks" --ks-pass pass:cv29test --key-pass pass:cv29test --out "$apk" "$out/delivery/CV109_source_only_aligned.apk"
rm -f "$out/disposable.jks"
"$bt/apksigner" verify --verbose --print-certs "$apk" > "$out/delivery/signature.txt"
"$bt/aapt" dump permissions "$apk" > "$out/delivery/permissions.txt"
test "$(grep '^uses-permission' "$out/delivery/permissions.txt")" = "uses-permission: name='android.permission.ACCESS_NETWORK_STATE'"
"$bt/aapt" dump badging "$apk" > "$out/delivery/badging.txt"
grep -F "package: name='org.bravefrontier.offlinenative' versionCode='109001' versionName='CV109'" "$out/delivery/badging.txt"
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
 assert all(x.startswith('Lorg/bravefrontier/cv29activity/') for x in classes(z.read('classes.dex')))
 assert classes(z.read('assets/cv29-adapter.dex'))=={'Lorg/bravefrontier/cv29adapter/OriginalActivity;','Lorg/bravefrontier/cv29adapter/EngineActivity;','Lorg/bravefrontier/cv29adapter/ObservedRenderer;','Lorg/bravefrontier/cv29adapter/NativeRoute;','Lsg/gumi/util/Cv47LocalDownloadManager;','Lsg/gumi/util/Cv47LocalDownloadManager$LocalClient;','Lsg/gumi/util/Cv47LocalDownloadManager$LocalDirector;'}
 assert not any(n.startswith(('assets/game_content/','assets/offline-client/','assets/offline-packs/','assets/offline-bulk/')) for n in z.namelist())
PY
(cd "$out/delivery";sha256sum CV109_source_only_aligned.apk > SHELL_SHA256;sha256sum BF_CV109_Source_Only.apk > SHA256SUMS)
echo 'CV109 source-only CI candidate; private permanent signing and owner acceptance required.' > "$out/delivery/STATUS.txt"
