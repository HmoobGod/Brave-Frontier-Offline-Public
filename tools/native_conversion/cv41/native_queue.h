#ifndef BF_CV41_NATIVE_QUEUE_H
#define BF_CV41_NATIVE_QUEUE_H
#include "async_dls.h"
/* Single-flight owner-thread handoff to the original response dispatcher.
 * Caller must establish the exact ABI, original client and queue lifetime, and
 * exclusive admission of original requests. This API never touches a request
 * queue or dispatches a socket request. Success transfers the caller's existing
 * response reference to the original dispatcher; the array holds its own ref.
 * A post-commit unlock failure is terminal: do not release/retry the response.
 * Native methods must obey their verified no-throw contract on admitted inputs.
 */
typedef struct {
 bf_thread owner;
 void *queue,*mutex,*scheduler,*client;
 unsigned long *pending;
 int (*lock)(void*),(*unlock)(void*);
 unsigned (*count)(void*);
 void (*add)(void*,void*);
 _Bool (*paused)(void*,void*);
 void (*resume)(void*,void*);
} bf_native_queue;
enum { BF_QUEUE_OK=0,BF_QUEUE_INVALID=1,BF_QUEUE_WRONG_THREAD=2,
 BF_QUEUE_BUSY=3,BF_QUEUE_LOCK_FAILED=4,BF_QUEUE_UNLOCK_FAILED=5,
 BF_QUEUE_COMMITTED_UNCERTAIN=6 };
int bf_queue_publish(const bf_native_queue*,void* response);
#endif
