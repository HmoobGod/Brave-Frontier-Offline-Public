#!/usr/bin/env python3
"""CV53: original title-scoped offline readiness and original guest callback transport."""
import pathlib,shutil,subprocess,sys
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:
    subprocess.run([sys.executable,str(here.parent/'cv52/prepare.py'),str(out)],check=True)
def edit(file,old,new):
    p=out/file;s=p.read_text();assert s.count(old)==1,(file,old,s.count(old));p.write_text(s.replace(old,new))
for n in ('guest_route.c','guest_route.h'):shutil.copyfile(here/n,out/n)
edit('OfflineGuest.java','    private static boolean attempted;', '''    private static boolean attempted;
    private static volatile String preparedIdentity;
    static String identityForOriginalRoute()throws IOException{
        String key=preparedIdentity;
        if(!LocalWorker.ready()||!OfflineIdentity.valid(key))throw new IOException("Local guest bootstrap not verified");
        return key;
    }''')
edit('OfflineGuest.java','            report.record("PASS guest: embedded community server issued actual local account and session; original client login not established");','''            preparedIdentity=identity;
            report.record("PASS guest: embedded community server issued actual local account and session; original client login not established");''')
edit('adapter/org/bravefrontier/cv29adapter/NativeRoute.java','String report,int leases);','String report,int leases,String privateKey);')
edit('RuntimeSupport.java','byte[].class,long.class,String.class,int.class).invoke(null,','byte[].class,long.class,String.class,int.class,String.class).invoke(null,')
edit('RuntimeSupport.java','fn,routeFile(app).getAbsolutePath(),OfflineResourcePolicy.MAX_LEASES);','fn,routeFile(app).getAbsolutePath(),OfflineResourcePolicy.MAX_LEASES,OfflineGuest.identityForOriginalRoute());')
edit('route.c','#include "capacity.h"','#include "capacity.h"\n#include "guest_route.h"')
edit('route.c','static int capacity_ready,capacity_render_ready,capacity_reported;','''static int capacity_ready,capacity_render_ready,capacity_reported;
static int active_kind,completed_kind,deferred_kind,title_reported;
static void *deferred,*title_touch;
static _Bool (*original_permission)(void*);
static char private_key[39];
/* The exact original TitleScene touch dependency becomes local readiness, not
 * a report of an Android permission. Other callers retain the original predicate.
 * No OS permission API, original consent flag, or original binary is modified. */
__attribute__((visibility("default"),noinline)) _Bool route_title_ready(void*) __asm__("_ZN10TitleScene26isAndroidPermissionGrantedEv");
_Bool route_title_ready(void*scene){
 Dl_info caller;
 if(original_permission&&title_touch&&dladdr(__builtin_extract_return_addr(__builtin_return_address(0)),&caller)&&caller.dli_fbase==game_base&&caller.dli_saddr==title_touch){
  if(__atomic_load_n(&capacity_ready,__ATOMIC_ACQUIRE)&&!__atomic_load_n(&closing,__ATOMIC_ACQUIRE)&&armed&&pthread_equal(mailbox.owner,pthread_self())&&completed_kind>=CV53_DLS&&cv53_key_valid(private_key,38)){
   if(!title_reported++){logline("PASS title: original touch readiness uses verified local bootstrap; Android permissions and original consent unchanged");}return 1;
  }
  return 0;
 }
 return original_permission?original_permission(scene):0;
}'''.replace('if(!title_reported++){logline','if(!title_reported){title_reported=1;logline'))
# Forward declaration needed because readiness adapter logs before existing logline definition.
edit('route.c','static int active_kind,completed_kind,deferred_kind,title_reported;','static void logline(const char*);\nstatic int active_kind,completed_kind,deferred_kind,title_reported;')
edit('route.c','static void deliver(void*r,int status,const unsigned char*bytes,size_t n){','''/* Reuse the already tested single-flight mailbox. Only its independent bridge
 * function is selected for a guest operation; original query bytes never leave
 * the render owner. Bridge completion can be asynchronous; this static context
 * is reused only after the mailbox has returned and delivered. */
static bf_completion_v1 guest_completion;
static void *guest_context;
static void checked_guest_reply(void*unused,const bf_response_v1*r){(void)unused;guest_completion(guest_context,cv53_guest_response(r)?r:0);}
static int32_t guest_dispatch(const bf_request_v1*ignored,bf_completion_v1 cb,void*ctx){
 (void)ignored;char target[128];if(!cv53_target(active_kind,private_key,target,sizeof(target)))return BF_INVALID;
 guest_completion=cb;guest_context=ctx;
 const bf_request_v1 req={{"GET",3},{target,strlen(target)},{0,0},0,0};
 return dispatch(&req,checked_guest_reply,0);
}
static int request_guest_kind(void*r){
 const unsigned char*s=(const unsigned char*)r+p[REQUEST_URL];size_t n;const char*t;
 if(s[0]&1){size_t cap;memcpy(&cap,s,8);memcpy(&n,s+8,8);memcpy(&t,s+16,8);if(!t||!n||n>8192||n>=(cap&~(size_t)1))return 0;}
 else{n=s[0]>>1;t=(const char*)s+1;if(!n||n>22)return 0;}
 return cv53_guest_url(t,n);
}
static void deliver(void*r,int status,const unsigned char*bytes,size_t n){''')
edit('route.c','if(__atomic_load_n(&closing,__ATOMIC_ACQUIRE)||!armed||!r||status!=200||!n||n>BF_DLS_CAP)stop("FAIL route: local DLS rejected; no fallback");','if(__atomic_load_n(&closing,__ATOMIC_ACQUIRE)||!armed||!r||status!=200||!n||n>(active_kind==CV53_DLS?BF_DLS_CAP:4096u))stop("FAIL route: local response rejected; no fallback");')
edit('route.c','__atomic_store_n(&published,1,__ATOMIC_RELEASE);logline("PASS route: actual local DLS response published to original native dispatcher");','''__atomic_store_n(&published,1,__ATOMIC_RELEASE);
 logline(active_kind==CV53_DLS?"PASS route: actual local DLS response published to original native dispatcher":active_kind==CV53_LOOKUP?"PASS guest route: actual local lookup response published to original native dispatcher":"PASS guest route: actual embedded guest login response published to original native dispatcher");''')
