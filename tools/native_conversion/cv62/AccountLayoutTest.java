package org.bravefrontier.cv29activity;
import java.io.*;import java.nio.file.*;import java.util.*;
public final class AccountLayoutTest {
 static int checks;
 static void fixture()throws Exception{
  Path root=Files.createTempDirectory("cv62-fixture");try{
   Path f=root.resolve("game_content/content/_dlcbundle/layout_user_create.csv");Files.createDirectories(f.getParent());Files.createDirectories(root.resolve("system"));byte[] b={1,2,3};Files.write(f,b);
   byte[] m=("content/_dlcbundle/layout_user_create.csv\t3\t"+ContentCatalog.hash(b)+"\n").getBytes(java.nio.charset.StandardCharsets.US_ASCII);Files.write(root.resolve("system/cv60-content.tsv"),m);
   ContentCatalog c=ContentCatalog.load(root.toFile(),ContentCatalog.hash(m),1);
   String h="https://bf-offline.invalid";check(c.classify("GET",h,h+"/_dlcbundle/layout_user_create.csv",true)==0);check(c.classify("GET",h,h+"/content/_dlcbundle/layout_user_create.csv?v=132",true)==0);
   check(c.classify("GET",h,h+"/_dlcbundle/pre_tutorial_filelist.csv",true)==-1);check(c.classify("GET",h,h+"/_dlcbundle/layout_user_create.csv?v=133",true)==-1);check(c.classify("GET",h,h+"/_dlcbundle/layout_user_create.csv",false)==-1);check(c.classify("GET",h,"https://other.invalid/_dlcbundle/layout_user_create.csv",true)==-1);
   check(Arrays.equals(b,c.read(0)));try{c.withAccountLayout();throw new AssertionError("invalid base count accepted");}catch(IOException expected){checks++;}
   System.out.println("PASS "+checks+" synthetic account route checks");
  }finally{try(java.util.stream.Stream<Path> stream=Files.walk(root)){for(Path p:(Iterable<Path>)stream.sorted(Comparator.reverseOrder())::iterator)Files.delete(p);}}
 }
 static void check(boolean v){if(!v)throw new AssertionError("check "+checks);checks++;}
 public static void main(String[] args)throws Exception{
  if(args.length==0){fixture();return;}
  Path root=Paths.get(args[0]);OfflineResourcePolicy.installMst(root.toFile());OfflineResourcePolicy.installDlc(root.toFile());OfflineResourcePolicy.installContent(root.toFile());
  check(OfflineResourcePolicy.contentCount()==298);
  byte[] b=OfflineResourcePolicy.readContent(550);check(b.length==164);check(ContentCatalog.hash(b).equals("ea6450552bec2f77c1f3b5f03365bc0346ded25cd7a933c564fe712fcc95f633"));
  for(String scheme:new String[]{"http","https"})for(String port:new String[]{"",scheme.equals("http")?":80":":443"})for(String prefix:new String[]{"/_dlcbundle/","/content/_dlcbundle/"})for(String q:new String[]{"","?v=132"}){
   String h=scheme+"://bf-offline.invalid"+port,u=h+prefix+"layout_user_create.csv"+q;check(OfflineResourcePolicy.classify("GET",h,u,true)==550);check(OfflineResourcePolicy.classify("POST",h,u,true)==-1);check(OfflineResourcePolicy.classify("GET",h,u,false)==-1);
  }
  String h=OfflineResourcePolicy.ORIGIN;
  for(String p:new String[]{"/_dlcbundle/pre_tutorial_filelist.csv","/content/_dlcbundle/pre_tutorial_filelist.csv","/_dlcbundle/layout_user_create.csv?v=133","/_dlcbundle/layout_user_create.csv?x=1","/_dlcbundle/layout_user_create.csv#x","/_dlcbundle/../_dlcbundle/layout_user_create.csv","/_dlcbundle/%6cayout_user_create.csv","/_dlcbundle/layout_USER_create.csv","/layout_user_create.csv","/_dlcbundle/layout_title.csv"})check(OfflineResourcePolicy.classify("GET",h,h+p,true)==-1);
  check(OfflineResourcePolicy.classify("GET",h,"https://other.invalid/_dlcbundle/layout_user_create.csv",true)==-1);
  check(OfflineResourcePolicy.classify("GET",h,"https://u@bf-offline.invalid/_dlcbundle/layout_user_create.csv",true)==-1);
  check(OfflineResourcePolicy.classify("GET",h,"https://bf-offline.invalid:444/_dlcbundle/layout_user_create.csv",true)==-1);
  // Test tamper after successful catalog admission and restore the disposable file.
  Path file=root.resolve("game_content/content/_dlcbundle/layout_user_create.csv");byte[] bad=b.clone();bad[0]^=1;
  try{Files.write(file,bad);try{OfflineResourcePolicy.readContent(550);throw new AssertionError("tamper accepted");}catch(IOException expected){checks++;}
   try{ContentCatalog.load(root.toFile(),"37d0877267e4c74ae6a44d05bd13bbd800594bffb6dc3cb734eb330e8469c1c8",297).withAccountLayout();throw new AssertionError("tampered admission");}catch(IOException expected){checks++;}
  }finally{Files.write(file,b);}
  check(Arrays.equals(b,OfflineResourcePolicy.readContent(550)));
  System.out.println("PASS "+checks+" exact account layout checks; no native runtime claim");
 }
}
