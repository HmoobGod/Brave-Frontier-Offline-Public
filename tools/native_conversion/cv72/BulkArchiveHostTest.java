package org.bravefrontier.cv29activity;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.io.*;
import java.util.*;
public final class BulkArchiveHostTest {
 static int checks;static void ck(boolean b)throws IOException{if(!b)throw new IOException("test failure "+checks);checks++;}
 interface A{void run()throws Exception;}
 static void reject(A a)throws Exception{try{a.run();throw new AssertionError("expected reject");}catch(IOException expected){checks++;}}
 static String sha(byte[] b)throws Exception{return java.util.HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
 public static void main(String[] a)throws Exception{
  Path r=Path.of(a[0]).toRealPath(),i=Path.of(a[1]).toRealPath();Set<String> old=new HashSet<>();for(String s:Files.readAllLines(i.resolve("preserved_catalog.tsv")).subList(1,4874))old.add(s.split("\t")[1]);
  Path index=i.resolve("bulk-index.bin");String pin=sha(Files.readAllBytes(index));List<String> rows=Files.readAllLines(i.resolve("append_catalog.tsv"));int count=rows.size()-1;
  BulkArchiveCatalog.LocalPackSource source=new BulkArchiveCatalog.LocalPackSource(r);BulkArchiveCatalog cat=BulkArchiveCatalog.load(index,pin,count,old,source);ck(cat.addedCount()==count&&cat.totalCount()==4873+count);
  reject(()->BulkArchiveCatalog.load(index,"0".repeat(64),count,old,source));reject(()->BulkArchiveCatalog.load(index,pin,count-1,old,source));
  for(String s:old)ck(cat.find(s)==-1);
  Map<String,String[]> exact=new HashMap<>();Map<String,String[]> groupFirst=new HashMap<>();
  for(int j=1;j<rows.size();j++){String[] p=rows.get(j).split("\t");int id=Integer.parseInt(p[0]);ck(cat.find(p[1])==id);ck(cat.name(id).equals(p[1]));exact.put(p[1],p);groupFirst.putIfAbsent(p[2],p);}
  for(String bad:new String[]{"content/../a","content/./a","/content/a","content/sgtext/foo.zip","content/a%2fb","content/a b","https://bf-offline.invalid/content/a","content/none/does_not_exist.png"})ck(cat.find(bad)==-1);
  reject(()->cat.read(4872));reject(()->cat.read(cat.totalCount()));
  int served=0;Set<String> paths=new HashSet<>();for(String s:Files.readAllLines(i.resolve("full_report_matches.tsv")).subList(1,Files.readAllLines(i.resolve("full_report_matches.tsv")).size())){String[] p=s.split("\t",-1);if(p[4].equals("new candidate"))paths.add(p[1]);}
  for(String[] p:groupFirst.values())paths.add(p[1]);
  for(String n:paths){String[] p=exact.get(n);byte[] b=cat.read(Integer.parseInt(p[0]));ck(b.length==Integer.parseInt(p[3]));ck(sha(b).equals(p[4]));served++;}
  System.out.println(checks+" CV72 host checks PASS, "+count+" exact appended IDs roundtrip, "+served+" actual archive member reads, "+groupFirst.size()+" source packs sampled");
 }
}