p=out/'route.c';s=p.read_text();a=s.index('void route_send(void*c,void*r){');b=s.index('static int plan_valid(void)',a)
s=s[:a]+'''static void submit_request(void*c,void*r,int kind,int already_retained){
 if(__atomic_load_n(&closing,__ATOMIC_ACQUIRE)||!cv53_next(completed_kind,kind)||admitted||mailbox.busy||!c||!r||get_client()!=c)stop("STOP route: sequencing or ownership rejected");
 if(!client){client=c;void*d=director();scheduler=d?get_scheduler(d):0;
  if(!scheduler||!init_client(c)||!empty_request_queue())stop("FAIL route: original queue initialization");
  void*q=at(game_base,p[RESPONSE_QUEUE]);unsigned long*pending=(void*)((char*)game_base+p[PENDING]);
  queue=(bf_native_queue){pthread_self(),q,(char*)game_base+p[RESPONSE_MUTEX],scheduler,c,pending,(int(*)(void*))pthread_mutex_lock,(int(*)(void*))pthread_mutex_unlock,count,add,paused,resume};
 }
 if(client!=c||!queue.queue||at(game_base,p[RESPONSE_QUEUE])!=queue.queue||!empty_request_queue()||*queue.pending||count(queue.queue)||!paused(scheduler,c))stop("FAIL route: original queue not exclusive and idle");
 if(!already_retained)retain(r);
 active_kind=kind;mailbox.dispatch=kind==CV53_DLS?dispatch:guest_dispatch;
 __atomic_store_n(&published,0,__ATOMIC_RELEASE);__atomic_store_n(&admitted,1,__ATOMIC_RELEASE);
 if(__atomic_load_n(&closing,__ATOMIC_ACQUIRE))stop("STOP route: client retired before dispatch");
 if(bf_async_submit(&mailbox,r)!=BF_ASYNC_OK){release(r);stop("FAIL route: local dispatch admission");}
 logline(kind==CV53_DLS?"PASS route: actual game-generated DLS request admitted; original callback retained; no socket dispatch":kind==CV53_LOOKUP?"PASS guest route: actual original guest lookup admitted; private installation key only":"PASS guest route: actual original guest login admitted; private installation key only");
}
void route_send(void*c,void*r){
 if(__atomic_load_n(&closing,__ATOMIC_ACQUIRE)||!armed||!pthread_equal(mailbox.owner,pthread_self()))stop("FAIL route: send before owner admission or wrong thread");
 if(!c||!r||get_client()!=c||__atomic_load_n(&deferred,__ATOMIC_ACQUIRE))stop("STOP route: concurrent or invalid original request; no network fallback");
 if(at(r,0)!=(char*)request_vtable+p[VTABLE_HEADER]||cast_object(r,base_type,request_type,0)!=r||refs(r)==0)stop("FAIL route: native request type mismatch");
 if(integer(r,p[REQUEST_TYPE])!=0||integer(r,p[REQUEST_HANDLING])!=0||at(r,p[REQUEST_DATA])!=at(r,p[REQUEST_DATA]+sizeof(void*)))stop("STOP route: unsupported method, handling or body; no fallback");
 int kind=classify_url(r)==DLS_MATCH?CV53_DLS:request_guest_kind(r);
 if(!kind)stop("STOP route: unsupported original request; no network fallback");
 if(!at(r,p[REQUEST_TARGET])||!at(r,p[REQUEST_SELECTOR]))stop("FAIL route: original callback missing");
 if(admitted){if(__atomic_load_n(&published,__ATOMIC_ACQUIRE)!=1||!cv53_next(active_kind,kind))stop("STOP route: overlapping or unordered original request");retain(r);deferred_kind=kind;__atomic_store_n(&deferred,r,__ATOMIC_RELEASE);logline("PASS route: next original request retained until preceding response retires");return;}
 submit_request(c,r,kind,0);
}
'''+s[b:];p.write_text(s)
edit('route.c','size_t n,bf_dispatch_fn fn,unsigned leases){','size_t n,bf_dispatch_fn fn,unsigned leases,const char*key){')
edit('route.c','if(configured||leases!=4||!fn||n<=sizeof(p)','if(configured||leases!=4||!fn||!key||!cv53_key_valid(key,strlen(key))||n<=sizeof(p)')
edit('route.c',' logline("PASS capacity: exact original ELF relocation bound to local capability adapter");',''' logline("PASS capacity: exact original ELF relocation bound to local capability adapter");
 if(!cv49_bound_slot(game,"_ZN10TitleScene26isAndroidPermissionGrantedEv",game_base,(void*)route_title_ready))return 9;
 title_touch=sym(game_handle,"_ZN10TitleScene10touchBeganEPN7cocos2d7CCTouchEPNS0_7CCEventE",game_base);
 *(void**)(&original_permission)=sym(game_handle,"_ZN10TitleScene26isAndroidPermissionGrantedEv",game_base);
 if(!title_touch||!original_permission||(void*)original_permission==(void*)route_title_ready)return 10;
 memcpy(private_key,key,39);
 logline("PASS title: exact original title readiness relocation bound; no Android permission result changed");''')
