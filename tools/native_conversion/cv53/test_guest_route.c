#include "guest_route.h"
#include <assert.h>
#include <string.h>
#include <stdio.h>
static int checks;
#define CK(x) do{assert(x);checks++;}while(0)
#define URL(s,k) CK(cv53_guest_url(s,strlen(s))==(k))
int main(void){const char *key="local-1234567890abcdef1234567890abcdef";char target[128];
CK(cv53_key_valid(key,strlen(key)));CK(!cv53_key_valid("local-00000000000000000000000000000000",38));CK(!cv53_key_valid("local-1234567890ABCDEF1234567890abcdef",38));CK(!cv53_key_valid(key,37));CK(!cv53_key_valid(NULL,38));
URL("https://bf-offline.invalid/accounts/guest/login/?dn=x&dp=Android&vid=&v=11&ak=abc&device_id=&altvid=&identifiers=%7B%7D&daid=",CV53_LOGIN);
URL("http://bf-offline.invalid/accounts/guest/get/?dn=x",CV53_LOOKUP);
URL("https://bf-offline.invalid/accounts/guest/login/?dn=x&dn=y",0);URL("https://bf-offline.invalid/accounts/guest/login/?token=x",0);URL("https://bf-offline.invalid/accounts/guest/login/?dn=%Q0",0);URL("https://bf-offline.invalid/accounts/guest/login/?dn=%0",0);URL("https://bf-offline.invalid/accounts/guest/login/?dn=x&",0);URL("https://bf-offline.invalid/accounts/guest/login/?",0);URL("https://bf-offline.invalid/accounts/guest/login/?dn=x#y",0);URL("https://bf-offline.invalid.evil/accounts/guest/login/?dn=x",0);URL("https://bf-offline.invalid@evil/accounts/guest/login/?dn=x",0);URL("https://bf-offline.invalid/accounts/guest/login/extra?dn=x",0);URL("https://bf-offline.invalid/accounts/guest/login?dn=x",0);URL("https://bf-offline.invalid/accounts/game_user/update/?dn=x",0);URL("https://bf-offline.invalid/accounts/guest/login/?dn=x y",0);
for(int a=0;a<4;a++)for(int b=0;b<4;b++)CK(cv53_next(a,b)==((a==0&&b==1)||(a==1&&(b==2||b==3))||(a==2&&b==3)));
CK(cv53_target(CV53_LOGIN,key,target,sizeof(target)));CK(!strcmp(target,"/accounts/guest/login/?device_id=local-1234567890abcdef1234567890abcdef"));CK(cv53_target(CV53_LOOKUP,key,target,sizeof(target)));CK(!strcmp(target,"/accounts/guest/get/?device_id=local-1234567890abcdef1234567890abcdef"));CK(!cv53_target(0,key,target,sizeof(target)));CK(!cv53_target(CV53_LOGIN,key,target,4));CK(!cv53_target(CV53_LOGIN,"bad",target,sizeof(target)));
bf_header h={{"content-type",12},{"application/json",16}};bf_response_v1 r={200,{"{}",2},&h,1};CK(cv53_guest_response(&r));r.status=500;CK(!cv53_guest_response(&r));r.status=200;r.body.size=4097;CK(!cv53_guest_response(&r));r.body.size=2;h.value=(bf_slice){"text/html",9};CK(!cv53_guest_response(&r));h.value=(bf_slice){"application/jsonx",17};CK(!cv53_guest_response(&r));h.value=(bf_slice){"application/json; charset=utf-8",31};CK(cv53_guest_response(&r));r.header_count=0;CK(!cv53_guest_response(&r));printf("%d guest route policy checks PASS\n",checks);}
