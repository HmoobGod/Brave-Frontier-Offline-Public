#ifndef CV67_HOME_ROUTE_H
#define CV67_HOME_ROUTE_H
#include "account_route.h"
enum {CV67_DECK=17,CV67_HOME=18,CV67_UPDATE=19,CV67_EVENT=20,CV67_NOTICE=21,CV67_ARENA=22,CV67_CAMPAIGN=23};
int cv67_next(int,int,int,int,int);
const char*cv67_kind_label(int);
const char*cv67_rejected_group(const void*,size_t);
#endif