edit('route.c','jstring report,jint leases){(void)k;','jstring report,jint leases,jstring key){(void)k;')
edit('route.c','if(!g||!r||!a||!f||!report)return 1;','if(!g||!r||!a||!f||!report||!key||(*e)->GetStringUTFLength(e,key)!=38)return 1;')
edit('route.c','jbyte*data=(*e)->GetByteArrayElements(e,a,0);int result=1;','const char*ks=(*e)->GetStringUTFChars(e,key,0);\n jbyte*data=(*e)->GetByteArrayElements(e,a,0);int result=1;')
edit('route.c','if(gs&&rs&&path&&data){','if(gs&&rs&&path&&data&&ks){')
edit('route.c','(bf_dispatch_fn)(uintptr_t)f,(unsigned)leases);','(bf_dispatch_fn)(uintptr_t)f,(unsigned)leases,ks);')
edit('route.c','if(gs)(*e)->ReleaseStringUTFChars(e,g,gs);','if(ks)(*e)->ReleaseStringUTFChars(e,key,ks);\n if(gs)(*e)->ReleaseStringUTFChars(e,g,gs);')
edit('route.c','if(__atomic_load_n(&closing,__ATOMIC_ACQUIRE)||!armed||bf_async_pump(&mailbox)<0)stop("FAIL route: owner pump");','''if(__atomic_load_n(&closing,__ATOMIC_ACQUIRE)||!armed||!pthread_equal(mailbox.owner,pthread_self()))stop("FAIL route: owner pump");
 if(__atomic_load_n(&deferred,__ATOMIC_ACQUIRE)&&!admitted){void*r=__atomic_exchange_n(&deferred,0,__ATOMIC_ACQ_REL);int kind=deferred_kind;deferred_kind=0;submit_request(client,r,kind,1); }
 int rc=bf_async_pump(&mailbox);if(rc<0)stop("FAIL route: owner pump");if(rc>0&&active_kind!=CV53_DLS)memset(mailbox.data,0,sizeof(mailbox.data));''')
