#!/usr/bin/env python3
"""CV59: genuine pinned original text ZIP delivery through existing local director."""
import pathlib,subprocess,sys
here=pathlib.Path(__file__).resolve().parent;out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:subprocess.run([sys.executable,str(here.parent/'cv58/prepare.py'),str(out)],check=True)
def edit(name,old,new):
 p=out/name;s=p.read_text();assert s.count(old)==1,(name,old,s.count(old));p.write_text(s.replace(old,new))
# Reuse the audited immutable catalog, retaining origin/query/path/integrity checks.
s=(out/'MstCatalog.java').read_text().replace('MstCatalog','SgtextCatalog').replace('MST','DLC').replace('CAP=4*1024*1024','CAP=8*1024*1024').replace('system/cv55-mst.tsv','system/cv59-sgtext.tsv').replace('game_content/mst','game_content/content/sgtext')
s=s.replace('s.matches("Ver[0-9]+_[A-Za-z0-9]+(?:_[0-9]+)?\\\\.dat")','s.matches("sgtext_[A-Za-z0-9_]+_[0-9]+\\\\.zip")').replace('s.length()<=80','s.length()<=120')
assert 's.matches("sgtext_' in s
old='String path=u.getRawPath();if(path==null||!path.startsWith("/mst/"))return -1;\n            String name=path.substring(5);'
new='String path=u.getRawPath();if(path==null)return -1;\n            String prefix=path.startsWith("/content/sgtext/")?"/content/sgtext/":path.startsWith("/sgtext/")?"/sgtext/":null;\n            if(prefix==null)return -1;String name=path.substring(prefix.length());'
assert s.count(old)==1;s=s.replace(old,new);(out/'SgtextCatalog.java').write_text(s)
edit('LocalData.java','00ed973e2416e2bf86ebeb88e0be0aefe460302ab3f81d4241902f04a4bfa2ac','6cb13e23ae6fde91a32d923c6bcf2b8fde36b0632f83dab0c5201031ebdc9a10')
edit('LocalData.java','SIZE=57740062L, UNPACKED=233293384L','SIZE=75643333L, UNPACKED=251578564L')
edit('LocalData.java','COUNT=299','COUNT=403')
edit('LocalData.java','need 360 MB free after original APK import','need 400 MB free after original APK import')
edit('OfflineResourcePolicy.java','private static volatile MstCatalog mst;','''private static volatile MstCatalog mst;
 private static volatile SgtextCatalog dlc;
 static void installDlc(java.io.File root)throws IOException{
  if(dlc!=null||mstCount()!=147)throw new IOException("DLC catalog state");
  dlc=SgtextCatalog.load(root,"7ff54402a9834cfc954274751130989a5f675f3f768b5140d1b5f6acd77afecd",103);
 }
 static int dlcCount(){return dlc==null?0:dlc.count();}
 static byte[] readDlc(int id)throws IOException{if(dlc==null)throw new IOException("DLC catalog unavailable");return dlc.read(id-3-mstCount());}''')
edit('OfflineResourcePolicy.java','if(!clean||!"GET".equals(method)||!ORIGIN.equals(target))return -1;','''SgtextCatalog d=dlc;
  if(d!=null){int id=d.classify(method,target,url,clean);if(id>=0)return id+3+mstCount();}
  if(!clean||!"GET".equals(method)||!ORIGIN.equals(target))return -1;''')
edit('RuntimeSupport.java','record("PASS MST: 147 original versioned files admitted from pinned private catalog");','''record("PASS MST: 147 original versioned files admitted from pinned private catalog");
            OfflineResourcePolicy.installDlc(LocalData.root(app));
            record("PASS DLC: 103 original sgtext ZIP files admitted from pinned private catalog");''')
edit('OfflineResources.java','new boolean[150]','new boolean[253]')
edit('OfflineResources.java','private static int deliveredMst;','private static int deliveredMst,deliveredDlc;')
edit('OfflineResources.java','else if(p!=null&&p.startsWith("/content/"))','else if(p!=null&&(p.startsWith("/sgtext/")||p.startsWith("/content/sgtext/")))category="sgtext path or version outside catalog";\n      else if(p!=null&&p.startsWith("/content/"))')
edit('OfflineResources.java','id>=3+OfflineResourcePolicy.mstCount()','id>=3+OfflineResourcePolicy.mstCount()+OfflineResourcePolicy.dlcCount()')
edit('OfflineResources.java','OfflineResourcePolicy.readMst(id);','id<3+OfflineResourcePolicy.mstCount()?OfflineResourcePolicy.readMst(id):OfflineResourcePolicy.readDlc(id);')
edit('OfflineResources.java','if(id>=3){deliveredMst++;','''if(id>=3+OfflineResourcePolicy.mstCount()){deliveredDlc++;if(deliveredDlc==1||deliveredDlc%10==0||deliveredDlc==OfflineResourcePolicy.dlcCount())RuntimeSupport.record("PASS DLC: original downloader received verified ZIP bytes "+deliveredDlc+"/"+OfflineResourcePolicy.dlcCount()+"; native callback not assumed");}
   else if(id>=3){deliveredMst++;''')
# Existing versioned MST label must not be emitted by a DLC-only response.
edit('adapter/sg/gumi/util/Cv47LocalDownloadManager.java','if(id>=3 && org.bravefrontier','if(id>=3 && id<150 && org.bravefrontier')
for n in ('AndroidManifest.xml','MainActivity.java','WorkerEntry.java','build.sh'):
 p=out/n;s=p.read_text().replace('org.bravefrontier.cv58startup','org.bravefrontier.cv59dlc').replace('58001','59001').replace('CV58','CV59').replace('Original_Startup_GET_Test','Original_DLC_Test').replace('Original startup GET','Original DLC delivery').replace('Independent startup GET','Independent DLC').replace('Import CV55 private MST data ZIP','Import CV59 private DLC data ZIP').replace('exact CV55 data','exact CV59 data').replace('CV59 Initialize','CV59 DLC').replace('CV59 original startup GET candidate','CV59 original DLC candidate');p.write_text(s)
print('CV59: original sgtext ZIP bytes via pinned private catalog, original callbacks preserved')
