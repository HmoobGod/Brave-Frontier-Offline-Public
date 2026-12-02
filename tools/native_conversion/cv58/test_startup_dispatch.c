/* Host-only fixtures of exact generated route. Not Android/native gameplay. */
#include <assert.h>
#include <sched.h>
#include "route.c"
static int rejected,calls,delivered;
static const char *reply;
static int32_t fixture(const bf_request_v1*r,bf_completion_v1 cb,void*ctx){
 ++calls;const char*p=active_kind==CV58_TIME?"/bf/gme/action/getServerTime.php":"/bf/gme/featureCheck.php";
 assert(r->method.size==3&&!memcmp(r->method.data,"GET",3));assert(r->target.size==strlen(p)&&!memcmp(r->target.data,p,strlen(p)));assert(!r->body.size&&!r->header_count);
 const bf_header h={{"content-type",12},{"application/json",16}};
 bf_response_v1 response={200,{reply,strlen(reply)},active_kind==CV58_TIME?NULL:&h,active_kind==CV58_TIME?0:1};cb(ctx,&response);return BF_ACCEPTED;
}
static void received(void*ctx,int status,const unsigned char*b,size_t n){++delivered;assert(ctx==(void*)42);if(rejected)assert(!status&&!n);else assert(status==200&&n==strlen(reply)&&!memcmp(b,reply,n));}
int main(void){
 dispatch=fixture;const int kinds[]={CV57_FEATURE,CV58_TIME};
 for(int i=0;i<2;i++){active_kind=kinds[i];assert(bf_async_init(&mailbox,i?time_dispatch:feature_dispatch,received)==BF_ASYNC_OK);
 for(int bad=0;bad<2;bad++){rejected=bad;reply=i?(bad?"not a time":"1796173500"):(bad?"{\"tutorial_skip\":0}":"{\"tutorial_skip\":1}");assert(bf_async_submit(&mailbox,(void*)42)==BF_ASYNC_OK);int rc;while((rc=bf_async_pump(&mailbox))==0)sched_yield();assert(rc==1);}}
 assert(calls==4&&delivered==4);active_kind=CV57_FEATURE;assert(time_dispatch(NULL,NULL,NULL)==BF_INVALID);active_kind=CV58_TIME;assert(feature_dispatch(NULL,NULL,NULL)==BF_INVALID);assert(calls==4);
 puts("4 startup GET dispatch fixtures + 2 invalid dispatch checks PASS");return 0;
}
