#!/usr/bin/env python3
"""CV109: retire a drained original engine process after original destruction; preserve save/resource identity."""
import pathlib,subprocess,sys
here=pathlib.Path(__file__).resolve().parent;out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:subprocess.run([sys.executable,str(here.parent/'cv108/prepare.py'),str(out)],check=True)
def edit(n,a,b):
 p=out/n;s=p.read_text();assert s.count(a)==1,(n,a,s.count(a));p.write_text(s.replace(a,b))
# Close admission atomically only if no lease is active or queued. No cancellation.
edit('LocalLeaseGate.java','private int active,waiting;','private int active,waiting; private boolean retired;')
edit('LocalLeaseGate.java','if(Thread.interrupted())throw new InterruptedException("Offline asset worker interrupted");\n  if(active<limit','if(Thread.interrupted())throw new InterruptedException("Offline asset worker interrupted");\n  if(retired)throw new IllegalStateException("Offline asset leases retired");\n  if(active<limit')
edit('LocalLeaseGate.java',' synchronized int active(){return active;}',' public synchronized boolean retireIfIdle(){if(active!=0||waiting!=0)return false;retired=true;return true;}\n synchronized int active(){return active;}')
edit('adapter/sg/gumi/util/Cv47LocalDownloadManager.java',' public void prove()throws IOException{',' public boolean retireIfIdle(){return gate.retireIfIdle();}\n public void prove()throws IOException{')
edit('RuntimeSupport.java','private static volatile boolean localDownloadsBound;','private static volatile boolean localDownloadsBound;\n    private static Object localDownloadManager;')
edit('RuntimeSupport.java','field.set(null,local);','field.set(null,local);\n            localDownloadManager=local;')
# Use a content-addressed read-only adapter generation, not the stale CV108 cache path.
edit('RuntimeSupport.java','File shim=PrivatePath.child(app.getCodeCacheDir(),engine?"cv29-engine-adapter.dex":"cv29-adapter.dex").toFile();','File shim;')
edit('RuntimeSupport.java','byte[] payload=bytes.toByteArray();\n            if(shim.exists())','byte[] payload=bytes.toByteArray();\n            shim=PrivatePath.child(app.getCodeCacheDir(),(engine?"engine-adapter-":"adapter-")+PrivateInputs.sha(payload)+".dex").toFile();\n            if(shim.exists())')
# Do not reset static guards or start a second engine. Original route retire and
# lifecycle return are prerequisites; original download leases must be idle.
edit('RuntimeSupport.java','    public static void failed(String phase,Throwable t)', '''    public static void retireDestroyedEngine(Activity owner){
        if(!engine||!constructed||!localDownloadsBound||localDownloadManager==null||owner.isChangingConfigurations()||
           Looper.myLooper()!=Looper.getMainLooper()||!android.app.Application.getProcessName().equals(owner.getPackageName()+":engine"))return;
        main.post(()->{
            // Wait until Android completes the destruction callback itself.
            if(!owner.isDestroyed())return;
            try{
                if(!Boolean.TRUE.equals(localDownloadManager.getClass().getMethod("retireIfIdle").invoke(localDownloadManager))){
                    record("OBS lifecycle: engine retirement deferred; original asset leases active or queued");return;
                }
                record("PASS lifecycle: original destruction returned, route retired, asset leases idle; retiring isolated engine process");
            }catch(Exception e){return;}
            android.os.Process.killProcess(android.os.Process.myPid());
        });
    }
    public static void failed(String phase,Throwable t)''')
edit('adapter/org/bravefrontier/cv29adapter/EngineActivity.java','RuntimeSupport.record("PASS: original onDestroy returned");}','RuntimeSupport.record("PASS: original onDestroy returned");RuntimeSupport.retireDestroyedEngine(this);}')
# Retain guard on abnormal or incomplete destruction.
edit('WorkerEntry.java','Engine already used in this process. Fully close the app before reopening the same local account.','Engine already used in this process; clean retirement was not confirmed. Force stop in App info, then reopen. Do not clear data.')
for n in ('AndroidManifest.xml','WorkerEntry.java','MainActivity.java','build.sh'):
 p=out/n;s=p.read_text().replace('108001','109001').replace('CV108','CV109');p.write_text(s)
edit('MainActivity.java','Fully close the engine before reopening.','A clean original engine exit retires its isolated process. If retirement is uncertain, force stop without clearing data.')
print('CV109: isolated process retirement only after original destruction and idle assets; hash-keyed adapter cache')
