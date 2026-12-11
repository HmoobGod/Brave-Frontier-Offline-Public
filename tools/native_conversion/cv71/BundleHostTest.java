package org.bravefrontier.cv29activity;
import java.io.*;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;
import java.util.zip.*;
public final class BundleHostTest {
 static int checks;
 static void ck(boolean x){if(!x)throw new AssertionError("check "+checks);checks++;}
 interface Action{void run()throws Exception;}
 static void reject(Action a)throws Exception{try{a.run();throw new AssertionError("expected rejection");}catch(IOException expected){checks++;}}
 static String hash(InputStream in)throws Exception{try(InputStream stream=in){MessageDigest d=MessageDigest.getInstance("SHA-256");byte[] b=new byte[65536];for(int n;(n=stream.read(b))!=-1;)d.update(b,0,n);return HexFormat.of().formatHex(d.digest());}}
 static void profile(OriginalProfile p,Path path)throws Exception{
   ck(OriginalProfile.exact(Files.size(path),hash(Files.newInputStream(path)))==p);
   Set<String> names=new HashSet<>();try(ZipFile z=new ZipFile(path.toFile())){
     for(Enumeration<? extends ZipEntry> es=z.entries();es.hasMoreElements();)ck(names.add(es.nextElement().getName()));
     p.verifyLibraryNames(names);checks++;
     for(int i=0;i<p.libs.length;i++){ZipEntry e=z.getEntry("lib/arm64-v8a/"+p.libs[i]);ck(e!=null&&e.getSize()==p.sizes[i]);try(InputStream in=z.getInputStream(e)){ck(p.pins[i].equals(hash(in)));}}
     Set<String> extra=new HashSet<>(names);extra.add("lib/arm64-v8a/unexpected.so");reject(()->p.verifyLibraryNames(extra));
     Set<String> missing=new HashSet<>(names);missing.remove("lib/arm64-v8a/libgame.so");reject(()->p.verifyLibraryNames(missing));
   }
 }
 static void remove(Path p)throws IOException{try(var paths=Files.walk(p)){for(Path f:paths.sorted(Comparator.reverseOrder()).toArray(Path[]::new))Files.deleteIfExists(f);}}
 public static void main(String[] a)throws Exception{
   ck(OriginalProfile.exact(OriginalProfile.V25.size,OriginalProfile.V25.sha)==OriginalProfile.V25);
   ck(OriginalProfile.exact(OriginalProfile.V26.size,OriginalProfile.V26.sha)==OriginalProfile.V26);
   reject(()->OriginalProfile.exact(OriginalProfile.V26.size,OriginalProfile.V25.sha));reject(()->OriginalProfile.exact(0,""));
   if(a.length==2){profile(OriginalProfile.V25,Path.of(a[0]));profile(OriginalProfile.V26,Path.of(a[1]));}
   System.out.println(checks+" CV71 original profile checks PASS");
 }
}
