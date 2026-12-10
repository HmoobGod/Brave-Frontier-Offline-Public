package org.bravefrontier.cv29activity;
import java.io.*;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
public final class LoaderCapacityTest {
 static int checks;
 static void ck(boolean b){if(!b)throw new AssertionError("check "+checks);checks++;}
 public static void main(String[] args)throws Exception{
  ck(OfflineResourcePolicy.MAX_LEASES==8);
  LocalLeaseGate gate=new LocalLeaseGate(8,16,10000);
  ExecutorService threads=Executors.newFixedThreadPool(12);
  try{
   CountDownLatch admitted=new CountDownLatch(8),release=new CountDownLatch(1);
   AtomicInteger peak=new AtomicInteger(),complete=new AtomicInteger();
   List<Future<?>> fs=new ArrayList<>();
   for(int i=0;i<147;i++)fs.add(threads.submit(()->{gate.acquire();try{
    peak.accumulateAndGet(gate.active(),Math::max);admitted.countDown();if(!release.await(10,TimeUnit.SECONDS))throw new AssertionError("release timeout");complete.incrementAndGet();
   }finally{gate.release();}return null;}));
   ck(admitted.await(10,TimeUnit.SECONDS));ck(gate.active()==8);release.countDown();
   for(Future<?> f:fs)f.get(10,TimeUnit.SECONDS);
   ck(peak.get()==8);ck(complete.get()==147);ck(gate.active()==0&&gate.waiting()==0);
  }finally{threads.shutdownNow();}
  Path root=Files.createTempDirectory("cv66-loader");
  try{
   Files.createDirectories(root.resolve("system"));Files.createDirectories(root.resolve("game_content/mst"));
   byte[] b={1,2,3};String leaf="Ver1002_B57MJYoF.dat";
   Files.write(root.resolve("game_content/mst").resolve(leaf),b);
   byte[] cat=(leaf+"\t3\t"+MstCatalog.hash(b)+"\n").getBytes(StandardCharsets.US_ASCII);
   Files.write(root.resolve("system/cv55-mst.tsv"),cat);MstCatalog m=MstCatalog.load(root.toFile(),MstCatalog.hash(cat),1);
   Path w=Files.createDirectory(root.resolve("writable")),p=w.resolve(leaf);ck(m.countNativeVerifiedFiles(w.toFile())==0);
   Files.write(p,new byte[]{1});ck(m.countNativeVerifiedFiles(w.toFile())==0);Files.write(p,new byte[]{3,2,1});ck(m.countNativeSizedFiles(w.toFile())==1);ck(m.countNativeVerifiedFiles(w.toFile())==0);
   Files.write(p,b);ck(m.countNativeVerifiedFiles(w.toFile())==1);ck(Arrays.equals(Files.readAllBytes(p),b));Files.delete(p);Files.createSymbolicLink(p,root.resolve("game_content/mst").resolve(leaf));ck(m.countNativeVerifiedFiles(w.toFile())==0);
  }finally{try(var paths=Files.walk(root)){for(Path p:paths.sorted(Comparator.reverseOrder()).toArray(Path[]::new))Files.delete(p);}}
  System.out.println(checks+" CV66 eight-worker 147-job lease and read-only hash fixture checks PASS");
 }
}
