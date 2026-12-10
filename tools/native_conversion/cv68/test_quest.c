#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "quest_route.h"
#include "guest_route.h"
static unsigned checks;
#define CK(x) do{assert(x);++checks;}while(0)
static const int kinds[]={CV68_MISSION_START,CV68_MISSION_END,CV68_FRIEND};
static const char*ids[]={"jE6Sp0q4","9TvyNR5H","2o4axPIC"};
static const char*leaves[]={"I4vTo3Xw","QNa7hKX9","Y2S1IQRa"};
static size_t env(char*b,const char*id,int response){int n=snprintf(b,256,"{\"F4q6i9xe\":{\"Hhgi79M1\":\"%s\",\"aV6cLn3v\":\"%s\"},\"a3vSYuq2\":{\"Kn51uR4Y\":\"AAAAAAAAAAAAAAAAAAAAAA==\"}}",id,response?"---":"1");assert(n>0&&n<256);return(size_t)n;}
int main(void){
 for(int i=0;i<3;i++){
  char b[256],r[256],u[128];size_t n=env(b,ids[i],0),z=env(r,ids[i],1);
  const char*o[]={"https://bf-offline.invalid","http://bf-offline.invalid"};
  for(int j=0;j<2;j++){
   snprintf(u,sizeof(u),"%s/bf/gme/action.php",o[j]);CK(cv57_game_kind(u,strlen(u),b,n)==kinds[i]);CK(!cv57_game_kind(u,strlen(u),b,n-1));
   for(int q=0;q<2;q++){snprintf(u,sizeof(u),"%s%s/actionSymbol/%s.php",o[j],q?"/bf/gme":"",leaves[i]);CK(cv57_game_kind(u,strlen(u),b,n)==kinds[i]);snprintf(u,sizeof(u),"%s%s/actionSymbol/%s.php",o[j],q?"/bf/gme":"",leaves[(i+1)%3]);CK(!cv57_game_kind(u,strlen(u),b,n));}
  }
  const char*bad="https://bf-offline.invalid.evil/bf/gme/action.php";CK(!cv57_game_kind(bad,strlen(bad),b,n));
  bf_response_v1 rep={200,{r,z},0,0};CK(cv57_game_reply(kinds[i],&rep));CK(!cv57_game_reply(kinds[(i+1)%3],&rep));
  CK(strstr(cv68_rejected_group(b,n),"registered group")!=0);CK(strstr(cv68_rejected_group(b,n-1),"invalid envelope")!=0);
  for(int a=0;a<=CV54_INIT;a++)CK(!cv68_next(a,kinds[i],1,1,1));
 }
 for(int a=0;a<=23;a++)for(int b=0;b<=23;b++)for(int t=0;t<=1;t++)for(int m=0;m<=1;m++)for(int d=0;d<=1;d++)CK(cv68_next(a,b,t,m,d)==cv67_next(a,b,t,m,d));
 CK(cv68_next(CV67_DECK,CV68_MISSION_START,1,1,1));CK(cv68_next(CV68_MISSION_START,CV68_MISSION_END,1,1,1));CK(!cv68_next(CV67_DECK,CV68_MISSION_END,1,1,1));CK(cv68_next(CV68_MISSION_START,CV57_SKIP,1,1,1));CK(cv68_next(CV68_MISSION_END,CV68_FRIEND,1,1,1));CK(cv68_next(CV68_FRIEND,CV67_HOME,1,1,1));
 char b[256];size_t n=env(b,"YPBU7MD8",0);CK(strstr(cv68_rejected_group(b,n),"GetAchievementInfo")!=0);const char*u="https://bf-offline.invalid/bf/gme/action.php";CK(!cv57_game_kind(u,strlen(u),b,n));
 n=env(b,"notKnown",0);CK(strstr(cv68_rejected_group(b,n),"no public registry")!=0);CK(strstr(cv68_rejected_group("bad",3),"unrecognized envelope")!=0);
 static const struct {const char*id,*label,*invalid;} registry[]={
#include "public_registry.inc"
 };
 CK(sizeof(registry)/sizeof(*registry)==221);
 for(unsigned i=0;i<sizeof(registry)/sizeof(*registry);i++){
   n=env(b,registry[i].id,0);CK(!strcmp(cv68_rejected_group(b,n),registry[i].label));CK(!strcmp(cv68_rejected_group(b,n-1),registry[i].invalid));
 }
 printf("%u CV68 original quest route and public registry checks PASS\n",checks);return 0;
}
