/* Synthetic envelope/worker fixtures; no original client or game state. */
#include <assert.h>
#include <sched.h>
#include "route.c"
static unsigned checks;
#define CK(x) do {assert(x);++checks;} while(0)
static const int kinds[]={CV64_USER,CV64_LIGHT,CV64_BADGE,CV64_CONTROL};
static const char* ids[]={"cTZ3W2JG","ynB7X5P9","nJ3A7qFp","uYF93Mhc"};
static const char* leaves[]={"1TU6SdK4","caY41fXg","4ncik5o3","zn2k8Zox"};
static char reqbuf[256],respbuf[256];
static unsigned calls,delivered,which;
static int bad;
static size_t envelope(char*b,const char*id,int response){
 int n=snprintf(b,256,"{\"F4q6i9xe\":{\"Hhgi79M1\":\"%s\",\"aV6cLn3v\":\"%s\"},\"a3vSYuq2\":{\"Kn51uR4Y\":\"AAAAAAAAAAAAAAAAAAAAAA==\"}}",id,response?"---":"1");
 assert(n>0&&n<256);return (size_t)n;
}
static int32_t fixture(const bf_request_v1*r,bf_completion_v1 cb,void*ctx){
 ++calls;assert(r->method.size==4&&!memcmp(r->method.data,"POST",4));
 assert(r->target.size==sizeof("/bf/gme/action.php")-1&&!memcmp(r->target.data,"/bf/gme/action.php",r->target.size));
 assert(r->body.size==strlen(reqbuf)&&!memcmp(r->body.data,reqbuf,r->body.size));
 assert(r->header_count==1&&r->headers[0].value.size==16&&!memcmp(r->headers[0].value.data,"application/json",16));
 size_t n=envelope(respbuf,ids[bad==1?(which+1)%4:which],1);
 bf_response_v1 reply={bad==2?503:200,{respbuf,n},NULL,0};cb(ctx,&reply);return BF_ACCEPTED;
}
static void received(void*ctx,int status,const unsigned char*b,size_t n){
 ++delivered;assert(ctx==(void*)42);assert(status==(bad?0:200));
 if(bad)assert(!n);else assert(n==strlen(respbuf)&&!memcmp(b,respbuf,n));
}
int main(void){
 for(unsigned i=0;i<4;i++){
  size_t n=envelope(reqbuf,ids[i],0);char u[128];
  const char* prefixes[]={"https://bf-offline.invalid/actionSymbol/","http://bf-offline.invalid/bf/gme/actionSymbol/"};
  for(unsigned j=0;j<2;j++){
   snprintf(u,sizeof(u),"%s%s.php",prefixes[j],leaves[i]);
   CK(cv57_game_kind(u,strlen(u),reqbuf,n)==kinds[i]);
   snprintf(u,sizeof(u),"%s%s.php",prefixes[j],leaves[(i+1)%4]);
   CK(!cv57_game_kind(u,strlen(u),reqbuf,n));
  }
  const char* canonical="https://bf-offline.invalid/bf/gme/action.php";
  CK(cv57_game_kind(canonical,strlen(canonical),reqbuf,n)==kinds[i]);
  const char* wrong="https://bf-offline.invalid.evil/bf/gme/action.php";
  CK(!cv57_game_kind(wrong,strlen(wrong),reqbuf,n));
  CK(!cv57_game_kind(canonical,strlen(canonical),reqbuf,n-1));
  CK(cv57_game(kinds[i]));
  size_t z=envelope(respbuf,ids[i],1);bf_response_v1 r={200,{respbuf,z},NULL,0};
  CK(cv57_game_reply(kinds[i],&r));CK(!cv57_game_reply(kinds[(i+1)%4],&r));
 }
 for(int a=0;a<=12;a++)for(int b=0;b<=12;b++)for(int t=0;t<2;t++)for(int m=0;m<2;m++)for(int d=0;d<2;d++)
   CK(cv64_next(a,b,t,m,d)==cv63_next(a,b,t,m,d));
 CK(cv64_next(CV57_CREATE,CV64_USER,0,0,0));
 CK(cv64_next(CV64_USER,CV64_USER,0,0,0));
 CK(cv64_next(CV64_USER,CV64_LIGHT,0,0,0));
 CK(cv64_next(CV64_LIGHT,CV57_SKIP,0,0,0));
 CK(cv64_next(CV64_LIGHT,CV54_INIT,0,0,0));
 CK(cv64_next(CV57_FEATURE,CV64_BADGE,0,1,1));
 CK(cv64_next(CV64_BADGE,CV64_CONTROL,0,1,1));
 CK(cv64_next(CV64_CONTROL,CV64_LIGHT,0,1,1));
 CK(!cv64_next(CV57_FEATURE,CV64_BADGE,0,1,0));
 for(int a=0;a<=CV53_LOGIN;a++)for(unsigned i=0;i<4;i++)CK(!cv64_next(a,kinds[i],0,1,1));
 dispatch=fixture;CK(bf_async_init(&mailbox,init_dispatch,received)==BF_ASYNC_OK);
 for(which=0;which<4;which++){
  active_kind=kinds[which];init_size=envelope(reqbuf,ids[which],0);memcpy(init_body,reqbuf,init_size);
  for(bad=0;bad<3;bad++){CK(bf_async_submit(&mailbox,(void*)42)==BF_ASYNC_OK);int rc;while((rc=bf_async_pump(&mailbox))==0)sched_yield();CK(rc==1);}
 }
 CK(calls==12&&delivered==12);
 printf("%u account route, preserved sequence and synthetic worker checks PASS\n",checks);
 return 0;
}
