package org.bravefrontier.cv29activity;
import android.content.Context;import android.content.res.AssetManager;import java.io.*;import java.nio.file.*;import java.util.*;
/** Host context/asset fixtures only; actual LocalData, DlcSupplement and catalog classes. */
public class EmbeddedStageTest {
 static int checks;static void ck(boolean x){if(!x)throw new AssertionError("check "+checks);checks++;}
 interface A{void run()throws Exception;}static void reject(A a)throws Exception{try{a.run();throw new AssertionError("expected reject");}catch(IOException e){checks++;}}
 public static void main(String[] a)throws Exception{
  Path t=Files.createTempDirectory("cv71-stage-");try{
   AssetManager am=new AssetManager();am.files.put(BundledData.BASE,Path.of(a[0]));Context c=new Context(Files.createDirectory(t.resolve("files")).toFile(),Files.createDirectory(t.resolve("cache")).toFile(),am);
   c.offline=false;reject(()->BundledData.prepare(c));ck(am.opens==0);c.offline=true;
   reject(()->BundledData.prepare(c));ck(LocalData.baseReady(c)&&!LocalData.ready(c));ck(am.opens==2);
   Path root=LocalData.root(c).toPath();String before=PrivateInputs.sha(root.resolve("system/features.json").toFile());
   Path bad=t.resolve("bad.zip");Files.write(bad,new byte[]{1,2,3});am.files.put(BundledData.DLC,bad);reject(()->BundledData.prepare(c));ck(!LocalData.ready(c));ck(before.equals(PrivateInputs.sha(root.resolve("system/features.json").toFile())));
   am.files.put(BundledData.DLC,Path.of(a[1]));BundledData.prepare(c);ck(LocalData.ready(c));LocalData.requireFresh(c);checks++;int count=am.opens;BundledData.prepare(c);ck(am.opens==count);
   OfflineResourcePolicy.installMst(root.toFile());OfflineResourcePolicy.installDlc(root.toFile());OfflineResourcePolicy.installContent(root.toFile());ck(OfflineResourcePolicy.contentCount()==4873);
   Path marker=root.resolve(".cv27-ready");Files.writeString(marker,"bad");reject(()->BundledData.prepare(c));ck(am.opens==count);Files.writeString(marker,LocalData.SHA);
   Path save=root.resolve("save/test-save");Files.writeString(save,"preserve");Files.createFile(WorkerEntry.receipt(c).toPath());reject(()->BundledData.prepare(c));ck(Files.readString(save).equals("preserve"));ck(am.opens==count);
   System.out.println(checks+" CV71 embedded staging checks PASS; actual base+DLC and catalog, host Android context fixture");
  }finally{BundleHostTest.remove(t);}
 }
}
