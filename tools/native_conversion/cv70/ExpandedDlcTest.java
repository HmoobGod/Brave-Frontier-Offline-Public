package org.bravefrontier.cv29activity;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
public final class ExpandedDlcTest {
 static int checks; static void ck(boolean b){if(!b)throw new AssertionError("check "+checks);checks++;}
 static void remove(Path p)throws IOException{try(var s=Files.walk(p)){for(Path f:s.sorted(Comparator.reverseOrder()).toArray(Path[]::new))Files.delete(f);}}
 static void fixture()throws Exception{
  Path p=Files.createTempDirectory("cv70-fixture");try{
   Path base=Files.createDirectory(p.resolve("base")),cache=Files.createDirectory(p.resolve("cache"));Files.writeString(base.resolve(".cv27-ready"),DlcSupplement.BASE_SHA);
   ck(!DlcSupplement.ready(base.toFile()));ck(DlcSupplement.allowed("content/common/test.png"));ck(DlcSupplement.allowed("content/guild/test.png"));
   for(String s:new String[]{"../catalog.tsv","content/common/../x","content/common/%61.png","archive/ai.json","content/common/x:y","content/common//x","/content/common/a","content/sgtext/x.zip"})ck(!DlcSupplement.allowed(s));
   try{DlcSupplement.stage(base.toFile(),cache.toFile(),new ByteArrayInputStream(new byte[]{1}));throw new AssertionError("wrong archive");}catch(IOException expected){checks++;}
   ck(!Files.exists(DlcSupplement.root(base)));try(var files=Files.list(cache)){ck(files.count()==0);}
   Path f=base.resolve("game_content/content/common/a.png");Files.createDirectories(f.getParent());Files.createDirectories(base.resolve("system"));byte[] data={1,2,3};Files.write(f,data);
   byte[] m=("content/common/a.png\t3\t"+ContentCatalog.hash(data)+"\n").getBytes(StandardCharsets.US_ASCII);Files.write(base.resolve("system/cv60-content.tsv"),m);
   ContentCatalog c=ContentCatalog.load(base.toFile(),ContentCatalog.hash(m),1);String o=OfflineResourcePolicy.ORIGIN;
   ck(c.classify("GET",o,o+"/content/common/a.png?v=132",true)==0);ck(c.classify("GET",o,o+"/common/a.png",true)<0);ck(c.classify("GET",o,o+"/content/common/b.png",true)<0);
   ck(c.classify("GET",o,o+"/content/common/a.png?v=133",true)<0);ck(c.classify("POST",o,o+"/content/common/a.png",true)<0);ck(c.classify("GET",o,o+"/content/common/a.png",false)<0);
   ck(c.classify("GET",o,"https://other.invalid/content/common/a.png",true)<0);
  }finally{remove(p);}
 }
 static void actual(Path base,Path pack,Path priorCatalog)throws Exception{
  Path cache=Files.createTempDirectory("cv70-cache");try{
   Files.writeString(base.resolve(".cv27-ready"),DlcSupplement.BASE_SHA);try(InputStream in=Files.newInputStream(pack)){DlcSupplement.stage(base.toFile(),cache.toFile(),in);}
   ck(DlcSupplement.ready(base.toFile()));
   try(InputStream in=Files.newInputStream(pack)){try{DlcSupplement.stage(base.toFile(),cache.toFile(),in);throw new AssertionError("duplicate stage");}catch(IOException expected){checks++;}}
   OfflineResourcePolicy.installMst(base.toFile());OfflineResourcePolicy.installDlc(base.toFile());OfflineResourcePolicy.installContent(base.toFile());ck(OfflineResourcePolicy.contentCount()==4873);
   String o=OfflineResourcePolicy.ORIGIN;int i=0;List<String> rows=Files.readAllLines(DlcSupplement.root(base).resolve("catalog.tsv"),StandardCharsets.US_ASCII);
   ck(rows.subList(0,927).equals(Files.readAllLines(priorCatalog,StandardCharsets.US_ASCII)));
   for(String line:rows){String[] r=line.split("\t");int id=571+i++;byte[] b=OfflineResourcePolicy.readContent(id);ck(b.length==Integer.parseInt(r[1]));ck(ContentCatalog.hash(b).equals(r[2]));
    String p="/"+r[0];ck(OfflineResourcePolicy.classify("GET",o,o+p,true)==id);ck(OfflineResourcePolicy.classify("GET",o,o+p+"?v=132",true)==id);
    ck(OfflineResourcePolicy.classify("GET",o,o+p+"?v=133",true)<0);ck(OfflineResourcePolicy.classify("POST",o,o+p,true)<0);ck(OfflineResourcePolicy.classify("GET",o,o+p,false)<0);
    if(r[0].startsWith("content/_dlcbundle/")||r[0].startsWith("content/Randall/"))ck(OfflineResourcePolicy.classify("GET",o,o+r[0].substring(7),true)==id);
    else ck(OfflineResourcePolicy.classify("GET",o,o+r[0].substring(7),true)<0);
   }ck(i==4555);ck(OfflineResourcePolicy.classify("GET",o,o+"/_dlcbundle/layout_user_create.csv",true)==550);
   int id=OfflineResourcePolicy.classify("GET",o,o+"/content/area/area_plate_0001.png",true);ck(id>=1498);
   Path file=DlcSupplement.root(base).resolve("content/area/area_plate_0001.png");byte[] orig=OfflineResourcePolicy.readContent(id);byte[] bad=orig.clone();bad[0]^=1;
   try{Files.write(file,bad);try{OfflineResourcePolicy.readContent(id);throw new AssertionError("corrupt file");}catch(IOException expected){checks++;}}finally{Files.write(file,orig);}
   ck(Arrays.equals(orig,OfflineResourcePolicy.readContent(id)));
  }finally{remove(cache);}
 }
 public static void main(String[] a)throws Exception{fixture();if(a.length==3)actual(Path.of(a[0]),Path.of(a[1]),Path.of(a[2]));System.out.println(checks+" CV70 expanded DLC checks PASS");}
}
