#include "init_route.h"
#include "guest_route.h"
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static unsigned checks;
#define CK(x) do{assert(x);checks++;}while(0)
#define U(s,ok) CK(cv54_init_url(s,strlen(s))==(ok))
#define E(s,r,ok) CK(cv54_envelope(s,strlen(s),r)==(ok))
#define HDR "\"F4q6i9xe\":{\"Hhgi79M1\":\"MfZyu1q9\",\"aV6cLn3v\":\"42\"}"
#define RES "\"F4q6i9xe\":{\"Hhgi79M1\":\"MfZyu1q9\",\"aV6cLn3v\":\"---\"}"
#define BODY "\"a3vSYuq2\":{\"Kn51uR4Y\":\"AAAAAAAAAAAAAAAAAAAAAA==\"}"
int main(void){
 U("https://bf-offline.invalid/bf/gme/action.php",1);U("http://bf-offline.invalid/actionSymbol/qHNx5D4d.php",1);U("https://bf-offline.invalid/bf/gme/actionSymbol/qHNx5D4d.php",1);
 U("https://bf-offline.invalid/bf/gme/action.php?x=1",0);U("https://bf-offline.invalid/bf/gme/action.php#x",0);U("https://bf-offline.invalid.evil/bf/gme/action.php",0);U("https://bf-offline.invalid@evil/bf/gme/action.php",0);U("https://bf-offline.invalid:443/bf/gme/action.php",0);U("https://bf-offline.invalid/actionSymbol/other.php",0);U("https://bf-offline.invalid/bf/gme/action.php/",0);U("https://bf-offline.invalid//bf/gme/action.php",0);CK(!cv54_init_url(NULL,1));
 E("{" HDR "," BODY "}",0,1);E("{ " BODY ", " HDR " }\n",0,1);E("{" RES "," BODY "}",1,1);E("{" HDR "," BODY "}",1,0);E("{" RES "," BODY "}",0,0);E("{" HDR "," HDR "}",0,0);E("{" BODY "," BODY "}",0,0);E("{" HDR "," BODY ",\"b5PH6mZa\":{}}",0,0);E("{" HDR "," BODY "}junk",0,0);E("{" HDR "," BODY,0,0);E("{" HDR "}",0,0);E("{\"F4q6i9xe\":{\"Hhgi79M1\":\"uV6yH5MX\",\"aV6cLn3v\":\"42\"}," BODY "}",0,0);E("{\"F4q6i9xe\":{\"Hhgi79M1\":\"MfZyu1q9\",\"aV6cLn3v\":\"token\"}," BODY "}",0,0);E("{\"F4q6i9xe\":{\"Hhgi79M1\":\"MfZyu1q9\",\"Hhgi79M1\":\"MfZyu1q9\"}," BODY "}",0,0);
 E("{" HDR ",\"a3vSYuq2\":{\"Kn51uR4Y\":\"AAAA\"}}",0,0);E("{" HDR ",\"a3vSYuq2\":{\"Kn51uR4Y\":\"AAAAAAAAAAAAAAAAAAAAA===\"}}",0,0);E("{" HDR ",\"a3vSYuq2\":{\"Kn51uR4Y\":\"AAAAAAAAAAAAAAAAAAAAA! ==\"}}",0,0);E("{" HDR ",\"a3vSYuq2\":{\"Kn51uR4Y\":\"\"}}",0,0);CK(!cv54_envelope(NULL,1,0));CK(!cv54_envelope("{}",CV54_REQ_CAP+1,0));CK(!cv54_envelope("{}",CV54_RESP_CAP+1,1));
 for(int a=0;a<=4;a++)for(int b=0;b<=4;b++)CK(cv54_next(a,b)==(cv53_next(a,b)||(a==CV53_LOGIN&&b==CV54_INIT)));
 bf_response_v1 r={200,{"{" RES "," BODY "}",sizeof("{" RES "," BODY "}")-1},NULL,0};CK(cv54_reply(&r));r.status=401;CK(!cv54_reply(&r));r.status=200;r.body=(bf_slice){"{}",2};CK(!cv54_reply(&r));CK(!cv54_reply(NULL));
 /* Match historical 5,783,256 plaintext bytes with real AES-block/base64 size. */
 size_t enc=(5783256u/16+1)*16, b64=((enc+2)/3)*4;const char *pre="{" RES ",\"a3vSYuq2\":{\"Kn51uR4Y\":\"",*post="\"}}";size_t n=strlen(pre)+b64+strlen(post);char *big=malloc(n+1);CK(big!=NULL);memcpy(big,pre,strlen(pre));memset(big+strlen(pre),'A',b64);for(size_t i=0;i<(3-enc%3)%3;i++)big[strlen(pre)+b64-1-i]='=';memcpy(big+strlen(pre)+b64,post,strlen(post)+1);CK(n>7u*1024u*1024u&&n<CV54_RESP_CAP);CK(cv54_envelope(big,n,1));CK(!cv54_envelope(big,n,0));r.body=(bf_slice){big,n};CK(cv54_reply(&r));big[strlen(pre)+b64/2]='!';CK(!cv54_reply(&r));free(big);printf("%u Initialize route/envelope checks PASS\n",checks);return 0;
}
