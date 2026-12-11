package org.bravefrontier.cv29activity;

import java.io.*;
import java.nio.*;
import java.nio.channels.FileChannel;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.util.*;
import java.util.zip.*;

/** Read a verified classic ZIP from a bounded, read-only region of a larger file. */
final class SliceZip {
    static final int MAX_CENTRAL=8*1024*1024, MAX_ENTRIES=20000;
    private static final long EOCD=0x06054b50L, CENTRAL=0x02014b50L, LOCAL=0x04034b50L;
    private final long length, central;
    private final Map<String,Member> members;
    private static final class Member {
        final long offset, compressed, size, crc; final int method, flags; final byte[] name;
        Member(long o,long c,long s,long r,int m,int f,byte[] n){offset=o;compressed=c;size=s;crc=r;method=m;flags=f;name=n;}
    }
    private SliceZip(long len,long cd,Map<String,Member> m){length=len;central=cd;members=m;}
    private static void require(boolean ok,String message)throws IOException{if(!ok)throw new IOException(message);}
    private static long u32(ByteBuffer b,int p){return Integer.toUnsignedLong(b.getInt(p));}
    private static int u16(ByteBuffer b,int p){return Short.toUnsignedInt(b.getShort(p));}
    private static MessageDigest digest(){try{return MessageDigest.getInstance("SHA-256");}catch(NoSuchAlgorithmException e){throw new AssertionError(e);}}
    private static String hex(byte[] b){StringBuilder s=new StringBuilder(64);for(byte v:b){s.append(Character.forDigit((v&255)>>>4,16));s.append(Character.forDigit(v&15,16));}return s.toString();}
    private static void range(FileChannel ch,long base,long length)throws IOException{require(base>=0&&length>=22&&length<=160L*1024*1024&&base<=ch.size()&&length<=ch.size()-base,"embedded ZIP region bounds");}
    private static ByteBuffer bytes(FileChannel ch,long base,long length,long offset,int count)throws IOException{
        require(offset>=0&&count>=0&&offset<=length&&count<=length-offset,"embedded ZIP read bounds");
        ByteBuffer b=ByteBuffer.allocate(count).order(ByteOrder.LITTLE_ENDIAN);
        fill(ch,b,base+offset);b.flip();return b;
    }
    private static void fill(FileChannel ch,ByteBuffer b,long p)throws IOException{while(b.hasRemaining()){int n=ch.read(b,p);require(n>0,"embedded ZIP short read");p+=n;}}
    static SliceZip open(FileChannel ch,long base,long len,String expected)throws IOException{
        range(ch,base,len);require(expected!=null&&expected.matches("[0-9a-f]{64}"),"embedded ZIP pin");
        MessageDigest md=digest();ByteBuffer scratch=ByteBuffer.allocate(65536);
        for(long pos=0;pos<len;){scratch.clear();scratch.limit((int)Math.min(scratch.capacity(),len-pos));int n=scratch.remaining();fill(ch,scratch,base+pos);scratch.flip();md.update(scratch);pos+=n;}
        require(hex(md.digest()).equals(expected),"embedded ZIP SHA mismatch");
        int tail=(int)Math.min(len,65557);ByteBuffer end=bytes(ch,base,len,len-tail,tail);int e=-1;
        for(int i=tail-22;i>=0;i--)if(u32(end,i)==EOCD&&i+22+u16(end,i+20)==tail){e=i;break;}
        require(e>=0,"embedded ZIP EOCD");int count=u16(end,e+10);long cd=u32(end,e+16),size=u32(end,e+12);
        require(u16(end,e+4)==0&&u16(end,e+6)==0&&u16(end,e+8)==count&&count>0&&count<=MAX_ENTRIES&&size<=MAX_CENTRAL&&cd+size==len-tail+e,"embedded ZIP central bounds");
        ByteBuffer dir=bytes(ch,base,len,cd,(int)size);Map<String,Member> map=new HashMap<>();int p=0;
        for(int i=0;i<count;i++){
            require(dir.limit()-p>=46&&u32(dir,p)==CENTRAL,"embedded ZIP central header");
            int n=u16(dir,p+28),x=u16(dir,p+30),comment=u16(dir,p+32),f=u16(dir,p+8),m=u16(dir,p+10);
            long crc=u32(dir,p+16),compressed=u32(dir,p+20),plain=u32(dir,p+24),offset=u32(dir,p+42);
            require(n>0&&n<=4096&&46L+n+x+comment<=dir.limit()-p&&u16(dir,p+34)==0&&offset<cd&&compressed<=cd-offset,"embedded ZIP central entry bounds");
            byte[] name=new byte[n];dir.position(p+46);dir.get(name);String key=new String(name,StandardCharsets.UTF_8);
            require(map.put(key,new Member(offset,compressed,plain,crc,m,f,name))==null,"embedded ZIP duplicate member");p+=46+n+x+comment;
        }
        require(p==dir.limit(),"embedded ZIP central trailing bytes");return new SliceZip(len,cd,map);
    }
    byte[] read(FileChannel ch,long base,long len,String name,int expectedSize)throws IOException{
        range(ch,base,len);require(len==length&&expectedSize>0&&expectedSize<=BulkArchiveCatalog.MAX_FILE,"embedded ZIP member size bound");Member m=members.get(name);
        require(m!=null&&m.size==expectedSize&&(m.flags&~0x080e)==0&&(m.method==0||m.method==8),"embedded ZIP unsupported member");
        ByteBuffer h=bytes(ch,base,central,m.offset,30);int n=u16(h,26),x=u16(h,28);
        require(u32(h,0)==LOCAL&&u16(h,6)==m.flags&&u16(h,8)==m.method&&n==m.name.length,"embedded ZIP local header mismatch");
        if((m.flags&8)==0)require(u32(h,14)==m.crc&&u32(h,18)==m.compressed&&u32(h,22)==m.size,"embedded ZIP local sizes mismatch");
        ByteBuffer raw=bytes(ch,base,central,m.offset+30,n);byte[] actual=new byte[n];raw.get(actual);require(Arrays.equals(actual,m.name),"embedded ZIP local name mismatch");
        long start=m.offset+30L+n+x;require(start<=central&&m.compressed<=central-start,"embedded ZIP member region");byte[] result=new byte[expectedSize];
        if(m.method==0){require(m.compressed==expectedSize,"embedded ZIP stored length");fill(ch,ByteBuffer.wrap(result),base+start);}
        else {
            Inflater inflater=new Inflater(true);byte[] buf=new byte[65536],extra=new byte[1];long fed=0;int out=0;
            try{while(!inflater.finished()){
                if(inflater.needsInput()){require(fed<m.compressed,"embedded ZIP truncated deflate");int k=(int)Math.min(buf.length,m.compressed-fed);fill(ch,ByteBuffer.wrap(buf,0,k),base+start+fed);inflater.setInput(buf,0,k);fed+=k;}
                int k=out<result.length?inflater.inflate(result,out,result.length-out):inflater.inflate(extra);
                require(out<result.length||k==0,"embedded ZIP inflated too much");out+=k;
                require(k>0||inflater.finished()||inflater.needsInput(),"embedded ZIP deflate stalled");
            }require(out==expectedSize&&fed-inflater.getRemaining()==m.compressed,"embedded ZIP deflate length mismatch");}
            catch(DataFormatException e){throw new IOException("embedded ZIP malformed deflate",e);}finally{inflater.end();}
        }
        CRC32 crc=new CRC32();crc.update(result);require(crc.getValue()==m.crc,"embedded ZIP member CRC");return result;
    }
}
