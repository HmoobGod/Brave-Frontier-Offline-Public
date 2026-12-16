#include <stdio.h>
#include <string.h>
#include "init_route.h"
#include "reward_route.h"
#include "tutorial_route.h"
#include "startup_get.h"
static int checks;
#define OK(x) do{++checks;if(!(x)){fprintf(stderr,"FAIL %d\n",__LINE__);return 1;}}while(0)
static void env(char *b,size_t n,const char *id,int resp){snprintf(b,n,"{\"F4q6i9xe\":{\"Hhgi79M1\":\"%s\",\"aV6cLn3v\":\"%s\"},\"a3vSYuq2\":{\"Kn51uR4Y\":\"AAAAAAAAAAAAAAAAAAAAAA==\"}}",id,resp?"---":"1");}
int main(void){
 const int kinds[]={CV111_WORLD_EVENT,CV111_PERMIT_REFRESH,CV111_SCENARIO_INFO,CV111_FEATURE_VISIT};
 const char *ids[]={"BjAt1D6b","1MJT6L3W","VRfsv4e3","983D5Dii"};
 const char *leaf[]={"4iqcLm1s","AsTF24Gn","b8VJfSq1","action"};
 const char *canonical="https://bf-offline.invalid/bf/gme/action.php";
 char req[512],resp[512],url[256];
 for(int i=0;i<4;i++){
  int k=kinds[i];env(req,sizeof(req),ids[i],0);env(resp,sizeof(resp),ids[i],1);
  OK(cv57_game(k));OK(cv99_aux(k));OK(cv57_game_kind(canonical,strlen(canonical),req,strlen(req))==k);
  snprintf(url,sizeof(url),"https://bf-offline.invalid/actionSymbol/%s.php",leaf[i]);OK(cv57_game_kind(url,strlen(url),req,strlen(req))==k);
  snprintf(url,sizeof(url),"http://bf-offline.invalid/bf/gme/actionSymbol/%s.php",leaf[i]);OK(cv57_game_kind(url,strlen(url),req,strlen(req))==k);
  snprintf(url,sizeof(url),"https://bf-offline.invalid/actionSymbol/%s.php",leaf[(i+1)%4]);OK(!cv57_game_kind(url,strlen(url),req,strlen(req)));
  const char *foreign="https://example.org/bf/gme/action.php";OK(!cv57_game_kind(foreign,strlen(foreign),req,strlen(req)));
  snprintf(url,sizeof(url),"%s?x=1",canonical);OK(!cv57_game_kind(url,strlen(url),req,strlen(req)));OK(!cv57_game_kind(canonical,strlen(canonical),req,strlen(req)-1));
  bf_response_v1 r={200,{resp,strlen(resp)},0,0};OK(cv79_reply(k,&r)==CV79_OK);OK(cv108_response_cap(k)==CV54_RESP_CAP);OK(!cv79_reply(kinds[(i+1)%4],&r));r.status=500;OK(!cv79_reply(k,&r));
  OK(!cv78_next(CV54_INIT,k,0,0,0));OK(!cv78_next(CV57_CREATE,k,0,0,0));OK(!cv78_next(CV68_MISSION_START,k,1,1,1));OK(!cv78_next(CV78_MISSION_CONTINUE,k,1,1,1));
  OK(cv78_next(CV64_USER,k,1,1,1));OK(cv78_next(CV67_HOME,k,1,1,1));OK(cv78_next(CV78_AREA,k,1,1,1));OK(cv78_next(CV68_MISSION_END,k,1,1,1));OK(cv78_next(CV80_KEY_USE,k,1,1,1));
  OK(!cv99_next(CV67_HOME,0,CV79_CLOSE,1,1,1,1,k));
  /* Model actual afterFrame/deferred rule: auxiliary success leaves context. */
  OK(cv99_next(CV78_AREA,cv99_aux(k)?0:k,CV79_OK,1,1,1,1,CV68_MISSION_START));
  OK(cv99_next(CV78_GACHA_LIST,cv99_aux(k)?0:k,CV79_OK,1,1,1,1,CV78_GACHA_ACTION));
  OK(cv99_next(CV110_BRAVE_INFO,cv99_aux(k)?0:k,CV79_OK,1,1,1,1,CV110_BRAVE_CLAIM));
  OK(cv99_next(CV88_ACHIEVEMENT_INFO,cv99_aux(k)?0:k,CV79_OK,1,1,1,1,CV110_MERIT_TRADE));
 }
 OK(!cv99_aux(CV78_GACHA_ACTION));OK(!cv99_aux(CV68_MISSION_END));OK(!cv99_aux(CV78_FUSION));OK(!cv99_aux(CV110_MERIT_TRADE));
 printf("PASS CV111 checks=%d\n",checks);return 0;
}
