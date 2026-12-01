#ifndef BF_CV49_CAPACITY_H
#define BF_CV49_CAPACITY_H
#include <stddef.h>
#include <stdint.h>
/* 0 = conservative three-worker branch; 1 = eight-worker branch; -1 = not admitted. */
static inline int cv49_capacity_policy(unsigned leases,int ready,int owner){
    if(!ready||!owner||leases<3||leases>64)return -1;
    return leases>=8;
}
int cv49_find_slot(const void *bytes,size_t size,const char *symbol,uint64_t *result);
int cv49_bound_slot(const char *file,const char *symbol,void *base,void *expected);
#endif
