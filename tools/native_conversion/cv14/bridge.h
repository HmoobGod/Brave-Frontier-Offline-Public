#ifndef BF_CV14_BRIDGE_H
#define BF_CV14_BRIDGE_H
#include <stddef.h>
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
#define BF_EXPORT __attribute__((visibility("default")))
typedef struct { const void *data; size_t size; } bf_slice;
typedef struct { bf_slice name, value; } bf_header;
typedef struct { bf_slice method,target,body; const bf_header *headers; size_t header_count; } bf_request_v1;
typedef struct { int32_t status; bf_slice body; const bf_header *headers; size_t header_count; } bf_response_v1;
typedef void (*bf_completion_v1)(void*,const bf_response_v1*);
enum { BF_ACCEPTED=0, BF_INVALID=1, BF_NOT_READY=2, BF_INTERNAL=3 };
BF_EXPORT uint32_t bf_bridge_version(void);
BF_EXPORT int32_t bf_dispatch_v1(const bf_request_v1*,bf_completion_v1,void*);
/* run blocks until server exits. One process, one server; caller owns thread.
 * state: cold=0, starting=1, ready=2, failed=3, stopped=4. */
BF_EXPORT int32_t bf_run_v1(bf_slice root);
BF_EXPORT int32_t bf_state_v1(void);
#ifdef __cplusplus
}
#endif
#endif
