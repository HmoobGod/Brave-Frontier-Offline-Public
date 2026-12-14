#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "startup_get.h"
#include "error_route.h"
#include "home_route.h"
static unsigned checks,additions;
#define CK(x) do{checks++;if(!(x)){fprintf(stderr,"FAIL %d: %s\n",__LINE__,#x);exit(1);}}while(0)
static int parent(int c,int a,int o,int t,int m,int d,int seen,int n){
 if(n!=CV99_ACCOUNT_UPDATE)return cv79_next(c,a,o,t,m,d,n);
 return o==CV79_OK&&!seen&&((a?a:c)==CV64_LIGHT||(a?a:c)==CV67_HOME);
}
int main(void){
 CK(cv99_next(CV64_LIGHT,0,CV79_OK,0,1,1,1,CV58_TIME));
 CK(!cv99_next(CV64_LIGHT,0,CV79_OK,1,1,1,1,CV58_TIME));
 CK(!cv99_next(CV64_LIGHT,0,CV79_CLOSE,0,1,1,1,CV58_TIME));
 CK(!cv99_next(CV64_LIGHT,0,CV79_RETRY,0,1,1,1,CV58_TIME));
 CK(!cv99_next(CV64_LIGHT,0,CV79_RETURN,0,1,1,1,CV58_TIME));
 CK(cv99_aux(CV58_TIME));
 CK(cv99_next(CV64_LIGHT,0,CV79_OK,1,1,1,1,CV67_HOME));
 const char*url="https://bf-offline.invalid/bf/gme/action/getServerTime.php";
 CK(cv59_startup_get(url,strlen(url))==CV58_TIME);
 const char*bad="https://external.invalid/bf/gme/action/getServerTime.php";
 CK(!cv59_startup_get(bad,strlen(bad)));
 const int outcomes[]={CV79_OK,CV79_RETRY,CV79_CLOSE,CV79_RETURN};
 for(int c=0;c<=56;c++)for(int a=0;a<=56;a++)for(unsigned o=0;o<4;o++)for(int f=0;f<16;f++)for(int n=0;n<=56;n++){
  int t=!!(f&1),m=!!(f&2),d=!!(f&4),s=!!(f&8);
  int old=parent(c,a,outcomes[o],t,m,d,s,n),now=cv99_next(c,a,outcomes[o],t,m,d,s,n);
  int add=n==CV58_TIME&&outcomes[o]==CV79_OK&&!t&&(a?a:c)==CV64_LIGHT;
  CK(now==!!(old||add)); if(now&&!old)additions++;
 }
 CK(additions>0);printf("CV101: %u assertions PASS; %u exact late-time admissions added\n",checks,additions);return 0;
}
