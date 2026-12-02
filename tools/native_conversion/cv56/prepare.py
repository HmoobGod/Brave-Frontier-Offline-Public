#!/usr/bin/env python3
"""CV56: accept the original pinned CDN version query, preserving the exact local bytes."""
import pathlib,shutil,subprocess,sys
here=pathlib.Path(__file__).resolve().parent;out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:subprocess.run([sys.executable,str(here.parent/'cv55/prepare.py'),str(out)],check=True)
def edit(name,old,new):
 p=out/name;s=p.read_text();assert s.count(old)==1,(name,old,s.count(old));p.write_text(s.replace(old,new))
shutil.copyfile(here/'MstCatalog.java',out/'MstCatalog.java')
# The same original native URL builder is used for the two existing pinned art files.
edit('OfflineResourcePolicy.java','if((ORIGIN+PATH[i]).equals(url))return i;','if((ORIGIN+PATH[i]).equals(url)||(ORIGIN+PATH[i]+"?"+MstCatalog.CDN_QUERY).equals(url))return i;')
# Explicitly mark the accepted CDN query on the device report, without logging a URL.
name='adapter/sg/gumi/util/Cv47LocalDownloadManager.java'
edit(name,'byte[] data=OfflineResources.read(id);','''byte[] data=OfflineResources.read(id);
   if(id>=3 && org.bravefrontier.cv29activity.MstCatalog.CDN_QUERY.equals(r.getURI().getRawQuery()))OfflineResources.versionedMst();''')
edit('OfflineResources.java',' private OfflineResources(){}',''' private static boolean reportedVersioned;
 public static synchronized void versionedMst(){if(!reportedVersioned){reportedVersioned=true;RuntimeSupport.record("PASS MST: original CDN version query admitted with verified local bytes");}}
 private OfflineResources(){}''')
for n in ('AndroidManifest.xml','MainActivity.java','WorkerEntry.java','build.sh'):
 p=out/n;s=p.read_text();s=s.replace('org.bravefrontier.cv55mst','org.bravefrontier.cv56mst').replace('55001','56001').replace('CV55.1','CV56.1').replace('CV55','CV56').replace('Original_MST_Test','Original_CDN_MST_Test').replace('Original MST delivery','Original CDN MST delivery').replace('Independent MST','Independent CDN MST').replace('Import CV56 private MST data ZIP','Import CV55 private MST data ZIP').replace('exact CV56 data','exact CV55 data');p.write_text(s)
print('CV56: original F_CDN cache query for pinned CV55 content; no external fallback.')
