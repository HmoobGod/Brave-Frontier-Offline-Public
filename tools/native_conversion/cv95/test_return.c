#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "error_route.h"
#include "guest_route.h"
#include "reward_route.h"
static unsigned checks;
#define CK(x) do{checks++;if(!(x)){fprintf(stderr,"FAIL %d: %s\n",__LINE__,#x);exit(1);}}while(0)
int main(void){
 const int a=CV68_FRIEND;
 CK(cv79_next(a,0,CV79_OK,0,0,0,CV58_TIME));
 CK(cv79_next(CV64_USER,0,CV79_OK,0,0,0,CV58_TIME));
 CK(cv79_next(CV64_USER,a,CV79_OK,0,0,0,CV58_TIME));
 CK(!cv79_next(a,0,CV79_OK,1,0,0,CV58_TIME));
 CK(cv79_next(a,0,CV79_OK,1,0,0,CV59_MAINTENANCE));
 CK(!cv79_next(a,0,CV79_OK,1,1,0,CV59_MAINTENANCE));
 CK(!cv79_next(a,0,CV79_OK,1,0,0,CV63_DAILY));
 CK(cv79_next(a,0,CV79_OK,1,1,0,CV63_DAILY));
 CK(!cv79_next(a,0,CV79_OK,1,1,1,CV63_DAILY));
 CK(cv79_next(a,0,CV79_OK,1,1,1,CV64_BADGE));
 CK(cv79_next(a,0,CV79_OK,1,1,1,CV64_LIGHT));
 CK(cv79_next(CV64_LIGHT,0,CV79_OK,1,1,1,CV67_HOME));
 CK(cv63_aux(CV58_TIME)&&cv63_aux(CV59_MAINTENANCE)&&cv63_aux(CV63_DAILY));
 for(int prev=0;prev<=CV88_ACHIEVEMENT_REWARD;prev++)for(int k=CV58_TIME;k<=CV63_DAILY;k++)for(int f=0;f<8;f++){
   CK(!cv79_next(prev,0,CV79_CLOSE,f&1,f&2,f&4,k));
   if(prev<=CV53_LOGIN)CK(!cv79_next(prev,0,CV79_OK,f&1,f&2,f&4,k));
   if(prev==CV68_FRIEND){int want=k==CV58_TIME?!(f&1):k==CV59_MAINTENANCE?!(f&2):!!(f&2)&&!(f&4);CK(cv79_next(prev,0,CV79_OK,f&1,f&2,f&4,k)==want);}
 }
 const char *time="https://bf-offline.invalid/bf/gme/action/getServerTime.php",*maint="https://bf-offline.invalid/bf/gme/maintenanceClient.php",*bad="https://external.invalid/bf/gme/action/getServerTime.php";
 CK(cv59_startup_get(time,strlen(time))==CV58_TIME);CK(cv59_startup_get(maint,strlen(maint))==CV59_MAINTENANCE);CK(!cv59_startup_get(bad,strlen(bad)));
 const char *daily="https://bf-offline.invalid" CV63_DAILY_PATH;
 CK(cv63_daily_request(daily,strlen(daily),"user_id=local",13)==CV63_DAILY);CK(!cv63_daily_request(daily,strlen(daily),"user_id=local&x=1",17));
 printf("CV95 returning login: %u host assertions PASS\n",checks);return 0;
}
