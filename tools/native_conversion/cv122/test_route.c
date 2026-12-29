#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "init_route.h"
#include "gameplay_route.h"
#include "reward_route.h"
#include "tutorial_route.h"
int main(void){
 assert(cv57_game(CV122_EVENT_TOKEN));
 assert(!strcmp(cv78_label(CV122_EVENT_TOKEN),"OBS request group: EventTokenInfo"));
 assert(cv78_next(CV67_HOME,CV122_EVENT_TOKEN,0,0,0));
 assert(cv78_next(CV68_MISSION_END,CV122_EVENT_TOKEN,0,0,0));
 assert(!cv78_next(CV68_MISSION_START,CV122_EVENT_TOKEN,0,0,0));
 assert(cv99_aux(CV122_EVENT_TOKEN));
 puts("PASS CV122 EventTokenInfo route");return 0;
}
