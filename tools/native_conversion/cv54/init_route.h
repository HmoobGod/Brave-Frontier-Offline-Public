#ifndef CV54_INIT_ROUTE_H
#define CV54_INIT_ROUTE_H
#include "bridge.h"
#include <stddef.h>
#define CV54_INIT 4
#define CV54_REQ_CAP 65536u
#define CV54_RESP_CAP (8u*1024u*1024u)
int cv54_init_url(const char*,size_t);
int cv54_envelope(const void*,size_t,int response);
int cv54_reply(const bf_response_v1*);
int cv54_next(int,int);
#endif
