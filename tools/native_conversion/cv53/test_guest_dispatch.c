/* Host fixture of the generated adapter, not actual Android game execution. */
#include <assert.h>
#include "route.c"
static unsigned calls,delivered;
static int reject_reply;
static int expected_kind;
static int32_t fixture(const bf_request_v1*req,bf_completion_v1 cb,void*ctx){
 ++calls;char target[128];assert(cv53_target(expected_kind,private_key,target,sizeof(target)));
 assert(req->method.size==3&&!memcmp(req->method.data,"GET",3));
 assert(req->target.size==strlen(target)&&!memcmp(req->target.data,target,req->target.size));
 assert(!req->body.size&&!req->header_count);
 const bf_header h={{"content-type",12},{"application/json",16}};
 const bf_response_v1 r={reject_reply?500:200,{"{}",2},&h,1};cb(ctx,&r);return BF_ACCEPTED;
}
static void receive(void*ctx,const bf_response_v1*r){assert(ctx==(void*)1);++delivered;if(reject_reply)assert(!r);else assert(r&&r->status==200&&r->body.size==2&&!memcmp(r->body.data,"{}",2));}
int main(void){memcpy(private_key,"local-1234567890abcdef1234567890abcdef",39);dispatch=fixture;const bf_request_v1 untrusted={{"POST",4},{"https://not-local.invalid/?token=not-forwarded",46},{"untrusted",9},NULL,0};
 for(int kind=CV53_LOOKUP;kind<=CV53_LOGIN;kind++){active_kind=expected_kind=kind;for(int bad=0;bad<2;bad++){reject_reply=bad;assert(guest_dispatch(&untrusted,receive,(void*)1)==BF_ACCEPTED);}}
 assert(calls==4&&delivered==4);active_kind=CV53_REJECT;assert(guest_dispatch(&untrusted,receive,(void*)1)==BF_INVALID);assert(calls==4&&delivered==4);puts("4 original adapter guest dispatch fixtures + invalid route rejection PASS");return 0;}
