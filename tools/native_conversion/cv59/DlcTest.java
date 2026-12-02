package org.bravefrontier.cv29activity;
import java.io.*;import java.nio.file.*;import java.util.*;
public final class DlcTest{
 static int checks;
 static void yes(boolean b){checks++;if(!b)throw new AssertionError("check "+checks);}
 public static void main(String[] args)throws Exception{
  File root=new File(args[0]);OfflineResourcePolicy.installMst(root);OfflineResourcePolicy.installDlc(root);
  yes(OfflineResourcePolicy.mstCount()==147);yes(OfflineResourcePolicy.dlcCount()==103);
  String origin="https://bf-offline.invalid"; int i=0;
  for(String row:Files.readAllLines(root.toPath().resolve("system/cv59-sgtext.tsv"))){String[] r=row.split("\t");int id=150+i++;String leaf=r[0];
   for(String p:new String[]{"/sgtext/","/content/sgtext/"})for(String q:new String[]{"","?v=132"}){
    yes(OfflineResourcePolicy.classify("GET",origin,origin+p+leaf+q,true)==id);
    yes(OfflineResourcePolicy.classify("GET","http://bf-offline.invalid","http://bf-offline.invalid"+p+leaf+q,true)==id);
   }
   yes(MstCatalog.hash(OfflineResourcePolicy.readDlc(id)).equals(r[2]));
   for(String bad:new String[]{origin+"/sgtext/"+leaf+"?v=133",origin+"/sgtext/../sgtext/"+leaf,origin+"/sgtext/"+leaf+"#x","https://other.invalid/sgtext/"+leaf})yes(OfflineResourcePolicy.classify("GET",origin,bad,true)==-1);
   yes(OfflineResourcePolicy.classify("POST",origin,origin+"/sgtext/"+leaf,true)==-1);yes(OfflineResourcePolicy.classify("GET",origin,origin+"/sgtext/"+leaf,false)==-1);
  }
  i=0;for(String row:Files.readAllLines(root.toPath().resolve("system/cv55-mst.tsv"))){String[] r=row.split("\t");int id=3+i++;yes(OfflineResourcePolicy.classify("GET",origin,origin+"/mst/"+r[0]+"?v=132",true)==id);yes(MstCatalog.hash(OfflineResourcePolicy.readMst(id)).equals(r[2]));}
  yes(OfflineResourcePolicy.classify("GET",origin,origin+"/sgtext/sgtext_missing_1.zip",true)==-1);
  yes(OfflineResourcePolicy.classify("GET",origin,origin+"/content/home/home_new_btn_menu3.png?v=132",true)==0);
  System.out.println("PASS "+checks+" real-file route, integrity and rejection checks");
 }
}
