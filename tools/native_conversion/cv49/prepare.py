#!/usr/bin/env python3
"""CV49 local resource scheduling compatibility, preserving original native code."""
import pathlib, shutil, subprocess, sys
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:
    subprocess.run([sys.executable,str(here.parent/'cv48/prepare.py'),str(out)],check=True)
def edit(file,old,new):
    p=out/file;s=p.read_text();assert s.count(old)==1,(file,old);p.write_text(s.replace(old,new))
for name in ('capacity.c','capacity.h'):shutil.copyfile(here/name,out/name)
edit('OfflineResourcePolicy.java',' public static final String ORIGIN=', ' public static final int MAX_LEASES=4;\n public static final String ORIGIN=')
edit('adapter/sg/gumi/util/Cv47LocalDownloadManager.java','if(active.size()>=4)','if(active.size()>=OfflineResourcePolicy.MAX_LEASES)')
edit('adapter/org/bravefrontier/cv29adapter/NativeRoute.java','long dispatch,String report);','long dispatch,String report,int leases);')
edit('RuntimeSupport.java','    private static Class<?> routeClass;','    private static Class<?> routeClass;\n    private static volatile boolean localDownloadsBound;')
edit('RuntimeSupport.java','long fn=LocalWorker.dispatchAddress();','PrivateInputs.check(localDownloadsBound&&LocalWorker.ready(),"local download capacity not established");\n        long fn=LocalWorker.dispatchAddress();')
edit('RuntimeSupport.java','byte[].class,long.class,String.class).invoke(null,','byte[].class,long.class,String.class,int.class).invoke(null,')
edit('RuntimeSupport.java','fn,routeFile(app).getAbsolutePath());','fn,routeFile(app).getAbsolutePath(),OfflineResourcePolicy.MAX_LEASES);')
edit('RuntimeSupport.java','record("PASS: original AsyncFileLoad bound to scoped local Apache director; genuine GL callback retained");','localDownloadsBound=true;\n        record("PASS: original AsyncFileLoad bound to scoped local Apache director; genuine GL callback retained");')
edit('route.c','#include "native_queue.h"','#include "native_queue.h"\n#include "capacity.h"')
edit('route.c','static int report_fd=-1,configured,armed,admitted,published,closing;','static int report_fd=-1,configured,armed,admitted,published,closing;\nstatic unsigned local_leases;\nstatic pthread_t capacity_config_owner;\nstatic int capacity_ready,capacity_render_ready,capacity_reported;')
edit('route.c','static void *at(void*o,size_t k)', '''/* Original high branch creates eight download workers; low branch creates three.
 * The verified local manager has four leases. This is a transport capability,
 * not a simulated connectivity status or an altered preference value. */
__attribute__((visibility("default"))) _Bool route_capacity(void) __asm__("_ZN11CommonUtils25isCanSimultaneousDownloadEv");
_Bool route_capacity(void){
 if(!__atomic_load_n(&capacity_ready,__ATOMIC_ACQUIRE)||__atomic_load_n(&closing,__ATOMIC_ACQUIRE))stop("STOP capacity: local transport not admitted");
 pthread_t owner=__atomic_load_n(&capacity_render_ready,__ATOMIC_ACQUIRE)?mailbox.owner:capacity_config_owner;
 int choice=cv49_capacity_policy(local_leases,1,pthread_equal(owner,pthread_self()));
 if(choice<0)stop("STOP capacity: unverified native owner or capacity");
 if(!__atomic_exchange_n(&capacity_reported,1,__ATOMIC_ACQ_REL))logline(choice?"PASS capacity: original native capability uses local eight-worker branch":"PASS capacity: original native capability uses local three-worker branch within verified four leases");
 return choice!=0;
}
static void *at(void*o,size_t k)''')
edit('route.c','size_t n,bf_dispatch_fn fn){\n if(configured||!fn', 'size_t n,bf_dispatch_fn fn,unsigned leases){\n if(configured||leases!=4||!fn')
edit('route.c','if(at(game_base,p[SEND_SLOT])!=(void*)route_send)return 5; /* ordinary linker binding only */','''if(at(game_base,p[SEND_SLOT])!=(void*)route_send)return 5; /* ordinary linker binding only */
 if(!cv49_bound_slot(game,"_ZN11CommonUtils25isCanSimultaneousDownloadEv",game_base,(void*)route_capacity))return 8;
 logline("PASS capacity: exact original ELF relocation bound to local capability adapter");''')
