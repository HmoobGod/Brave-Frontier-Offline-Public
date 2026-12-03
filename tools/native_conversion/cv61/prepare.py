#!/usr/bin/env python3
"""CV61 worker lease backpressure; preserve CV60 private input and original native callbacks."""
import pathlib, shutil, subprocess, sys
here=pathlib.Path(__file__).resolve().parent;out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:subprocess.run([sys.executable,str(here.parent/'cv60/prepare.py'),str(out)],check=True)
def edit(name,old,new):
 p=out/name;s=p.read_text();assert s.count(old)==1,(name,old,s.count(old));p.write_text(s.replace(old,new))
shutil.copyfile(here/'LocalLeaseGate.java',out/'LocalLeaseGate.java')
edit('OfflineResources.java',' private static boolean reportedVersioned;',''' private static boolean reportedVersioned,reportedWait;
 public static void requireLeaseThread(){
  Thread t=Thread.currentThread();
  if(downloader==null||(t!=preflight&&t.getClass()!=downloader)||Looper.myLooper()==Looper.getMainLooper()||!LocalWorker.ready()){
   denied(3);throw new IllegalStateException("Offline asset worker unavailable");
  }
 }
 public static synchronized void leaseWaited(){if(!reportedWait){reportedWait=true;RuntimeSupport.record("PASS lease: original download worker acquired capacity after waiting; native callback not assumed");}}''')
a='adapter/sg/gumi/util/Cv47LocalDownloadManager.java'
edit(a,'import org.bravefrontier.cv29activity.OfflineResources;','import org.bravefrontier.cv29activity.OfflineResources;\nimport org.bravefrontier.cv29activity.LocalLeaseGate;')
edit(a,' public Cv47LocalDownloadManager(){super();}',' public Cv47LocalDownloadManager(){super();}\n private final LocalLeaseGate gate=new LocalLeaseGate(OfflineResourcePolicy.MAX_LEASES,16,30000);')
edit(a,''' @Override public synchronized DefaultHttpClient getConnection(){
  if(active.size()>=OfflineResourcePolicy.MAX_LEASES)throw new IllegalStateException("Offline asset concurrency limit");
  DefaultHttpClient client=new LocalClient();active.add(client);return client;
 }''',''' @Override public DefaultHttpClient getConnection(){
  OfflineResources.requireLeaseThread();
  final boolean waited;
  try{waited=gate.acquire();}catch(InterruptedException e){Thread.currentThread().interrupt();throw new IllegalStateException("Offline asset worker interrupted",e);}
  try{
   if(waited)OfflineResources.leaseWaited();
   DefaultHttpClient client=new LocalClient();
   synchronized(this){active.add(client);}
   return client;
  }catch(RuntimeException|Error e){gate.release();throw e;}
 }''')
edit(a,'  started.remove(c);if(active.remove(c))c.getConnectionManager().shutdown();','  started.remove(c);if(active.remove(c)){try{c.getConnectionManager().shutdown();}finally{gate.release();}}')
for n in ('AndroidManifest.xml','MainActivity.java','WorkerEntry.java','build.sh'):
 p=out/n;s=p.read_text().replace('org.bravefrontier.cv60content','org.bravefrontier.cv61lease').replace('60001','61001').replace('CV60.1','CV61.1').replace('CV60 — Original content delivery','CV61 — Native download backpressure').replace('START: CV60 original','START: CV61 original').replace('CV60 Independent DLC','CV61 Independent DLC').replace('BF_CV60_Original_Content_Test.apk','BF_CV61_Original_Lease_Test.apk').replace('Signed CV61.1 original DLC and LoginScene maintenance candidate; native tutorial skip and Home pending.','Signed CV61.1 bounded worker lease candidate; actual native downloads and Home pending.');p.write_text(s)
print('CV61: bounded worker lease backpressure; original CV60 data unchanged')
