#include "enhancement_route.h"
#include "guest_route.h"
#include "tutorial_route.h"
#include <stdio.h>
#include <string.h>
#include <assert.h>
static unsigned checks;
#define CK(x) do{if(!(x)){fprintf(stderr,"CV87 check %u failed line %d\n",checks,__LINE__);return 1;}checks++;}while(0)
static int classify(const char*u,const char*b,size_t n){return cv57_game_kind(u,strlen(u),b,n);}
static size_t envelope(char*b,size_t cap,const char*id,int response){int n=snprintf(b,cap,"{\"F4q6i9xe\":{\"Hhgi79M1\":\"%s\",\"aV6cLn3v\":\"%s\"},\"a3vSYuq2\":{\"Kn51uR4Y\":\"AAAAAAAAAAAAAAAAAAAAAA==\"}}",id,response?"---":"1234");assert(n>0&&(size_t)n<cap);return n;}
int main(void){
 const char*ids[]={"nSQxNOeL","4Dk4spf9"};const int kinds[]={CV87_SP_GET,CV87_OMNI_BOOST};char b[512],r[512];
 for(int i=0;i<2;i++){
  int k=kinds[i];size_t n=envelope(b,sizeof b,ids[i],0),z=envelope(r,sizeof r,ids[i],1);CK(cv57_game(k));CK(strstr(cv78_label(k),i?"UnitOmniEvo":"FeSkillGet"));
  CK(classify("https://bf-offline.invalid/bf/gme/action.php",b,n)==k);CK(classify("http://bf-offline.invalid/bf/gme/action.php",b,n)==k);
  const char*bad[]={"https://bf-offline.invalid/actionSymbol/.php","https://bf-offline.invalid/bf/gme/actionSymbol/.php","https://bf-offline.invalid/actionSymbol/nSQxNOeL.php","https://bf-offline.invalid/actionSymbol/4Dk4spf9.php","https://bf-offline.invalid/bf/gme/actionSymbol/action.php","https://bf-offline.invalid/bf/gme/action.php?x=1","https://bf-offline.invalid/bf/gme/action.php#x","https://bf-offline.invalid.evil/bf/gme/action.php","https://other.invalid/bf/gme/action.php","https://bf-offline.invalid/bf/gme/action.php/"};
  for(size_t j=0;j<sizeof bad/sizeof *bad;j++)CK(!classify(bad[j],b,n));
  for(size_t j=0;j<n;j++)CK(!classify("https://bf-offline.invalid/bf/gme/action.php",b,j));
  CK(!classify("https://bf-offline.invalid/bf/gme/action.php",r,z));bf_response_v1 resp={200,{r,z},0,0};CK(cv79_reply(k,&resp)==CV79_OK);CK(!cv79_reply(kinds[1-i],&resp));resp.status=500;CK(!cv79_reply(k,&resp));resp.status=200;
  for(int cmd=2;cmd<=6;cmd+=2){int x=snprintf(r,sizeof r,"{\"F4q6i9xe\":{\"Hhgi79M1\":\"%s\",\"aV6cLn3v\":\"---\"},\"b5PH6mZa\":{\"3e9aGpus\":1,\"iPD12YCr\":%d,\"ZC0msu2L\":\"Refused\",\"zcJeTx18\":\"\"}}",ids[i],cmd);resp.body.size=x;CK(cv79_reply(k,&resp)==cmd);CK(!cv79_reply(kinds[1-i],&resp));for(int j=0;j<x;j++){resp.body.size=j;CK(!cv79_reply(k,&resp));}}
  CK(!cv78_next(0,k,0,0,0));CK(!cv78_next(CV53_DLS,k,0,0,0));CK(!cv78_next(CV53_LOGIN,k,0,0,0));CK(!cv78_next(CV68_MISSION_START,k,1,1,1));CK(!cv78_next(CV78_MISSION_CONTINUE,k,1,1,1));CK(cv78_next(CV67_HOME,k,1,1,1));CK(cv78_next(k,CV67_HOME,1,1,1));CK(cv79_next(CV67_HOME,k,CV79_RETRY,1,1,1,k));CK(!cv79_next(CV67_HOME,k,CV79_CLOSE,1,1,1,k));
 }
 const int path[]={CV67_HOME,CV87_OMNI_BOOST,CV87_SP_GET,CV87_SP_GET,CV81_DBB_BOND,CV81_DBB_BOOST,CV78_SPHERE,CV67_DECK,CV78_AREA,CV68_MISSION_START,CV68_MISSION_END,CV67_HOME};for(unsigned i=1;i<sizeof path/sizeof *path;i++)CK(cv78_next(path[i-1],path[i],1,1,1));
 CK(!cv78_next(CV87_SP_GET,CV68_MISSION_END,1,1,1));CK(!cv78_next(CV87_OMNI_BOOST,CV78_GACHA_ACTION,1,1,1));
 printf("CV87 %u host assertions PASS; experimental SP and Omni+ canonical dispatch only\n",checks);return 0;
}
