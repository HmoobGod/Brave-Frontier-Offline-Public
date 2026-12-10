package org.bravefrontier.cv29activity;
import java.io.*;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
public final class DownloadCompatibilityTest {
 static int checks;
 static void ck(boolean b){if(!b)throw new AssertionError("check "+checks);checks++;}
 static final String O="https://bf-offline.invalid",W="/content/wallpaper/title_logo20151028.jpg",A="/content/home/test.png";
 public static void main(String[] args)throws Exception{
  Path root=Files.createTempDirectory("cv65-synthetic");
  try{
   Files.createDirectories(root.resolve("system"));
   Files.createDirectories(root.resolve("game_content/content/wallpaper"));Files.createDirectories(root.resolve("game_content/content/home"));Files.createDirectories(root.resolve("game_content/mst"));
   byte[] b={1,2,3};String hash=ContentCatalog.hash(b);
   Files.write(root.resolve("game_content"+W),b);Files.write(root.resolve("game_content"+A),b);
   byte[] cat=(A.substring(1)+"\t3\t"+hash+"\n"+W.substring(1)+"\t3\t"+hash+"\n").getBytes(StandardCharsets.US_ASCII);
   Files.write(root.resolve("system/cv60-content.tsv"),cat);
   ContentCatalog c=ContentCatalog.load(root.toFile(),ContentCatalog.hash(cat),2);
   for(String q:new String[]{"","?v=0","?v=132","?v=1","?v=-1","?v=2147483647","?v=-2147483648"}){
    int id=c.classify("GET",O,O+W+q,true);ck(id==1);ck(java.util.Arrays.equals(c.read(id),b));
    ck(c.classify("GET",O,O+A+q,true)==((q.isEmpty()||q.equals("?v=132"))?0:-1));
    ck(c.classify("POST",O,O+W+q,true)<0);ck(c.classify("GET",O,O+W+q,false)<0);
   }
   for(String q:new String[]{"?","?v=","?v=00","?v=-0","?v=+1","?v=2147483648","?v=-2147483649","?v=1&x=2","?v=%31","?x=1","?v=1#fragment"})ck(c.classify("GET",O,O+W+q,true)<0);
   ck(c.classify("GET",O,"https://evil.invalid"+W+"?v=0",true)<0);
   ck(c.classify("GET",O,O+":444"+W+"?v=0",true)<0);
   ck(c.classify("GET",O,O+W.replace("wallpaper/","wallpaper/../wallpaper/")+"?v=0",true)<0);
   ck(c.classify("GET",O,O+W.replace("title_","%74itle_")+"?v=0",true)<0);
   ck(c.classify("GET",O+"?v=0",O+W+"?v=0",true)<0);
   Files.write(root.resolve("game_content"+W),new byte[]{3,2,1});
   try{c.read(1);throw new AssertionError("tamper accepted");}catch(IOException e){checks++;}
   String leaf="Ver1002_B57MJYoF.dat";Files.write(root.resolve("game_content/mst").resolve(leaf),b);
   byte[] mst=(leaf+"\t3\t"+hash+"\n").getBytes(StandardCharsets.US_ASCII);Files.write(root.resolve("system/cv55-mst.tsv"),mst);
   MstCatalog m=MstCatalog.load(root.toFile(),MstCatalog.hash(mst),1);
   Path writable=Files.createDirectory(root.resolve("writable"));ck(m.countNativeSizedFiles(writable.toFile())==0);
   ck(m.classify("GET",O,O+"/mst/"+leaf+"?v=0",true)<0);ck(m.classify("GET",O,O+"/mst/"+leaf+"?v=132",true)==0);
   Path p=writable.resolve(leaf);Files.write(p,new byte[]{1});ck(m.countNativeSizedFiles(writable.toFile())==0);
   Files.write(p,b);ck(m.countNativeSizedFiles(writable.toFile())==1);Files.delete(p);Files.createSymbolicLink(p,root.resolve("game_content/mst").resolve(leaf));ck(m.countNativeSizedFiles(writable.toFile())==0);
   System.out.println(checks+" CV65 exact wallpaper and read-only native file observation checks PASS");
  }finally{try(var paths=Files.walk(root)){for(Path p:paths.sorted(java.util.Comparator.reverseOrder()).toArray(Path[]::new))Files.delete(p);}}
 }
}
