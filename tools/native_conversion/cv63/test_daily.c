/* Host fixture for the generated route, never loads original native client. */
#include <assert.h>
#include <sched.h>
#include "route.c"
static unsigned checks;
#define CK(x) do{assert(x);++checks;}while(0)
static unsigned char payload[1356];
static int bad,calls,delivered;
static int32_t fixture(const bf_request_v1*r,bf_completion_v1 cb,void*ctx){
 ++calls;assert(r->method.size==4&&!memcmp(r->method.data,"POST",4));assert(r->target.size==sizeof(CV63_DAILY_PATH)-1&&!memcmp(r->target.data,CV63_DAILY_PATH,r->target.size));assert(r->body.size==8&&!memcmp(r->body.data,"user_id=",8));assert(r->header_count==1&&r->headers[0].value.size==33&&!memcmp(r->headers[0].value.data,"application/x-www-form-urlencoded",33));
 bf_response_v1 res={bad==2?503:200,{payload,bad==1?0:sizeof(payload)},NULL,0};cb(ctx,&res);return BF_ACCEPTED;
}
static void received(void*ctx,int status,const unsigned char*b,size_t n){++delivered;assert(ctx==(void*)42);assert(status==(bad?0:200));if(bad)assert(!n);else assert(n==sizeof(payload)&&!memcmp(b,payload,n));}
int main(int argc,char**argv){
 memset(payload,'A',sizeof(payload));memcpy(payload,"W3si",4);memcpy(payload+sizeof(payload)-4,"XQ==",4);
 if(argc==2){FILE*f=fopen(argv[1],"rb");assert(f);assert(fread(payload,1,sizeof(payload),f)==sizeof(payload)&&fgetc(f)==EOF);fclose(f);}
 const char*u="https://bf-offline.invalid" CV63_DAILY_PATH "?";const char*v="http://bf-offline.invalid" CV63_DAILY_PATH;
 CK(cv63_daily_request(u,strlen(u),"user_id=",8)==CV63_DAILY);CK(cv63_daily_request(v,strlen(v),"user_id=abc-09_",15)==CV63_DAILY);
 const char*badurl[]={"https://bf-offline.invalid.evil" CV63_DAILY_PATH,"https://bf-offline.invalid:443" CV63_DAILY_PATH,"https://bf-offline.invalid" CV63_DAILY_PATH "?x=1","https://bf-offline.invalid" CV63_DAILY_PATH "??","https://bf-offline.invalid" CV63_DAILY_PATH "#fragment","https://bf-offline.invalid/bf/gme/action/daily_login.php","https://bf-offline.invalid/bf/gme/action.php"};for(unsigned i=0;i<sizeof(badurl)/sizeof(*badurl);i++)CK(!cv63_daily_request(badurl[i],strlen(badurl[i]),"user_id=",8));
 const char*badbody[]={"","user_id","user_id=x&token=y","user_id=x%26token","user_id=x y","user_id=x\n","user_id=x=","other_id=x","user_id=x&"};for(unsigned i=0;i<sizeof(badbody)/sizeof(*badbody);i++)CK(!cv63_daily_request(u,strlen(u),badbody[i],strlen(badbody[i])));
 CK(!cv63_daily_request(u,strlen(u),NULL,8));unsigned char big[513];memset(big,'x',sizeof(big));memcpy(big,"user_id=",8);CK(!cv63_daily_request(u,strlen(u),big,sizeof(big)));CK(cv63_daily_request(u,strlen(u),big,512)==CV63_DAILY);
 for(int a=0;a<=12;a++)for(int b=0;b<=11;b++)for(int t=0;t<2;t++)for(int m=0;m<2;m++)for(int d=0;d<2;d++)CK(cv63_next(a,b,t,m,d)==cv59_next(a,b,t,m));
 for(int a=0;a<=12;a++)for(int t=0;t<2;t++)for(int m=0;m<2;m++)for(int d=0;d<2;d++)CK(cv63_next(a,CV63_DAILY,t,m,d)==(a==CV57_FEATURE&&m&&!d));
 CK(cv63_aux(CV63_DAILY)&&cv63_aux(CV59_MAINTENANCE)&&cv63_aux(CV58_TIME)&&!cv63_aux(CV57_FEATURE));
 bf_response_v1 r={200,{payload,sizeof(payload)},NULL,0};CK(cv63_daily_reply(&r));r.status=503;CK(!cv63_daily_reply(&r));r.status=200;r.body.size--;CK(!cv63_daily_reply(&r));r.body.size++;r.header_count=1;CK(!cv63_daily_reply(&r));r.header_count=0;unsigned char old=payload[20];payload[20]='&';CK(!cv63_daily_reply(&r));payload[20]=old;CK(!cv63_daily_reply(NULL));
 dispatch=fixture;active_kind=CV63_DAILY;memcpy(init_body,"user_id=",8);init_size=8;CK(bf_async_init(&mailbox,daily_dispatch,received)==BF_ASYNC_OK);
 for(bad=0;bad<3;bad++){CK(bf_async_submit(&mailbox,(void*)42)==BF_ASYNC_OK);int rc;while((rc=bf_async_pump(&mailbox))==0)sched_yield();CK(rc==1);}CK(calls==3&&delivered==3);active_kind=CV57_FEATURE;CK(daily_dispatch(NULL,NULL,NULL)==BF_INVALID);
 printf("%u daily request, reply, sequence and worker fixture checks PASS (%s)\n",checks,argc==2?"retained handler literal":"synthetic framing fixture");return 0;
}
