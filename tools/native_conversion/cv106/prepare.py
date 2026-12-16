#!/usr/bin/env python3
"""CV106: persistent original resource generation, stable test package; no game logic changes."""
import pathlib,subprocess,sys,shutil
here=pathlib.Path(__file__).resolve().parent;out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:subprocess.run([sys.executable,str(here.parent/'cv104/prepare.py'),str(out)],check=True)
def edit(n,a,b):
 p=out/n;s=p.read_text();assert s.count(a)==1,(n,a,s.count(a));p.write_text(s.replace(a,b))
for n in ('PersistentResources.java','ResourcePins.java','ResourceAccess.java','EmbeddedBulkSource.java'):shutil.copyfile(here/n,out/n)
for n in ('AndroidManifest.xml','WorkerEntry.java','MainActivity.java','build.sh'):
 p=out/n;s=p.read_text();s=s.replace('org.bravefrontier.cv104daily','org.bravefrontier.offlinenative').replace('104001','106001').replace('CV104','CV106');p.write_text(s)
edit('AndroidManifest.xml','BF Offline CV106 Bulk','Brave Frontier Offline')
# Use the original descriptor-aware direct reader for immutable imported archive files.
edit('RawAssetReader.java','        if(start<0||length<=0||start>Long.MAX_VALUE-length)return null;\n        FileDescriptor fd=a.getFileDescriptor();','        return open(a.getFileDescriptor(),start,length);\n    }\n    static RawAssetReader open(FileDescriptor fd,long start,long length)throws IOException {\n        if(start<0||length<=0||start>Long.MAX_VALUE-length)return null;')
for n,asset in [('EmbeddedOriginal.java','ASSET'),('BundledData.java','BASE'),('BundledData.java','DLC')]:
 p=out/n;s=p.read_text();a='c.getAssets().open('+asset+')';assert a in s;p.write_text(s.replace(a,'ResourceAccess.open(c,'+asset+')'))
edit('MainActivity.java','Enable airplane mode and turn Wi-Fi off. Tap Play to prepare the embedded V26 client and game data. No separate original APK or ZIP import is needed in the complete private build. Manual V25/V26 import is available before first setup. This build creates or reopens its own local account. After closing the engine, fully close the app before reopening. Prior unbound saves are preserved, not reset. It never opens your existing game or saves. Original title touch uses local readiness; Android permissions and original consent are unchanged.','Import your existing CV104_full_signed.apk once from local storage. Its verified original resources stay in this app through normal updates. Keep your previous installation and saves; this is a new app identity. Tap Play after import. Fully close the engine before reopening. No Internet or extra app is needed for gameplay.')
edit('MainActivity.java','Import original V25 / V26 APK','Import CV104 full APK resources')
edit('MainActivity.java','PrivateInputs.check(PrivateInputs.root(this).isDirectory()||EmbeddedOriginal.available(this),"Embedded original unavailable; import an exact V25/V26 APK");','PrivateInputs.check(ResourceAccess.ready(this),"Import the exact CV104 full APK first");')
edit('MainActivity.java','boolean staged=PrivateInputs.root(this).isDirectory();','boolean staged=false;try{staged=ResourceAccess.ready(this);}catch(IOException e){status.setText(PrivateInputs.error(e));}')
edit('MainActivity.java','boolean embedded=false;try{embedded=EmbeddedOriginal.available(this);}catch(IOException e){status.setText(PrivateInputs.error(e));}','boolean embedded=staged;')
edit('MainActivity.java','(staged||embedded)','embedded')
edit('MainActivity.java','Verifying and staging original file…','Importing original resources from CV104…')
edit('MainActivity.java','''                PrivateInputs.importApk(this,in);
                BundledData.prepare(this);
                resultLine="PASS: original APK and libraries pinned; embedded base and DLC ready. Tap Launch.";''','''                PrivateInputs.requireOffline(this);
                ResourceAccess.install(this,in,(done,total)->runOnUiThread(()->{if(!isDestroyed()&&!isFinishing())status.setText("Verified resources: "+done+"/"+total);}));
                resultLine="PASS: all 116 original resources verified and retained. Tap Play.";''')
edit('WorkerEntry.java','            LocalData.requirePrepared(this,reopening);','            PrivateInputs.check(ResourceAccess.ready(this),"persistent resources not ready");\n            LocalData.requirePrepared(this,reopening);')
# The release key must never be generated or published in public CI. Existing CI disposable key is a test signer only.
print('CV106: stable package and local verified resource import; no route changes')
