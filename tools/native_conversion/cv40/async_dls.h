#ifndef BF_CV40_ASYNC_DLS_H
#define BF_CV40_ASYNC_DLS_H
#include "bridge.h"
#ifdef BF_FREESTANDING_ANDROID
extern unsigned long pthread_self(void);
extern int pthread_equal(unsigned long,unsigned long),pthread_create(unsigned long*,const void*,void*(*)(void*),void*),pthread_detach(unsigned long);
typedef unsigned long bf_thread;
#else
#include <pthread.h>
typedef pthread_t bf_thread;
#endif
/* One outstanding local DLS. All public operations except the worker's callback
 * belong to the creating thread. Context and mailbox storage must outlive accepted
 * work. The exact CV14 bridge guarantees one callback for accepted requests
 * and none for rejected requests; no callback may arrive after retirement.
 * Initialize only once, or after explicit idle retirement. No timeout/reuse
 * while the bridge may still own the completion context. */
#define BF_DLS_CAP 65536u
typedef int32_t (*bf_dispatch_fn)(const bf_request_v1*,bf_completion_v1,void*);
typedef void (*bf_owner_delivery)(void*,int,const unsigned char*,size_t);
typedef struct {
 bf_thread owner;
 bf_dispatch_fn dispatch;
 bf_owner_delivery deliver;
 void *context;
 int busy, pumping, abandoned, completed, returned, dispatch_code, status;
 size_t size;
 unsigned char data[BF_DLS_CAP];
} bf_async_dls;
enum { BF_ASYNC_OK=0,BF_ASYNC_BUSY=1,BF_ASYNC_WRONG_THREAD=2,BF_ASYNC_INVALID=3,BF_ASYNC_THREAD_FAILED=4 };
int bf_async_init(bf_async_dls*,bf_dispatch_fn,bf_owner_delivery);
int bf_async_submit(bf_async_dls*,void* context);
/* Owner abandons only the client delivery, not the server transaction. The
 * caller must release its retained native request on this same owner thread.
 * The mailbox stays busy until the bridge retires; pump still returns 1 then. */
int bf_async_abandon(bf_async_dls*,void** retired_context);
/* Returns 1 on owner delivery, 0 pending/idle, -1 on wrong thread/reentry. */
int bf_async_pump(bf_async_dls*);
#endif
