#ifndef CV53_GUEST_ROUTE_H
#define CV53_GUEST_ROUTE_H
#include <stddef.h>
#include "bridge.h"
enum cv53_route { CV53_REJECT=0,CV53_DLS=1,CV53_LOOKUP=2,CV53_LOGIN=3 };
int cv53_key_valid(const char*,size_t);
int cv53_guest_url(const char*,size_t);
int cv53_next(int completed,int requested);
int cv53_target(int kind,const char* key,char*,size_t);
int cv53_guest_response(const bf_response_v1*);
#endif
