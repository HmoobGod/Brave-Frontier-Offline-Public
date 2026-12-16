#!/usr/bin/env python3
"""Add exact archive alias and optional signed-manifest supplemental asset generation."""
import pathlib,subprocess,sys,shutil
here=pathlib.Path(__file__).resolve().parent;out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:subprocess.run([sys.executable,str(here.parent/'cv106/prepare.py'),str(out)],check=True)
def edit(n,a,b):
 p=out/n;s=p.read_text();assert s.count(a)==1,(n,a,s.count(a));p.write_text(s.replace(a,b))
for n in ('RecoveredAssets.java','EmbeddedRecoveredAssets.java'):shutil.copyfile(here/n,out/n)
edit('ContentCatalog.java','    private BulkArchiveCatalog bulk;','    private BulkArchiveCatalog bulk;\n    private RecoveredAssets recovered;')
edit('ContentCatalog.java','''            if(!leaf(name))return -1;
            Integer id=ids.get(name);return id!=null?id:bulk==null?-1:bulk.find(name);''','''            int id=leaf(name)?originalId(name):-1;
            if(id>=0)return id;
            // One observed case mismatch in the April 2022 historical inventory.
            if(name.equals("content/bundleshop/banner_bundle_light_211110.png")){
                id=originalId("content/bundleshop/banner_bundle_Light_211110.png");if(id>=0)return id;
            }
            // Punctuation is admitted only by exact name in the signed manifest;
            // no relaxed generic path policy or URI percent decoding.
            int extra=recovered==null?-1:recovered.find(name);return extra<0?-1:originalCount()+extra;''')
edit('ContentCatalog.java','''    public int count(){return bulk==null?entries.size():bulk.totalCount();}
    public byte[] read(int id)throws IOException{
        if(id<0||id>=count())throw new IOException("content index");
        if(id>=entries.size())return bulk.read(id);''','''    private int originalId(String name)throws IOException{Integer id=ids.get(name);return id!=null?id:bulk==null?-1:bulk.find(name);}
    private int originalCount(){return bulk==null?entries.size():bulk.totalCount();}
    ContentCatalog withRecovered(RecoveredAssets extra)throws IOException{
        if(extra==null)return this;
        if(recovered!=null)throw new IOException("recovered already attached");
        for(int i=0;i<extra.count();i++){String n=extra.name(i);if(originalId(n)>=0||n.equals("content/bundleshop/banner_bundle_light_211110.png"))throw new IOException("recovered catalog collision");}
        ContentCatalog result=new ContentCatalog(root,entries,ids);result.bulk=bulk;result.recovered=extra;return result;
    }
    public int count(){return originalCount()+(recovered==null?0:recovered.count());}
    public byte[] read(int id)throws IOException{
        if(id<0||id>=count())throw new IOException("content index");
        if(id>=originalCount())return recovered.read(id-originalCount());
        if(id>=entries.size())return bulk.read(id);''')
edit('OfflineResourcePolicy.java','content=baseContent(root).withBulk(source.index(),EmbeddedBulkSource.INDEX_SHA,EmbeddedBulkSource.ADDED,source);','content=baseContent(root).withBulk(source.index(),EmbeddedBulkSource.INDEX_SHA,EmbeddedBulkSource.ADDED,source).withRecovered(EmbeddedRecoveredAssets.open(context));')
for n in ('AndroidManifest.xml','WorkerEntry.java','MainActivity.java','build.sh'):
 p=out/n;s=p.read_text().replace('106001','107001').replace('CV106','CV107');p.write_text(s)
print('CV107 exact case alias and optional private signed-manifest archive; unchanged native requests, base pins and package')
