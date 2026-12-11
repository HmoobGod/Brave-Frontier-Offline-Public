#include "gameplay_route.h"
#include "guest_route.h"
#include "tutorial_route.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
static unsigned checks;
#define CK(x) do {if(!(x)){fprintf(stderr,"CV78 check %u failed line %d\n",checks,__LINE__);return 1;}checks++;}while(0)
static size_t envelope(char *b,size_t cap,const char *id,int response){int n=snprintf(b,cap,"{\"F4q6i9xe\":{\"Hhgi79M1\":\"%s\",\"aV6cLn3v\":\"%s\"},\"a3vSYuq2\":{\"Kn51uR4Y\":\"AAAAAAAAAAAAAAAAAAAAAA==\"}}",id,response?"---":"1234");assert(n>0&&(size_t)n<cap);return (size_t)n;}
static int classify(const char *url,const char *b,size_t n){return cv57_game_kind(url,strlen(url),b,n);}
struct route{int k;const char*id,*leaf,*name;};
static const struct route routes[]={
#define CV78_ROUTE(k,id,leaf,name) {k,id,leaf,name},
#include "gameplay_routes.inc"
#undef CV78_ROUTE
};
int main(void){
 char b[256],u[256],r[256];
 for(unsigned i=0;i<sizeof(routes)/sizeof(*routes);i++){
  const struct route *q=routes+i;size_t n=envelope(b,sizeof b,q->id,0),z=envelope(r,sizeof r,q->id,1);
  CK(cv57_game(q->k));CK(strstr(cv78_label(q->k),q->name)!=NULL);
  CK(classify("https://bf-offline.invalid/bf/gme/action.php",b,n)==q->k);
  CK(classify("http://bf-offline.invalid/bf/gme/action.php",b,n)==q->k);
  snprintf(u,sizeof u,"https://bf-offline.invalid/actionSymbol/%s.php",q->leaf);CK(classify(u,b,n)==q->k);
  snprintf(u,sizeof u,"https://bf-offline.invalid/bf/gme/actionSymbol/%s.php",q->leaf);CK(classify(u,b,n)==q->k);
  strcat(u,"?x=1");CK(!classify(u,b,n));CK(!classify("https://other.invalid/bf/gme/action.php",b,n));CK(!classify("https://bf-offline.invalid.evil/bf/gme/action.php",b,n));CK(!classify("https://bf-offline.invalid/bf/gme/action.php#x",b,n));
  CK(!classify("https://bf-offline.invalid/bf/gme/action.php",b,n-1));CK(!classify("https://bf-offline.invalid/bf/gme/action.php",r,z));
  bf_response_v1 resp={200,{r,z},0,0};CK(cv57_game_reply(q->k,&resp));resp.status=500;CK(!cv57_game_reply(q->k,&resp));resp.status=200;resp.body.size=z-1;CK(!cv57_game_reply(q->k,&resp));resp.body.size=z;
  for(unsigned j=0;j<sizeof(routes)/sizeof(*routes);j++)if(j!=i){snprintf(u,sizeof u,"https://bf-offline.invalid/actionSymbol/%s.php",routes[j].leaf);CK(!classify(u,b,n));CK(!cv57_game_reply(routes[j].k,&resp));}
  CK(!cv78_next(0,q->k,0,0,0));CK(!cv78_next(CV53_DLS,q->k,0,0,0));CK(!cv78_next(CV53_LOGIN,q->k,0,0,0));
 }
 /* Exhaustive preservation of the previously admitted state machine. */
 for(int a=0;a<=CV68_FRIEND;a++)for(int q=0;q<=CV68_FRIEND;q++)for(int flags=0;flags<8;flags++)CK(cv78_next(a,q,flags&1,flags&2,flags&4)==cv68_next(a,q,flags&1,flags&2,flags&4));
 const int quest[]={CV67_HOME,CV78_AREA,CV78_ITEM_EDIT,CV68_FRIEND,CV68_MISSION_START,CV78_MISSION_CONTINUE,CV78_MISSION_CONTINUE,CV68_MISSION_END,CV67_HOME,CV78_AREA,CV68_MISSION_START,CV68_MISSION_END,CV67_HOME};
 const int resume[]={CV64_LIGHT,CV78_MISSION_RESTART,CV78_MISSION_CONTINUE,CV68_MISSION_END,CV64_USER,CV78_AREA};
 const int progress[]={CV67_HOME,CV78_GACHA_LIST,CV78_GACHA_ACTION,CV78_GACHA_ACTION,CV78_FAVORITE,CV78_FUSION,CV78_EVOLUTION,CV78_SPHERE,CV67_DECK,CV78_ITEM_EDIT,CV78_AREA,CV68_MISSION_START,CV68_MISSION_END};
 for(unsigned i=1;i<sizeof quest/sizeof *quest;i++)CK(cv78_next(quest[i-1],quest[i],1,1,1));
 for(unsigned i=1;i<sizeof resume/sizeof *resume;i++)CK(cv78_next(resume[i-1],resume[i],1,1,1));
 for(unsigned i=1;i<sizeof progress/sizeof *progress;i++)CK(cv78_next(progress[i-1],progress[i],1,1,1));
 CK(!cv78_next(CV67_HOME,CV78_MISSION_CONTINUE,1,1,1));CK(!cv78_next(CV78_AREA,CV68_MISSION_END,1,1,1));CK(!cv78_next(CV68_MISSION_START,CV78_FUSION,1,1,1));CK(!cv78_next(CV78_MISSION_RESTART,CV78_SPHERE,1,1,1));CK(!cv78_next(CV78_AREA,CV78_GACHA_ACTION,1,1,1));CK(!cv78_next(CV57_FEATURE,CV78_MISSION_RESTART,0,0,0));CK(cv78_next(CV57_FEATURE,CV78_MISSION_RESTART,1,1,1));
 puts("CV78: all ten exact routes, original predecessor preservation, manual quest/resume/progression sequences and rejection fixtures PASS");printf("%u host assertions (not original-client gameplay)\n",checks);return 0;
}
