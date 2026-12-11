#!/usr/bin/env python3
"""CV73 runtime integration; exact anchored edits over verified CV71 generation."""
import pathlib, subprocess, sys
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:
    subprocess.run([sys.executable,str(here.parent/'cv71/prepare.py'),str(out)],check=True)
def edit(name,a,b):
    p=out/name;s=p.read_text();assert s.count(a)==1,(name,a,s.count(a));p.write_text(s.replace(a,b))
(out/'EmbeddedBulkSource.java').write_bytes((here/'EmbeddedBulkSource.java').read_bytes())
(out/'BulkArchiveCatalog.java').write_bytes((here.parent/'cv72/BulkArchiveCatalog.java').read_bytes())
edit('ContentCatalog.java','private final Map<String,Integer> ids;','private final Map<String,Integer> ids;\n    private BulkArchiveCatalog bulk;')
edit('ContentCatalog.java','Integer id=ids.get(name);return id==null?-1:id;','Integer id=ids.get(name);return id!=null?id:bulk==null?-1:bulk.find(name);')
edit('ContentCatalog.java','}catch(java.net.URISyntaxException|IllegalArgumentException e){return -1;}','}catch(java.net.URISyntaxException|IllegalArgumentException|IOException e){return -1;}')
edit('ContentCatalog.java','    public int count(){return entries.size();}','''    ContentCatalog withBulk(java.nio.file.Path index,String pin,int added,BulkArchiveCatalog.PackSource source)throws IOException {
        if(bulk!=null||entries.size()!=BulkArchiveCatalog.BASE)throw new IOException("bulk content state");
        ContentCatalog result=new ContentCatalog(root,entries,ids);
        result.bulk=BulkArchiveCatalog.load(index,pin,added,ids.keySet(),source);
        return result;
    }
    public int count(){return bulk==null?entries.size():bulk.totalCount();}''')
edit('ContentCatalog.java','        if(id<0||id>=entries.size())throw new IOException("content index");Entry e=entries.get(id);','        if(id<0||id>=count())throw new IOException("content index");\n        if(id>=entries.size())return bulk.read(id);\n        Entry e=entries.get(id);')
edit('OfflineResourcePolicy.java','  content=ContentCatalog.load(root,','  content=baseContent(root);\n }\n private static ContentCatalog baseContent(java.io.File root)throws IOException{\n  return ContentCatalog.load(root,')
edit('OfflineResourcePolicy.java',' static int contentCount(){',''' static void installBulkContent(java.io.File root,android.content.Context context)throws IOException{
  if(content!=null||mstCount()!=147||dlcCount()!=103)throw new IOException("bulk content catalog state");
  EmbeddedBulkSource source=new EmbeddedBulkSource(context);
  content=baseContent(root).withBulk(source.index(),EmbeddedBulkSource.INDEX_SHA,EmbeddedBulkSource.ADDED,source);
 }
 static int contentCount(){''')
edit('BundledData.java','PrivateInputs.check(LocalData.ready(c),"Embedded preparation incomplete");','PrivateInputs.check(LocalData.ready(c),"Embedded preparation incomplete");\n        new EmbeddedBulkSource(c).index();')
edit('MainActivity.java','if(LocalData.ready(this)){startActivity','if(LocalData.ready(this)&&EmbeddedBulkSource.indexPresent(this)){startActivity')
edit('RuntimeSupport.java','OfflineResourcePolicy.installContent(LocalData.root(app));','OfflineResourcePolicy.installBulkContent(LocalData.root(app),app);')
edit('RuntimeSupport.java','record("PASS content: 4873 original content paths admitted including expanded original UI resources; native acceptance not assumed");','record("PASS content: "+OfflineResourcePolicy.contentCount()+" exact original content paths admitted; native acceptance not assumed");')
for n in ('AndroidManifest.xml','WorkerEntry.java','MainActivity.java','build.sh'):
    p=out/n;s=p.read_text()
    for a,b in [('org.bravefrontier.cv71bundle','org.bravefrontier.cv73bulk'),('71001','73001'),('CV71.1','CV73.1'),('START: CV71 original','START: CV73 original'),('CV71 — All-in-one offline setup','CV73 — Bulk offline setup'),('BF Offline CV71 Bundle','BF Offline CV73 Bulk'),('CV71 Independent Bundle','CV73 Independent Bulk'),('CV71_source_only_aligned.apk','CV73_source_only_aligned.apk'),('BF_CV71_Source_Only.apk','BF_CV73_Source_Only.apk')]:s=s.replace(a,b)
    p.write_text(s)
print('CV73: exact 75653-path runtime catalog; private lazy archive staging; inherited routes retained')
