package org.bravefrontier.cv29activity;

import java.io.*;
import java.nio.*;
import java.nio.channels.FileChannel;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.zip.*;

/** Host tests: actual parser and metadata cache, no Android/gameplay claims. */
public final class DirectoryCacheTest {
    static int checks;
    static void ck(boolean x){if(!x)throw new AssertionError("cache check "+checks);checks++;}
    static String sha(byte[] b)throws Exception{StringBuilder s=new StringBuilder();for(byte x:MessageDigest.getInstance("SHA-256").digest(b))s.append(String.format("%02x",x&255));return s.toString();}
    static final class Bytes implements SliceZip.Reader {
        final byte[] b;long read;
        Bytes(byte[] bytes){b=bytes;}
        public long size(){return b.length;}
        public int read(ByteBuffer dst,long pos){int n=(int)Math.min(dst.remaining(),b.length-pos);if(n<=0)return -1;dst.put(b,(int)pos,n);read+=n;return n;}
    }
    static byte[] archive()throws Exception{
        ByteArrayOutputStream bytes=new ByteArrayOutputStream();
        try(ZipOutputStream z=new ZipOutputStream(bytes)){for(int i=0;i<7;i++){z.putNextEntry(new ZipEntry("content/test/"+i));z.write(new byte[]{(byte)i,2,3});z.closeEntry();}}
        return bytes.toByteArray();
    }
    static void fixtures()throws Exception{
        byte[] raw=archive();String pin=sha(raw);Bytes r=new Bytes(raw);
        DirectoryCache cache=new DirectoryCache();SliceZip a=cache.get("a",r,0,raw.length,pin);long first=r.read;
        ck(first>=raw.length);ck(cache.size()==1);ck(cache.weight()==a.cacheWeight());
        ck(cache.get("a",r,0,raw.length,pin)==a);ck(r.read==first);
        ck(Arrays.equals(a.read(r,0,raw.length,"content/test/5",3),new byte[]{5,2,3}));ck(r.read>first);
        for(int i=0;i<12;i++)cache.get("pack"+i,r,0,raw.length,pin);
        ck(cache.size()==13);ck(cache.get("a",r,0,raw.length,pin)==a);
        try{cache.get("bad",r,0,raw.length,"0".repeat(64));throw new AssertionError("bad pin accepted");}catch(IOException expected){checks++;}
        ck(cache.size()==13);ck(cache.weight()==13*a.cacheWeight());
        DirectoryCache bounded=new DirectoryCache(2*a.cacheWeight(),128);
        SliceZip one=bounded.get("one",r,0,raw.length,pin),two=bounded.get("two",r,0,raw.length,pin);
        ck(bounded.get("one",r,0,raw.length,pin)==one);bounded.get("three",r,0,raw.length,pin);
        ck(bounded.size()==2);ck(bounded.weight()==2*a.cacheWeight());ck(bounded.get("one",r,0,raw.length,pin)==one);
        ck(bounded.get("two",r,0,raw.length,pin)!=two);
        DirectoryCache count=new DirectoryCache(Long.MAX_VALUE,2);count.get("1",r,0,raw.length,pin);count.get("2",r,0,raw.length,pin);count.get("3",r,0,raw.length,pin);ck(count.size()==2);
        DirectoryCache oversize=new DirectoryCache(a.cacheWeight()-1,10);ck(oversize.get("large",r,0,raw.length,pin)!=null);ck(oversize.size()==0);ck(oversize.weight()==0);
        // Cached metadata does not cache member bytes, which must still pass CRC.
        Bytes changed=new Bytes(raw.clone());SliceZip s=cache.get("changed",changed,0,raw.length,pin);
        changed.b[30+"content/test/0".length()]^=1;
        try{s.read(changed,0,raw.length,"content/test/0",3);throw new AssertionError("corrupt member accepted");}catch(IOException expected){checks++;}
        System.out.println("CV84 "+checks+" cache policy assertions PASS");
    }
    static final class FileReader implements SliceZip.Reader {
        final FileChannel channel;long read;
        FileReader(FileChannel f){channel=f;}
        public long size()throws IOException{return channel.size();}
        public int read(ByteBuffer b,long p)throws IOException{int n=channel.read(b,p);if(n>0)read+=n;return n;}
    }
    static void privateWorkload(Path apk,Path manifest)throws Exception{
        List<String> rows=Files.readAllLines(manifest);long oldBytes=0,newBytes=0;int members=0;
        try(FileChannel ch=FileChannel.open(apk,StandardOpenOption.READ)){
            FileReader reader=new FileReader(ch);DirectoryCache cache=new DirectoryCache();
            LinkedHashMap<String,SliceZip> previous=new LinkedHashMap<>(8,.75f,true);
            for(int pass=0;pass<2;pass++)for(String line:rows){
                String[] f=line.split("\t");String key=f[0];long base=Long.parseLong(f[1]),length=Long.parseLong(f[2]);int size=Integer.parseInt(f[5]);
                long before=reader.read;SliceZip old=previous.get(key);if(old==null){old=SliceZip.open(reader,base,length,f[3]);previous.put(key,old);if(previous.size()>4)previous.remove(previous.keySet().iterator().next());}
                byte[] expected=old.read(reader,base,length,f[4],size);oldBytes+=reader.read-before;
                before=reader.read;SliceZip fresh=cache.get(key,reader,base,length,f[3]);byte[] actual=fresh.read(reader,base,length,f[4],size);newBytes+=reader.read-before;
                ck(Arrays.equals(expected,actual));ck(sha(actual).equals(f[6]));ck(cache.weight()<=DirectoryCache.BUDGET);members++;
            }
            System.out.println("Private APK workload: packs="+rows.size()+" passes=2 reads="+members+" old_bytes="+oldBytes+" new_bytes="+newBytes+" retained_dirs="+cache.size()+" estimated_weight="+cache.weight());
            ck(newBytes<oldBytes);System.out.println("CV84 "+checks+" total assertions PASS; host byte counts, not device timing");
        }
    }
    public static void main(String[] args)throws Exception{fixtures();if(args.length==2)privateWorkload(Path.of(args[0]),Path.of(args[1]));}
}
