#!/usr/bin/env python3
"""CV46 original BFWebView local document integration; no original binary edits."""
import pathlib,subprocess,sys,shutil
here=pathlib.Path(__file__).resolve().parent;out=pathlib.Path(sys.argv[1]).resolve()
subprocess.run([sys.executable,str(here.parent/'cv45/prepare.py'),str(out)],check=True)
def edit(file,old,new):
 p=out/file;s=p.read_text();assert s.count(old)==1,(file,old);p.write_text(s.replace(old,new))
for name in ('OfflineWebPolicy.java','OfflineOriginalWeb.java'):shutil.copyfile(here/name,out/name)
edit('AndroidManifest.xml','package="org.bravefrontier.cv45title" android:versionCode="45001" android:versionName="CV45.1"','package="org.bravefrontier.cv46web" android:versionCode="46001" android:versionName="CV46.1"')
edit('AndroidManifest.xml','BF Offline CV45 Title JNI','BF Offline CV46 Title Web')
edit('MainActivity.java','CV45 — Original title JNI compatibility','CV46 — Original title and local web')
edit('WorkerEntry.java','START: CV45 original + worker process','START: CV46 original + worker process')
edit('LocalWorker.java','    private static native byte[] nativeDlsProbe() throws java.io.IOException;','    private static native byte[] nativeDlsProbe() throws java.io.IOException;\n    static native byte[] nativeTermsPage() throws java.io.IOException;')
edit('WorkerEntry.java','            LocalWorker.proveDls();','            LocalWorker.proveDls();\n            OfflineOriginalWeb.prepare(HostApplication.current,LocalWorker.nativeTermsPage());\n            log("PASS: exact actual local community license response and bundled license verified");')
edit('RuntimeSupport.java','            a.setVolumeControlStream(android.media.AudioManager.STREAM_MUSIC);','            a.setVolumeControlStream(android.media.AudioManager.STREAM_MUSIC);\n            OfflineOriginalWeb.install(a,loader);')
edit('adapter/org/bravefrontier/cv29adapter/EngineActivity.java','    @Override protected void onStart(){','    @Override public void startActivity(android.content.Intent intent){\n        RuntimeSupport.record("BLOCK original Activity external launch; no URI logged");\n        throw new android.content.ActivityNotFoundException("External Activity disabled in offline trial");\n    }\n    @Override public void startActivity(android.content.Intent intent,android.os.Bundle options){startActivity(intent);}\n    @Override protected void onStart(){')
p=out/'worker.cpp';p.write_text(p.read_text()+'\n'+(here/'worker_terms.cpp').read_text())
p=out/'build.sh';s=p.read_text().replace('BF_CV45_Original_Title_JNI_Test.apk','BF_CV46_Original_Title_Web_Test.apk').replace('org.bravefrontier.cv45title','org.bravefrontier.cv46web').replace('CV45 Independent Title JNI','CV46 Independent Title Web').replace('Signed CV45 title JNI compatibility candidate; device title and Home pending.','Signed CV46 original title and local WebView candidate; device title and Home pending.');p.write_text(s)
print('CV46 uses exact CV44 data; genuine community license notice, no original consent automation.')
