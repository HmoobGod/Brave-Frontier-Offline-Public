#include "async_dls.h"
#ifdef BF_FREESTANDING_ANDROID
extern void *memcpy(void*,const void*,size_t),*memset(void*,int,size_t);
#else
#include <string.h>
#endif
static int owner(bf_async_dls *m){return m&&pthread_equal(m->owner,pthread_self());}
static void finish(void *arg,const bf_response_v1 *r){
 bf_async_dls *m=arg;int expected=0;
 if(!__atomic_compare_exchange_n(&m->completed,&expected,1,0,__ATOMIC_ACQ_REL,__ATOMIC_ACQUIRE))return;
 m->status=0;m->size=0;
 if(r&&r->status>=100&&r->status<=599&&r->body.size<=BF_DLS_CAP&&(!r->body.size||r->body.data)){
  m->status=r->status;m->size=r->body.size;
  if(m->size)memcpy(m->data,r->body.data,m->size);
 }
 __atomic_store_n(&m->completed,2,__ATOMIC_RELEASE);
}
static void *worker(void *arg){
 bf_async_dls *m=arg;
 const bf_request_v1 req={{"GET",3},{"/dls",4},{0,0},0,0};
 int rc=m->dispatch(&req,finish,m);m->dispatch_code=rc;
 if(rc!=BF_ACCEPTED)finish(m,0);
 __atomic_store_n(&m->returned,1,__ATOMIC_RELEASE);
 return 0;
}
int bf_async_init(bf_async_dls *m,bf_dispatch_fn dispatch,bf_owner_delivery deliver){
 if(!m||!dispatch||!deliver)return BF_ASYNC_INVALID;
 memset(m,0,sizeof(*m));m->owner=pthread_self();m->dispatch=dispatch;m->deliver=deliver;return BF_ASYNC_OK;
}
int bf_async_submit(bf_async_dls *m,void *context){
 if(!owner(m))return BF_ASYNC_WRONG_THREAD;
 if(m->busy||m->pumping)return BF_ASYNC_BUSY;
 m->busy=1;m->context=context;m->abandoned=0;m->size=0;m->status=0;m->dispatch_code=BF_INTERNAL;
 __atomic_store_n(&m->completed,0,__ATOMIC_RELAXED);__atomic_store_n(&m->returned,0,__ATOMIC_RELAXED);
 bf_thread t;if(pthread_create(&t,0,worker,m)){m->busy=0;m->context=0;return BF_ASYNC_THREAD_FAILED;}
 /* Worker does not access mailbox after publishing returned. A failed detach is
  * a thread-resource issue, not a reason to fabricate or retry a request. */
 (void)pthread_detach(t);return BF_ASYNC_OK;
}
int bf_async_abandon(bf_async_dls *m,void **retired_context){
 if(!owner(m))return BF_ASYNC_WRONG_THREAD;
 if(!retired_context||!m->busy||m->pumping||m->abandoned)return BF_ASYNC_INVALID;
 *retired_context=m->context;m->context=0;m->abandoned=1;return BF_ASYNC_OK;
}
int bf_async_pump(bf_async_dls *m){
 if(!owner(m)||m->pumping)return -1;
 if(!m->busy||!__atomic_load_n(&m->returned,__ATOMIC_ACQUIRE)||__atomic_load_n(&m->completed,__ATOMIC_ACQUIRE)!=2)return 0;
 m->pumping=1;
 int status=m->dispatch_code==BF_ACCEPTED?m->status:0;
 if(!m->abandoned)m->deliver(m->context,status,m->data,status?m->size:0);
 m->context=0;
 m->pumping=0;m->busy=0;return 1;
}
