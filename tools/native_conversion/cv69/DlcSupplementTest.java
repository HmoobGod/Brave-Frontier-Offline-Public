package org.bravefrontier.cv29activity;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
public final class DlcSupplementTest {
 static int checks;static void ck(boolean b){if(!b)throw new AssertionError("check "+checks);checks++;}
 static void remove(Path root)throws IOException{try(var p=Files.walk(root)){for(Path f:p.sorted(Comparator.reverseOrder()).toArray(Path[]::new))Files.delete(f);}}
 static void fixture()throws Exception{
  Path root=Files.createTempDirectory("cv69-fixture");try{
   Path base=Files.createDirectory(root.resolve("base")),cache=Files.createDirectory(root.resolve("cache"));Files.write(base.resolve(".cv27-ready"),DlcSupplement.BASE_SHA.getBytes(StandardCharsets.US_ASCII));
   ck(!DlcSupplement.ready(base.toFile()));ck(DlcSupplement.allowed("content/Randall/Randall2.jpg"));ck(DlcSupplement.allowed("content/_dlcbundle/layout_home2.csv"));
   for(String s:new String[]{"../catalog.tsv","content/Randall/../x","content/_dlcbundle/%61.png","content/home/x","archive/ai.json","content/Randall/x:y","content/_dlcbundle//x","/content/Randall/a"})ck(!DlcSupplement.allowed(s));
   try{DlcSupplement.stage(base.toFile(),cache.toFile(),new ByteArrayInputStream(new byte[]{1}));throw new AssertionError("accepted wrong zip");}catch(IOException expected){checks++;}
   ck(!Files.exists(DlcSupplement.root(base)));try(var p=Files.list(cache)){ck(p.count()==0);}
   Path f=base.resolve("game_content/content/_dlcbundle/a.csv");Files.createDirectories(f.getParent());Files.createDirectories(base.resolve("system"));byte[] data={1,2,3};Files.write(f,data);
   byte[] m=("content/_dlcbundle/a.csv\t3\t"+ContentCatalog.hash(data)+"\n").getBytes(StandardCharsets.US_ASCII);Files.write(base.resolve("system/cv60-content.tsv"),m);
   ContentCatalog c=ContentCatalog.load(base.toFile(),ContentCatalog.hash(m),1);String o=OfflineResourcePolicy.ORIGIN;
   ck(c.classify("GET",o,o+"/_dlcbundle/a.csv?v=132",true)==0);ck(c.classify("GET",o,o+"/content/_dlcbundle/a.csv",true)==0);ck(c.classify("GET",o,o+"/_dlcbundle/b.csv",true)<0);ck(c.classify("GET",o,o+"/_dlcbundle/a.csv?v=133",true)<0);
   ck(c.classify("POST",o,o+"/_dlcbundle/a.csv",true)<0);ck(c.classify("GET",o,o+"/_dlcbundle/a.csv",false)<0);ck(c.classify("GET",o,o+"/_dlcbundle/../_dlcbundle/a.csv",true)<0);ck(c.classify("GET",o,"https://other.invalid/_dlcbundle/a.csv",true)<0);
   try{c.withDlcSupplement();throw new AssertionError("admitted without expected base");}catch(IOException expected){checks++;}
  }finally{remove(root);}
 }
 static void actual(Path base,Path pack)throws Exception{
  Path cache=Files.createTempDirectory("cv69-cache");try{
   Files.write(base.resolve(".cv27-ready"),DlcSupplement.BASE_SHA.getBytes(StandardCharsets.US_ASCII));try(InputStream in=Files.newInputStream(pack)){DlcSupplement.stage(base.toFile(),cache.toFile(),in);}
   ck(DlcSupplement.ready(base.toFile()));
   try(InputStream in=Files.newInputStream(pack)){try{DlcSupplement.stage(base.toFile(),cache.toFile(),in);throw new AssertionError("duplicate stage");}catch(IOException expected){checks++;}}
   OfflineResourcePolicy.installMst(base.toFile());OfflineResourcePolicy.installDlc(base.toFile());OfflineResourcePolicy.installContent(base.toFile());ck(OfflineResourcePolicy.contentCount()==1245);
   String o=OfflineResourcePolicy.ORIGIN;int i=0;
   for(String line:Files.readAllLines(DlcSupplement.root(base).resolve("catalog.tsv"),StandardCharsets.US_ASCII)){
    String[] r=line.split("\t");int id=571+i++;byte[] b=OfflineResourcePolicy.readContent(id);ck(b.length==Integer.parseInt(r[1]));ck(ContentCatalog.hash(b).equals(r[2]));ck(Arrays.equals(b,Files.readAllBytes(DlcSupplement.root(base).resolve(r[0]))));
    for(String prefix:new String[]{"/"+r[0],r[0].substring(7)})for(String q:new String[]{"","?v=132"}){
      String path=prefix.startsWith("/")?prefix:"/"+prefix;ck(OfflineResourcePolicy.classify("GET",o,o+path+q,true)==id);ck(OfflineResourcePolicy.classify("POST",o,o+path+q,true)<0);ck(OfflineResourcePolicy.classify("GET",o,o+path+q,false)<0);
    }
   }ck(i==927);
   for(String p:new String[]{"/Randall/Randall2.jpg","/Randall/operating_room2.jpg","/Randall/randall_reception2.jpg","/_dlcbundle/BattleBraveBarstBar.png","/_dlcbundle/layout_home2.csv"})ck(OfflineResourcePolicy.classify("GET",o,o+p+"?v=132",true)>=571);
   int id=OfflineResourcePolicy.classify("GET",o,o+"/_dlcbundle/layout_home2.csv",true);byte[] layout=OfflineResourcePolicy.readContent(id);ck(ContentCatalog.hash(layout).equals("7bcaa5d269b163a800f5870646f4a22a480c3b1f2d5841b168f83bccf1adc15e"));String text=new String(layout,StandardCharsets.US_ASCII);for(int k=1;k<=5;k++)ck(text.contains(",unit"+k+","));
   Path file=DlcSupplement.root(base).resolve("content/_dlcbundle/layout_home2.csv");byte[] bad=layout.clone();bad[0]^=1;try{Files.write(file,bad);try{OfflineResourcePolicy.readContent(id);throw new AssertionError("corrupt layout read");}catch(IOException expected){checks++;}}finally{Files.write(file,layout);}
   ck(Arrays.equals(layout,OfflineResourcePolicy.readContent(id)));ck(OfflineResourcePolicy.classify("GET",o,o+"/_dlcbundle/layout_user_create.csv",true)==550);
   ck(OfflineResourcePolicy.classify("GET",o,o+"/_dlcbundle/layout_home2.csv?v=133",true)<0);ck(OfflineResourcePolicy.classify("GET",o,o+"/Randall/../Randall/Randall2.jpg",true)<0);
  }finally{remove(cache);}
 }
 public static void main(String[] args)throws Exception{fixture();if(args.length==2)actual(Path.of(args[0]),Path.of(args[1]));System.out.println(checks+" CV69 DLC supplement checks PASS");}
}
