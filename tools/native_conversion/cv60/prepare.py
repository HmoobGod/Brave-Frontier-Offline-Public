#!/usr/bin/env python3
"""CV60 exact additional private content paths; no production network or original binary edits."""
import pathlib, shutil, subprocess, sys
here=pathlib.Path(__file__).resolve().parent;out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:subprocess.run([sys.executable,str(here.parent/'cv59/prepare_maintenance.py'),str(out)],check=True)
def edit(name,old,new):
 p=out/name;s=p.read_text();assert s.count(old)==1,(name,old,s.count(old));p.write_text(s.replace(old,new))
shutil.copyfile(here/'ContentCatalog.java',out/'ContentCatalog.java')
edit('LocalData.java','6cb13e23ae6fde91a32d923c6bcf2b8fde36b0632f83dab0c5201031ebdc9a10','97666c1f2823f35c3c09afda2edc7d8c3753643d50c83633bf7868f6843c075f')
edit('LocalData.java','SIZE=75643333L, UNPACKED=251578564L','SIZE=94961949L, UNPACKED=271881287L')
edit('LocalData.java','COUNT=403','COUNT=699')
edit('LocalData.java','need 400 MB free after original APK import','need 480 MB free after original APK import')
edit('OfflineResourcePolicy.java','private static volatile SgtextCatalog dlc;','''private static volatile SgtextCatalog dlc;
 private static volatile ContentCatalog content;
 static void installContent(java.io.File root)throws IOException{
  if(content!=null||mstCount()!=147||dlcCount()!=103)throw new IOException("content catalog state");
  content=ContentCatalog.load(root,"37d0877267e4c74ae6a44d05bd13bbd800594bffb6dc3cb734eb330e8469c1c8",297);
 }
 static int contentCount(){return content==null?0:content.count();}
 static byte[] readContent(int id)throws IOException{if(content==null)throw new IOException("content catalog unavailable");return content.read(id-3-mstCount()-dlcCount());}''')
# Preserve existing canonical artwork paths and their native resource preflight.
edit('OfflineResourcePolicy.java','if(!clean||!"GET".equals(method)||!ORIGIN.equals(target))return -1;\n  for(int i=0;i<(c==null?PATH.length:2);i++)if((ORIGIN+PATH[i]).equals(url)||(ORIGIN+PATH[i]+"?"+MstCatalog.CDN_QUERY).equals(url))return i;','''if(clean&&"GET".equals(method)&&ORIGIN.equals(target)){
   for(int i=0;i<(c==null?PATH.length:2);i++)if((ORIGIN+PATH[i]).equals(url)||(ORIGIN+PATH[i]+"?"+MstCatalog.CDN_QUERY).equals(url))return i;
  }
  ContentCatalog art=content;
  if(art!=null){int id=art.classify(method,target,url,clean);if(id>=0)return id+3+mstCount()+dlcCount();}''')
edit('RuntimeSupport.java','record("PASS DLC: 103 original sgtext ZIP files admitted from pinned private catalog");','''record("PASS DLC: 103 original sgtext ZIP files admitted from pinned private catalog");
            OfflineResourcePolicy.installContent(LocalData.root(app));
            record("PASS content: 297 original artwork and UI paths admitted from pinned private catalog");''')
edit('OfflineResources.java','new boolean[253]','new boolean[550]')
edit('OfflineResources.java','private static int deliveredMst,deliveredDlc;','private static int deliveredMst,deliveredDlc,deliveredContent;')
edit('OfflineResources.java','id>=3+OfflineResourcePolicy.mstCount()+OfflineResourcePolicy.dlcCount()','id>=3+OfflineResourcePolicy.mstCount()+OfflineResourcePolicy.dlcCount()+OfflineResourcePolicy.contentCount()')
edit('OfflineResources.java','OfflineResourcePolicy.readMst(id):OfflineResourcePolicy.readDlc(id);','OfflineResourcePolicy.readMst(id):id<3+OfflineResourcePolicy.mstCount()+OfflineResourcePolicy.dlcCount()?OfflineResourcePolicy.readDlc(id):OfflineResourcePolicy.readContent(id);')
edit('OfflineResources.java','if(id>=3+OfflineResourcePolicy.mstCount()){deliveredDlc++;','''if(id>=3+OfflineResourcePolicy.mstCount()+OfflineResourcePolicy.dlcCount()){deliveredContent++;if(deliveredContent==1||deliveredContent%10==0||deliveredContent==OfflineResourcePolicy.contentCount())RuntimeSupport.record("PASS content: original downloader received verified bytes "+deliveredContent+"/"+OfflineResourcePolicy.contentCount()+"; native callback not assumed");}
   else if(id>=3+OfflineResourcePolicy.mstCount()){deliveredDlc++;''')
# Bounded diagnostic for exact local path only; never record URL, query, userinfo, or arbitrary input.
edit('OfflineResources.java','private static final java.util.Set<String> denials=new java.util.HashSet<>();','''private static final java.util.Set<String> denials=new java.util.HashSet<>();
 private static final java.util.Set<String> pathPins=new java.util.HashSet<>();''')
edit('OfflineResources.java','else if(p!=null&&p.startsWith("/content/"))category="content asset outside catalog or URL shape";','''else if(p!=null&&p.startsWith("/content/")){
        category="content asset outside catalog or URL shape";
        if(clean&&"GET".equals(method)&&ContentCatalog.leaf(p.substring(1))&&pathPins.size()<24){
          String pin=ContentCatalog.hash(p.getBytes(java.nio.charset.StandardCharsets.US_ASCII));
          if(pathPins.add(pin))RuntimeSupport.record("STOP content path SHA256: "+pin+"; CDN query accepted="+ContentCatalog.cacheQuery(u.getRawQuery()));
        }
      }''')
for n in ('AndroidManifest.xml','MainActivity.java','WorkerEntry.java','build.sh'):
 p=out/n;s=p.read_text().replace('org.bravefrontier.cv59dlc','org.bravefrontier.cv60content').replace('59002','60001').replace('CV59.2','CV60.1').replace('CV59','CV60').replace('Original_DLC_Test','Original_Content_Test').replace('Original DLC delivery','Original content delivery').replace('private DLC data ZIP','private content data ZIP');p.write_text(s)
print('CV60: exact original content catalog, unchanged MST and sgtext routes; original callback retained')
