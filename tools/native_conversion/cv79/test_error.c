#include "error_route.h"
#include "guest_route.h"
#include "tutorial_route.h"
#include <stdio.h>
#include <string.h>
#include <assert.h>
static unsigned checks;
#define CK(x) do{if(!(x)){fprintf(stderr,"CV79 check %u failed line %d\n",checks,__LINE__);return 1;}checks++;}while(0)
static int reply(int kind,const char *p,size_t n){bf_response_v1 r={200,{p,n},0,0};return cv79_reply(kind,&r);}
static const char *ids[]={"MfZyu1q9","TA4MnZX8","uV6yH5MX","d36DaiJl","T1nCVvx4","cTZ3W2JG","ynB7X5P9","nJ3A7qFp","uYF93Mhc","m2Ve9PkJ","NiYWKdzs","RUV94Dqz","rCB7ZI8x","68pTQAJv","Zw3WIoWu","5fc8bf2c","jE6Sp0q4","9TvyNR5H","2o4axPIC",
#define CV78_ROUTE(kind,id,leaf,name) id,
#include "gameplay_routes.inc"
#undef CV78_ROUTE
};
static const int kinds[]={CV54_INIT,CV57_NAME,CV57_CREATE,CV57_SKIP,CV57_UPDATE,CV64_USER,CV64_LIGHT,CV64_BADGE,CV64_CONTROL,CV67_DECK,CV67_HOME,CV67_UPDATE,CV67_EVENT,CV67_NOTICE,CV67_ARENA,CV67_CAMPAIGN,CV68_MISSION_START,CV68_MISSION_END,CV68_FRIEND,
#define CV78_ROUTE(kind,id,leaf,name) kind,
#include "gameplay_routes.inc"
#undef CV78_ROUTE
};
static size_t error(char*b,size_t cap,const char*id,int flag,int cmd,const char*message,const char*url,int reverse){int n=snprintf(b,cap,reverse?"{\"b5PH6mZa\":{\"zcJeTx18\":\"%s\",\"ZC0msu2L\":\"%s\",\"iPD12YCr\":%d,\"3e9aGpus\":%d},\"F4q6i9xe\":{\"aV6cLn3v\":\"---\",\"Hhgi79M1\":\"%s\"}}":"{\"b5PH6mZa\":{\"zcJeTx18\":\"%s\",\"ZC0msu2L\":\"%s\",\"iPD12YCr\":%d,\"3e9aGpus\":%d},\"F4q6i9xe\":{\"Hhgi79M1\":\"%s\",\"aV6cLn3v\":\"---\"}}",url,message,cmd,flag,id);assert(n>0&&(size_t)n<cap);return (size_t)n;}
int main(void){char b[20000];size_t n;for(size_t i=0;i<sizeof(kinds)/sizeof(*kinds);i++){
 int k=kinds[i];n=(size_t)snprintf(b,sizeof b,"{\"F4q6i9xe\":{\"Hhgi79M1\":\"%s\",\"aV6cLn3v\":\"---\"},\"a3vSYuq2\":{\"Kn51uR4Y\":\"AAAAAAAAAAAAAAAAAAAAAA==\"}}",ids[i]);CK(reply(k,b,n)==CV79_OK);CK(!reply(k,b,n-1));
 for(int cmd=2;cmd<=6;cmd+=2)for(int rev=0;rev<2;rev++){
 n=error(b,sizeof b,ids[i],1,cmd,"Refused \\\"item\\\" \\u65e5 \\uD83D\\uDE00 café 日本", "",rev);CK(reply(k,b,n)==cmd);for(size_t j=0;j<n;j++)CK(!reply(k,b,j));
 for(size_t j=0;j<sizeof(kinds)/sizeof(*kinds);j++)if(i!=j)CK(!reply(kinds[j],b,n));
 bf_response_v1 r={500,{b,n},0,0};CK(!cv79_reply(k,&r));r.status=200;r.header_count=1;CK(!cv79_reply(k,&r));
 }
 n=error(b,sizeof b,ids[i],1,2,"error","https://example.invalid/",0);CK(!reply(k,b,n));
 for(int cmd=0;cmd<12;cmd++)if(cmd!=2&&cmd!=4&&cmd!=6){n=error(b,sizeof b,ids[i],1,cmd,"x","",0);CK(!reply(k,b,n));}
 n=error(b,sizeof b,ids[i],2,2,"x","",0);CK(!reply(k,b,n));
 const char*bad[]={"\\u0000","\\uD800","\\uDC00","\\uD800\\u0041","\\x","\001","\xc0\x80","\xed\xa0\x80","\xf4\x90\x80\x80"};for(size_t j=0;j<sizeof(bad)/sizeof(*bad);j++){n=error(b,sizeof b,ids[i],1,2,bad[j],"",0);CK(!reply(k,b,n));}
 }
 for(int a=0;a<=CV78_MISSION_RESTART;a++)for(int q=0;q<=CV78_MISSION_RESTART;q++)for(int f=0;f<8;f++){
 CK(cv79_next(a,0,CV79_OK,f&1,f&2,f&4,q)==cv78_next(a,q,f&1,f&2,f&4));CK(cv79_next(a,0,CV79_RETRY,f&1,f&2,f&4,q)==cv78_next(a,q,f&1,f&2,f&4));CK(!cv79_next(a,0,CV79_CLOSE,f&1,f&2,f&4,q));}
 CK(!cv79_next(CV53_LOGIN,CV54_INIT,CV79_RETURN,0,0,0,CV67_HOME));CK(cv79_next(CV68_MISSION_START,CV78_MISSION_CONTINUE,CV79_RETRY,1,1,1,CV78_MISSION_CONTINUE));CK(!cv79_next(CV67_HOME,CV68_MISSION_START,CV79_RETRY,1,1,1,CV68_MISSION_END));CK(cv79_next(CV68_MISSION_START,CV78_MISSION_CONTINUE,CV79_RETURN,1,1,1,CV67_HOME));
 n=error(b,sizeof b,ids[0],1,2,"x","",0);b[n++]='x';CK(!reply(kinds[0],b,n));
 n=(size_t)snprintf(b,sizeof b,"{\"F4q6i9xe\":{\"Hhgi79M1\":\"MfZyu1q9\",\"aV6cLn3v\":\"---\"},\"b5PH6mZa\":{\"3e9aGpus\":1,\"iPD12YCr\":2,\"ZC0msu2L\":\"x\",\"zcJeTx18\":\"\"},\"a3vSYuq2\":{\"Kn51uR4Y\":\"AAAAAAAAAAAAAAAAAAAAAA==\"}}");CK(!reply(kinds[0],b,n));
 n=(size_t)snprintf(b,sizeof b,"{\"F4q6i9xe\":{\"Hhgi79M1\":\"MfZyu1q9\",\"aV6cLn3v\":\"---\"},\"b5PH6mZa\":{\"3e9aGpus\":1,\"iPD12YCr\":2,\"ZC0msu2L\":\"x\",\"iPD12YCr\":4}}");CK(!reply(kinds[0],b,n));
 printf("CV79 %u host assertions PASS; genuine response framing and refusal-aware admission only\n",checks);return 0;}
