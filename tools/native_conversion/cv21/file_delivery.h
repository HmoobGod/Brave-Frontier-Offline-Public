#ifndef BF_CV21_FILE_DELIVERY_H
#define BF_CV21_FILE_DELIVERY_H
#include <stddef.h>
#ifdef __cplusplus
extern "C" {
#endif
/* Worker-side publication only. Caller supplies an already-open private cache
 * directory and a leaf name, never a path from an untrusted URL. No range
 * requests, append, server-thread file I/O, or network fallback. */
enum bf_file_result { BF_FILE_OK=0, BF_FILE_INVALID=1, BF_FILE_HTTP=2,
 BF_FILE_IO=3, BF_FILE_DURABILITY_UNKNOWN=4 };
int bf_publish_full(int dirfd,const char* leaf,int status,const void* bytes,
 size_t size,size_t expected_size);
#ifdef __cplusplus
}
#endif
#endif
