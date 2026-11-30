#include "native_queue.h"
int bf_queue_publish(const bf_native_queue*q,void*response){
 if(!q||!response||!q->queue||!q->mutex||!q->scheduler||!q->client||!q->pending||!q->lock||!q->unlock||!q->count||!q->add||!q->paused||!q->resume)return BF_QUEUE_INVALID;
 if(!pthread_equal(q->owner,pthread_self()))return BF_QUEUE_WRONG_THREAD;
 if(!q->paused(q->scheduler,q->client))return BF_QUEUE_BUSY;
 if(q->lock(q->mutex))return BF_QUEUE_LOCK_FAILED;
 if(*q->pending||q->count(q->queue))return q->unlock(q->mutex)?BF_QUEUE_UNLOCK_FAILED:BF_QUEUE_BUSY;
 q->add(q->queue,response);
 *q->pending=1;
 if(q->unlock(q->mutex))return BF_QUEUE_COMMITTED_UNCERTAIN;
 q->resume(q->scheduler,q->client);
 return BF_QUEUE_OK;
}
