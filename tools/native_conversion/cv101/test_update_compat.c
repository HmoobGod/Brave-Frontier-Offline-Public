#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "startup_get.h"
#include "reward_route.h"
#include "error_route.h"
#include "guest_route.h"
static unsigned checks;
#define CK(x) do{checks++;if(!(x)){fprintf(stderr,"FAIL %d: %s\n",__LINE__,#x);exit(1);}}while(0)
int main(void){
 const char*good[]={"https://bf-offline.invalid" CV99_UPDATE_PATH "?country=US&language=en&opaque=a%2Bb%3D", "http://bf-offline.invalid" CV99_UPDATE_PATH "?x=&y=a+/=_-~."};
 for(unsigned i=0;i<2;i++){CK(cv99_update_url(good[i],strlen(good[i]))==CV99_ACCOUNT_UPDATE);CK(!cv53_guest_url(good[i],strlen(good[i])));CK(!cv59_startup_get(good[i],strlen(good[i])));}
 const char*bad[]={"https://outside.invalid" CV99_UPDATE_PATH "?x=y","https://bf-offline.invalid.evil" CV99_UPDATE_PATH "?x=y","https://bf-offline.invalid/accounts/game_user/update/?","https://bf-offline.invalid/accounts/game_user/update/","https://bf-offline.invalid/accounts/game_user/update/?x","https://bf-offline.invalid/accounts/game_user/update/?=x","https://bf-offline.invalid/accounts/game_user/update/?x=%G0","https://bf-offline.invalid/accounts/game_user/update/?x=%","https://bf-offline.invalid/accounts/game_user/update/?x=y&","https://bf-offline.invalid/accounts/game_user/update/?x=y#z","https://bf-offline.invalid/accounts/game_user/update/?x=y\n","https://bf-offline.invalid/accounts/game_user/update/extra?x=y","https://bf-offline.invalid/accounts/game_user/update/?x=y&&a=b"};
 for(unsigned i=0;i<sizeof(bad)/sizeof(*bad);i++)CK(!cv99_update_url(bad[i],strlen(bad[i])));
 CK(!cv99_update_url(NULL,0));CK(!cv99_update_url("x",8193));
 const char*json="{\"status\":\"successful\"}";bf_header h={{"content-type",12},{"application/json",16}};bf_response_v1 r={200,{json,strlen(json)},&h,1};CK(cv99_update_reply(&r));
 for(size_t i=0;i<strlen(json);i++){r.body.size=i;CK(!cv99_update_reply(&r));}r.body.size=strlen(json);r.status=500;CK(!cv99_update_reply(&r));r.status=200;r.header_count=0;CK(!cv99_update_reply(&r));r.header_count=1;r.body.data="{\"status\":\"not exist!\"}";CK(!cv99_update_reply(&r));
 for(int p=0;p<=CV88_ACHIEVEMENT_REWARD;p++)for(int a=0;a<=CV88_ACHIEVEMENT_REWARD;a++)for(int seen=0;seen<2;seen++){
  int prior=a?a:p;CK(cv99_next(p,a,CV79_OK,1,1,1,seen,CV99_ACCOUNT_UPDATE)==(!seen&&(prior==CV64_LIGHT||prior==CV67_HOME)));CK(!cv99_next(p,a,CV79_CLOSE,1,1,1,seen,CV99_ACCOUNT_UPDATE));CK(!cv99_next(p,a,CV79_RETRY,1,1,1,seen,CV99_ACCOUNT_UPDATE));CK(!cv99_next(p,a,CV79_RETURN,1,1,1,seen,CV99_ACCOUNT_UPDATE));
 }
 for(int p=0;p<=CV88_ACHIEVEMENT_REWARD;p++)for(int n=0;n<=CV88_ACHIEVEMENT_REWARD;n++)for(int f=0;f<8;f++)CK(cv99_next(p,0,CV79_OK,f&1,f&2,f&4,1,n)==!!(cv79_next(p,0,CV79_OK,f&1,f&2,f&4,n)||(p==CV64_LIGHT&&n==CV58_TIME&&!(f&1))));
 CK(cv99_aux(CV99_ACCOUNT_UPDATE));CK(!cv57_game(CV99_ACCOUNT_UPDATE));CK(!cv99_aux(CV64_LIGHT));
 printf("CV99 account update: %u host assertions PASS\n",checks);return 0;
}
