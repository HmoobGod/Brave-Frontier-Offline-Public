#!/usr/bin/env python3
"""CV55: deliver original pinned MST bytes via the existing Apache director."""
import pathlib,shutil,subprocess,sys
here=pathlib.Path(__file__).resolve().parent;out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:subprocess.run([sys.executable,str(here.parent/'cv54/prepare.py'),str(out)],check=True)
def edit(name,old,new):
 p=out/name;s=p.read_text();assert s.count(old)==1,(name,old,s.count(old));p.write_text(s.replace(old,new))
shutil.copyfile(here/'MstCatalog.java',out/'MstCatalog.java')
edit('LocalData.java','5b307aa3863cc0016d20ae7245dac0661a3938594550f910abfabb86e5b681bb','00ed973e2416e2bf86ebeb88e0be0aefe460302ab3f81d4241902f04a4bfa2ac')
edit('LocalData.java','SIZE=9065747L, UNPACKED=141875222L','SIZE=57740062L, UNPACKED=233293384L')
edit('LocalData.java','COUNT=152','COUNT=299')
edit('LocalData.java','need 220 MB free after original APK import','need 360 MB free after original APK import')
edit('OfflineResourcePolicy.java','private OfflineResourcePolicy(){}','''private OfflineResourcePolicy(){}
 private static volatile MstCatalog mst;
 static void installMst(java.io.File root)throws IOException{
  if(mst!=null)throw new IOException("MST catalog already installed");
  mst=MstCatalog.load(root,"d748e0b00896bc9b84a44e008568271dce6c39f10fe405b22566c3d158d52276",147);
 }
 static int mstCount(){return mst==null?0:mst.count();}
 static byte[] readMst(int id)throws IOException{if(mst==null)throw new IOException("MST catalog unavailable");return mst.read(id-3);}''')
edit('OfflineResourcePolicy.java','if(!clean||!"GET".equals(method)||!ORIGIN.equals(target))return -1;','''MstCatalog c=mst;
  if(c!=null){int id=c.classify(method,target,url,clean);if(id>=0)return id+3;}
  if(!clean||!"GET".equals(method)||!ORIGIN.equals(target))return -1;''')
# If the exact original one-file URL matches the historical route but the new
# catalog failed admission, don't fall back to the older ID once configured.
edit('OfflineResourcePolicy.java','for(int i=0;i<PATH.length;i++)','for(int i=0;i<(c==null?PATH.length:2);i++)')
edit('RuntimeSupport.java','OfflineResources.enable(original);','''OfflineResourcePolicy.installMst(LocalData.root(app));
            record("PASS MST: 147 original versioned files admitted from pinned private catalog");
            OfflineResources.enable(original);''')
edit('OfflineResources.java','private static final boolean[] reported=new boolean[3];','''private static final boolean[] reported=new boolean[150];
 private static int deliveredMst;
 private static final java.util.Set<String> denials=new java.util.HashSet<>();
 public static synchronized void denied(int kind){
  String reason=kind==1?"request shape":kind==2?"catalog or origin mismatch":kind==3?"worker or thread admission":"local data integrity";
  if(denials.add(reason))RuntimeSupport.record("STOP asset: "+reason+"; no external fallback");
 }''')
edit('OfflineResources.java','||id<0||id>2||!LocalWorker.ready())throw new IOException("Offline resource worker unavailable");','''||id<0||id>=3+OfflineResourcePolicy.mstCount()||!LocalWorker.ready()){denied(3);throw new IOException("Offline resource worker unavailable");}''')
edit('OfflineResources.java','byte[] b=OfflineResourcePolicy.require(id,LocalWorker.nativeResource(id));','''byte[] b;
  try{b=id<3?OfflineResourcePolicy.require(id,LocalWorker.nativeResource(id)):OfflineResourcePolicy.readMst(id);}
  catch(IOException e){denied(4);throw e;}''')
edit('OfflineResources.java','if(!probe&&!reported[id]){reported[id]=true;RuntimeSupport.record("PASS asset: original downloader received verified local bytes; original native callback not assumed");}','''if(!probe&&!reported[id]){reported[id]=true;
   if(id>=3){deliveredMst++;if(deliveredMst==1||deliveredMst%10==0||deliveredMst==OfflineResourcePolicy.mstCount())RuntimeSupport.record("PASS MST: original downloader received verified bytes "+deliveredMst+"/"+OfflineResourcePolicy.mstCount()+"; native callback not assumed");}
   else RuntimeSupport.record("PASS asset: original downloader received verified local bytes; original native callback not assumed");
  }''')
name='adapter/sg/gumi/util/Cv47LocalDownloadManager.java'
edit(name,'if(!(request instanceof HttpUriRequest)||target==null)throw new IOException("Offline asset request rejected");','if(!(request instanceof HttpUriRequest)||target==null){OfflineResources.denied(1);throw new IOException("Offline asset request rejected");}')
edit(name,'if(id<0)throw new IOException("Offline asset route rejected");','if(id<0){OfflineResources.denied(2);throw new IOException("Offline asset route rejected");}')
for n in ('AndroidManifest.xml','MainActivity.java','WorkerEntry.java','build.sh'):
 p=out/n;s=p.read_text();s=s.replace('org.bravefrontier.cv54init','org.bravefrontier.cv55mst').replace('54001','55001').replace('CV54.1','CV55.1').replace('CV54','CV55').replace('Original_Initialize_Test','Original_MST_Test').replace('Original Initialize route','Original MST delivery').replace('Independent Initialize','Independent MST').replace('Import CV44 private data ZIP','Import CV55 private MST data ZIP').replace('exact CV44 data','exact CV55 data');p.write_text(s)
print('CV55: exact original MST catalog and local Apache file delivery candidate.')
