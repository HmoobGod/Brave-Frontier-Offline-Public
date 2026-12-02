#ifndef CV57_TUTORIAL_ROUTE_H
#define CV57_TUTORIAL_ROUTE_H
#include "init_route.h"
enum {CV57_FEATURE=5,CV57_NAME=6,CV57_CREATE=7,CV57_SKIP=8,CV57_UPDATE=9};
int cv57_feature_url(const char*,size_t);
int cv57_feature_reply(const bf_response_v1*);
int cv57_game_kind(const char*,size_t,const void*,size_t);
int cv57_game_reply(int,const bf_response_v1*);
int cv57_next(int,int);
int cv57_game(int);
#endif
