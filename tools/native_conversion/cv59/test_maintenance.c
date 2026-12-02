/* Exact generated native route fixture. No original game or owner save is loaded. */
#include <assert.h>
#include <sched.h>
#include <sys/wait.h>
#include "route.c"
static unsigned checks;
#define CK(x) do{assert(x);++checks;}while(0)
static int calls,delivered,bad;
static int32_t fixture(const bf_request_v1*r,bf_completion_v1 cb,void*ctx){
 ++calls;const char*path="/bf/gme/maintenanceClient.php";assert(r->method.size==3&&!memcmp(r->method.data,"GET",3));assert(r->target.size==strlen(path)&&!memcmp(r->target.data,path,strlen(path)));assert(!r->body.size&&!r->header_count);
 const bf_response_v1 res={bad==2?503:200,{bad==1?"x":NULL,bad==1?1u:0u},NULL,0};cb(ctx,&res);return BF_ACCEPTED;
}
static void received(void*ctx,int status,const unsigned char*b,size_t n){(void)b;++delivered;assert(ctx==(void*)42);assert(status==(bad?0:200)&&n==0);}
static unsigned char response[256],dummy;
static _Alignas(pthread_mutex_t) unsigned char game[256];
static pthread_mutex_t response_mutex=PTHREAD_MUTEX_INITIALIZER;
static unsigned long pending;
static void*published_response;
static int writes,constructs,retains,releases;
static void*new_response(size_t n){assert(n==sizeof(response));return response;}
static void make_response(void*r){assert(r==response);++constructs;}
static void retain_request(void*r){assert(r==&dummy);++retains;}
static void release_request(void*r){assert(r==&dummy);++releases;}
static size_t copy_bytes(void*b,size_t size,size_t n,void*v){(void)b;(void)v;assert(size==1);++writes;return n;}
static unsigned empty_count(void*q){assert(q==&dummy);return 0;}
static void add_response(void*q,void*r){assert(q==&dummy&&r==response);published_response=r;}
static _Bool paused_client(void*s,void*c){return s==&dummy&&c==&dummy;}
static void resume_client(void*s,void*c){assert(s==&dummy&&c==&dummy);}
static void*own_client(void){return &dummy;}
static int child_status(int kind,size_t n){pid_t child=fork();assert(child>=0);if(!child){active_kind=kind;deliver(&dummy,200,(const unsigned char*)"x",n);_exit(0);}int st=0;assert(waitpid(child,&st,0)==child);return WIFEXITED(st)?WEXITSTATUS(st):-1;}
int main(void){
 char u[256];const char*origins[]={"https://bf-offline.invalid","http://bf-offline.invalid"};
 for(unsigned i=0;i<2;i++){snprintf(u,sizeof(u),"%s/bf/gme/maintenanceClient.php",origins[i]);CK(cv59_startup_get(u,strlen(u))==CV59_MAINTENANCE);strcat(u,"?");CK(cv59_startup_get(u,strlen(u))==CV59_MAINTENANCE);strcat(u,"bad=1");CK(!cv59_startup_get(u,strlen(u)));CK(strstr(cv59_rejection(u,strlen(u)),"maintenance GET"));}
 const char*bad_urls[]={"https://bf-offline.invalid.evil/bf/gme/maintenanceClient.php?","https://bf-offline.invalid:443/bf/gme/maintenanceClient.php?","https://bf-offline.invalid/bf/gme/maintenanceClient.php??","https://bf-offline.invalid/bf/gme/maintenanceClient.php#x","https://bf-offline.invalid/bf/gme/%6daintenanceClient.php","https://bf-offline.invalid/bf/gme/maintenanceClient.php/"};for(unsigned i=0;i<sizeof(bad_urls)/sizeof(*bad_urls);i++)CK(!cv59_startup_get(bad_urls[i],strlen(bad_urls[i])));
 for(int a=0;a<=11;a++)for(int b=0;b<=10;b++)for(int t=0;t<2;t++)CK(cv59_next(a,b,t,0)==cv58_next(a,b,t)&&cv59_next(a,b,t,1)==cv58_next(a,b,t));
 for(int a=0;a<=11;a++){CK(cv59_next(a,CV59_MAINTENANCE,0,0)==(a==CV57_FEATURE));CK(!cv59_next(a,CV59_MAINTENANCE,0,1));}
 CK(cv59_aux(CV59_MAINTENANCE)&&cv59_aux(CV58_TIME)&&!cv59_aux(CV57_FEATURE));
 bf_response_v1 res={200,{NULL,0},NULL,0};CK(cv59_maintenance_reply(&res));res.body.data="x";res.body.size=1;CK(!cv59_maintenance_reply(&res));res.body.size=0;res.status=404;CK(!cv59_maintenance_reply(&res));res.status=200;res.header_count=1;CK(!cv59_maintenance_reply(&res));CK(!cv59_maintenance_reply(NULL));
 dispatch=fixture;active_kind=CV59_MAINTENANCE;CK(bf_async_init(&mailbox,maintenance_dispatch,received)==BF_ASYNC_OK);
 for(bad=0;bad<3;bad++){CK(bf_async_submit(&mailbox,(void*)42)==BF_ASYNC_OK);int rc;while((rc=bf_async_pump(&mailbox))==0)sched_yield();CK(rc==1);}CK(calls==3&&delivered==3);active_kind=CV57_FEATURE;CK(maintenance_dispatch(NULL,NULL,NULL)==BF_INVALID);
 /* Actual generated deliver function with disposable native ABI fixtures. */
 p[REQUEST_MUTEX]=0;p[REQUEST_QUEUE]=64;p[RESPONSE_QUEUE]=80;p[RESPONSE_BYTES]=sizeof(response);p[RESPONSE_REQUEST]=16;p[RESPONSE_SUCCEED]=24;p[RESPONSE_DATA]=32;p[RESPONSE_STATUS]=64;p[RESPONSE_TRANSPORT]=68;p[VTABLE_HEADER]=16;
 CK(pthread_mutex_init((pthread_mutex_t*)game,NULL)==0);put_ptr(game,p[REQUEST_QUEUE],&dummy);put_ptr(game,p[RESPONSE_QUEUE],&dummy);game_base=game;client=&dummy;get_client=own_client;count=empty_count;
 allocate=new_response;construct=make_response;retain=retain_request;release=release_request;writer=copy_bytes;response_vtable=response;
 queue=(bf_native_queue){pthread_self(),&dummy,&response_mutex,&dummy,&dummy,&pending,(int(*)(void*))pthread_mutex_lock,(int(*)(void*))pthread_mutex_unlock,empty_count,add_response,paused_client,resume_client};armed=1;active_kind=CV59_MAINTENANCE;
 CK(child_status(CV57_FEATURE,0)==74);CK(child_status(CV59_MAINTENANCE,1)==74);
 deliver(&dummy,200,NULL,0);CK(writes==0&&constructs==1&&retains==1&&releases==1);CK(published_response==response&&pending==1&&published==1);CK(integer(response,p[RESPONSE_STATUS])==200&&response[p[RESPONSE_SUCCEED]]==1);CK(at(response,p[RESPONSE_REQUEST])==&dummy);
 pending=0;completed_kind=CV57_FEATURE;admitted=1;maintenance_seen=1;mailbox.owner=pthread_self();Java_org_bravefrontier_cv29adapter_NativeRoute_afterFrame(NULL,NULL);CK(completed_kind==CV57_FEATURE&&published==2&&!admitted);CK(pthread_mutex_destroy((pthread_mutex_t*)game)==0);
 printf("%u maintenance GET, preservation and empty native response fixture checks PASS\n",checks);return 0;
}
