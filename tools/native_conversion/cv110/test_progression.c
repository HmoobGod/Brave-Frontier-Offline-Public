#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "init_route.h"
#include "reward_route.h"
#include "tutorial_route.h"
#include "startup_get.h"
static int checks;
#define OK(x) do{++checks;if(!(x)){fprintf(stderr,"FAIL %d\n",__LINE__);return 1;}}while(0)
static const char *canonical="https://bf-offline.invalid/bf/gme/action.php";
static void envelope(char *out,size_t n,const char *id,int reply){snprintf(out,n,"{\"F4q6i9xe\":{\"Hhgi79M1\":\"%s\",\"aV6cLn3v\":\"%s\"},\"a3vSYuq2\":{\"Kn51uR4Y\":\"AAAAAAAAAAAAAAAAAAAAAA==\"}}",id,reply?"---":"1");}
int main(void){
 const int kinds[]={CV110_SELECTOR,CV110_MERIT_TRADE,CV110_MERIT_ACCEPT,CV110_MERIT_DELIVER,CV110_BRAVE_INFO,CV110_BRAVE_CLAIM};
 const char *ids[]={"k57TdKDj","m9LiF6P2","dx5qvm7L","vsaXI4M0","m7g0Ekb5","oP3bn47e"};
 const char *leaf[]={"","YP2q9DXF","9JLAI1k2","H2guKY1A","action","action"};
 char req[512],resp[512],url[256];
 for(int i=0;i<6;i++){
  int k=kinds[i];envelope(req,sizeof(req),ids[i],0);envelope(resp,sizeof(resp),ids[i],1);
  OK(cv57_game(k));OK(cv57_game_kind(canonical,strlen(canonical),req,strlen(req))==k);
  snprintf(url,sizeof(url),"https://bf-offline.invalid/actionSymbol/%s.php",leaf[i]);
  OK(cv57_game_kind(url,strlen(url),req,strlen(req))==(*leaf[i]?k:0));
  snprintf(url,sizeof(url),"http://bf-offline.invalid/bf/gme/actionSymbol/%s.php",leaf[i]);
  OK(cv57_game_kind(url,strlen(url),req,strlen(req))==(*leaf[i]?k:0));
  const char *foreign="https://example.org/bf/gme/action.php";OK(!cv57_game_kind(foreign,strlen(foreign),req,strlen(req)));
  snprintf(url,sizeof(url),"%s?x=1",canonical);OK(!cv57_game_kind(url,strlen(url),req,strlen(req)));
  snprintf(url,sizeof(url),"https://bf-offline.invalid/actionSymbol/17Q6ARps.php");OK(!cv57_game_kind(url,strlen(url),req,strlen(req)));
  OK(!cv57_game_kind(canonical,strlen(canonical),req,strlen(req)-1));
  bf_response_v1 r={200,{resp,strlen(resp)},0,0};OK(cv79_reply(k,&r)==CV79_OK);OK(cv108_response_cap(k)==CV54_RESP_CAP);
  OK(!cv79_reply(kinds[(i+1)%6],&r));r.status=500;OK(!cv79_reply(k,&r));r.status=200;
  snprintf(resp,sizeof(resp),"{\"F4q6i9xe\":{\"Hhgi79M1\":\"%s\",\"aV6cLn3v\":\"---\"},\"b5PH6mZa\":{\"3e9aGpus\":1,\"iPD12YCr\":6,\"ZC0msu2L\":\"Denied\",\"zcJeTx18\":\"\"}}",ids[i]);r.body.size=strlen(resp);OK(cv79_reply(k,&r)==CV79_RETURN);
  OK(!cv78_next(CV54_INIT,k,0,0,0));OK(!cv78_next(CV68_MISSION_START,k,1,1,1));
  OK(cv78_next(k,CV67_HOME,1,1,1));OK(cv78_next(k,CV68_MISSION_START,1,1,1));
  OK(!cv79_next(CV67_HOME,k,CV79_CLOSE,1,1,1,CV67_HOME));
 }
 OK(cv78_next(CV78_GACHA_LIST,CV110_SELECTOR,1,1,1));OK(!cv78_next(CV67_HOME,CV110_SELECTOR,1,1,1));
 OK(cv78_next(CV110_SELECTOR,CV78_GACHA_ACTION,1,1,1));OK(cv78_next(CV110_SELECTOR,CV78_GACHA_LIST,1,1,1));
 for(int k=CV110_MERIT_TRADE;k<=CV110_MERIT_DELIVER;k++){OK(cv78_next(CV88_ACHIEVEMENT_INFO,k,1,1,1));OK(!cv78_next(CV67_HOME,k,1,1,1));OK(cv78_next(k,CV88_ACHIEVEMENT_INFO,1,1,1));OK(cv78_next(k,k,1,1,1));}
 OK(cv78_next(CV67_HOME,CV110_BRAVE_INFO,1,1,1));OK(cv78_next(CV110_BRAVE_INFO,CV110_BRAVE_CLAIM,1,1,1));OK(!cv78_next(CV67_HOME,CV110_BRAVE_CLAIM,1,1,1));OK(cv78_next(CV110_BRAVE_CLAIM,CV110_BRAVE_INFO,1,1,1));
 OK(cv78_next(CV67_HOME,CV78_FUSION,1,1,1));OK(cv78_next(CV78_FUSION,CV78_EVOLUTION,1,1,1));OK(cv78_next(CV78_EVOLUTION,CV87_SP_GET,1,1,1));OK(cv78_next(CV68_MISSION_START,CV68_MISSION_END,1,1,1));
 printf("PASS CV110 checks=%d\n",checks);return 0;
}
