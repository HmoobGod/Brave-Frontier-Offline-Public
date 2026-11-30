#include "async_dls.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <time.h>
static bf_async_dls box;static int checks,delivered,mode,status;static size_t size;static unsigned char got[8];static int gate,entered;static bf_completion_v1 deferred;static void *deferred_ctx;
#define OK(x) do{assert(x);checks++;}while(0)
static void pause_ms(void){struct timespec t={0,1000000};nanosleep(&t,0);}
static void await(int *flag){for(int i=0;i<5000&&!__atomic_load_n(flag,__ATOMIC_ACQUIRE);i++)pause_ms();assert(__atomic_load_n(flag,__ATOMIC_ACQUIRE));}
static int32_t dispatch(const bf_request_v1*r,bf_completion_v1 cb,void*ctx){
 assert(r->method.size==3&&!memcmp(r->method.data,"GET",3)&&r->target.size==4&&!memcmp(r->target.data,"/dls",4));
 assert(!pthread_equal(pthread_self(),box.owner));
 if(mode==1){deferred=cb;deferred_ctx=ctx;__atomic_store_n(&entered,1,__ATOMIC_RELEASE);return BF_ACCEPTED;}
 if(mode==2)return BF_NOT_READY;
 unsigned char bytes[]={1,0,255,2};bf_response_v1 res={mode==3?503:200,{bytes,mode==4?BF_DLS_CAP+1:sizeof(bytes)},0,0};
 cb(ctx,&res);memset(bytes,0,sizeof bytes);cb(ctx,0);
 if(mode==5){__atomic_store_n(&entered,1,__ATOMIC_RELEASE);await(&gate);}
 return BF_ACCEPTED;
}
static void delivery(void*ctx,int s,const unsigned char *p,size_t n){
 assert(ctx==&box&&pthread_equal(pthread_self(),box.owner));assert(bf_async_pump(&box)==-1&&bf_async_submit(&box,&box)==BF_ASYNC_BUSY);status=s;size=n;assert(n<=sizeof got);memcpy(got,p,n);delivered++;
}
static void *wrong(void *unused){(void)unused;assert(bf_async_submit(&box,&box)==BF_ASYNC_WRONG_THREAD&&bf_async_pump(&box)==-1);return 0;}
static void pump(void){for(int i=0;i<5000;i++){if(bf_async_pump(&box)==1)return;pause_ms();}assert(0);}
int main(void){
 OK(bf_async_init(0,dispatch,delivery)==BF_ASYNC_INVALID);OK(bf_async_init(&box,dispatch,delivery)==0);OK(!bf_async_pump(&box));
 pthread_t t;OK(!pthread_create(&t,0,wrong,0));OK(!pthread_join(t,0));
 for(mode=0;mode<=5;mode++){
  entered=gate=0;int before=delivered;
  OK(bf_async_submit(&box,&box)==0);OK(bf_async_submit(&box,&box)==BF_ASYNC_BUSY);OK(delivered==before);
  if(mode==1){await(&entered);OK(!bf_async_pump(&box));unsigned char b[]={1,0,255,2};bf_response_v1 r={200,{b,4},0,0};deferred(deferred_ctx,&r);memset(b,0,4);}
  if(mode==5){await(&entered);OK(!bf_async_pump(&box));__atomic_store_n(&gate,1,__ATOMIC_RELEASE);}
  pump();OK(delivered==before+1);OK(!bf_async_pump(&box));
  if(mode==2||mode==4){OK(status==0);OK(size==0);}else{OK(status==(mode==3?503:200));OK(size==4&&!memcmp(got,"\1\0\377\2",4));}
 }
 mode=1;entered=0;int before=delivered;void*retired=0;
 OK(bf_async_abandon(&box,&retired)==BF_ASYNC_INVALID);
 OK(bf_async_submit(&box,&box)==0);await(&entered);
 OK(bf_async_abandon(&box,&retired)==0&&retired==&box);
 OK(bf_async_abandon(&box,&retired)==BF_ASYNC_INVALID);
 OK(bf_async_submit(&box,&box)==BF_ASYNC_BUSY);
 OK(!bf_async_pump(&box));
 bf_response_v1 late={200,{"late",4},0,0};deferred(deferred_ctx,&late);pump();
 OK(delivered==before);OK(!bf_async_pump(&box));
 mode=0;OK(bf_async_submit(&box,&box)==0);pump();OK(delivered==before+1);
 printf("PASS %d async owner mailbox checks\n",checks);return 0;
}
