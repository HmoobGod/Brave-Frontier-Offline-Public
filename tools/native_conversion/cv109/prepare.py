#!/usr/bin/env python3
"""CV109: clean idle retirement; exact CV108 chain, no save or game-content edits."""
import pathlib, subprocess, sys, shutil
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]: subprocess.run([sys.executable,str(here.parent/'cv108/prepare.py'),str(out)],check=True)
def edit(name,old,new):
 p=out/name;s=p.read_text();assert s.count(old)==1,(name,old,s.count(old));p.write_text(s.replace(old,new))
for n in ('AndroidManifest.xml','MainActivity.java','WorkerEntry.java','build.sh'):
 p=out/n;s=p.read_text();assert 'CV108' in s;s=s.replace('CV108','CV109').replace('108001','109001');p.write_text(s)
shutil.copyfile(here/'RetirementGate.java',out/'RetirementGate.java')
edit('LocalLeaseGate.java','private int active,waiting;','private int active,waiting; private boolean sealed;')
edit('LocalLeaseGate.java','  if(Thread.interrupted())throw new InterruptedException("Offline asset worker interrupted");\n  if(active<limit', '  if(sealed)throw new IllegalStateException("Offline asset manager retired");\n  if(Thread.interrupted())throw new InterruptedException("Offline asset worker interrupted");\n  if(active<limit')
edit('LocalLeaseGate.java',' synchronized int active(){return active;}',' public synchronized boolean sealIdle(){if(sealed||active!=0||waiting!=0)return false;sealed=true;return true;}\n synchronized int active(){return active;}')
edit('adapter/sg/gumi/util/Cv47LocalDownloadManager.java',' public void prove()throws IOException{',' public boolean sealIdle(){return gate.sealIdle();}\n public void prove()throws IOException{')
edit('RuntimeSupport.java','private static volatile boolean localDownloadsBound;','private static volatile boolean localDownloadsBound;\n    private static Object localDownloadManager;')
edit('RuntimeSupport.java','            field.set(null,local);','            field.set(null,local);\n            localDownloadManager=local;')
edit('RuntimeSupport.java','engine?"cv29-engine-adapter.dex":"cv29-adapter.dex"','engine?"cv109-engine-adapter.dex":"cv109-adapter.dex"')
edit('RuntimeSupport.java','    public static void finishLocalCreate(Activity a,android.os.Bundle state){','''    /** Only called after a genuine finishing Activity has paused, stopped and destroyed. */
    public static void retireEngine(){
        if(!engine||app==null||!android.app.Application.getProcessName().equals(app.getPackageName()+":engine")||!LocalWorker.ready())return;
        try{
            if(localDownloadManager==null||!Boolean.TRUE.equals(localDownloadManager.getClass().getMethod("sealIdle").invoke(localDownloadManager))){record("STOP retirement: active asset leases; no forced process exit");return;}
            if(!LocalWorker.requestStop()){record("STOP retirement: embedded quit unavailable; no forced process exit");return;}
            new Thread(()->{
                long until=android.os.SystemClock.elapsedRealtime()+30000;
                while(!LocalWorker.stopComplete()&&android.os.SystemClock.elapsedRealtime()<until){
                    try{Thread.sleep(100);}catch(InterruptedException e){Thread.currentThread().interrupt();return;}
                }
                if(!LocalWorker.stopComplete()){record("STOP retirement: server did not finish; no forced process exit");return;}
                main.post(()->{
                    boolean own=android.app.Application.getProcessName().equals(app.getPackageName()+":engine");
                    if(!RetirementGate.mayExit(own,LocalWorker.state()==4,LocalWorker.stopComplete()))return;
                    record("PASS retirement: original lifecycle, idle asset leases, and embedded server stopped; ending only engine process");
                    android.os.Process.killProcess(android.os.Process.myPid());
                });
            },"cv109-clean-retirement").start();
        }catch(Exception e){record("STOP retirement: "+PrivateInputs.error(e));}
    }
    public static void finishLocalCreate(Activity a,android.os.Bundle state){''')
edit('LocalWorker.java','    private static volatile boolean loaded;','''    private static native boolean nativeRequestStop();
    private static native boolean nativeStopComplete();
    private static volatile boolean retiring;
    static boolean requestStop(){if(!ready()||retiring)return false;retiring=nativeRequestStop();return retiring;}
    static boolean stopComplete(){return loaded&&retiring&&nativeStopComplete();}
    static boolean retiring(){return retiring;}
    private static volatile boolean loaded;''')
