#include "startup_get.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
static unsigned checks;
#define CK(x) do{assert(x);++checks;}while(0)
int main(void){
 const char*origin[]={"https://bf-offline.invalid","http://bf-offline.invalid"};
 const char*paths[]={"/bf/gme/featureCheck.php","/bf/gme/action/getServerTime.php"};
 const int kinds[]={CV57_FEATURE,CV58_TIME};char u[256];
 for(int i=0;i<2;i++)for(int j=0;j<2;j++){
  snprintf(u,sizeof(u),"%s%s",origin[i],paths[j]);CK(cv58_startup_get(u,strlen(u))==kinds[j]);
  strcat(u,"?");CK(cv58_startup_get(u,strlen(u))==kinds[j]);
  CK(!cv58_startup_get(u,strlen(u)+1));strcat(u,"x=1");CK(!cv58_startup_get(u,strlen(u)));CK(strstr(cv58_rejection(u,strlen(u)),j?"server-time":"feature GET"));
 }
 const char*bad[]={"https://bf-offline.invalid.evil/bf/gme/featureCheck.php?","https://bf-offline.invalid@evil/bf/gme/featureCheck.php?","https://bf-offline.invalid/bf/gme/featureCheck.php??","https://bf-offline.invalid/bf/gme/featureCheck.php?#","https://bf-offline.invalid/bf/gme/featureCheck.php/","https://bf-offline.invalid//bf/gme/featureCheck.php?","https://bf-offline.invalid:443/bf/gme/featureCheck.php?","https://bf-offline.invalid/bf/gme/%66eatureCheck.php?","https://bf-offline.invalid/bf/gme/action/getServerTime.php?v=132","https://bf-offline.invalid/bf/gme/featureCheck.php?token=secret","https://bf-offline.invalid/bf/gme/action.php?","/bf/gme/featureCheck.php?"};
 for(unsigned i=0;i<sizeof(bad)/sizeof(*bad);i++)CK(!cv58_startup_get(bad[i],strlen(bad[i])));
 CK(!cv58_startup_get(NULL,0));CK(!cv58_startup_get("",0));
 CK(strstr(cv58_rejection(bad[0],strlen(bad[0])),"origin"));CK(strstr(cv58_rejection(bad[10],strlen(bad[10])),"unclassified"));CK(strstr(cv58_rejection(NULL,0),"invalid URL"));CK(!strstr(cv58_rejection(bad[9],strlen(bad[9])),"secret"));
 const char*times[]={"1","1796173500","2147483647","0","01","2147483648","99999999999","-1","1.1"," 1","1\n","abc",""};
 for(unsigned i=0;i<sizeof(times)/sizeof(*times);i++){bf_response_v1 r={200,{times[i],strlen(times[i])},NULL,0};CK(cv58_time_reply(&r)==(i<3));r.status=403;CK(!cv58_time_reply(&r));}
 CK(!cv58_time_reply(NULL));
 for(int a=0;a<=9;a++)for(int b=0;b<=9;b++){CK(cv58_next(a,b,0)==cv57_next(a,b));CK(cv58_next(a,b,1)==cv57_next(a,b));}
 for(int a=0;a<=9;a++){CK(cv58_next(a,CV58_TIME,0)==(a>=4));CK(!cv58_next(a,CV58_TIME,1));}
 CK(!cv58_next(CV58_TIME,CV57_CREATE,0));
 printf("%u startup GET policy checks PASS\n",checks);return 0;
}
