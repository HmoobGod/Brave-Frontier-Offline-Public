#include "reward_route.h"
#include "startup_get.h"
#include "error_route.h"
#include "guest_route.h"
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
static unsigned checks;
#define CK(x) do{checks++;if(!(x)){fprintf(stderr,"FAIL line %d: %s\n",__LINE__,#x);exit(1);}}while(0)
int main(void){
 const char*req="{\"F4q6i9xe\":{\"Hhgi79M1\":\"4aClzokO\",\"aV6cLn3v\":\"1234\"},\"a3vSYuq2\":{\"Kn51uR4Y\":\"AAAAAAAAAAAAAAAAAAAAAA==\"}}";
 const char*resp="{\"F4q6i9xe\":{\"Hhgi79M1\":\"4aClzokO\",\"aV6cLn3v\":\"---\"},\"a3vSYuq2\":{\"Kn51uR4Y\":\"AAAAAAAAAAAAAAAAAAAAAA==\"}}";
 const char*url="https://bf-offline.invalid/bf/gme/action.php";
 const char*good[]={url,"http://bf-offline.invalid/bf/gme/action.php"};
 const char*bad[]={"https://bf-offline.invalid/bf/gme/action/Daily_login.php","https://bf-offline.invalid/actionSymbol/stI81haQ.php","https://bf-offline.invalid/actionSymbol/4aClzokO.php","https://bf-offline.invalid/bf/gme/action.php?x=1","https://bf-offline.invalid/bf/gme/action.php#x","https://bf-offline.invalid.evil/bf/gme/action.php","https://outside.invalid/bf/gme/action.php"};
 int k=CV104_DAILY_SPIN;
 CK(cv57_game(k));CK(!cv99_aux(k));CK(!cv57_game(CV99_ACCOUNT_UPDATE));
 for(unsigned i=0;i<sizeof(good)/sizeof(*good);i++)CK(cv57_game_kind(good[i],strlen(good[i]),req,strlen(req))==k);
 for(unsigned i=0;i<sizeof(bad)/sizeof(*bad);i++)CK(!cv57_game_kind(bad[i],strlen(bad[i]),req,strlen(req)));
 for(size_t i=0;i<strlen(req);i++)CK(!cv57_game_kind(url,strlen(url),req,i));
 CK(!cv57_game_kind(url,strlen(url),resp,strlen(resp)));
 bf_response_v1 r={200,{resp,strlen(resp)},0,0};
 CK(cv79_reply(k,&r)==CV79_OK);
 for(int i=0;i<k;i++)CK(!cv79_reply(i,&r));
 for(size_t i=0;i<strlen(resp);i++){r.body.size=i;CK(!cv79_reply(k,&r));}
 r.body.size=strlen(resp);r.status=503;CK(!cv79_reply(k,&r));r.status=200;
 char err[256];
 for(int cmd=2;cmd<=6;cmd+=2){int n=snprintf(err,sizeof err,"{\"F4q6i9xe\":{\"Hhgi79M1\":\"4aClzokO\",\"aV6cLn3v\":\"---\"},\"b5PH6mZa\":{\"3e9aGpus\":1,\"iPD12YCr\":%d,\"ZC0msu2L\":\"Refused\",\"zcJeTx18\":\"\"}}",cmd);CK(n>0&&(size_t)n<sizeof err);r.body.data=err;r.body.size=n;CK(cv79_reply(k,&r)==cmd);}
 for(int f=0;f<16;f++){
  int t=!!(f&1),m=!!(f&2),d=!!(f&4),s=!!(f&8);
  CK(cv99_next(CV67_HOME,0,CV79_OK,t,m,d,s,k));
  CK(cv99_next(CV64_LIGHT,CV67_HOME,CV79_OK,t,m,d,s,k));
  CK(cv99_next(CV67_HOME,0,CV79_RETRY,t,m,d,s,k));
  CK(!cv99_next(CV67_HOME,0,CV79_CLOSE,t,m,d,s,k));
  CK(!cv99_next(CV53_LOGIN,0,CV79_OK,t,m,d,s,k));
  CK(!cv99_next(CV54_INIT,0,CV79_OK,t,m,d,s,k));
  CK(!cv99_next(CV64_LIGHT,0,CV79_OK,t,m,d,s,k));
  CK(!cv99_next(CV68_MISSION_START,0,CV79_OK,t,m,d,s,k));
  CK(!cv99_next(CV78_MISSION_CONTINUE,0,CV79_OK,t,m,d,s,k));
  CK(cv99_next(CV88_PRESENT_LIST,0,CV79_OK,t,m,d,s,k));
  CK(cv99_next(k,0,CV79_OK,t,m,d,s,CV67_HOME));
  CK(cv99_next(k,0,CV79_OK,t,m,d,s,CV78_AREA));
  CK(!cv99_next(k,0,CV79_OK,t,m,d,s,CV68_MISSION_END));
  CK(!cv99_next(k,0,CV79_OK,t,m,d,s,CV78_GACHA_ACTION));
 }
 printf("CV104 daily spin: %u host policy assertions PASS; no native or reward result assumed\n",checks);
 return 0;
}
