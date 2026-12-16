package org.bravefrontier.cv29activity;
import java.io.*;import java.nio.file.*;import java.security.*;import java.util.*;import java.util.zip.*;
public final class ResourceStoreTest {
 static int checks;static void check(boolean b){if(!b)throw new AssertionError("check "+checks);checks++;}
 static String hash(byte[] b)throws Exception{StringBuilder s=new StringBuilder();for(byte x:MessageDigest.getInstance("SHA-256").digest(b))s.append(String.format("%02x",x&255));return s.toString();}
 static byte[] archive(Map<String,byte[]> m)throws Exception{ByteArrayOutputStream o=new ByteArrayOutputStream();try(ZipOutputStream z=new ZipOutputStream(o)){for(Map.Entry<String,byte[]> e:m.entrySet()){z.putNextEntry(new ZipEntry(e.getKey()));z.write(e.getValue());z.closeEntry();}}return o.toByteArray();}
 static void fail(Path p,PersistentResources.Inventory i,byte[] z,String sha)throws Exception{try{PersistentResources.install(p,i,new ByteArrayInputStream(z),z.length,sha,(a,b)->{});throw new AssertionError("accepted bad archive");}catch(IOException expected){checks++;}check(!PersistentResources.ready(p,i));check(!Files.exists(p.resolve(PersistentResources.DIR+".staging")));}
 public static void main(String[] args)throws Exception{
  byte[] a={1,2,3},b={4,5,6,7};String x="assets/offline-packs/base.zip",y="assets/offline-bulk/bulk-index.bin";
  Map<String,byte[]> m=new LinkedHashMap<>();m.put("classes.dex",new byte[]{0});m.put(x,a);m.put(y,b);byte[] z=archive(m);
  PersistentResources.Inventory i=new PersistentResources.Inventory(new PersistentResources.Pin[]{new PersistentResources.Pin(x,a.length,hash(a)),new PersistentResources.Pin(y,b.length,hash(b))},hash(new byte[]{9}));
  Path p=Files.createTempDirectory("cv106");Path save=p.resolve("save");Files.write(save,new byte[]{42});
  fail(p,i,z,hash(new byte[]{0}));m.remove(y);byte[] missing=archive(m);fail(p,i,missing,hash(missing));m.put(y,new byte[]{4,5,6,0});byte[] corrupt=archive(m);fail(p,i,corrupt,hash(corrupt));
  Path stage=p.resolve(PersistentResources.DIR+".staging");Files.createDirectory(stage);Files.write(stage.resolve("partial"),a);
  final int[] last={0};PersistentResources.install(p,i,new ByteArrayInputStream(z),z.length,hash(z),(n,t)->{check(t==2);check(n==++last[0]);});
  check(last[0]==2);check(PersistentResources.ready(p,i));check(Arrays.equals(a,Files.readAllBytes(PersistentResources.file(p,i,"offline-packs/base.zip"))));check(Arrays.equals(b,Files.readAllBytes(PersistentResources.file(p,i,"offline-bulk/bulk-index.bin"))));check(Files.readAllBytes(save)[0]==42);
  PersistentResources.install(p,i,new ByteArrayInputStream(new byte[0]),0,"",(n,t)->{throw new AssertionError();});check(PersistentResources.ready(p,i));
  try{PersistentResources.file(p,i,"../save");throw new AssertionError();}catch(IOException expected){checks++;}
  check(ResourcePins.inventory().pins.size()==116);check(ResourcePins.inventory().total==2752916097L);
  System.out.println("CV106 persistent import: "+checks+" checks PASS");
 }
}
