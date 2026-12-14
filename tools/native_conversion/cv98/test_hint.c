#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "startup_get.h"
static unsigned checks;
#define CK(x) do{checks++;if(!(x)){fprintf(stderr,"FAIL %d: %s\n",__LINE__,#x);exit(1);}}while(0)
int main(void){
 const char*paths[]={"/bf/gme/languageCheck.php","/bf/gme/action/Daily_login.php","/bf/gme/action/Do_reward_act_ne.php","/bf/gme/action.php","/bf/gme/action_apple.php","/bf/gme/action_fb.php","/bf/gme/action_fblist.php","/bf/pusher/pres-auth.php"};
 const char*origins[]={"https://bf-offline.invalid","http://bf-offline.invalid"};
 char b[512];
 for(unsigned i=0;i<8;i++)for(unsigned j=0;j<2;j++){
  snprintf(b,sizeof b,"%s%s",origins[j],paths[i]);const char*h=cv98_get_hint(b,strlen(b));CK(h);CK(!cv59_startup_get(b,strlen(b)));
  snprintf(b,sizeof b,"%s%s?private=secret",origins[j],paths[i]);CK(cv98_get_hint(b,strlen(b))==h);CK(!strstr(h,"secret"));CK(!cv59_startup_get(b,strlen(b)));
  snprintf(b,sizeof b,"%s%s/extra",origins[j],paths[i]);CK(!cv98_get_hint(b,strlen(b)));
  snprintf(b,sizeof b,"https://external.invalid%s",paths[i]);CK(!cv98_get_hint(b,strlen(b)));
 }
 const char*bad[]={"https://bf-offline.invalid.evil/bf/gme/languageCheck.php","https://bf-offline.invalid/bf/gme/languageCheck.phpX","https://bf-offline.invalid/bf/gme/actionSymbol/action.php","https://bf-offline.invalid/user/private","https://bf-offline.invalid/bf/gme/getServerTime.php"};
 for(unsigned i=0;i<sizeof bad/sizeof *bad;i++)CK(!cv98_get_hint(bad[i],strlen(bad[i])));
 CK(!cv98_get_hint(0,0));CK(!cv98_get_hint("x",8193));
 const char*time="https://bf-offline.invalid/bf/gme/action/getServerTime.php";CK(cv59_startup_get(time,strlen(time))==CV58_TIME);
 printf("CV98 fixed GET observations: %u assertions PASS\n",checks);return 0;
}
