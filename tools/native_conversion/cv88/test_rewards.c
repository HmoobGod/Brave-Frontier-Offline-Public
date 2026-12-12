#include "reward_route.h"
#include "guest_route.h"
#include "tutorial_route.h"
#include <stdio.h>
#include <string.h>
#include <assert.h>
static unsigned checks;
#define CK(x) do{if(!(x)){fprintf(stderr,"CV88 check %u failed line %d\n",checks,__LINE__);return 1;}checks++;}while(0)
static int classify(const char*u,const char*b,size_t n){return cv57_game_kind(u,strlen(u),b,n);}
static size_t envelope(char*b,size_t cap,const char*id,int response){
 int n=snprintf(b,cap,"{\"F4q6i9xe\":{\"Hhgi79M1\":\"%s\",\"aV6cLn3v\":\"%s\"},\"a3vSYuq2\":{\"Kn51uR4Y\":\"AAAAAAAAAAAAAAAAAAAAAA==\"}}",id,response?"---":"1234");
 assert(n>0&&(size_t)n<cap);return n;
}
int main(void){
 const char*ids[]={"nSQxNOeL","4Dk4spf9","nhjvB52R","bV5xa0ZW","YPBU7MD8","uq69mTtR"};
 const char*leaves[]={"p23iaZ45","","XKF7BT8m","mwWk9Gh4","17Q6ARps","4PK0ejW8"};
 const int kinds[]={CV87_SP_GET,CV87_OMNI_BOOST,CV88_PRESENT_LIST,CV88_PRESENT_RECEIPT,CV88_ACHIEVEMENT_INFO,CV88_ACHIEVEMENT_REWARD};
 const char*canonical="https://bf-offline.invalid/bf/gme/action.php";
 char b[512],r[512],url[256];
 for(unsigned i=0;i<6;i++){
  int k=kinds[i];size_t n=envelope(b,sizeof b,ids[i],0),z=envelope(r,sizeof r,ids[i],1);
  CK(cv57_game(k));CK(classify(canonical,b,n)==k);
  for(unsigned j=0;j<6;j++)for(unsigned p=0;p<2;p++)for(unsigned scheme=0;scheme<2;scheme++){
   snprintf(url,sizeof url,"%s://bf-offline.invalid%s/actionSymbol/%s.php",scheme?"http":"https",p?"/bf/gme":"",leaves[j]);
   CK(classify(url,b,n)==(i==j&&*leaves[j]?k:0));
  }
  const char*bad[]={"https://bf-offline.invalid.evil/bf/gme/action.php","https://other.invalid/bf/gme/action.php","https://bf-offline.invalid/bf/gme/action.php?x=1","https://bf-offline.invalid/actionSymbol/.php"};
  for(unsigned j=0;j<sizeof bad/sizeof *bad;j++)CK(!classify(bad[j],b,n));
  if(*leaves[i]){
   snprintf(url,sizeof url,"https://bf-offline.invalid/actionSymbol/%s.php?x=1",leaves[i]);CK(!classify(url,b,n));
   snprintf(url,sizeof url,"https://bf-offline.invalid/actionSymbol/%s.php#x",leaves[i]);CK(!classify(url,b,n));
  }
  for(size_t j=0;j<n;j++)CK(!classify(canonical,b,j));
  CK(!classify(canonical,r,z));bf_response_v1 resp={200,{r,z},0,0};
  CK(cv79_reply(k,&resp)==CV79_OK);
  for(unsigned j=0;j<6;j++)if(i!=j)CK(!cv79_reply(kinds[j],&resp));
  for(int cmd=2;cmd<=6;cmd+=2){
   int x=snprintf(r,sizeof r,"{\"F4q6i9xe\":{\"Hhgi79M1\":\"%s\",\"aV6cLn3v\":\"---\"},\"b5PH6mZa\":{\"3e9aGpus\":1,\"iPD12YCr\":%d,\"ZC0msu2L\":\"Refused\",\"zcJeTx18\":\"\"}}",ids[i],cmd);
   resp.body.size=x;CK(cv79_reply(k,&resp)==cmd);
   for(int j=0;j<x;j++){resp.body.size=j;CK(!cv79_reply(k,&resp));}
  }
  CK(!cv78_next(0,k,0,0,0));CK(!cv78_next(CV53_DLS,k,0,0,0));CK(!cv78_next(CV53_LOGIN,k,0,0,0));
  CK(!cv78_next(CV68_MISSION_START,k,1,1,1));CK(!cv78_next(CV78_MISSION_CONTINUE,k,1,1,1));
  CK(cv78_next(CV67_HOME,k,1,1,1));CK(cv78_next(k,CV67_HOME,1,1,1));
  CK(cv79_next(CV67_HOME,k,CV79_RETRY,1,1,1,k));CK(!cv79_next(CV67_HOME,k,CV79_CLOSE,1,1,1,k));
  CK(!cv78_next(k,CV68_MISSION_END,1,1,1));CK(!cv78_next(k,CV78_GACHA_ACTION,1,1,1));
 }
 const int path[]={CV67_HOME,CV88_ACHIEVEMENT_INFO,CV88_ACHIEVEMENT_REWARD,CV88_PRESENT_LIST,CV88_PRESENT_RECEIPT,CV88_PRESENT_LIST,CV87_SP_GET,CV87_OMNI_BOOST,CV78_SPHERE,CV67_DECK,CV78_AREA,CV68_MISSION_START,CV68_MISSION_END,CV67_HOME};
 for(unsigned i=1;i<sizeof path/sizeof *path;i++)CK(cv78_next(path[i-1],path[i],1,1,1));
 printf("CV88 %u host assertions PASS; exact SP and original reward admission only\n",checks);return 0;
}
