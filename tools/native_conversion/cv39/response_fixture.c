/* Isolated fixture: native allocator, CCObject, native vector writer and CCArray.
 * No original worker, renderer, scheduler or game callbacks; no global game queue
 * modifications, no patching. Exact private plan supplied only after image pins. */
#include "layout.h"
#include "bridge.h"
typedef bf_completion_v1 completion;
extern void* dlopen(const char*,int),*dlsym(void*,const char*);
extern char* dlerror(void);
extern long write(int,const void*,size_t);
extern size_t strlen(const char*);
extern int strcmp(const char*,const char*),memcmp(const void*,const void*,size_t);
extern void* memset(void*,int,size_t),*memcpy(void*,const void*,size_t);
extern void _exit(int) __attribute__((noreturn));
extern int pthread_create(unsigned long*,const void*,void*(*)(void*),void*),pthread_detach(unsigned long),nanosleep(const void*,void*);
struct info{const char* name;void* base;const char* symbol;void* address;};extern int dladdr(const void*,struct info*);
static unsigned char body[65536];static size_t body_size;static int done,valid;
static int32_t(*run_server)(bf_slice),(*state)(void),(*dispatch)(const bf_request_v1*,completion,void*);
static void* (*allocate)(size_t);static void(*construct)(void*),(*retain)(void*),(*release)(void*);
static uint32_t(*count_refs)(void*);static size_t(*writer)(void*,size_t,size_t,void*);
static void*(*assign_string)(void*,const char*,size_t);static void*(*cast)(const void*,const void*,const void*,long);
static void* request_vtable,*response_vtable,*base_type,*request_type,*response_type;
static void(*array_ctor)(void*),(*add)(void*,void*),(*remove_at)(void*,unsigned int,_Bool);
static _Bool(*array_init)(void*);static unsigned int(*array_count)(void*);static void*(*array_at)(void*,unsigned int);
static void line(const char* s){write(2,s,strlen(s));write(2,"\n",1);}
static void check(int yes,const char* msg){if(!yes){line("FAIL");line(msg);_exit(1);}line(msg);}
static void* load(const char*p){void*h=dlopen(p,2);if(!h){line(dlerror());_exit(2);}return h;}
static void* sym(void*h,const char*n){void*p=dlsym(h,n);if(!p){line(n);_exit(3);}return p;}
static void* own(void*h,const char*n,const char*path){void*p=sym(h,n);struct info i={0};if(!dladdr(p,&i)||!i.name||strcmp(i.name,path)){line("unexpected symbol owner");line(n);_exit(4);}return p;}
static void put_ptr(void*p,size_t off,void*v){memcpy((char*)p+off,&v,sizeof(v));}
static void* get_ptr(void*p,size_t off){void*v;memcpy(&v,(char*)p+off,sizeof(v));return v;}
static void put_int(void*p,size_t off,int v){memcpy((char*)p+off,&v,sizeof(v));}
static int get_int(void*p,size_t off){int v;memcpy(&v,(char*)p+off,sizeof(v));return v;}
static void* object(size_t n,void*vt){void*p=allocate(n);if(!p)_exit(5);memset(p,0,n);construct(p);if(vt)put_ptr(p,0,(char*)vt+VTABLE_HEADER);return p;}
static bf_slice sl(const char*s){return (bf_slice){s,strlen(s)};}
static void sleep_ms(void){long t[2]={0,100000000};nanosleep(t,0);}
static void* server_thread(void*p){run_server(sl(p));return 0;}
static void reply(void*unused,const bf_response_v1*r){(void)unused;if(r&&r->status==200&&r->body.data&&r->body.size>0&&r->body.size<sizeof(body)){body_size=r->body.size;memcpy(body,r->body.data,body_size);valid=1;}__atomic_store_n(&done,1,__ATOMIC_RELEASE);}
static void start_server(const char*bridge,const char*root){void*h=load(bridge);uint32_t(*version)(void)=sym(h,"bf_bridge_version");check(version()==1,"PASS bridge ABI");run_server=sym(h,"bf_run_v1");state=sym(h,"bf_state_v1");dispatch=sym(h,"bf_dispatch_v1");unsigned long t;check(!pthread_create(&t,0,server_thread,(void*)root),"PASS server thread started");pthread_detach(t);for(int i=0;i<1200&&state()<2;i++)sleep_ms();check(state()==2,"PASS real server READY");}
static int dls_target(void*req,bf_slice*target){
 const unsigned char*str=(const unsigned char*)req+REQUEST_URL;size_t n;const char*p;
 if(str[0]&1){memcpy(&n,str+8,sizeof(n));memcpy(&p,str+16,sizeof(p));}else{n=str[0]>>1;p=(const char*)str+1;if(n>22)return 0;}
 const char*local="https://bf-offline.invalid/dls";
 if(get_int(req,REQUEST_TYPE)!=0||get_int(req,REQUEST_HANDLING)!=0||get_ptr(req,REQUEST_DATA)!=get_ptr(req,REQUEST_DATA+sizeof(void*))||!p||n!=strlen(local)||memcmp(p,local,n))return 0;
 *target=(bf_slice){p+strlen("https://bf-offline.invalid"),4};return 1;
}
static void real_dls(void*req){bf_slice target;check(dls_target(req,&target),"PASS original-layout request decoded into exact local DLS target");bf_request_v1 r={sl("GET"),target,{0,0},0,0};check(dispatch(&r,reply,0)==0,"PASS real DLS accepted");for(int i=0;i<900&&!__atomic_load_n(&done,__ATOMIC_ACQUIRE);i++)sleep_ms();check(__atomic_load_n(&done,__ATOMIC_ACQUIRE)&&valid,"PASS real DLS returned");int envelope=0;for(size_t i=0;i+6<=body_size;i++)if(!memcmp(body+i,"\"SREE\"",6))envelope=1;check(envelope,"PASS DLS envelope");}
static void cycle(const unsigned char*bytes,size_t size,int status,int live){
 void*req=object(REQUEST_BYTES,request_vtable);check(count_refs(req)==1,"PASS request initial reference");
 check(cast(req,base_type,request_type,0)==req,"PASS original request RTTI");
 put_int(req,REQUEST_TYPE,0);put_int(req,REQUEST_HANDLING,0);
 const char*url="https://bf-offline.invalid/dls";assign_string((char*)req+REQUEST_URL,url,strlen(url));
 if(!live){put_int(req,REQUEST_TYPE,1);check(writer((void*)"a\0b",1,3,(char*)req+REQUEST_DATA)==3,"PASS original request binary vector writer");}
 else {bf_slice target;const char*external="https://external.invalid/dls";assign_string((char*)req+REQUEST_URL,external,strlen(external));check(!dls_target(req,&target),"PASS reject external fixture URL before dispatch");assign_string((char*)req+REQUEST_URL,url,strlen(url));put_int(req,REQUEST_TYPE,1);check(!dls_target(req,&target),"PASS reject unsupported fixture method");put_int(req,REQUEST_TYPE,0);}
 retain(req);check(count_refs(req)==2,"PASS request retained by pending owner");release(req);check(count_refs(req)==1,"PASS caller release leaves pending owner");
 if(live){real_dls(req);bytes=body;size=body_size;}
 void*res=object(RESPONSE_BYTES,response_vtable);put_ptr(res,RESPONSE_REQUEST,req);retain(req);release(req);check(count_refs(req)==1,"PASS response holds request after pending release");
 check(cast(res,base_type,response_type,0)==res,"PASS original response RTTI");
 size_t mid=size/2;check(writer((void*)bytes,1,mid,(char*)res+RESPONSE_DATA)==mid,"PASS native response write first chunk");check(writer((void*)(bytes+mid),1,size-mid,(char*)res+RESPONSE_DATA)==size-mid,"PASS native response write second chunk");
 put_int(res,RESPONSE_STATUS,status);put_int(res,RESPONSE_TRANSPORT_STATUS,status==200?0:1);*((unsigned char*)res+RESPONSE_SUCCEED)=status==200;
 if(status!=200){const char*err="Local request failure fixture";assign_string((char*)res+RESPONSE_ERROR,err,strlen(err));}
 void*q=allocate(ARRAY_BYTES);memset(q,0,ARRAY_BYTES);array_ctor(q);check(array_init(q)!=0&&array_count(q)==0,"PASS original CCArray initialized");
 add(q,res);check(array_count(q)==1&&count_refs(res)==2,"PASS native queue retains response");
 void*item=array_at(q,0);check(item==res&&cast(item,base_type,response_type,0)==res,"PASS native queue yields original response type");
 remove_at(q,0,1);check(array_count(q)==0&&count_refs(res)==1,"PASS queue removal leaves dispatcher ownership");
 char*begin=get_ptr(res,RESPONSE_DATA),*end=get_ptr(res,RESPONSE_DATA+sizeof(void*));check(begin&&end>=begin&&(size_t)(end-begin)==size&&!memcmp(begin,bytes,size),"PASS exact response payload after queue delivery");
 check(get_ptr(res,RESPONSE_REQUEST)==req&&get_int(res,RESPONSE_STATUS)==status&&*((unsigned char*)res+RESPONSE_SUCCEED)==(status==200),"PASS response status and retained request");
 retain(req);release(res);check(count_refs(req)==1,"PASS original response destructor released request exactly once");release(req);release(q);line("PASS original native request and queue destructors returned");
}
int main(int argc,char**argv){if(argc!=3&&argc!=5)_exit(10);void*cxx=load(argv[2]);void*game=load(argv[1]);
 allocate=own(cxx,"_Znwm",argv[2]);cast=own(cxx,"__dynamic_cast",argv[2]);assign_string=own(cxx,"_ZNSt6__ndk112basic_stringIcNS_11char_traitsIcEENS_9allocatorIcEEE6assignEPKcm",argv[2]);
 #define O(n) own(game,n,argv[1])
 construct=O("_ZN7cocos2d8CCObjectC2Ev");retain=O("_ZN7cocos2d8CCObject6retainEv");release=O("_ZN7cocos2d8CCObject7releaseEv");count_refs=O("_ZN7cocos2d8CCObject11retainCountEv");writer=O("_ZN7cocos2d9extension9writeDataEPvmmS1_");
 request_vtable=O("_ZTVN7cocos2d9extension13CCHttpRequestE");response_vtable=O("_ZTVN7cocos2d9extension14CCHttpResponseE");base_type=O("_ZTIN7cocos2d8CCObjectE");request_type=O("_ZTIN7cocos2d9extension13CCHttpRequestE");response_type=O("_ZTIN7cocos2d9extension14CCHttpResponseE");
 array_ctor=O("_ZN7cocos2d7CCArrayC1Ev");array_init=O("_ZN7cocos2d7CCArray4initEv");add=O("_ZN7cocos2d7CCArray9addObjectEPNS_8CCObjectE");array_at=O("_ZN7cocos2d7CCArray13objectAtIndexEj");array_count=O("_ZN7cocos2d7CCArray5countEv");remove_at=O("_ZN7cocos2d7CCArray19removeObjectAtIndexEjb");
 line("PASS exact original native symbols resolved");
 static const unsigned char binary[]={0x41,0,0xff,0x42,0,0x43,0x80};cycle(binary,sizeof(binary),200,0);cycle(binary,sizeof(binary),503,0);
 if(argc==5){start_server(argv[3],argv[4]);cycle(0,0,200,1);}
 line("CV39_NATIVE_RESPONSE_FIXTURE_PASS");_exit(0);
}
