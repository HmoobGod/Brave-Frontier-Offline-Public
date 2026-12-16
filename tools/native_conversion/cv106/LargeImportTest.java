package org.bravefrontier.cv29activity;
import java.io.*;import java.nio.file.*;import java.security.*;import java.util.zip.*;import java.util.*;
/** Synthetic classic ZIP with payload offsets beyond signed 32-bit range; no original assets. */
public final class LargeImportTest {
 static String hex(byte[] b){StringBuilder s=new StringBuilder();for(byte x:b)s.append(String.format("%02x",x&255));return s.toString();}
 static String hash(Path p)throws Exception{MessageDigest h=MessageDigest.getInstance("SHA-256");try(InputStream i=Files.newInputStream(p)){byte[] b=new byte[1024*1024];for(int n;(n=i.read(b))!=-1;)h.update(b,0,n);}return hex(h.digest());}
 public static void main(String[] args)throws Exception{
  Path p=Files.createTempDirectory("cv106-large"),z=p.resolve("large.apk");byte[] block=new byte[1024*1024];int n=17,mb=128;long size=mb*1024L*1024;CRC32 crc=new CRC32();MessageDigest md=MessageDigest.getInstance("SHA-256");for(int i=0;i<mb;i++){crc.update(block);md.update(block);}String sha=hex(md.digest());PersistentResources.Pin[] pins=new PersistentResources.Pin[n];
  try{
   try(ZipOutputStream o=new ZipOutputStream(new BufferedOutputStream(Files.newOutputStream(z)))){for(int i=0;i<n;i++){String name="assets/offline-bulk/BF1_test_part"+String.format("%03d",i)+".zip";pins[i]=new PersistentResources.Pin(name,size,sha);ZipEntry e=new ZipEntry(name);e.setMethod(ZipEntry.STORED);e.setSize(size);e.setCompressedSize(size);e.setCrc(crc.getValue());o.putNextEntry(e);for(int j=0;j<mb;j++)o.write(block);o.closeEntry();}}
   long len=Files.size(z);if(len<=Integer.MAX_VALUE)throw new AssertionError();String apkSha=hash(z);PersistentResources.Inventory inv=new PersistentResources.Inventory(pins,sha);
   try(InputStream in=Files.newInputStream(z)){PersistentResources.install(p,inv,in,len,apkSha,(a,b)->{if(a==b)System.out.println("All "+b+" payloads imported");});}
   if(!PersistentResources.ready(p,inv)||!hash(PersistentResources.file(p,inv,pins[n-1].name.substring(7))).equals(sha))throw new AssertionError();System.out.println("PASS classic ZIP "+len+" bytes, final payload starts beyond 2 GiB; "+inv.total+" bytes imported");
  }finally{try(java.util.stream.Stream<Path> stream=Files.walk(p)){for(Path f:(Iterable<Path>)stream.sorted(Comparator.reverseOrder())::iterator)Files.delete(f);}}
 }
}
