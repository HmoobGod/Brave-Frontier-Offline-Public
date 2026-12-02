/* Independent fixture: verify real-route dispatch shape; not a game runtime. */
#include <assert.h>
#include <sched.h>
#include "route.c"
static char req[512],reply[512];static size_t req_n,reply_n;static unsigned calls,delivered;static int reject;
static int32_t fixture(const bf_request_v1*r,bf_completion_v1 cb,void*ctx){
 ++calls;
 if(active_kind==CV57_FEATURE){assert(r->method.size==3&&!memcmp(r->method.data,"GET",3));assert(r->target.size==sizeof("/bf/gme/featureCheck.php")-1&&!memcmp(r->target.data,"/bf/gme/featureCheck.php",r->target.size));assert(!r->body.size&&!r->header_count);}
 else{assert(r->method.size==4&&!memcmp(r->method.data,"POST",4));assert(r->target.size==sizeof("/bf/gme/action.php")-1&&!memcmp(r->target.data,"/bf/gme/action.php",r->target.size));assert(r->body.size==req_n&&!memcmp(r->body.data,req,req_n));assert(r->header_count==1);}
 const bf_header h={{"content-type",12},{"application/json",16}};bf_response_v1 response={reject?403:200,{reply,reply_n},&h,1};cb(ctx,&response);return BF_ACCEPTED;
}
static void received(void*ctx,int status,const unsigned char*b,size_t n){++delivered;assert(ctx==(void*)42);if(reject){assert(status==0&&n==0);}else assert(status==200&&n==reply_n&&!memcmp(b,reply,n));}
static size_t env(char *b,size_t n,const char *id,int response){int z=snprintf(b,n,"{\"F4q6i9xe\":{\"Hhgi79M1\":\"%s\",\"aV6cLn3v\":\"%s\"},\"a3vSYuq2\":{\"Kn51uR4Y\":\"AAAAAAAAAAAAAAAAAAAAAA==\"}}",id,response?"---":"42");assert(z>0&&(size_t)z<n);return (size_t)z;}
int main(void){
 dispatch=fixture;const int kinds[]={CV57_FEATURE,CV57_NAME,CV57_CREATE,CV57_SKIP,CV57_UPDATE};const char*ids[]={0,"TA4MnZX8","uV6yH5MX","d36DaiJl","T1nCVvx4"};
 for(int i=0;i<5;i++){active_kind=kinds[i];if(i==0){strcpy(reply,"{\"tutorial_skip\":1,\"bb_timer\":1000}");reply_n=strlen(reply);}else{req_n=env(req,sizeof(req),ids[i],0);reply_n=env(reply,sizeof(reply),ids[i],1);memcpy(init_body,req,req_n);init_size=req_n;}
 assert(bf_async_init(&mailbox,i?init_dispatch:feature_dispatch,received)==BF_ASYNC_OK);for(int bad=0;bad<2;bad++){reject=bad;assert(bf_async_submit(&mailbox,(void*)42)==BF_ASYNC_OK);int rc;while((rc=bf_async_pump(&mailbox))==0)sched_yield();assert(rc==1);}}
 assert(calls==10&&delivered==10);active_kind=CV57_SKIP;assert(feature_dispatch(NULL,NULL,NULL)==BF_INVALID);active_kind=CV57_FEATURE;assert(init_dispatch(NULL,NULL,NULL)==BF_INVALID);assert(calls==10);puts("10 tutorial dispatch fixtures + 2 invalid dispatch checks PASS");return 0;
}
