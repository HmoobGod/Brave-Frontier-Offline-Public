#ifndef CV78_GAMEPLAY_ROUTE_H
#define CV78_GAMEPLAY_ROUTE_H
#include "quest_route.h"
/* Original user-initiated operations; the existing server owns all state. */
enum {CV78_AREA=27,CV78_ITEM_EDIT,CV78_SPHERE,CV78_FAVORITE,CV78_FUSION,CV78_EVOLUTION,CV78_GACHA_LIST,CV78_GACHA_ACTION,CV78_MISSION_CONTINUE,CV78_MISSION_RESTART};
int cv78_next(int,int,int,int,int);
const char *cv78_label(int);
#endif
