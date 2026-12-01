/* Host unit tests of the independent admission code; no original game bytes. */
#include "route.c"
#include <assert.h>
#include <sys/wait.h>
#include <time.h>
static unsigned checks;
#define CHECK(x) do{if(!(x)){fprintf(stderr,"FAIL line %d: %s\n",__LINE__,#x);exit(1);}checks++;}while(0)
static unsigned char req[256],base[1024],vt[64],respvt[64];
static pthread_mutex_t reqmutex=PTHREAD_MUTEX_INITIALIZER,resmutex=PTHREAD_MUTEX_INITIALIZER;
static unsigned long reqref=1;static void *response;static unsigned qcount;static unsigned char copied[128];static size_t copied_n;static int target_paused=1;
static const char url[]="https://local.invalid/dls";
static const char full_url[]="https://local.invalid/dls?PARAM=abc%2F&TOKEN=x%3D&SECRET=";
static void request_url(const char*u){unsigned char*s=req+p[REQUEST_URL];size_t n=strlen(u),cap=(n+16)&~(size_t)15;memset(s,0,24);if(n<=22){s[0]=(unsigned char)(n*2);memcpy(s+1,u,n);}else{cap|=1;memcpy(s,&cap,8);memcpy(s+8,&n,8);memcpy(s+16,&u,8);}}
static void* fake_client(void){return base+16;}
static void* fake_director(void){return base+24;}
static void* fake_scheduler(void*d){assert(d==base+24);return base+32;}
static _Bool fake_init(void*c){return c==fake_client();}
static _Bool fake_paused(void*s,void*c){return s==base+32&&c==fake_client()&&target_paused;}
static void fake_resume(void*s,void*c){assert(s==base+32&&c==fake_client());target_paused=0;}
static unsigned fake_count(void*q){return q==base+40?0:qcount;}
static void fake_add(void*q,void*r){assert(q==base+48&&!qcount);response=r;qcount++;}
static void* fake_cast(const void*x,const void*a,const void*b,long d){(void)a;(void)b;(void)d;return (void*)x;}
static void* fake_alloc(size_t n){return calloc(1,n);}
static void fake_construct(void*x){assert(x);}
static void fake_retain(void*x){assert(x==req);reqref++;}
static void fake_release(void*x){assert(x==req&&reqref);reqref--;}
static unsigned fake_refs(void*x){return x==req?reqref:0;}
static size_t fake_writer(void*b,size_t sz,size_t n,void*dest){assert(dest&&sz==1&&n<=sizeof(copied));memcpy(copied,b,n);copied_n=n;return n;}
static int32_t fake_dispatch(const bf_request_v1*r,bf_completion_v1 cb,void*c){assert(r->method.size==3&&!memcmp(r->method.data,"GET",3)&&r->target.size==4&&!memcmp(r->target.data,"/dls",4));char bytes[]={1,0,2,3};bf_response_v1 res={200,{bytes,sizeof(bytes)},0,0};cb(c,&res);memset(bytes,0,sizeof(bytes));return BF_ACCEPTED;}
static void setup(void){
 uint64_t layout[PLAN_COUNT]={64,24,28,32,56,128,24,32,40,64,72,96,16,128,256,136,384,144,104,112,120,256};memcpy(p,layout,sizeof(p));
 memcpy(base+p[REQUEST_MUTEX],&reqmutex,sizeof(reqmutex));memcpy(base+p[RESPONSE_MUTEX],&resmutex,sizeof(resmutex));
 game_base=base;request_vtable=vt;response_vtable=respvt;put_ptr(req,0,vt+16);put_int(req,p[REQUEST_TYPE],0);put_int(req,p[REQUEST_HANDLING],0);
 strcpy(approved_url,url);request_url(full_url);
 put_ptr(req,p[REQUEST_TARGET],base+80);put_ptr(req,p[REQUEST_SELECTOR],base+88);put_ptr(base,p[REQUEST_QUEUE],base+40);put_ptr(base,p[RESPONSE_QUEUE],base+48);
 get_client=fake_client;director=fake_director;get_scheduler=fake_scheduler;init_client=fake_init;paused=fake_paused;resume=fake_resume;count=fake_count;add=fake_add;cast_object=fake_cast;allocate=fake_alloc;construct=fake_construct;retain=fake_retain;release=fake_release;refs=fake_refs;writer=fake_writer;dispatch=fake_dispatch;configured=1;
 Java_org_bravefrontier_cv29adapter_NativeRoute_arm(0,0);
}
static void expect_stop(int kind){pid_t child=fork();CHECK(child>=0);if(!child){switch(kind){case 0:armed=0;break;case 1:put_int(req,p[REQUEST_TYPE],1);break;case 2:approved_url[0]='X';break;case 3:put_ptr(req,p[REQUEST_TARGET],0);break;case 4:admitted=1;break;case 5:put_ptr(req,0,0);break;case 6:closing=1;break;case 7:put_int(req,p[REQUEST_HANDLING],1);break;case 8:put_ptr(req,p[REQUEST_DATA],base+1);break;case 9:request_url("https://local.invalid/dls?PARAM=x&TOKEN=x");break;}route_send(fake_client(),req);_exit(99);}int status;CHECK(waitpid(child,&status,0)==child&&WIFEXITED(status)&&WEXITSTATUS(status)==74);}
int main(void){setup();CHECK(plan_valid());uint64_t old=p[RESPONSE_BYTES];p[RESPONSE_BYTES]=16;CHECK(!plan_valid());p[RESPONSE_BYTES]=old;CHECK(classify_url(req)==DLS_MATCH);
 CHECK(approved_base_valid(url));
 CHECK(!approved_base_valid("https://https://local.invalid/dls"));
 CHECK(!approved_base_valid("http://local.invalid/dls"));
 CHECK(!approved_base_valid("https://local.invalid/dls?"));
 CHECK(!approved_base_valid("https://local.invalid:443/dls"));
 CHECK(!approved_base_valid("https://user@local.invalid/dls"));
 CHECK(!approved_base_valid("https://local..invalid/dls"));
 CHECK(!approved_base_valid("https:///dls"));
 const struct { const char *url; int result; } categories[]={
  {"http://local.invalid/dls?PARAM=x&TOKEN=x&SECRET=x",DLS_SCHEME},
  {"https://https://local.invalid/dls?PARAM=x&TOKEN=x&SECRET=x",DLS_AUTHORITY},
  {"https://other.invalid/dls?PARAM=x&TOKEN=x&SECRET=x",DLS_AUTHORITY},
  {"https://local.invalid/other?PARAM=x&TOKEN=x&SECRET=x",DLS_PATH},
  {"https://local.invalid/dls/extra?PARAM=x&TOKEN=x&SECRET=x",DLS_PATH},
  {"https://local.invalid/dls",DLS_BOUNDARY},
  {"https://local.invalid/dls#fragment",DLS_BOUNDARY},
  {"https://local.invalid/dls?PARAM=x&TOKEN=x",DLS_QUERY}};
 for(size_t i=0;i<sizeof(categories)/sizeof(*categories);i++){request_url(categories[i].url);CHECK(classify_url(req)==categories[i].result);}
 strcpy(approved_url,"https://https://local.invalid/dls");request_url(full_url);CHECK(classify_url(req)==DLS_PLAN);strcpy(approved_url,url);
 const char* accepted[]={"https://local.invalid/dls?TOKEN=&SECRET=xx&PARAM=x", "https://local.invalid/dls?PARAM=a%2b%3D&TOKEN=b+c/=&SECRET=z", "https://local.invalid/dls?PARAM=&TOKEN=&SECRET="};
 const char* rejected[]={"https://local.invalid/dls", "https://local.invalid/dls?", "https://local.invalid/dls/extra?PARAM=x&TOKEN=x&SECRET=x", "https://local.invalid.evil/dls?PARAM=x&TOKEN=x&SECRET=x", "https://local.invalid/dls?PARAM=x&TOKEN=x&SECRET=x#fragment", "https://local.invalid/dls?PARAM=x&TOKEN=x&SECRET=x&", "https://local.invalid/dls?PARAM=x&PARAM=y&TOKEN=x&SECRET=x", "https://local.invalid/dls?PARAM=x&TOKEN=x&SECRET=x&extra=1", "https://local.invalid/dls?PARAM=x&TOKEN=x&SECRET=%ZZ", "https://local.invalid/dls?PARAM=x&TOKEN=x&SECRET=%", "https://local.invalid/dls?PARAM=x&TOKEN=x&SECRET=x y", "https://local.invalid/dls?PARAM=x&TOKEN=x&secret=x", "https://local.invalid/dls?PARAM=x&TOKEN=x", "https://local.invalid/dls?PARAM=x&TOKEN=x&SECRET", "https://local.invalid/dls?PARAM=x&TOKEN=x&SECRET=x?x", "https://local.invalid/dls?PARAM=x&TOKEN=x&SECRET=x\\x", "http://local.invalid/dls?PARAM=x&TOKEN=x&SECRET=x", "https://user@local.invalid/dls?PARAM=x&TOKEN=x&SECRET=x"};
 for(size_t i=0;i<sizeof(accepted)/sizeof(*accepted);i++){request_url(accepted[i]);CHECK(classify_url(req)==DLS_MATCH);}
 for(size_t i=0;i<sizeof(rejected)/sizeof(*rejected);i++){request_url(rejected[i]);CHECK(classify_url(req)!=DLS_MATCH);}
 request_url(full_url);size_t big=8193;memcpy(req+p[REQUEST_URL]+8,&big,8);CHECK(classify_url(req)==DLS_STRING);request_url(full_url);size_t cap=1;memcpy(req+p[REQUEST_URL],&cap,8);CHECK(classify_url(req)==DLS_STRING);request_url(full_url);
 for(int i=0;i<10;i++)expect_stop(i);
 route_send(fake_client(),req);CHECK(admitted==1&&reqref==2&&!response);fake_release(req);CHECK(reqref==1);
 for(int i=0;i<1000&&!published;i++){Java_org_bravefrontier_cv29adapter_NativeRoute_pump(0,0);struct timespec t={0,1000000};nanosleep(&t,0);}
 CHECK(published==1&&response&&qcount==1&&!target_paused);CHECK(reqref==1&&at(response,p[RESPONSE_REQUEST])==req);CHECK(integer(response,p[RESPONSE_STATUS])==200&&*((unsigned char*)response+p[RESPONSE_SUCCEED])==1);CHECK(copied_n==4&&!memcmp(copied,"\1\0\2\3",4));
 free(response);response=0;qcount=0;*(unsigned long*)(base+p[PENDING])=0;target_paused=1;fake_release(req);
 Java_org_bravefrontier_cv29adapter_NativeRoute_afterFrame(0,0);CHECK(published==2&&reqref==0);Java_org_bravefrontier_cv29adapter_NativeRoute_retire(0,0);CHECK(closing==1);
 printf("PASS: %u CV44 route admission/query/owner publication checks (host fixtures)\n",checks);return 0;
}
