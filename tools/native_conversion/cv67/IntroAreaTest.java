package org.bravefrontier.cv29activity;
import java.io.*;import java.nio.file.*;import java.nio.charset.StandardCharsets;import java.util.*;
public final class IntroAreaTest {
 static int checks;static void ck(boolean x){if(!x)throw new AssertionError("check "+checks);checks++;}
 public static void main(String[] args)throws Exception {
   // Public CI has no private game data. Actual pack is tested privately.
   if(args.length==0){Path root=Files.createTempDirectory("cv67-fixture");try{
      Files.createDirectories(root.resolve("system"));Files.createDirectories(root.resolve("game_content/content/area"));byte[] b={1,2,3};Files.write(root.resolve("game_content/content/area/x.jpg"),b);
      byte[] t=("content/area/x.jpg\t3\t"+ContentCatalog.hash(b)+"\n").getBytes(StandardCharsets.US_ASCII);Files.write(root.resolve("system/cv60-content.tsv"),t);ContentCatalog c=ContentCatalog.load(root.toFile(),ContentCatalog.hash(t),1);
      try{c.withIntroAreas();throw new AssertionError("incorrect base count");}catch(IOException expected){checks++;}
      ck(c.classify("GET",OfflineResourcePolicy.ORIGIN,OfflineResourcePolicy.ORIGIN+"/content/area/x.jpg?v=132",true)==0);ck(c.classify("GET",OfflineResourcePolicy.ORIGIN,OfflineResourcePolicy.ORIGIN+"/content/area/x.jpg?v=133",true)<0);
   }finally{try(var paths=Files.walk(root)){for(Path p:paths.sorted(Comparator.reverseOrder()).toArray(Path[]::new))Files.delete(p);}}}
   else{Path root=Path.of(args[0]);OfflineResourcePolicy.installMst(root.toFile());OfflineResourcePolicy.installDlc(root.toFile());OfflineResourcePolicy.installContent(root.toFile());ck(OfflineResourcePolicy.mstCount()==147);ck(OfflineResourcePolicy.dlcCount()==103);ck(OfflineResourcePolicy.contentCount()==318);int i=0;
    for(String line:Files.readAllLines(root.resolve("system/cv67-area.tsv"),StandardCharsets.US_ASCII)){String[] r=line.split("\t");int id=551+i++;byte[] b=OfflineResourcePolicy.readContent(id);ck(b.length==Integer.parseInt(r[1]));ck(ContentCatalog.hash(b).equals(r[2]));ck(Arrays.equals(b,Files.readAllBytes(root.resolve("game_content").resolve(r[0]))));
     for(String scheme:new String[]{"http","https"})for(String port:new String[]{"",scheme.equals("http")?":80":":443"})for(String q:new String[]{"","?v=132"}){String o=scheme+"://bf-offline.invalid"+port,u=o+"/"+r[0]+q;ck(OfflineResourcePolicy.classify("GET",o,u,true)==id);ck(OfflineResourcePolicy.classify("POST",o,u,true)<0);ck(OfflineResourcePolicy.classify("GET",o,u,false)<0);}
     String o=OfflineResourcePolicy.ORIGIN,u=o+"/"+r[0];ck(OfflineResourcePolicy.classify("GET",o,u+"?v=133",true)<0);ck(OfflineResourcePolicy.classify("GET",o,u.replace("/area/","/area/../area/"),true)<0);ck(OfflineResourcePolicy.classify("GET",o,u.replace("bf-offline.invalid","other.invalid"),true)<0);
    }ck(i==20);ck(ContentCatalog.hash(OfflineResourcePolicy.readContent(551)).equals("6bbeb80e2e1928f5736cbfdf8d3039441050a91ef80547f6b21e1abe1139c925"));
    ck(OfflineResourcePolicy.classify("GET",OfflineResourcePolicy.ORIGIN,OfflineResourcePolicy.ORIGIN+"/_dlcbundle/layout_user_create.csv",true)==550);
   }System.out.println(checks+" CV67 intro area checks PASS");
 }
}
