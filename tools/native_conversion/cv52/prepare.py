#!/usr/bin/env python3
"""CV52: persist a host-local identity and use the existing embedded guest endpoint."""
import pathlib, shutil, subprocess, sys
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:
    subprocess.run([sys.executable,str(here.parent/'cv51/prepare.py'),str(out)],check=True)
def edit(file,old,new):
    p=out/file;s=p.read_text();assert s.count(old)==1,(file,old);p.write_text(s.replace(old,new))
for name in ('OfflineIdentity.java','GuestPolicy.java','OfflineGuest.java','guest_wire.hpp'):shutil.copyfile(here/name,out/name)
p=out/'worker.cpp';p.write_text(p.read_text()+'\n'+(here/'guest_worker.cpp').read_text())
edit('LocalWorker.java','    static native byte[] nativeTermsPage()', '    static native byte[] nativeGuestLogin(String identity) throws java.io.IOException;\n    static native byte[] nativeTermsPage()')
edit('WorkerEntry.java','            LocalWorker.proveDls();','''            LocalWorker.proveDls();
            try{OfflineGuest.initialize(this,this::log);}
            catch(Exception guest){log("STOP guest: local account initialization not verified; original login not fabricated");return;}''')
edit('AndroidManifest.xml','package="org.bravefrontier.cv51launch" android:versionCode="51001" android:versionName="CV51.1"','package="org.bravefrontier.cv52identity" android:versionCode="52001" android:versionName="CV52.1"')
edit('AndroidManifest.xml','BF Offline CV51 Local Launch','BF Offline CV52 Local Identity')
edit('MainActivity.java','CV51 — Original local launch','CV52 — Local guest identity')
edit('MainActivity.java','This test never opens your existing game or saves.','This test creates a disposable local guest account in this app only. It never opens your existing game or saves. Original title permission handling remains unchanged.')
edit('MainActivity.java','Start original client + offline DLS route once','Create private local guest + start original client once')
edit('WorkerEntry.java','START: CV51 original + worker process','START: CV52 original + worker process')
edit('build.sh','cp "$here/worker.cpp" "$out/assets/source/"','cp "$here/worker.cpp" "$here/guest_wire.hpp" "$out/assets/source/"')
p=out/'build.sh';s=p.read_text()
for old,new in {'BF_CV51_Original_Local_Launch_Test.apk':'BF_CV52_Original_Local_Identity_Test.apk','org.bravefrontier.cv51launch':'org.bravefrontier.cv52identity','CV51 Independent Local Launch':'CV52 Independent Local Identity','Signed CV51 local launch candidate; Android title and Home pending.':'Signed CV52 private guest candidate; original-client authentication and title permission dependency pending.'}.items():
    assert old in s,old;s=s.replace(old,new)
p.write_text(s)
print('CV52: private identity and real in-process guest endpoint candidate; original permission gate unchanged.')
