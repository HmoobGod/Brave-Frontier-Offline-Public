package org.bravefrontier.cv29activity;

import java.io.*;
import java.nio.*;
import java.nio.channels.FileChannel;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import java.util.zip.*;
import java.util.regex.Pattern;

/** Host-validated append-only archive backend. No URI admission or network access here. */
public final class BulkArchiveCatalog {
    public static final int BASE=4873, MAX_FILE=16*1024*1024;
    private static final int MAX_INDEX=16*1024*1024, MAX_PACK=160*1024*1024;
    private static final Pattern LEAF=Pattern.compile("content/(?:[A-Za-z0-9_.-]+/)*[A-Za-z0-9_.-]+");
    private static final byte[] MAGIC={'B','F','C','V','7','2',0,1};
    public interface PackSource { Path acquire(Pack pack) throws IOException; }
    public static final class Pack {
        public final String name; public final long size; private final byte[] sha;
        private Pack(String n,long s,byte[] h){name=n;size=s;sha=h;}
        public String sha256(){return hex(sha);}
    }
    private static final class Entry {
        final String name; final int pack,size; final byte[] sha;
        Entry(String n,int p,int s,byte[] h){name=n;pack=p;size=s;sha=h;}
    }
    private final ByteBuffer data; private final int count,offsetStart,body;
    private final Pack[] packs; private final PackSource source;
    private BulkArchiveCatalog(ByteBuffer data,int count,int offsets,int body,Pack[] packs,PackSource source){this.data=data;this.count=count;offsetStart=offsets;this.body=body;this.packs=packs;this.source=source;}
    private static void require(boolean ok,String msg)throws IOException{if(!ok)throw new IOException(msg);}
    private static MessageDigest sha(){try{return MessageDigest.getInstance("SHA-256");}catch(NoSuchAlgorithmException e){throw new AssertionError(e);}}
    private static String hex(byte[] a){StringBuilder s=new StringBuilder(a.length*2);for(byte b:a){s.append(Character.forDigit((b&255)>>>4,16));s.append(Character.forDigit(b&15,16));}return s.toString();}
    static boolean leaf(String n){return n!=null&&n.length()<=200&&LEAF.matcher(n).matches()&&!n.contains("/./")&&!n.contains("/../")&&!n.endsWith("/.")&&!n.endsWith("/..")&&!n.startsWith("content/sgtext/");}
    private static String ascii(ByteBuffer b,int max)throws IOException{int n=Short.toUnsignedInt(b.getShort());require(n>0&&n<=max&&b.remaining()>=n,"index string bounds");byte[] a=new byte[n];b.get(a);for(byte c:a)require(c>0&&c<127,"index string ASCII");return new String(a,StandardCharsets.US_ASCII);}
    public static BulkArchiveCatalog load(Path index,String expectedSha,int expectedCount,Set<String> existing,PackSource source)throws IOException{
        require(index!=null&&index.toRealPath().equals(index.toAbsolutePath().normalize())&&Files.isRegularFile(index,LinkOption.NOFOLLOW_LINKS),"bulk index path");
        require(expectedSha!=null&&expectedSha.matches("[0-9a-f]{64}")&&expectedCount>0&&expectedCount<=100000&&existing!=null&&existing.size()==BASE&&source!=null,"bulk index configuration");
        long length=Files.size(index);require(length>=20&&length<=MAX_INDEX,"bulk index bounds");
        ByteBuffer data;try(FileChannel ch=FileChannel.open(index,StandardOpenOption.READ)){data=ch.map(FileChannel.MapMode.READ_ONLY,0,length).order(ByteOrder.BIG_ENDIAN);}
        MessageDigest d=sha();d.update(data.duplicate());require(hex(d.digest()).equals(expectedSha),"bulk index integrity");
        try{
            ByteBuffer b=data.duplicate();byte[] magic=new byte[8];b.get(magic);require(Arrays.equals(magic,MAGIC),"bulk index magic");
            require(b.getInt()==BASE,"bulk base ID");int count=b.getInt(),np=b.getInt();require(count==expectedCount&&np>0&&np<=256,"bulk counts");
            Pack[] packs=new Pack[np];String prior="";
            for(int i=0;i<np;i++){String n=ascii(b,128);long s=b.getLong();byte[] h=new byte[32];b.get(h);require(n.matches("BF1_[A-Za-z0-9_.-]+_part[0-9]{3}\\.zip")&&n.compareTo(prior)>0&&s>0&&s<=MAX_PACK,"bulk pack pin");packs[i]=new Pack(n,s,h);prior=n;}
            int offsets=b.position(),body=offsets+4*(count+1);require(body<data.limit(),"bulk offset table");require(data.getInt(offsets)==0&&data.getInt(offsets+4*count)==data.limit()-body,"bulk offset bounds");
            BulkArchiveCatalog result=new BulkArchiveCatalog(data,count,offsets,body,packs,source);prior="";
            for(int i=0;i<count;i++){Entry e=result.entry(i);require(e.name.compareTo(prior)>0&&!existing.contains(e.name),"bulk path overlap/order");prior=e.name;}
            return result;
        }catch(BufferUnderflowException|IndexOutOfBoundsException|IllegalArgumentException ex){throw new IOException("malformed bulk index",ex);}
    }
    private Entry entry(int slot)throws IOException{
        require(slot>=0&&slot<count,"bulk slot");int a=data.getInt(offsetStart+slot*4),z=data.getInt(offsetStart+(slot+1)*4);require(a>=0&&z>a&&z<=data.limit()-body,"bulk entry offsets");
        ByteBuffer b=data.duplicate();b.position(body+a);b.limit(body+z);String n=ascii(b,200);require(b.remaining()==38&&leaf(n),"bulk entry shape");int pack=Short.toUnsignedInt(b.getShort()),s=b.getInt();byte[] h=new byte[32];b.get(h);require(pack<packs.length&&s>0&&s<=MAX_FILE,"bulk entry bounds");return new Entry(n,pack,s,h);
    }
    public int addedCount(){return count;}
    public int totalCount(){return BASE+count;}
    public int find(String exactName)throws IOException{
        if(!leaf(exactName))return -1;int lo=0,hi=count-1;
        while(lo<=hi){int mid=(lo+hi)>>>1;int cmp=entry(mid).name.compareTo(exactName);if(cmp==0)return BASE+mid;if(cmp<0)lo=mid+1;else hi=mid-1;}
        return -1;
    }
    public String name(int id)throws IOException{return entry(id-BASE).name;}
    public byte[] read(int id)throws IOException{
        Entry e=entry(id-BASE);Pack pin=packs[e.pack];Path p=source.acquire(pin);require(p!=null&&p.toRealPath().equals(p.toAbsolutePath().normalize())&&Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)&&Files.size(p)==pin.size,"bulk pack path/size");
        try(ZipFile z=new ZipFile(p.toFile())){ZipEntry member=z.getEntry(e.name);require(member!=null&&!member.isDirectory()&&member.getSize()==e.size,"bulk member missing/size");byte[] result=new byte[e.size];
            try(InputStream in=z.getInputStream(member)){int pos=0;while(pos<result.length){int n=in.read(result,pos,result.length-pos);require(n>0,"bulk member truncated");pos+=n;}require(in.read()==-1,"bulk member grew");}
            require(MessageDigest.isEqual(sha().digest(result),e.sha),"bulk member SHA");return result;
        }
    }
    /** Existing local archive source for host testing, or already-staged private files.
     * A future Android asset provider must stage atomic, verified pack files before acquisition.
     * Hash each complete pack on first use. Every served member still has an independent SHA check. */
    public static final class LocalPackSource implements PackSource {
        private final Path root; private final Map<String,Pack> verified=new ConcurrentHashMap<>();
        private final Map<String,Object> locks=new ConcurrentHashMap<>();
        public LocalPackSource(Path root)throws IOException{this.root=root.toRealPath();require(Files.isDirectory(this.root),"bulk root");}
        @Override public Path acquire(Pack pack)throws IOException{
            synchronized(locks.computeIfAbsent(pack.name,k->new Object())){
            Path p=root.resolve(pack.name);require(p.toRealPath().equals(p)&&Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)&&Files.size(p)==pack.size,"bulk source path");
            Pack prior=verified.get(pack.name);if(prior==null){MessageDigest d=sha();try(InputStream in=Files.newInputStream(p,LinkOption.NOFOLLOW_LINKS)){byte[] b=new byte[65536];for(int n;(n=in.read(b))!=-1;){if(n>0)d.update(b,0,n);}}require(MessageDigest.isEqual(d.digest(),pack.sha),"bulk pack SHA");verified.put(pack.name,pack);}
            else require(prior.size==pack.size&&MessageDigest.isEqual(prior.sha,pack.sha),"bulk pack pin conflict");return p;
            }
        }
    }
}
