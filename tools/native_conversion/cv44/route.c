/* Independent offline V25 admission adapter. Exact private plan required, no
 * original binary writes, no original send fallback, no credential/identity changes.
 * Android application integration candidate: owner GL thread only, one query-shaped DLS.
 */
#include <jni.h>
#include <stdint.h>
#include <stddef.h>
#include <stdlib.h>
#include <string.h>
#include <stdio.h>
#include <unistd.h>
#include <fcntl.h>
#include <dlfcn.h>
#include <pthread.h>
#include "async_dls.h"
#include "native_queue.h"
/* Plan fields supplied by pinned private input, not compiled into public DSO. */
enum { SEND_SLOT, REQUEST_TYPE, REQUEST_HANDLING, REQUEST_URL, REQUEST_DATA,
 RESPONSE_BYTES, RESPONSE_REQUEST, RESPONSE_SUCCEED, RESPONSE_DATA, RESPONSE_STATUS,
 RESPONSE_ERROR, RESPONSE_TRANSPORT, VTABLE_HEADER, REQUEST_QUEUE, REQUEST_MUTEX,
 RESPONSE_QUEUE, RESPONSE_MUTEX, PENDING, REQUEST_TARGET, REQUEST_SELECTOR,
 REQUEST_SELECTOR_ADJUST, REQUEST_BYTES, PLAN_COUNT };
static uint64_t p[PLAN_COUNT];
static char approved_url[256];
static void *game_base,*game_handle,*runtime_handle,*client,*scheduler;
static void *request_vtable,*response_vtable,*base_type,*request_type;
static void *(*allocate)(size_t),*(*cast_object)(const void*,const void*,const void*,long);
static void(*construct)(void*),(*retain)(void*),(*release)(void*),(*resume)(void*,void*);
static unsigned(*refs)(void*),(*count)(void*);
static size_t(*writer)(void*,size_t,size_t,void*);
static void(*add)(void*,void*);
static _Bool(*paused)(void*,void*),(*init_client)(void*);
static void*(*get_client)(void),*(*director)(void),*(*get_scheduler)(void*);
static bf_dispatch_fn dispatch;
static bf_async_dls mailbox;
static bf_native_queue queue;
static int report_fd=-1,configured,armed,admitted,published,closing;
static void logline(const char*s){if(report_fd>=0){(void)write(report_fd,s,strlen(s));(void)write(report_fd,"\n",1);(void)fsync(report_fd);}}
static void stop(const char*s){logline(s);_exit(74);}
static void *at(void*o,size_t k){void*v;memcpy(&v,(char*)o+k,sizeof(v));return v;}
static int integer(void*o,size_t k){int v;memcpy(&v,(char*)o+k,sizeof(v));return v;}
static void put_ptr(void*o,size_t k,void*v){memcpy((char*)o+k,&v,sizeof(v));}
static void put_int(void*o,size_t k,int v){memcpy((char*)o+k,&v,sizeof(v));}
static int own(void*fn,void*base){Dl_info d;return fn&&dladdr(fn,&d)&&d.dli_fbase==base;}
static void* sym(void*h,const char*n,void*base){void*v=dlsym(h,n);return own(v,base)?v:0;}
static int empty_request_queue(void){pthread_mutex_t*m=(void*)((char*)game_base+p[REQUEST_MUTEX]);if(pthread_mutex_lock(m))return 0;void*q=at(game_base,p[REQUEST_QUEUE]);unsigned n=q?count(q):1;return pthread_mutex_unlock(m)==0&&n==0;}
/* Bounded libc++ string view: the exact binary and object type are already pinned.
 * No URL/query values are logged, copied into the bridge, or sent to any socket.
 * The immutable private plan names exactly one local-mapped DLS authority/path. */
static int hexchar(unsigned char c){return (c>='0'&&c<='9')||(c>='a'&&c<='f')||(c>='A'&&c<='F');}
static int query_value(unsigned char c){return (c>='A'&&c<='Z')||(c>='a'&&c<='z')||(c>='0'&&c<='9')||c=='-'||c=='_'||c=='.'||c=='~'||c=='+'||c=='/'||c=='=';}
enum dls_match { DLS_MATCH=0,DLS_STRING=1,DLS_SCHEME=2,DLS_QUERY=3,DLS_AUTHORITY=4,DLS_PATH=5,DLS_BOUNDARY=6,DLS_PLAN=7 };
/* Reject malformed private plan before launching original Activity. Only a
 * single canonical HTTPS origin and exact /dls path are supported. */