edit('route.c','__atomic_store_n(&published,2,__ATOMIC_RELEASE);logline("PASS route: original render drained native response queue; title progression not assumed");','''completed_kind=active_kind;__atomic_store_n(&published,2,__ATOMIC_RELEASE);__atomic_store_n(&admitted,0,__ATOMIC_RELEASE);logline(completed_kind==CV53_DLS?"PASS route: original render drained native response queue; title progression not assumed":completed_kind==CV53_LOOKUP?"PASS guest route: original lookup response queue drained":"PASS guest route: original login response queue drained; client session acceptance not assumed");''')
edit('route.c','if(__atomic_load_n(&admitted,__ATOMIC_ACQUIRE)&&__atomic_load_n(&published,__ATOMIC_ACQUIRE)!=2)','if(__atomic_load_n(&deferred,__ATOMIC_ACQUIRE)||(__atomic_load_n(&admitted,__ATOMIC_ACQUIRE)&&__atomic_load_n(&published,__ATOMIC_ACQUIRE)!=2))')
edit('AndroidManifest.xml','package="org.bravefrontier.cv52identity" android:versionCode="52001" android:versionName="CV52.1"','package="org.bravefrontier.cv53guest" android:versionCode="53001" android:versionName="CV53.1"')
edit('AndroidManifest.xml','BF Offline CV52 Local Identity','BF Offline CV53 Native Guest')
edit('MainActivity.java','CV52 — Local guest identity','CV53 — Original guest route')
edit('MainActivity.java','Original title permission handling remains unchanged.','Original title touch uses local readiness; Android permissions and original consent are unchanged.')
edit('WorkerEntry.java','START: CV52 original + worker process','START: CV53 original + worker process')
edit('WorkerEntry.java','with scoped original DLS admission','with scoped original DLS and guest admission')
edit('build.sh','"$here/route.c" "$here/capacity.c" "$here/cv40/async_dls.c"','"$here/route.c" "$here/capacity.c" "$here/guest_route.c" "$here/cv40/async_dls.c"')
edit('build.sh','cp "$here/route.c" "$here/capacity.c" "$here/capacity.h" "$out/assets/source/"','cp "$here/route.c" "$here/capacity.c" "$here/capacity.h" "$here/guest_route.c" "$here/guest_route.h" "$out/assets/source/"')
edit('build.sh',"grep -q '_ZN11CommonUtils25isCanSimultaneousDownloadEv' \"$out/delivery/route-elf.txt\"", "grep -q '_ZN11CommonUtils25isCanSimultaneousDownloadEv' \"$out/delivery/route-elf.txt\"\ngrep -q '_ZN10TitleScene26isAndroidPermissionGrantedEv' \"$out/delivery/route-elf.txt\"")
p=out/'build.sh';s=p.read_text()
for old,new in {'BF_CV52_Original_Local_Identity_Test.apk':'BF_CV53_Original_Guest_Route_Test.apk','org.bravefrontier.cv52identity':'org.bravefrontier.cv53guest','CV52 Independent Local Identity':'CV53 Independent Native Guest','Signed CV52 private guest candidate; original-client authentication and title permission dependency pending.':'Signed CV53 original guest route candidate; device title readiness, client session and Home pending.'}.items():
 assert old in s,old;s=s.replace(old,new)
p.write_text(s)
print('CV53: original title touch readiness and sequential original guest response transport candidate.')
