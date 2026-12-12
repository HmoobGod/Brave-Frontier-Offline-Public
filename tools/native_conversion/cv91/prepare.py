#!/usr/bin/env python3
"""Apply CV91 alias-aware bulk reader to exact generated CV88 source."""
import json,pathlib,re,subprocess,sys
out=pathlib.Path(sys.argv[1]).resolve();m=json.loads(pathlib.Path(sys.argv[2]).read_text());here=pathlib.Path(__file__).resolve().parent
if '--existing' not in sys.argv[3:]:subprocess.run([sys.executable,str(here.parent/'cv88/prepare.py'),str(out)],check=True)
def edit(n,a,b):
    p=out/n;s=p.read_text()
    if s.count(a)!=1:raise ValueError((n,a,s.count(a)))
    p.write_text(s.replace(a,b))
if m['logical_paths']!=70780 or not re.fullmatch('[0-9a-f]{64}',m['index_sha256']) or not 20<=m['index_size']<=16*1024*1024:raise ValueError('index manifest')
n='BulkArchiveCatalog.java'
edit(n,"private static final byte[] MAGIC={'B','F','C','V','7','2',0,1};","private static final byte[] MAGIC={'B','F','C','V','7','2',0,1}, MAGIC_V2={'B','F','C','V','7','2',0,2};")
edit(n,'final String name; final int pack,size; final byte[] sha;','final String name; final int pack,size,storage; final byte[] sha;')
edit(n,'Entry(String n,int p,int s,byte[] h){name=n;pack=p;size=s;sha=h;}','Entry(String n,int p,int s,byte[] h,int k){name=n;pack=p;size=s;sha=h;storage=k;}')
edit(n,'private final Pack[] packs; private final PackSource source;','private final Pack[] packs; private final PackSource source; private final boolean aliases;')
edit(n,'Pack[] packs,PackSource source){this.data=data;this.count=count;offsetStart=offsets;this.body=body;this.packs=packs;this.source=source;}','Pack[] packs,PackSource source,boolean aliases){this.data=data;this.count=count;offsetStart=offsets;this.body=body;this.packs=packs;this.source=source;this.aliases=aliases;}')
edit(n,'b.get(magic);require(Arrays.equals(magic,MAGIC),"bulk index magic");','b.get(magic);boolean aliases=Arrays.equals(magic,MAGIC_V2);require(aliases||Arrays.equals(magic,MAGIC),"bulk index magic");')
edit(n,'new BulkArchiveCatalog(data,count,offsets,body,packs,source)','new BulkArchiveCatalog(data,count,offsets,body,packs,source,aliases)')
edit(n,'prior=e.name;}\n            return result;','prior=e.name; if(aliases){Entry c=result.entry(e.storage);require(c.storage==e.storage&&c.pack==e.pack&&c.size==e.size&&MessageDigest.isEqual(c.sha,e.sha),"bulk alias integrity");}}\n            return result;')
edit(n,'b.remaining()==38&&leaf(n)','b.remaining()==(aliases?42:38)&&leaf(n)')
edit(n,'return new Entry(n,pack,s,h);','int storage=aliases?b.getInt():slot;require(storage>=0&&storage<count,"bulk alias slot");return new Entry(n,pack,s,h,storage);')
edit(n,'Entry e=entry(id-BASE);Pack pin=packs[e.pack];byte[] direct=source.direct(pin,e.name,e.size);','Entry e=entry(id-BASE),c=entry(e.storage);Pack pin=packs[c.pack];byte[] direct=source.direct(pin,c.name,e.size);')
edit(n,'z.getEntry(e.name)','z.getEntry(c.name)')
edit('EmbeddedBulkSource.java','f4ea35cdbc78adb92c1a876aa91f70c5aebef178b0f36f220cd6c791899d6075',m['index_sha256'])
edit('EmbeddedBulkSource.java','INDEX_SIZE=7105226L','INDEX_SIZE='+str(m['index_size'])+'L')
# The verified raw content path is useful when a new request is absent from all private catalogs.
# Record only the already-validated safe relative asset path, never query, URL, credentials or identity.
edit('OfflineResources.java','if(pathPins.add(pin))RuntimeSupport.record("STOP content path SHA256: "+pin+"; CDN query accepted="+ContentCatalog.cacheQuery(p,u.getRawQuery()));','if(pathPins.add(pin)){RuntimeSupport.record("STOP content path SHA256: "+pin+"; CDN query accepted="+ContentCatalog.cacheQuery(p,u.getRawQuery()));RuntimeSupport.record("OBS missing safe asset path: "+p);}')
print('CV91: pinned lossless logical aliases, safe asset-only missing-path evidence')
