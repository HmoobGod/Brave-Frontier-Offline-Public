#!/usr/bin/env python3
"""CV76 direct reads of verified stored archive regions; preserve staged fallback."""
import pathlib,subprocess,sys
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:subprocess.run([sys.executable,str(here.parent/'cv75/prepare.py'),str(out)],check=True)
def edit(name,a,b):
 p=out/name;s=p.read_text();assert s.count(a)==1,(name,a,s.count(a));p.write_text(s.replace(a,b))
for n in ('SliceZip.java','DirectEmbeddedZip.java'):(out/n).write_bytes((here/n).read_bytes())
edit('BulkArchiveCatalog.java','public interface PackSource { Path acquire(Pack pack) throws IOException; }','public interface PackSource { Path acquire(Pack pack) throws IOException; default byte[] direct(Pack pack,String name,int size)throws IOException{return null;} }')
edit('BulkArchiveCatalog.java','Entry e=entry(id-BASE);Pack pin=packs[e.pack];Path p=source.acquire(pin);','Entry e=entry(id-BASE);Pack pin=packs[e.pack];byte[] direct=source.direct(pin,e.name,e.size);\n        if(direct!=null){require(direct.length==e.size&&MessageDigest.isEqual(sha().digest(direct),e.sha),"bulk direct member SHA");return direct;}\n        Path p=source.acquire(pin);')
edit('EmbeddedBulkSource.java','    private final ArchiveCache cache;','    private final ArchiveCache cache;\n    private final DirectEmbeddedZip direct;')
edit('EmbeddedBulkSource.java','        context=c;','        context=c;direct=new DirectEmbeddedZip(c);')
edit('EmbeddedBulkSource.java','    @Override public Path acquire','    @Override public byte[] direct(BulkArchiveCatalog.Pack p,String name,int size)throws IOException{return direct.read(p,name,size);}\n    @Override public Path acquire')
for n in ('AndroidManifest.xml','WorkerEntry.java','MainActivity.java','build.sh'):
 p=out/n;s=p.read_text()
 for a,b in [('org.bravefrontier.cv75cache','org.bravefrontier.cv76direct'),('75001','76001'),('CV75','CV76')]:s=s.replace(a,b)
 p.write_text(s)
print('CV76: bounded direct APK archive reads, existing verified staged fallback, native source unchanged')
