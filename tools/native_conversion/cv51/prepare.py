#!/usr/bin/env python3
"""CV51: explicit local handling of original Activity launch requests."""
import pathlib, shutil, subprocess, sys
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:
    subprocess.run([sys.executable,str(here.parent/'cv50/prepare.py'),str(out)],check=True)
def edit(file,old,new):
    p=out/file;s=p.read_text();assert s.count(old)==1,(file,old);p.write_text(s.replace(old,new))
for name in ('OfflineLaunch.java','OfflineLaunchPolicy.java'):shutil.copyfile(here/name,out/name)
edit('OfflineOriginalWeb.java','    static void install(Activity a,ClassLoader loader)throws Exception{','''    static byte[] launchDocument(OfflineLaunchPolicy.Route route){
        OfflineOriginalWeb d=prepared;if(d==null)return null;
        if(route==OfflineLaunchPolicy.Route.LOCAL_NOTICE)return d.notice.clone();
        if(route==OfflineLaunchPolicy.Route.LOCAL_LICENSE)return d.license.clone();
        return null;
    }
    static void install(Activity a,ClassLoader loader)throws Exception{''')
edit('adapter/org/bravefrontier/cv29adapter/EngineActivity.java','''        RuntimeSupport.record("BLOCK original Activity external launch; no URI logged");
        throw new android.content.ActivityNotFoundException("External Activity disabled in offline trial");''','''        org.bravefrontier.cv29activity.OfflineLaunch.handle(this,intent);''')
edit('AndroidManifest.xml','package="org.bravefrontier.cv50service" android:versionCode="50001" android:versionName="CV50.1"','package="org.bravefrontier.cv51launch" android:versionCode="51001" android:versionName="CV51.1"')
edit('AndroidManifest.xml','BF Offline CV50 Local GameService','BF Offline CV51 Local Launch')
edit('MainActivity.java','CV50 — Original local GameService','CV51 — Original local launch')
edit('WorkerEntry.java','START: CV50 original + worker process','START: CV51 original + worker process')
p=out/'build.sh';s=p.read_text()
for old,new in {'BF_CV50_Original_Local_GameService_Test.apk':'BF_CV51_Original_Local_Launch_Test.apk','org.bravefrontier.cv50service':'org.bravefrontier.cv51launch','CV50 Independent Local GameService':'CV51 Independent Local Launch','Signed CV50 local original GameService candidate; Android title and Home pending.':'Signed CV51 local launch candidate; Android title and Home pending.'}.items():
    assert old in s,old;s=s.replace(old,new)
p.write_text(s)
