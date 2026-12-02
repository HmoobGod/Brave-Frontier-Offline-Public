package org.bravefrontier.cv29activity;
import java.io.*;import java.nio.charset.StandardCharsets;import java.nio.file.*;
public final class DlcFixtureTest{
 static int checks;
 static void yes(boolean b){checks++;if(!b)throw new AssertionError("check "+checks);}
 public static void main(String[] args)throws Exception{
  Path base=Files.createTempDirectory("cv59-fixture");Path root=Files.createDirectories(base.resolve("game_content/content/sgtext"));Path sys=Files.createDirectories(base.resolve("system"));
  String name="sgtext_fixture_42.zip",origin="https://bf-offline.invalid";
  ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(java.util.zip.ZipOutputStream zip=new java.util.zip.ZipOutputStream(bytes)){zip.putNextEntry(new java.util.zip.ZipEntry("sgtext_fixture_42.csv"));zip.write("fixture".getBytes(StandardCharsets.US_ASCII));zip.closeEntry();}byte[] b=bytes.toByteArray();
  Files.write(root.resolve(name),b);byte[] cat=(name+"\t"+b.length+"\t"+SgtextCatalog.hash(b)+"\n").getBytes(StandardCharsets.US_ASCII);Files.write(sys.resolve("cv59-sgtext.tsv"),cat);
  SgtextCatalog c=SgtextCatalog.load(base.toFile(),SgtextCatalog.hash(cat),1);
  yes(c.count()==1);yes(java.util.Arrays.equals(c.read(0),b));
  for(String p:new String[]{"/sgtext/","/content/sgtext/"})for(String q:new String[]{"","?v=132"}){
   yes(c.classify("GET",origin,origin+p+name+q,true)==0);yes(c.classify("GET","http://bf-offline.invalid:80","http://bf-offline.invalid:80"+p+name+q,true)==0);}
  for(String u:new String[]{origin+"/sgtext/"+name+"?v=133",origin+"/sgtext/"+name+"?v=132&x=1",origin+"/sgtext/../sgtext/"+name,origin+"/sgtext/"+name+"#x",origin+"/sgtext/sgtext_fixture_41.zip",origin+"/sgtext/%73gtext_fixture_42.zip","https://other.invalid/sgtext/"+name,"https://bf-offline.invalid:444/sgtext/"+name,origin+"/mst/"+name})yes(c.classify("GET",origin,u,true)==-1);
  yes(c.classify("POST",origin,origin+"/sgtext/"+name,true)==-1);yes(c.classify("GET",origin,origin+"/sgtext/"+name,false)==-1);
  b[0]^=1;Files.write(root.resolve(name),b);try{c.read(0);throw new AssertionError("tampering accepted");}catch(IOException expected){yes(true);}
  try{SgtextCatalog.load(base.toFile(),"0".repeat(64),1);throw new AssertionError("catalog mismatch accepted");}catch(IOException expected){yes(true);}
  try{SgtextCatalog.load(base.toFile(),SgtextCatalog.hash(cat),2);throw new AssertionError("catalog count mismatch accepted");}catch(IOException expected){yes(true);}
  System.out.println("PASS "+checks+" synthetic DLC catalog checks");
 }
}
