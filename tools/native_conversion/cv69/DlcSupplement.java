package org.bravefrontier.cv29activity;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;
import java.util.zip.*;

/** Independently pinned, atomic import into the fresh disposable game-data root. */
final class DlcSupplement {
 static final String SHA="c50151127b80f0477ad1c80ee8d8ec6909df7f6d22a9cf9542d6fe3a265ed7c0";
 static final String BASE_SHA="c79ddecc011032ae488fe1ba55946692bde8256dfd31a5d12e066f125589a06a";
 static final String CATALOG="6b628bdbf03cb7340bff137140945860e326bf1065ac81f7badfe035d74e8f94";
 static final long SIZE=5934556L, EXPANDED=6271121L;
 static final int FILES=927;
 static final String DIR="cv69-dlc";
 private static void check(boolean b,String message)throws IOException{if(!b)throw new IOException(message);}
 static boolean allowed(String name){return name.equals("catalog.tsv") || (ContentCatalog.leaf(name)&&(name.startsWith("content/_dlcbundle/")||name.startsWith("content/Randall/")));}
 static Path root(Path base){return base.resolve(DIR);}
 static boolean ready(File base){try{Path p=root(base.toPath()).resolve(".ready");return Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)&&Files.size(p)==64&&SHA.equals(new String(Files.readAllBytes(p),StandardCharsets.US_ASCII));}catch(IOException e){return false;}}
 static long copy(InputStream in,OutputStream out,long cap)throws IOException{
  byte[] b=new byte[65536];long total=0;for(int n;(n=in.read(b))!=-1;){if(n==0)continue;total+=n;check(total<=cap,"supplement size limit");out.write(b,0,n);}return total;
 }
 static String hash(File f)throws Exception{MessageDigest d=MessageDigest.getInstance("SHA-256");try(InputStream in=new FileInputStream(f)){byte[] b=new byte[65536];for(int n;(n=in.read(b))!=-1;)d.update(b,0,n);}StringBuilder s=new StringBuilder();for(byte v:d.digest())s.append(String.format(Locale.ROOT,"%02x",v&255));return s.toString();}
 private static void remove(Path root)throws IOException{if(!Files.exists(root,LinkOption.NOFOLLOW_LINKS))return;try(java.util.stream.Stream<Path> paths=Files.walk(root)){for(Path p:(Iterable<Path>)paths.sorted(Comparator.reverseOrder())::iterator)Files.deleteIfExists(p);}}
 static void stage(File base,File cache,InputStream in)throws Exception{
  Path b=base.toPath().toRealPath();Path marker=b.resolve(".cv27-ready");check(Files.isRegularFile(marker,LinkOption.NOFOLLOW_LINKS)&&Files.size(marker)==64&&BASE_SHA.equals(new String(Files.readAllBytes(marker),StandardCharsets.US_ASCII)),"import exact CV67 base ZIP first");Path target=root(b);check(!Files.exists(target,LinkOption.NOFOLLOW_LINKS),"supplement already staged");
  File zip=null;Path temp=null;
  try{
   zip=File.createTempFile("cv69-",".zip",cache);
   try(FileOutputStream out=new FileOutputStream(zip)){check(copy(in,out,SIZE)==SIZE,"supplement length");out.getFD().sync();}
   check(SHA.equals(hash(zip)),"supplement hash");
   temp=Files.createTempDirectory(b,"cv69-stage-");Set<String> seen=new HashSet<>();long total=0;
   try(ZipInputStream z=new ZipInputStream(new BufferedInputStream(new FileInputStream(zip)))){
    for(ZipEntry e;(e=z.getNextEntry())!=null;){String name=e.getName();check(!e.isDirectory()&&allowed(name)&&seen.add(name)&&seen.size()<=FILES+1,"unexpected supplement entry");Path p=temp.resolve(name);check(p.normalize().startsWith(temp),"supplement path");Files.createDirectories(p.getParent());Files.createFile(p);try(FileOutputStream out=new FileOutputStream(p.toFile())){total+=copy(z,out,Math.min(16L*1024*1024,EXPANDED-total));out.getFD().sync();}z.closeEntry();}
   }
   check(seen.size()==FILES+1&&total==EXPANDED,"supplement coverage");
   check(CATALOG.equals(hash(temp.resolve("catalog.tsv").toFile())),"supplement catalog hash");
   Files.write(temp.resolve(".ready"),SHA.getBytes(StandardCharsets.US_ASCII),StandardOpenOption.CREATE_NEW);
   Files.move(temp,target,StandardCopyOption.ATOMIC_MOVE);temp=null;
  }finally{if(zip!=null)zip.delete();if(temp!=null)remove(temp);}
 }
}
