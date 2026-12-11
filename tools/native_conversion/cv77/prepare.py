#!/usr/bin/env python3
"""CV77: use the raw Android backing descriptor; retain verified staging when unsupported."""
import pathlib,subprocess,sys
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:subprocess.run([sys.executable,str(here.parent/'cv76/prepare.py'),str(out)],check=True)
def edit(name,a,b):
 p=out/name;s=p.read_text();assert s.count(a)==1,(name,a,s.count(a));p.write_text(s.replace(a,b))
(out/'RawAssetReader.java').write_bytes((here/'RawAssetReader.java').read_bytes())
edit('SliceZip.java','    private final long length, central;', '''    interface Reader {long size()throws IOException;int read(ByteBuffer dst,long pos)throws IOException;}
    private static Reader channel(FileChannel c){return new Reader(){public long size()throws IOException{return c.size();}public int read(ByteBuffer b,long p)throws IOException{return c.read(b,p);}};}
    private final long length, central;''')
for signature in ['range(FileChannel ch','bytes(FileChannel ch','fill(FileChannel ch','open(FileChannel ch','read(FileChannel ch']:
 edit('SliceZip.java',signature,signature.replace('FileChannel','Reader'))
edit('SliceZip.java','    static SliceZip open(Reader ch,long base,long len,String expected)throws IOException{','''    static SliceZip open(FileChannel ch,long base,long len,String expected)throws IOException{return open(channel(ch),base,len,expected);}
    static SliceZip open(Reader ch,long base,long len,String expected)throws IOException{''')
edit('SliceZip.java','    byte[] read(Reader ch,long base,long len,String name,int expectedSize)throws IOException{','''    byte[] read(FileChannel ch,long base,long len,String name,int expectedSize)throws IOException{return read(channel(ch),base,len,name,expectedSize);}
    byte[] read(Reader ch,long base,long len,String name,int expectedSize)throws IOException{''')
edit('DirectEmbeddedZip.java','try(AssetFileDescriptor descriptor=fd;FileInputStream stream=descriptor.createInputStream()){','try(AssetFileDescriptor descriptor=fd){')
edit('DirectEmbeddedZip.java','FileChannel channel=stream.getChannel();String key=','RawAssetReader channel=RawAssetReader.open(descriptor,start,length);if(channel==null)return null;String key=')
edit('DirectEmbeddedZip.java','null only when openFd is unavailable','null only when no compatible backing descriptor is available')
for n in ('AndroidManifest.xml','WorkerEntry.java','MainActivity.java','build.sh'):
 p=out/n;s=p.read_text()
 for a,b in [('org.bravefrontier.cv76direct','org.bravefrontier.cv77raw'),('76001','77001'),('CV76','CV77')]:s=s.replace(a,b)
 p.write_text(s)
print('CV77: raw fstat/pread backing descriptor; geometry-only staged fallback; integrity checks unchanged')