edit('worker.cpp','#include <thread>','#include <thread>\n#include <atomic>\n#include <dlfcn.h>')
edit('worker.cpp','static bool started=false;','static bool started=false;\nstatic std::atomic<bool> stopped_cleanly{false};\nstatic bool quit_requested=false;')
edit('worker.cpp','std::thread([path]{bf_run_v1(sl(path));}).detach();','std::thread([path]{int rc=bf_run_v1(sl(path));stopped_cleanly.store(rc==BF_ACCEPTED&&bf_state_v1()==4,std::memory_order_release);}).detach();')
edit('worker.cpp','extern "C" JNIEXPORT jbyteArray JNICALL Java_org_bravefrontier_cv29activity_LocalWorker_nativeDlsProbe','''/* CV109: the exact DSO is SHA-pinned by build.sh. Drogon 1.9.12 quit resets
 * plugins/DB clients and joins IO loops before run returns. No signal or stop
 * on timeout; reject mismatched symbol origins or singleton layout. */
extern "C" JNIEXPORT jboolean JNICALL Java_org_bravefrontier_cv29activity_LocalWorker_nativeRequestStop(JNIEnv*,jclass){
    std::lock_guard<std::mutex> guard(lock);
    if(!started||quit_requested||bf_state_v1()!=2)return JNI_FALSE;
    void* h=dlopen("libofflinemod.so",RTLD_NOW|RTLD_NOLOAD);if(!h)return JNI_FALSE;
    void* instance=dlsym(h,"_ZN6drogon16HttpAppFramework8instanceEv");
    void* object=dlsym(h,"_ZZN6drogon20HttpAppFrameworkImpl8instanceEvE8instance");
    void* quit=dlsym(h,"_ZN6drogon20HttpAppFrameworkImpl4quitEv");
    Dl_info a{},b{},c{};
    bool ok=instance&&object&&quit&&dladdr(instance,&a)&&dladdr(object,&b)&&dladdr(quit,&c)&&a.dli_fbase==b.dli_fbase&&a.dli_fbase==c.dli_fbase;
    try{
        if(ok)ok=reinterpret_cast<void*(*)()>(instance)()==object;
        if(ok){quit_requested=true;reinterpret_cast<void(*)(void*)>(quit)(object);}
    }catch(...){ok=false;}
    dlclose(h);return ok?JNI_TRUE:JNI_FALSE;
}
extern "C" JNIEXPORT jboolean JNICALL Java_org_bravefrontier_cv29activity_LocalWorker_nativeStopComplete(JNIEnv*,jclass){
    return stopped_cleanly.load(std::memory_order_acquire)&&bf_state_v1()==4?JNI_TRUE:JNI_FALSE;
}
extern "C" JNIEXPORT jbyteArray JNICALL Java_org_bravefrontier_cv29activity_LocalWorker_nativeDlsProbe''')
edit('build.sh','"$here/worker.cpp" -lbfbridge -o','"$here/worker.cpp" -lbfbridge -ldl -o')
edit('adapter/org/bravefrontier/cv29adapter/NativeRoute.java','public static native void retire();','public static native boolean retire();')
edit('route.c','JNIEXPORT void JNICALL Java_org_bravefrontier_cv29adapter_NativeRoute_retire(JNIEnv*e,jclass k){(void)e;(void)k;__atomic_store_n(&closing,1,__ATOMIC_RELEASE);if(__atomic_load_n(&deferred,__ATOMIC_ACQUIRE)||(__atomic_load_n(&admitted,__ATOMIC_ACQUIRE)&&__atomic_load_n(&published,__ATOMIC_ACQUIRE)!=2))stop("STOP route: isolated client retired with pending request; no late delivery");logline("PASS route: client retired");}', '''JNIEXPORT jboolean JNICALL Java_org_bravefrontier_cv29adapter_NativeRoute_retire(JNIEnv*e,jclass k){(void)e;(void)k;__atomic_store_n(&closing,1,__ATOMIC_RELEASE);if(__atomic_load_n(&deferred,__ATOMIC_ACQUIRE)||__atomic_load_n(&admitted,__ATOMIC_ACQUIRE)){logline("STOP retirement: pending original request; no new delivery or forced process exit");return JNI_FALSE;}logline("PASS route: idle client retired");return JNI_TRUE;}''')
edit('adapter/org/bravefrontier/cv29adapter/EngineActivity.java','public final class EngineActivity extends sg.gumi.bravefrontier.BraveFrontier {','public final class EngineActivity extends sg.gumi.bravefrontier.BraveFrontier {\n    private final org.bravefrontier.cv29activity.RetirementGate retirement=new org.bravefrontier.cv29activity.RetirementGate();')
edit('adapter/org/bravefrontier/cv29adapter/EngineActivity.java','RuntimeSupport.record("PASS: original onStop returned");}','RuntimeSupport.record("PASS: original onStop returned");retirement.stopped();}')
edit('adapter/org/bravefrontier/cv29adapter/EngineActivity.java','NativeRoute.retire();RuntimeSupport.localLifecycle("onDestroy");RuntimeSupport.record("PASS: original onDestroy returned");','boolean idle=NativeRoute.retire();RuntimeSupport.localLifecycle("onDestroy");RuntimeSupport.record("PASS: original onDestroy returned");if(retirement.request(isFinishing(),isChangingConfigurations(),idle))RuntimeSupport.retireEngine();')
edit('adapter/org/bravefrontier/cv29adapter/EngineActivity.java','RuntimeSupport.resumed(this);}','RuntimeSupport.resumed(this);retirement.resumed();}')
edit('adapter/org/bravefrontier/cv29adapter/EngineActivity.java','RuntimeSupport.paused();}','RuntimeSupport.paused();retirement.paused();}')
edit('WorkerEntry.java','if(entered){view.setText("Engine already used in this process. Fully close the app before reopening the same local account.");return;}','if(entered){if(LocalWorker.retiring()){android.widget.Toast.makeText(this,"Previous game is closing. Tap Play again after it closes.",android.widget.Toast.LENGTH_SHORT).show();finish();}else view.setText("Engine already used in this process. Fully close the app before reopening the same local account.");return;}')
edit('MainActivity.java','Fully close the engine before reopening.','Exit normally from the game before reopening. If closure is still in progress, tap Play again after it closes.')
