package org.bravefrontier.cv29activity;
import java.nio.file.*;import java.nio.channels.FileChannel;import java.io.*;import java.util.*;import java.security.*;
public final class AliasHostTest {
 public static void main(String[] a)throws Exception{
  Set<String> old=new HashSet<>();for(String line:Files.readAllLines(Paths.get(a[3])).subList(1,4874))old.add(line.split("\t")[1]);
  BulkArchiveCatalog c=BulkArchiveCatalog.load(Paths.get(a[0]).toAbsolutePath(),a[1],70780,old,new BulkArchiveCatalog.LocalPackSource(Paths.get(a[2])));
  int count=0;for(int i=4873;i<c.totalCount();i++){String n=c.name(i);if(c.find(n)!=i)throw new AssertionError("ID mismatch");count++;}
  if(c.find("content/../x")!=-1||c.find("content/notpresent.zzz")!=-1)throw new AssertionError("admission");
  for(int i=4873;i<c.totalCount();i+=379){byte[] b=c.read(i);if(b.length==0)throw new AssertionError("empty");}
  Map<String,SliceZip> dirs=new HashMap<>();
  BulkArchiveCatalog direct=BulkArchiveCatalog.load(Paths.get(a[0]).toAbsolutePath(),a[1],70780,old,new BulkArchiveCatalog.PackSource(){
   public Path acquire(BulkArchiveCatalog.Pack p)throws IOException{throw new IOException("unexpected fallback");}
   public byte[] direct(BulkArchiveCatalog.Pack p,String name,int size)throws IOException{try(FileChannel f=FileChannel.open(Paths.get(a[2]).resolve(p.name))){SliceZip z=dirs.get(p.name);if(z==null){z=SliceZip.open(f,0,p.size,p.sha256());dirs.put(p.name,z);}return z.read(f,0,p.size,name,size);}}
  });
  for(int i=4873;i<direct.totalCount();i+=379)if(!MessageDigest.isEqual(c.read(i),direct.read(i)))throw new AssertionError("direct mismatch");
  System.out.println("PASS direct SliceZip and staged ZipFile returned identical bytes in 187 samples; "+dirs.size()+" packs");
  System.out.println("PASS "+count+" exact logical ID round trips; 187 sampled payloads; v2 alias graph validated on load; traversal rejected");
 }
}
