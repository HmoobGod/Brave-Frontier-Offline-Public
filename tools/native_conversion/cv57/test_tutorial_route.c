#include "tutorial_route.h"
#include "guest_route.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
static unsigned checks;
#define CK(x) do{assert(x);checks++;}while(0)
static const char *base="https://bf-offline.invalid/bf/gme/action.php";
static const char *feature="https://bf-offline.invalid/bf/gme/featureCheck.php";
static int env(char *b,size_t n,const char *id,int response){return snprintf(b,n,"{\"F4q6i9xe\":{\"Hhgi79M1\":\"%s\",\"aV6cLn3v\":\"%s\"},\"a3vSYuq2\":{\"Kn51uR4Y\":\"AAAAAAAAAAAAAAAAAAAAAA==\"}}",id,response?"---":"42");}
int main(void){
 CK(cv57_feature_url(feature,strlen(feature)));const char *bad[]={"https://bf-offline.invalid.evil/bf/gme/featureCheck.php","https://bf-offline.invalid/bf/gme/featureCheck.php?x=1","https://bf-offline.invalid/bf/gme/featureCheck.php#x","https://bf-offline.invalid@evil/bf/gme/featureCheck.php","https://bf-offline.invalid/bf/gme/featureCheck.php/","https://bf-offline.invalid/bf/gme/action.php"};for(unsigned i=0;i<sizeof(bad)/sizeof(*bad);i++)CK(!cv57_feature_url(bad[i],strlen(bad[i])));
 const char *ids[]={"MfZyu1q9","TA4MnZX8","uV6yH5MX","d36DaiJl","T1nCVvx4"},*leaf[]={"qHNx5D4d","3qrWb9Q6","7jz4FDpS","action","01YABGWc"};int kinds[]={4,6,7,8,9};char b[512],url[256];for(int i=0;i<5;i++){int n=env(b,sizeof(b),ids[i],0);CK(cv57_game_kind(base,strlen(base),b,n)==kinds[i]);snprintf(url,sizeof(url),"http://bf-offline.invalid/actionSymbol/%s.php",leaf[i]);CK(cv57_game_kind(url,strlen(url),b,n)==kinds[i]);snprintf(url,sizeof(url),"https://bf-offline.invalid/bf/gme/actionSymbol/%s.php",leaf[i]);CK(cv57_game_kind(url,strlen(url),b,n)==kinds[i]);snprintf(url,sizeof(url),"https://bf-offline.invalid/actionSymbol/%s.php",leaf[(i+1)%5]);CK(!cv57_game_kind(url,strlen(url),b,n));CK(!cv57_game_kind(feature,strlen(feature),b,n));CK(!cv57_game_kind(bad[0],strlen(bad[0]),b,n));bf_response_v1 r={200,{b,n},0,0};CK(!cv57_game_reply(kinds[i],&r));n=env(b,sizeof(b),ids[i],1);r.body.size=n;CK(cv57_game_reply(kinds[i],&r));CK(!cv57_game_reply(kinds[(i+1)%5],&r));r.status=401;CK(!cv57_game_reply(kinds[i],&r));}
 int n=env(b,sizeof(b),"fakeId00",0);CK(!cv57_game_kind(base,strlen(base),b,n));
 const bf_header h={{"content-type",12},{"application/json",16}};const char*good[]={"{\"tutorial_skip\":1}","{\"bb_timer\":1000,\"tutorial_skip\":1,\"daily_dungeon_list\":\"100,200\"}"," { \"tutorial_skip\" : 1,\"corrupted_mst_check\":1 } \n"};for(unsigned i=0;i<sizeof(good)/sizeof(*good);i++){bf_response_v1 r={200,{good[i],strlen(good[i])},&h,1};CK(cv57_feature_reply(&r));r.status=500;CK(!cv57_feature_reply(&r));r.status=200;r.headers=NULL;r.header_count=0;CK(!cv57_feature_reply(&r));}
 const char*badfeature[]={"{}","{\"tutorial_skip\":0}","{\"tutorial_skip\":\"1\"}","{\"tutorial_skip\":true}","{\"tutorial_skip\":1,\"tutorial_skip\":1}","{\"nested\":{\"tutorial_skip\":1}}","{\"tutorial_skip\":1}junk","{\"tutorial_skip\":01}","{\"tutorial_skip\":1,}","{\"tutorial_skip\":10}","{\"tutorial_skip\":-1}"};for(unsigned i=0;i<sizeof(badfeature)/sizeof(*badfeature);i++){bf_response_v1 r={200,{badfeature[i],strlen(badfeature[i])},&h,1};CK(!cv57_feature_reply(&r));}
 for(int a=0;a<=4;a++)for(int c=0;c<=4;c++)CK(cv57_next(a,c)==cv54_next(a,c));
 CK(cv57_next(4,5));CK(cv57_next(5,6));CK(cv57_next(5,7));CK(cv57_next(6,6));CK(cv57_next(6,7));CK(cv57_next(7,8));CK(cv57_next(7,9));CK(cv57_next(8,9));CK(cv57_next(9,9));CK(!cv57_next(3,5));CK(!cv57_next(4,7));CK(!cv57_next(5,8));CK(!cv57_next(6,9));CK(!cv57_next(7,7));CK(!cv57_next(8,7));CK(!cv57_next(9,10));printf("%u tutorial feature/onboarding route checks PASS\n",checks);return 0;
}
