package org.bravefrontier.cv29activity;
import java.io.*;
import java.nio.*;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import java.util.zip.*;
public final class BulkArchiveFixtureTest {
 static int checks;static void ck(boolean ok){if(!ok)throw new AssertionError("fixture check "+checks);checks++;}
 interface A{void run()throws Exception;}
 static void reject(A a)throws Exception{try{a.run();throw new AssertionError("expected IOException");}catch(IOException e){checks++;}}
 static byte[] sha(byte[] b)throws Exception{return MessageDigest.getInstance("SHA-256").digest(b);}
 static String pin(Path p)throws Exception{return HexFormat.of().formatHex(sha(Files.readAllBytes(p)));}
 static void text(DataOutputStream d,String s)throws IOException{byte[] b=s.getBytes(StandardCharsets.US_ASCII);d.writeShort(b.length);d.write(b);}
 static void zip(Path p,String n,byte[] b)throws Exception{try(ZipOutputStream z=new ZipOutputStream(Files.newOutputStream(p))){ZipEntry e=new ZipEntry(n);e.setMethod(ZipEntry.STORED);e.setSize(b.length);e.setCompressedSize(b.length);CRC32 c=new CRC32();c.update(b);e.setCrc(c.getValue());z.putNextEntry(e);z.write(b);z.closeEntry();}}
 static Path index(Path p,Path pack,String n,byte[] bytes,boolean wrongOffset)throws Exception{
  ByteArrayOutputStream rec=new ByteArrayOutputStream();try(DataOutputStream d=new DataOutputStream(rec)){text(d,n);d.writeShort(0);d.writeInt(bytes.length);d.write(sha(bytes));}
  try(DataOutputStream d=new DataOutputStream(Files.newOutputStream(p))){d.write(new byte[]{'B','F','C','V','7','2',0,1});d.writeInt(4873);d.writeInt(1);d.writeInt(1);text(d,pack.getFileName().toString());d.writeLong(Files.size(pack));d.write(sha(Files.readAllBytes(pack)));d.writeInt(wrongOffset?1:0);d.writeInt(rec.size());d.write(rec.toByteArray());}return p;
 }
 public static void main(String[] args)throws Exception{
  Path root=Files.createTempDirectory("bulk-fixture").toRealPath();try{
   String n="content/test/a.png";byte[] bytes={1,2,3};Path pack=root.resolve("BF1_fixture_part001.zip");zip(pack,n,bytes);Path i=index(root.resolve("index.bin"),pack,n,bytes,false);Set<String> old=new HashSet<>();for(int j=0;j<4873;j++)old.add("content/old/"+j);
   BulkArchiveCatalog cat=BulkArchiveCatalog.load(i,pin(i),1,old,new BulkArchiveCatalog.LocalPackSource(root));ck(cat.find(n)==4873);ck(Arrays.equals(cat.read(4873),bytes));ck(cat.find("content/test/../a.png")==-1);ck(cat.find("content/test/.hidden")==-1);
   Path wrong=index(root.resolve("wrong.bin"),pack,n,bytes,true);reject(()->BulkArchiveCatalog.load(wrong,pin(wrong),1,old,new BulkArchiveCatalog.LocalPackSource(root)));
   Set<String> overlap=new HashSet<>(old);overlap.remove("content/old/0");overlap.add(n);reject(()->BulkArchiveCatalog.load(i,pin(i),1,overlap,new BulkArchiveCatalog.LocalPackSource(root)));
   Path bad=root.resolve("corrupt.zip");zip(bad,n,new byte[]{4,5,6});ck(Files.size(bad)==Files.size(pack));BulkArchiveCatalog direct=BulkArchiveCatalog.load(i,pin(i),1,old,p->bad);reject(()->direct.read(4873));
   // Same-size pack corruption cannot pass a fresh provider or a member read from an already verified provider.
   Files.copy(bad,pack,StandardCopyOption.REPLACE_EXISTING);BulkArchiveCatalog fresh=BulkArchiveCatalog.load(i,pin(i),1,old,new BulkArchiveCatalog.LocalPackSource(root));reject(()->fresh.read(4873));reject(()->cat.read(4873));
   System.out.println(checks+" CV72 corruption/bounds fixtures PASS");
  }finally{try(var walk=Files.walk(root)){for(Path p:walk.sorted(Comparator.reverseOrder()).toArray(Path[]::new))Files.deleteIfExists(p);}}
 }
}
