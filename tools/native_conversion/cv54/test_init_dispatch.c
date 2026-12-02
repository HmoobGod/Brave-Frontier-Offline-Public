/* Generated adapter host fixture: original encrypted wire bytes are preserved,
 * callback payload may exceed the former 64 KiB mailbox. No live server here. */
#include <assert.h>
#include <sched.h>
#include "route.c"
static char *reply;
static size_t reply_len;
static unsigned calls, delivered;
static int reject;
static const char request[]="{\"F4q6i9xe\":{\"Hhgi79M1\":\"MfZyu1q9\",\"aV6cLn3v\":\"42\"},\"a3vSYuq2\":{\"Kn51uR4Y\":\"AAAAAAAAAAAAAAAAAAAAAA==\"}}";
static int32_t fixture(const bf_request_v1*r,bf_completion_v1 cb,void*ctx){
 ++calls;assert(r->method.size==4&&!memcmp(r->method.data,"POST",4));assert(r->target.size==sizeof("/bf/gme/action.php")-1&&!memcmp(r->target.data,"/bf/gme/action.php",r->target.size));assert(r->body.size==sizeof(request)-1&&!memcmp(r->body.data,request,r->body.size));assert(r->header_count==1&&r->headers[0].value.size==16&&!memcmp(r->headers[0].value.data,"application/json",16));
 bf_response_v1 resp={reject?403:200,{reply,reply_len},NULL,0};cb(ctx,&resp);return BF_ACCEPTED;
}
static void received(void*ctx,int status,const unsigned char*b,size_t n){++delivered;assert(ctx==(void*)42);if(reject){assert(status==0&&n==0);}else{assert(status==200&&n==reply_len&&!memcmp(b,reply,n));}}
int main(void){
 const char*pre="{\"F4q6i9xe\":{\"Hhgi79M1\":\"MfZyu1q9\",\"aV6cLn3v\":\"---\"},\"a3vSYuq2\":{\"Kn51uR4Y\":\"",*post="\"}}";size_t b64=7680000;reply_len=strlen(pre)+b64+strlen(post);reply=malloc(reply_len+1);assert(reply);memcpy(reply,pre,strlen(pre));memset(reply+strlen(pre),'A',b64);memcpy(reply+strlen(pre)+b64,post,strlen(post)+1);assert(cv54_envelope(reply,reply_len,1));
 memcpy(init_body,request,sizeof(request)-1);init_size=sizeof(request)-1;active_kind=CV54_INIT;dispatch=fixture;
 assert(bf_async_init(&mailbox,init_dispatch,received)==BF_ASYNC_OK);
 for(int bad=0;bad<2;bad++){reject=bad;assert(bf_async_submit(&mailbox,(void*)42)==BF_ASYNC_OK);int rc;while((rc=bf_async_pump(&mailbox))==0)sched_yield();assert(rc==1);}
 assert(calls==2&&delivered==2);active_kind=CV53_LOGIN;assert(init_dispatch(NULL,NULL,NULL)==BF_INVALID);active_kind=CV54_INIT;init_body[0]='!';assert(init_dispatch(NULL,NULL,NULL)==BF_INVALID);assert(calls==2);free(reply);puts("2 original Initialize dispatch/large mailbox fixtures + 2 invalid request checks PASS");return 0;
}
