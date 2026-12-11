package org.bravefrontier.cv29activity;
import android.content.Context;import android.content.res.AssetManager;
import java.io.*;import java.nio.file.*;import java.util.*;
/** Actual routing classes and pinned packs, with host Android context fixture. */
public final class BulkIntegrationTest {
 static int checks;
 static void ck(boolean b){if(!b)throw new AssertionError("check "+checks);checks++;}
 interface A{void run()throws Exception;}
 static void reject(A a)throws Exception{try{a.run();throw new AssertionError("expected rejection");}catch(IOException e){checks++;}}
 static final String O=OfflineResourcePolicy.ORIGIN;
 static String url(String name){return O+"/"+name;}
 public static void main(String[] args)throws Exception{
  Path work=Files.createTempDirectory("cv73-host-");Path index=Path.of(args[2]),archives=Path.of(args[3]);
  try{
   AssetManager am=new AssetManager();Context c=new Context(Files.createDirectory(work.resolve("files")).toFile(),Files.createDirectory(work.resolve("cache")).toFile(),am);
   am.files.put(BundledData.BASE,Path.of(args[0]));am.files.put(BundledData.DLC,Path.of(args[1]));reject(()->BundledData.prepare(c));ck(LocalData.ready(c));ck(!EmbeddedBulkSource.indexPresent(c));
   File root=LocalData.root(c);Path save=root.toPath().resolve("save/fixture");Files.write(save,new byte[]{7});
   EmbeddedBulkSource src=new EmbeddedBulkSource(c);reject(()->src.index());Path stage=c.getFilesDir().toPath().resolve("cv73-bulk-archives");try(var files=Files.list(stage)){ck(files.count()==0);}
   Path bad=work.resolve("bad-index");Files.write(bad,new byte[]{1,2,3});am.files.put("offline-bulk/bulk-index.bin",bad);reject(()->src.index());try(var files=Files.list(stage)){ck(files.count()==0);}
   am.files.put("offline-bulk/bulk-index.bin",index.resolve("bulk-index.bin"));BundledData.prepare(c);ck(EmbeddedBulkSource.indexPresent(c));int opens=am.opens;src.index();ck(am.opens==opens);
   OfflineResourcePolicy.installMst(root);OfflineResourcePolicy.installDlc(root);OfflineResourcePolicy.installBulkContent(root,c);ck(OfflineResourcePolicy.contentCount()==75653);ck(OfflineResourcePolicy.MAX_LEASES==8);ck(OfflineResourcePolicy.mstCount()==147&&OfflineResourcePolicy.dlcCount()==103);ck(am.opens==opens);
   List<String> old=Files.readAllLines(index.resolve("preserved_catalog.tsv"));List<String> added=Files.readAllLines(index.resolve("append_catalog.tsv"));
   // Existing fixed preflight paths have always taken precedence over catalog lookup.
   for(String line:old.subList(1,old.size())){String[] r=line.split("\t");int id=Integer.parseInt(r[0])+253;String u=url(r[1])+"?v=132";int got=OfflineResourcePolicy.classify("GET",O,u,true);ck(got==id||got>=0&&got<2&&(r[1].equals("content/home/home_new_btn_menu3.png")||r[1].equals("content/wallpaper/title_logo20151028.jpg")));if(Integer.parseInt(r[0])%500==0)ck(ContentCatalog.hash(OfflineResourcePolicy.readContent(id)).equals(r[3]));}
   Set<String> sampled=new HashSet<>();int reads=0;
   for(String line:added.subList(1,added.size())){String[] r=line.split("\t");int id=Integer.parseInt(r[0])+253;String u=url(r[1])+"?v=132";ck(OfflineResourcePolicy.classify("GET",O,u,true)==id);if(sampled.size()<12&&sampled.add(r[2])){String key="offline-bulk/"+r[2];reject(()->OfflineResourcePolicy.readContent(id));Path p=stage.resolve(r[2]);ck(!Files.exists(p));am.files.put(key,bad);reject(()->OfflineResourcePolicy.readContent(id));ck(!Files.exists(p));am.files.put(key,archives.resolve(r[2]));ck(ContentCatalog.hash(OfflineResourcePolicy.readContent(id)).equals(r[4]));int prev=am.opens;ck(ContentCatalog.hash(OfflineResourcePolicy.readContent(id)).equals(r[4]));ck(am.opens==prev);reads+=2;}}
   String path=added.get(1).split("\t")[1];for(String u:new String[]{"https://example.org/"+path,O+"/"+path+"?v=133",O+"/content/../"+path,O+"/"+path+"#x",O+"/content/not_real.png"})ck(OfflineResourcePolicy.classify("GET",O,u,true)==-1);
   ck(OfflineResourcePolicy.classify("POST",O,url(path),true)==-1);ck(OfflineResourcePolicy.classify("GET",O,url(path),false)==-1);reject(()->OfflineResourcePolicy.readContent(253+75653));ck(Files.readAllBytes(save)[0]==7);try(var files=Files.list(stage)){ck(files.noneMatch(p->p.getFileName().toString().startsWith(".stage-")));}
   System.out.println("CV73 "+checks+" host integration checks PASS; "+reads+" real bulk reads; "+sampled.size()+" actual archive packs staged; all catalog paths routed");
  }finally{BundleHostTest.remove(work);}
 }
}
