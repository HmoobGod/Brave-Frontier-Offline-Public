/* Called only for original admitted requests on their native render owner.
 * Never generate a request, replay a transaction, or infer a battle result. */
static int cv78_menu(int k){return k>=CV78_AREA&&k<=CV78_GACHA_ACTION;}
static int cv78_battle(int k){return k==CV78_MISSION_CONTINUE||k==CV78_MISSION_RESTART;}
int cv78_next(int a,int b,int t,int m,int d){
 if(cv68_next(a,b,t,m,d))return 1;
 int ready=cv67_post_account(a)||a==CV68_FRIEND||a==CV68_MISSION_END||cv78_menu(a);
 if(b==CV78_MISSION_CONTINUE)return a==CV68_MISSION_START||cv78_battle(a);
 if(b==CV78_MISSION_RESTART)return ready||(a==CV57_FEATURE&&m&&d);
 if(b==CV78_GACHA_ACTION)return a==CV78_GACHA_LIST||a==CV78_GACHA_ACTION;
 if(b==CV78_GACHA_LIST)return ready||a==CV57_CREATE;
 if(cv78_menu(b))return ready;
 if(cv78_menu(a))return cv68_next(CV67_HOME,b,t,m,d);
 if(cv78_battle(a))return cv68_next(CV68_MISSION_START,b,t,m,d);
 return 0;
}
const char *cv78_label(int k){switch(k){
#define CV78_ROUTE(kind,id,leaf,name) case kind:return "OBS request group: " name;
#include "gameplay_routes.inc"
#undef CV78_ROUTE
 default:return cv68_label(k);
}}
