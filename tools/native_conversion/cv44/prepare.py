#!/usr/bin/env python3
"""CV44: correct duplicated scheme and classify DLS components; no credentials logged or forwarded."""
import pathlib, subprocess, sys, shutil
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
subprocess.run([sys.executable,str(here.parent/'cv43/prepare.py'),str(out)],check=True)
def edit(file,old,new):
 p=out/file;s=p.read_text();assert s.count(old)==1,(file,old);p.write_text(s.replace(old,new))
shutil.copyfile(here/'route.c',out/'route.c')
edit('AndroidManifest.xml','package="org.bravefrontier.cv43route" android:versionCode="43001" android:versionName="CV43.1"','package="org.bravefrontier.cv44route" android:versionCode="44001" android:versionName="CV44.1"')
edit('AndroidManifest.xml','BF Offline CV43 Native DLS Route','BF Offline CV44 Native DLS Route')
edit('MainActivity.java','CV43 — Original startup request route','CV44 — Original startup request route')
edit('MainActivity.java','Import CV43 private data ZIP','Import CV44 private data ZIP')
edit('MainActivity.java','PASS: exact CV43 data and private route plan staged.','PASS: exact CV44 data and private route plan staged.')
edit('WorkerEntry.java','START: CV43 original + worker process','START: CV44 original + worker process')
edit('LocalData.java','4c2c6b272382146aa94efac8bfdad0dee8746535d35e1016bc57f5e7aabe72a2','5b307aa3863cc0016d20ae7245dac0661a3938594550f910abfabb86e5b681bb')
edit('LocalData.java','SIZE=9065749L, UNPACKED=141875230L','SIZE=9065747L, UNPACKED=141875222L')
edit('RuntimeSupport.java','system/cv43-route.bin','system/cv44-route.bin')
edit('RuntimeSupport.java','plan.length()==213&&"4cac2964e036a3a7e6618276019d78f8fae969eef476a05ec2602d32e49c08b0"','plan.length()==205&&"f850b2ca1ec956e0a146a5b61f27f2d603aacf5d7a7eb9389bfc333ffba1d30b"')
# Same independently owned native library filename and JNI adapter ABI; only
# the scoped admission logic and private plan changed.
p=out/'build.sh';s=p.read_text().replace('BF_CV43_Original_DLS_Route_Test.apk','BF_CV44_Original_DLS_Route_Test.apk').replace('org.bravefrontier.cv43route','org.bravefrontier.cv44route').replace('CV43 Independent DLS Route','CV44 Independent DLS Route').replace('Signed CV43 corrected DLS route candidate; actual callback and Home pending.','Signed CV44 corrected DLS route candidate; actual callback and Home pending.')
p.write_text(s)
print('CV44 corrected DLS route prepared; original V25 and private pack imported only on device.')