static int approved_base_valid(const char *url){
 const char *host=url+8;
 if(strncmp(url,"https://",8))return 0;
 size_t n=strcspn(host,"/");
 if(!n||n>253||strcmp(host+n,"/dls")||host[0]=='.'||host[n-1]=='.')return 0;
 for(size_t i=0;i<n;i++){unsigned char c=(unsigned char)host[i];if(!((c>='a'&&c<='z')||(c>='0'&&c<='9')||c=='-'||c=='.')||(c=='.'&&i&&host[i-1]=='.'))return 0;}
 return 1;
}
static int classify_url(void*r){
 const unsigned char*s=(const unsigned char*)r+p[REQUEST_URL];size_t n;const char*t;
 if(s[0]&1){size_t cap;memcpy(&cap,s,8);memcpy(&n,s+8,8);memcpy(&t,s+16,8);if(!t||!n||n>8192||n>=(cap&~(size_t)1))return DLS_STRING;}
 else{n=s[0]>>1;t=(const char*)s+1;if(!n||n>22)return DLS_STRING;}
 size_t base=strlen(approved_url);
 if(!approved_base_valid(approved_url))return DLS_PLAN;
 if(n<8||memcmp(t,"https://",8))return DLS_SCHEME;
 size_t host_end=8;while(host_end<n&&t[host_end]!='/'&&t[host_end]!='?'&&t[host_end]!='#')++host_end;
 size_t expected_host=base-4;
 if(host_end!=expected_host||memcmp(t+8,approved_url+8,expected_host-8))return DLS_AUTHORITY;
 if(n<base||memcmp(t+host_end,"/dls",4))return DLS_PATH;
 if(n==base||t[base]!='?')return (n>base&&t[base]=='/')?DLS_PATH:DLS_BOUNDARY;
 /* Only the three names constructed by the pinned original DLS routine.
  * Values are not authenticated, decoded, recorded, or forwarded; local DLS
  * is a public startup envelope, not a substitute for account authentication. */
 unsigned seen=0;size_t i=base+1;
 while(i<n){size_t k=i;while(i<n&&t[i]!='='&&t[i]!='&')++i;if(i==n||t[i]!='=')return DLS_QUERY;
  size_t len=i-k;unsigned bit=0;
  if(len==5&&!memcmp(t+k,"PARAM",5))bit=1;
  else if(len==5&&!memcmp(t+k,"TOKEN",5))bit=2;
  else if(len==6&&!memcmp(t+k,"SECRET",6))bit=4;
  if(!bit||(seen&bit))return DLS_QUERY;
  seen|=bit;++i;
  while(i<n&&t[i]!='&'){unsigned char c=(unsigned char)t[i++];if(c=='%'){if(n-i<2||!hexchar(t[i])||!hexchar(t[i+1]))return DLS_QUERY;i+=2;}else if(!query_value(c))return DLS_QUERY;}
  if(i<n&&++i==n)return DLS_QUERY;
 }
 return seen==7?DLS_MATCH:DLS_QUERY;
}
static void deliver(void*r,int status,const unsigned char*bytes,size_t n){
 if(__atomic_load_n(&closing,__ATOMIC_ACQUIRE)||!armed||!r||status!=200||!n||n>BF_DLS_CAP)stop("FAIL route: local DLS rejected; no fallback");
 if(!empty_request_queue()||get_client()!=client||at(game_base,p[RESPONSE_QUEUE])!=queue.queue)stop("FAIL route: native queue lifetime changed");
 void*res=allocate(p[RESPONSE_BYTES]);if(!res)stop("FAIL route: native allocation");
 memset(res,0,p[RESPONSE_BYTES]);construct(res);put_ptr(res,0,(char*)response_vtable+p[VTABLE_HEADER]);
 put_ptr(res,p[RESPONSE_REQUEST],r);retain(r);release(r); /* transfer retained request to response */
 if(writer((void*)bytes,1,n,(char*)res+p[RESPONSE_DATA])!=n)stop("FAIL route: native response copy");
 put_int(res,p[RESPONSE_STATUS],200);put_int(res,p[RESPONSE_TRANSPORT],0);*((unsigned char*)res+p[RESPONSE_SUCCEED])=1;
 if(bf_queue_publish(&queue,res)!=BF_QUEUE_OK)stop("FAIL route: native queue publication uncertain");
 __atomic_store_n(&published,1,__ATOMIC_RELEASE);logline("PASS route: actual local DLS response published to original native dispatcher");
}
/* Interpose only original send. Never invoke the original network producer. */
__attribute__((visibility("default"))) void route_send(void*c,void*r) __asm__("_ZN7cocos2d9extension12CCHttpClient4sendEPNS0_13CCHttpRequestE");
void route_send(void*c,void*r){
 if(__atomic_load_n(&closing,__ATOMIC_ACQUIRE)||!armed||!pthread_equal(mailbox.owner,pthread_self()))stop("FAIL route: send before owner admission or wrong thread");
 if(__atomic_load_n(&admitted,__ATOMIC_ACQUIRE)||!c||!r||get_client()!=c)stop("STOP route: additional or unexpected original request; no network fallback");
 if(at(r,0)!=(char*)request_vtable+p[VTABLE_HEADER]||cast_object(r,base_type,request_type,0)!=r||refs(r)==0)stop("FAIL route: native request type mismatch");
 if(integer(r,p[REQUEST_TYPE])!=0)stop("STOP route: request method is not GET; no network fallback");
 if(integer(r,p[REQUEST_HANDLING])!=0)stop("STOP route: request handling is not default; no network fallback");
 if(at(r,p[REQUEST_DATA])!=at(r,p[REQUEST_DATA]+sizeof(void*)))stop("STOP route: request body is not empty; no network fallback");
 int match=classify_url(r);
 if(match==DLS_STRING)stop("STOP route: invalid bounded native URL representation; no network fallback");
 if(match==DLS_PLAN)stop("STOP route: invalid private DLS base; no network fallback");
 if(match==DLS_SCHEME)stop("STOP route: DLS scheme mismatch; no network fallback");
 if(match==DLS_AUTHORITY)stop("STOP route: DLS authority mismatch; no network fallback");
 if(match==DLS_PATH)stop("STOP route: DLS path mismatch; no network fallback");
 if(match==DLS_BOUNDARY)stop("STOP route: DLS query boundary mismatch; no network fallback");
 if(match!=DLS_MATCH)stop("STOP route: unexpected DLS query structure; no network fallback");
 logline("PASS route: original DLS authority/path and query structure admitted; values discarded");
 if(!at(r,p[REQUEST_TARGET])||!at(r,p[REQUEST_SELECTOR]))stop("FAIL route: original callback missing");
 client=c;void*d=director();scheduler=d?get_scheduler(d):0;
 if(!scheduler||!init_client(c)||!empty_request_queue())stop("FAIL route: original queue initialization");
 void*q=at(game_base,p[RESPONSE_QUEUE]);unsigned long*pending=(void*)((char*)game_base+p[PENDING]);
 queue=(bf_native_queue){pthread_self(),q,(char*)game_base+p[RESPONSE_MUTEX],scheduler,c,pending,(int(*)(void*))pthread_mutex_lock,(int(*)(void*))pthread_mutex_unlock,count,add,paused,resume};
 if(!q||*pending||count(q)||!paused(scheduler,c))stop("FAIL route: original queue not exclusive and idle");
 retain(r);__atomic_store_n(&admitted,1,__ATOMIC_RELEASE);
 if(bf_async_submit(&mailbox,r)!=BF_ASYNC_OK){release(r);stop("FAIL route: local dispatch admission");}
 logline("PASS route: actual game-generated DLS request admitted; original callback retained; no socket dispatch");
}
static int plan_valid(void){
 if(p[REQUEST_BYTES]<128||p[REQUEST_BYTES]>4096||p[RESPONSE_BYTES]<64||p[RESPONSE_BYTES]>4096||p[VTABLE_HEADER]!=16)return 0;
 const unsigned req[]={REQUEST_TYPE,REQUEST_HANDLING,REQUEST_URL,REQUEST_DATA,REQUEST_TARGET,REQUEST_SELECTOR,REQUEST_SELECTOR_ADJUST};
 for(size_t i=0;i<sizeof(req)/sizeof(*req);i++)if(p[req[i]]>p[REQUEST_BYTES]-24)return 0;
 const unsigned res[]={RESPONSE_REQUEST,RESPONSE_SUCCEED,RESPONSE_DATA,RESPONSE_STATUS,RESPONSE_ERROR,RESPONSE_TRANSPORT};
 for(size_t i=0;i<sizeof(res)/sizeof(*res);i++)if(p[res[i]]>=p[RESPONSE_BYTES]||p[res[i]]%4)return 0;
 if(p[RESPONSE_DATA]+24>p[RESPONSE_BYTES]||p[RESPONSE_ERROR]+24>p[RESPONSE_BYTES]||p[RESPONSE_REQUEST]+8>p[RESPONSE_BYTES]||p[RESPONSE_STATUS]+4>p[RESPONSE_BYTES]||p[RESPONSE_TRANSPORT]+4>p[RESPONSE_BYTES])return 0;
 const unsigned rv[]={SEND_SLOT,REQUEST_QUEUE,REQUEST_MUTEX,RESPONSE_QUEUE,RESPONSE_MUTEX,PENDING};
 for(size_t i=0;i<sizeof(rv)/sizeof(*rv);i++)if(!p[rv[i]]||p[rv[i]]>64u*1024u*1024u||p[rv[i]]%8)return 0;
 return 1;
}
static int configure(const char*game,const char*runtime,const unsigned char*plan,size_t n,bf_dispatch_fn fn){
 if(configured||!fn||n<=sizeof(p)||n>sizeof(p)+sizeof(approved_url)||plan[n-1]!=0)return 1;
 memcpy(p,plan,sizeof(p));memcpy(approved_url,plan+sizeof(p),n-sizeof(p));
 if(!plan_valid()||strlen(approved_url)!=n-sizeof(p)-1||!approved_base_valid(approved_url))return 2;
 game_handle=dlopen(game,RTLD_NOW|RTLD_NOLOAD);runtime_handle=dlopen(runtime,RTLD_NOW|RTLD_NOLOAD);if(!game_handle||!runtime_handle)return 3;
 Dl_info gi,ri;void*vt=dlsym(game_handle,"_ZTVN7cocos2d9extension13CCHttpRequestE"),*alloc=dlsym(runtime_handle,"_Znwm");
 if(!vt||!alloc||!dladdr(vt,&gi)||!dladdr(alloc,&ri)||strcmp(gi.dli_fname,game)||strcmp(ri.dli_fname,runtime))return 4;
 game_base=gi.dli_fbase;
 if(at(game_base,p[SEND_SLOT])!=(void*)route_send)return 5; /* ordinary linker binding only */
 #define G(dst,name) do{*(void**)(&dst)=sym(game_handle,name,game_base);if(!dst)return 6;}while(0)
 #define R(dst,name) do{*(void**)(&dst)=sym(runtime_handle,name,ri.dli_fbase);if(!dst)return 7;}while(0)
 R(allocate,"_Znwm");R(cast_object,"__dynamic_cast");
 G(request_vtable,"_ZTVN7cocos2d9extension13CCHttpRequestE");G(response_vtable,"_ZTVN7cocos2d9extension14CCHttpResponseE");G(base_type,"_ZTIN7cocos2d8CCObjectE");G(request_type,"_ZTIN7cocos2d9extension13CCHttpRequestE");
 G(construct,"_ZN7cocos2d8CCObjectC2Ev");G(retain,"_ZN7cocos2d8CCObject6retainEv");G(release,"_ZN7cocos2d8CCObject7releaseEv");G(refs,"_ZN7cocos2d8CCObject11retainCountEv");G(writer,"_ZN7cocos2d9extension9writeDataEPvmmS1_");
 G(count,"_ZN7cocos2d7CCArray5countEv");G(add,"_ZN7cocos2d7CCArray9addObjectEPNS_8CCObjectE");G(get_client,"_ZN7cocos2d9extension12CCHttpClient11getInstanceEv");G(init_client,"_ZN7cocos2d9extension12CCHttpClient22lazyInitThreadSemphoreEv");G(director,"_ZN7cocos2d10CCDirector14sharedDirectorEv");G(get_scheduler,"_ZN7cocos2d10CCDirector12getSchedulerEv");G(paused,"_ZN7cocos2d11CCScheduler14isTargetPausedEPNS_8CCObjectE");G(resume,"_ZN7cocos2d11CCScheduler12resumeTargetEPNS_8CCObjectE");
 #undef G
 #undef R
 dispatch=fn;configured=1;logline("PASS route: original send relocation selects independent adapter; exact native symbols resolved");return 0;
}
JNIEXPORT jint JNICALL Java_org_bravefrontier_cv29adapter_NativeRoute_configure(JNIEnv*e,jclass k,jstring g,jstring r,jbyteArray a,jlong f,jstring report){(void)k;
 if(!g||!r||!a||!f||!report)return 1;
 const char*gs=(*e)->GetStringUTFChars(e,g,0),*rs=(*e)->GetStringUTFChars(e,r,0),*path=(*e)->GetStringUTFChars(e,report,0);
 jbyte*data=(*e)->GetByteArrayElements(e,a,0);int result=1;
 if(gs&&rs&&path&&data){if(report_fd>=0)result=configure(gs,rs,(unsigned char*)data,(*e)->GetArrayLength(e,a),(bf_dispatch_fn)(uintptr_t)f);}
 if(gs)(*e)->ReleaseStringUTFChars(e,g,gs);
 if(rs)(*e)->ReleaseStringUTFChars(e,r,rs);
 if(path)(*e)->ReleaseStringUTFChars(e,report,path);
 if(data)(*e)->ReleaseByteArrayElements(e,a,data,JNI_ABORT);
 return result;
}
JNIEXPORT void JNICALL Java_org_bravefrontier_cv29adapter_NativeRoute_arm(JNIEnv*e,jclass k){(void)e;(void)k;if(armed){if(!pthread_equal(mailbox.owner,pthread_self()))stop("STOP route: renderer owner changed");return;}if(!configured||bf_async_init(&mailbox,dispatch,deliver)!=BF_ASYNC_OK)stop("FAIL route: owner setup");armed=1;logline("PASS route: native render owner armed");}
JNIEXPORT void JNICALL Java_org_bravefrontier_cv29adapter_NativeRoute_pump(JNIEnv*e,jclass k){(void)e;(void)k;if(__atomic_load_n(&closing,__ATOMIC_ACQUIRE)||!armed||bf_async_pump(&mailbox)<0)stop("FAIL route: owner pump");}
JNIEXPORT void JNICALL Java_org_bravefrontier_cv29adapter_NativeRoute_afterFrame(JNIEnv*e,jclass k){(void)e;(void)k;if(__atomic_load_n(&published,__ATOMIC_ACQUIRE)==1){if(!pthread_equal(mailbox.owner,pthread_self())||get_client()!=client||at(game_base,p[RESPONSE_QUEUE])!=queue.queue)stop("FAIL route: response queue lifetime changed");if(!*queue.pending&&!count(queue.queue)){__atomic_store_n(&published,2,__ATOMIC_RELEASE);logline("PASS route: original render drained native response queue; title progression not assumed");}}}

JNIEXPORT jint JNICALL Java_org_bravefrontier_cv29adapter_NativeRoute_openReport(JNIEnv*e,jclass k,jstring report){(void)k;if(!report||report_fd>=0)return 1;const char*path=(*e)->GetStringUTFChars(e,report,0);if(!path)return 1;report_fd=open(path,O_WRONLY|O_CREAT|O_EXCL|O_CLOEXEC|O_NOFOLLOW,0600);(*e)->ReleaseStringUTFChars(e,report,path);if(report_fd<0)return 2;logline("START route: early independent native adapter loaded");return 0;}
JNIEXPORT void JNICALL Java_org_bravefrontier_cv29adapter_NativeRoute_retire(JNIEnv*e,jclass k){(void)e;(void)k;__atomic_store_n(&closing,1,__ATOMIC_RELEASE);if(__atomic_load_n(&admitted,__ATOMIC_ACQUIRE)&&__atomic_load_n(&published,__ATOMIC_ACQUIRE)!=2)stop("STOP route: isolated client retired with pending request; no late delivery");logline("PASS route: client retired");}
