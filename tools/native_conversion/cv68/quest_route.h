#ifndef CV68_QUEST_ROUTE_H
#define CV68_QUEST_ROUTE_H
#include "home_route.h"
enum {CV68_MISSION_START=24,CV68_MISSION_END=25,CV68_FRIEND=26};
int cv68_next(int,int,int,int,int);
const char*cv68_label(int);
const char*cv68_rejected_group(const void*,size_t);
#endif
