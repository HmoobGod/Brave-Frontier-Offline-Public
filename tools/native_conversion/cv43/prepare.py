#!/usr/bin/env python3
"""CV43: correct verified DLS authority and query shape; no credentials logged or forwarded."""
import pathlib, subprocess, sys, shutil
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
subprocess.run([sys.executable,str(here.parent/'cv42/prepare.py'),str(out)],check=True)
def edit(file,old,new):
 p=out/file;s=p.read_text();assert s.count(old)==1,(file,old);p.write_text(s.replace(old,new))
shutil.copyfile(here/'route.c',out/'route.c')
edit('AndroidManifest.xml','package="org.bravefrontier.cv42route" android:versionCode="42001" android:versionName="CV42.1"','package="org.bravefrontier.cv43route" android:versionCode="43001" android:versionName="CV43.1"')
edit('AndroidManifest.xml','BF Offline CV42 Native DLS Route','BF Offline CV43 Native DLS Route')
edit('MainActivity.java','CV42 — Original startup request route','CV43 — Original startup request route')
edit('MainActivity.java','Import CV42 private data ZIP','Import CV43 private data ZIP')
edit('MainActivity.java','PASS: exact CV42 data and private route plan staged.','PASS: exact CV43 data and private route plan staged.')
edit('WorkerEntry.java','START: CV42 original + worker process','START: CV43 original + worker process')
edit('LocalData.java','ab7b294d59cdedc860a00fccc4932c7fbe436572ede8a7f7cf9473278e57c16f','4c2c6b272382146aa94efac8bfdad0dee8746535d35e1016bc57f5e7aabe72a2')
edit('LocalData.java','SIZE=9065746L, UNPACKED=141875223L','SIZE=9065749L, UNPACKED=141875230L')
edit('RuntimeSupport.java','system/cv42-route.bin','system/cv43-route.bin')
edit('RuntimeSupport.java','plan.length()==206&&"67e17b90029ffb4d3fb38055f4c4435d2af28f982f69973339653c550800f53b"','plan.length()==213&&"4cac2964e036a3a7e6618276019d78f8fae969eef476a05ec2602d32e49c08b0"')
# Same independently owned native library filename and JNI adapter ABI; only
# the scoped admission logic and private plan changed.
p=out/'build.sh';s=p.read_text().replace('BF_CV42_Original_DLS_Route_Test.apk','BF_CV43_Original_DLS_Route_Test.apk').replace('org.bravefrontier.cv42route','org.bravefrontier.cv43route').replace('CV42 Independent DLS Route','CV43 Independent DLS Route').replace('Signed CV42 scoped original DLS route candidate; original app execution and Home pending.','Signed CV43 corrected DLS route candidate; actual callback and Home pending.')
p.write_text(s)
print('CV43 corrected DLS route prepared; original V25 and private pack imported only on device.')
