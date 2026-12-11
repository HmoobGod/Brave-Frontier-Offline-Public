#include "progression_route.h"
#include "guest_route.h"
#include "tutorial_route.h"
#include <stdio.h>
#include <string.h>
#include <assert.h>
static unsigned checks;
#define CK(x) do{if(!(x)){fprintf(stderr,"CV80 check %u failed line %d\n",checks,__LINE__);return 1;}checks++;}while(0)
struct route{int k;const char*id,*leaf,*name;};
static const struct route routes[]={
#define CV78_ROUTE(k,id,leaf,name) {k,id,leaf,name},
#include "progression_routes.inc"
#undef CV78_ROUTE
};
static size_t envelope(char *b,size_t cap,const char *id,int response){int n=snprintf(b,cap,"{\"F4q6i9xe\":{\"Hhgi79M1\":\"%s\",\"aV6cLn3v\":\"%s\"},\"a3vSYuq2\":{\"Kn51uR4Y\":\"AAAAAAAAAAAAAAAAAAAAAA==\"}}",id,response?"---":"1234");assert(n>0&&(size_t)n<cap);return (size_t)n;}
static int classify(const char *url,const char *b,size_t n){return cv57_game_kind(url,strlen(url),b,n);}
int main(void){char b[512],r[512],u[256];
 for(unsigned i=0;i<sizeof(routes)/sizeof(*routes);i++){
  const struct route*q=routes+i;size_t n=envelope(b,sizeof b,q->id,0),z=envelope(r,sizeof r,q->id,1);
  CK(cv57_game(q->k));CK(strstr(cv78_label(q->k),q->name)!=NULL);
  CK(classify("https://bf-offline.invalid/bf/gme/action.php",b,n)==q->k);
  CK(classify("http://bf-offline.invalid/bf/gme/action.php",b,n)==q->k);
  snprintf(u,sizeof u,"https://bf-offline.invalid/actionSymbol/%s.php",q->leaf);CK(classify(u,b,n)==q->k);
  snprintf(u,sizeof u,"https://bf-offline.invalid/bf/gme/actionSymbol/%s.php",q->leaf);CK(classify(u,b,n)==q->k);
  strcat(u,"?x=1");CK(!classify(u,b,n));CK(!classify("https://other.invalid/bf/gme/action.php",b,n));CK(!classify("https://bf-offline.invalid.evil/bf/gme/action.php",b,n));CK(!classify("https://bf-offline.invalid/bf/gme/action.php#x",b,n));
  CK(!classify("https://bf-offline.invalid/bf/gme/action.php",b,n-1));CK(!classify("https://bf-offline.invalid/bf/gme/action.php",r,z));
  bf_response_v1 resp={200,{r,z},0,0};CK(cv79_reply(q->k,&resp)==CV79_OK);resp.status=500;CK(!cv79_reply(q->k,&resp));resp.status=200;resp.body.size=z-1;CK(!cv79_reply(q->k,&resp));resp.body.size=z;
  for(unsigned j=0;j<sizeof(routes)/sizeof(*routes);j++)if(j!=i){snprintf(u,sizeof u,"https://bf-offline.invalid/actionSymbol/%s.php",routes[j].leaf);CK(!classify(u,b,n));CK(!cv79_reply(routes[j].k,&resp));}
  for(int cmd=2;cmd<=6;cmd+=2){int x=snprintf(r,sizeof r,"{\"F4q6i9xe\":{\"Hhgi79M1\":\"%s\",\"aV6cLn3v\":\"---\"},\"b5PH6mZa\":{\"3e9aGpus\":1,\"iPD12YCr\":%d,\"ZC0msu2L\":\"Refused\",\"zcJeTx18\":\"\"}}",q->id,cmd);resp.body.size=x;CK(cv79_reply(q->k,&resp)==cmd);for(int k=0;k<x;k++){resp.body.size=k;CK(!cv79_reply(q->k,&resp));}resp.body.size=x;CK(!cv79_next(CV67_HOME,q->k,CV79_CLOSE,1,1,1,CV67_HOME));}
  CK(!cv78_next(0,q->k,0,0,0));CK(!cv78_next(CV53_DLS,q->k,0,0,0));CK(!cv78_next(CV53_LOGIN,q->k,0,0,0));CK(!cv78_next(CV68_MISSION_START,q->k,1,1,1));CK(!cv78_next(CV78_MISSION_CONTINUE,q->k,1,1,1));CK(cv78_next(CV67_HOME,q->k,1,1,1));CK(cv78_next(q->k,CV67_HOME,1,1,1));CK(cv79_next(q->k,0,CV79_RETURN,1,1,1,CV64_USER));
 }
 const int trial[]={CV67_HOME,CV80_TRIAL_GET,CV80_TRIAL_EDIT,CV68_MISSION_START,CV68_MISSION_END,CV64_USER,CV67_HOME};
 const int farm[]={CV67_HOME,CV80_KEY_INFO,CV80_KEY_RECEIPT,CV80_KEY_USE,CV78_AREA,CV68_MISSION_START,CV68_MISSION_END,CV64_USER};
 const int town[]={CV67_HOME,CV80_TOWN_UPDATE,CV80_TOWN_FACILITY,CV80_ITEM_MIX,CV80_ITEM_FAVORITE,CV78_SPHERE,CV80_ITEM_SELL,CV80_UNIT_SELL,CV67_HOME};
 for(unsigned i=1;i<sizeof trial/sizeof *trial;i++)CK(cv78_next(trial[i-1],trial[i],1,1,1));
 for(unsigned i=1;i<sizeof farm/sizeof *farm;i++)CK(cv78_next(farm[i-1],farm[i],1,1,1));
 for(unsigned i=1;i<sizeof town/sizeof *town;i++)CK(cv78_next(town[i-1],town[i],1,1,1));
 CK(!cv78_next(CV80_TRIAL_EDIT,CV68_MISSION_END,1,1,1));CK(!cv78_next(CV80_KEY_USE,CV78_MISSION_CONTINUE,1,1,1));CK(!cv78_next(CV80_ITEM_MIX,CV78_GACHA_ACTION,1,1,1));
 printf("CV80 %u host assertions PASS; original route and refusal framing only\n",checks);return 0;
}