edit('route.c','dispatch=fn;configured=1;logline(', 'dispatch=fn;configured=1;local_leases=leases;capacity_config_owner=pthread_self();__atomic_store_n(&capacity_ready,1,__ATOMIC_RELEASE);logline(')
edit('route.c','jbyteArray a,jlong f,jstring report){','jbyteArray a,jlong f,jstring report,jint leases){')
edit('route.c','(bf_dispatch_fn)(uintptr_t)f);','(bf_dispatch_fn)(uintptr_t)f,(unsigned)leases);')
edit('route.c','armed=1;logline("PASS route: native render owner armed");','armed=1;__atomic_store_n(&capacity_render_ready,1,__ATOMIC_RELEASE);logline("PASS route: native render owner armed");')
# Additional fixed-category abort patterns supported by AOSP ART source. Never emit raw text.
edit('CrashStack.java','if(!message.startsWith(prefix))return "OTHER_NATIVE_ABORT";','''if(message.startsWith("No pending exception expected: "))return "ART_PENDING_EXCEPTION";
        if(message.startsWith("Throwing new exception '")&&message.substring(0,Math.min(message.length(),2048)).contains(" with unexpected pending exception: "))return "ART_UNEXPECTED_PENDING_EXCEPTION";
        if(message.startsWith("JNI ERROR (app bug): local reference table overflow"))return "JNI_LOCAL_REFERENCE_OVERFLOW";
        if(!message.startsWith(prefix))return "OTHER_NATIVE_ABORT";''')
edit('AndroidManifest.xml','package="org.bravefrontier.cv48jni" android:versionCode="48001" android:versionName="CV48.1"','package="org.bravefrontier.cv49local" android:versionCode="49001" android:versionName="CV49.1"')
edit('AndroidManifest.xml','BF Offline CV48 JNI Evidence','BF Offline CV49 Local FileLoader')
edit('MainActivity.java','CV48 — Original resource-loader JNI evidence','CV49 — Original local FileLoader')
edit('WorkerEntry.java','START: CV48 original + worker process','START: CV49 original + worker process')
edit('build.sh','"$here/route.c" "$here/cv40/async_dls.c"','"$here/route.c" "$here/capacity.c" "$here/cv40/async_dls.c"')
edit('build.sh','cp "$here/route.c" "$out/assets/source/"','cp "$here/route.c" "$here/capacity.c" "$here/capacity.h" "$out/assets/source/"')
edit('build.sh',"grep -q '_ZN7cocos2d9extension12CCHttpClient4sendEPNS0_13CCHttpRequestE' \"$out/delivery/route-elf.txt\"", "grep -q '_ZN7cocos2d9extension12CCHttpClient4sendEPNS0_13CCHttpRequestE' \"$out/delivery/route-elf.txt\"\ngrep -q '_ZN11CommonUtils25isCanSimultaneousDownloadEv' \"$out/delivery/route-elf.txt\"")
p=out/'build.sh';s=p.read_text()
for old,new in {'BF_CV48_Original_JNI_Evidence_Test.apk':'BF_CV49_Original_Local_FileLoader_Test.apk','org.bravefrontier.cv48jni':'org.bravefrontier.cv49local','CV48 Independent JNI Evidence':'CV49 Independent Local FileLoader','Signed CV48 original JNI evidence candidate; root cause, title and Home pending.':'Signed CV49 local FileLoader candidate; device root correction, title and Home pending.'}.items():
    assert old in s,old;s=s.replace(old,new)
p.write_text(s)
print('CV49: original native download capability uses verified local transport capacity.')
