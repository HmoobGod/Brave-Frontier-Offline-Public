package org.bravefrontier.cv29activity;
import java.io.IOException;
import android.os.Looper;
/** Child-loader adapter uses this parent-loader bridge. Never runs on UI/GL thread. */
public final class OfflineResources {
 private static volatile Class<?> downloader;
 private static volatile Thread preflight;
 private static final boolean[] reported=new boolean[3];
 private OfflineResources(){}
 static void enable(Class<?> type){downloader=type;preflight=Thread.currentThread();}
 static void endPreflight(){preflight=null;}
 public static synchronized byte[] read(int id)throws IOException{
  Thread t=Thread.currentThread();boolean probe=t==preflight;
  if(downloader==null||(!probe&&t.getClass()!=downloader)||Looper.myLooper()==Looper.getMainLooper()||id<0||id>2||!LocalWorker.ready())throw new IOException("Offline resource worker unavailable");
  byte[] b=OfflineResourcePolicy.require(id,LocalWorker.nativeResource(id));
  if(!probe&&!reported[id]){reported[id]=true;RuntimeSupport.record("PASS asset: original downloader received verified local bytes; original native callback not assumed");}
  return b;
 }
}
