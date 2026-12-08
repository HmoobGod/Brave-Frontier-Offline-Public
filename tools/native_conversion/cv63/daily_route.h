#ifndef CV63_DAILY_ROUTE_H
#define CV63_DAILY_ROUTE_H
#include "startup_get.h"
enum { CV63_DAILY=12 };
#define CV63_DAILY_PATH "/bf/gme/action/Daily_login.php"
#define CV63_DAILY_CAP 512u
int cv63_daily_request(const char*,size_t,const void*,size_t);
int cv63_daily_reply(const bf_response_v1*);
int cv63_next(int,int,int,int,int);
int cv63_aux(int);
#endif
