#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "home_route.h"
#include "guest_route.h"
static unsigned checks;
#define CK(x) do{assert(x);++checks;}while(0)
static const int kinds[]={CV67_DECK,CV67_HOME,CV67_UPDATE,CV67_EVENT,CV67_NOTICE,CV67_ARENA,CV67_CAMPAIGN};
static const char*ids[]={"m2Ve9PkJ","NiYWKdzs","RUV94Dqz","rCB7ZI8x","68pTQAJv","Zw3WIoWu","5fc8bf2c"};
static const char*leaves[]={"IGN1o5VY",0,"U76S3c5Q","UEt5bqp4","68pTQAJv",0,0};
static size_t envelope(char*b,const char*id,int resp){int n=snprintf(b,256,"{\"F4q6i9xe\":{\"Hhgi79M1\":\"%s\",\"aV6cLn3v\":\"%s\"},\"a3vSYuq2\":{\"Kn51uR4Y\":\"AAAAAAAAAAAAAAAAAAAAAA==\"}}",id,resp?"---":"1");assert(n>0&&n<256);return(size_t)n;}
int main(void){
 for(int i=0;i<7;i++){
  char req[256],resp[256],url[160];size_t n=envelope(req,ids[i],0),z=envelope(resp,ids[i],1);int k=kinds[i];
  for(int j=0;j<2;j++){
   const char*o=j?"http://bf-offline.invalid":"https://bf-offline.invalid";
   snprintf(url,sizeof(url),"%s/bf/gme/action.php",o);CK(cv57_game_kind(url,strlen(url),req,n)==k);
   CK(!cv57_game_kind(url,strlen(url),req,n-1));
   if(leaves[i])for(int q=0;q<2;q++){snprintf(url,sizeof(url),"%s%s/actionSymbol/%s.php",o,q?"/bf/gme":"",leaves[i]);CK(cv57_game_kind(url,strlen(url),req,n)==k);}
  }
  const char*bad="https://bf-offline.invalid.evil/bf/gme/action.php";CK(!cv57_game_kind(bad,strlen(bad),req,n));
  bad="https://bf-offline.invalid/bf/gme/action.php?foo=bar";CK(!cv57_game_kind(bad,strlen(bad),req,n));
  bf_response_v1 r={200,{resp,z},0,0};CK(cv57_game_reply(k,&r));CK(!cv57_game_reply(kinds[(i+1)%7],&r));r.status=503;CK(!cv57_game_reply(k,&r));
  CK(cv67_next(CV64_USER,k,0,1,1));CK(cv67_next(CV64_LIGHT,k,0,1,1));CK(cv67_next(CV67_DECK,k,0,1,1));
  for(int a=0;a<=CV54_INIT;a++)CK(!cv67_next(a,k,1,1,1));
  CK(!cv67_next(CV57_FEATURE,k,1,1,1));CK(!cv67_next(CV57_NAME,k,1,1,1));
  CK(cv67_kind_label(k)!=0);CK(!strcmp(cv67_rejected_group(req,n),cv67_kind_label(k)));
 }
 for(int a=0;a<=16;a++)for(int b=0;b<=16;b++)for(int t=0;t<=1;t++)for(int m=0;m<=1;m++)for(int d=0;d<=1;d++)CK(cv67_next(a,b,t,m,d)==cv64_next(a,b,t,m,d));
 CK(cv67_next(CV67_DECK,CV64_LIGHT,1,1,1));CK(cv67_next(CV67_HOME,CV54_INIT,1,1,1));CK(!cv67_next(CV67_DECK,CV53_LOGIN,1,1,1));
 puts("CV67 exact known envelope and prior route checks PASS");printf("%u checks\n",checks);return 0;
}
