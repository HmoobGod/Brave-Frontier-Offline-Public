#ifndef CV58_STARTUP_GET_H
#define CV58_STARTUP_GET_H
#include "tutorial_route.h"
enum {CV58_TIME=10};
int cv58_startup_get(const char*,size_t);
int cv58_time_reply(const bf_response_v1*);
int cv58_next(int completed,int requested,int time_seen);
const char *cv58_rejection(const char*,size_t);
#endif
