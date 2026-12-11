#!/usr/bin/env python3
"""CV84: bounded verified ZIP directory working set, no payload or route changes."""
import pathlib,subprocess,sys
here=pathlib.Path(__file__).resolve().parent;out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:subprocess.run([sys.executable,str(here.parent/'cv83/prepare.py'),str(out)],check=True)
def edit(n,a,b):
 p=out/n;s=p.read_text();assert s.count(a)==1,(n,a,s.count(a));p.write_text(s.replace(a,b))
(out/'DirectoryCache.java').write_bytes((here/'DirectoryCache.java').read_bytes())
edit('SliceZip.java','private final long length, central;','private final long length, central, cacheWeight;')
edit('SliceZip.java','private SliceZip(long len,long cd,Map<String,Member> m){length=len;central=cd;members=m;}','''private SliceZip(long len,long cd,Map<String,Member> m){
        length=len;central=cd;members=m;
        // Per-entry map, key, object, array and alignment allowance, plus names.
        long weight=4096;for(Member member:m.values())weight+=256L+4L*member.name.length;
        cacheWeight=weight;
    }
    long cacheWeight(){return cacheWeight;}''')
edit('RawAssetReader.java','private final long backingSize;\n    private RawAssetReader(FileDescriptor fd,long size){this.fd=fd;backingSize=size;}','''private final long backingSize;
    private final String backingIdentity;
    private RawAssetReader(FileDescriptor fd,StructStat stat){
        this.fd=fd;backingSize=stat.st_size;
        backingIdentity=stat.st_dev+":"+stat.st_ino+":"+stat.st_size+":"+stat.st_mtime+":"+stat.st_ctime;
    }
    String backingIdentity(){return backingIdentity;}''')
edit('RawAssetReader.java','return new RawAssetReader(fd,stat.st_size);','return new RawAssetReader(fd,stat);')
edit('DirectEmbeddedZip.java','''private final Map<String,SliceZip> directories=new LinkedHashMap<String,SliceZip>(8,0.75f,true){
        @Override protected boolean removeEldestEntry(Map.Entry<String,SliceZip> e){return size()>4;}
    };''','private final DirectoryCache directories=new DirectoryCache();')
edit('DirectEmbeddedZip.java','''String key=pack.name+":"+pack.sha256()+":"+start+":"+length;
            SliceZip zip=directories.get(key);if(zip==null){zip=SliceZip.open(channel,start,length,pack.sha256());directories.put(key,zip);}''','''String key=channel.backingIdentity()+":"+pack.name+":"+pack.sha256()+":"+start+":"+length;
            SliceZip zip=directories.get(key,channel,start,length,pack.sha256());''')
for n in ('AndroidManifest.xml','WorkerEntry.java','MainActivity.java','build.sh'):
 p=out/n;s=p.read_text()
 for a,b in [('org.bravefrontier.cv83handoff','org.bravefrontier.cv84cache'),('83001','84001'),('CV83','CV84')]:s=s.replace(a,b)
 p.write_text(s)
print('CV84: estimated 32 MiB verified directory LRU; existing member SHA, fallback and payload pins unchanged')
