#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "banner_policy.h"
static unsigned checks;
#define CK(x) do{checks++;if(!(x)){fprintf(stderr,"FAIL %d: %s\n",__LINE__,#x);exit(1);}}while(0)
static int omit(const char*i,const char*m,const char*u){return cv103_banner_omit(i,strlen(i),m,strlen(m),u,strlen(u));}
int main(void){
 const char*ids[]={"8015","8016","8017","8018","8019","8020","8021","8022","8023","8024","8025"};
 const char*names[]={"Anniversary2017_UOCBanner.png","NewYear18_UOC.png","SpringBlossom18_UOCbannerv2.png","BraveSummer18_UOCbanner.png","Anniversary2018_UOCBanner.png","ShionNendoroid_Banner.png","banner_jubilee_web.png","Valentine2019_UOCBanner.png","Spring2019_UOCBanner.png","Summer2019_UOCBanner.png","Autumn2019_UOCBanner.png"};
 for(unsigned i=0;i<11;i++)for(unsigned j=0;j<11;j++){
  CK(omit(ids[i],names[j],"")== (i==j));CK(omit(ids[i],names[j],"https://example.invalid/promotion")== (i==j));
  CK(!omit(ids[i],names[j],"/game/quest"));CK(!omit(ids[i],names[j],"https://bf-offline.invalid/bf/gme/action.php"));
 }
 CK(!omit("8014",names[0],""));CK(!omit("8015","different.png",""));CK(!omit("8015",names[0],"http://example.invalid/"));
 unsigned char object[208]={0};const char*t;size_t n;
 object[0x18]=8;memcpy(object+0x19,"8015",4);CK(cv103_str(object,0x18,&t,&n)&&n==4&&!memcmp(t,"8015",4));
 CK(cv103_str(object,0x68,&t,&n)&&n==0);object[0x18]=46;CK(!cv103_str(object,0x18,&t,&n));
 size_t cap=65,len=strlen(names[0]);const char*p=names[0];memcpy(object+0x80,&cap,8);memcpy(object+0x88,&len,8);memcpy(object+0x90,&p,8);CK(cv103_str(object,0x80,&t,&n)&&n==len&&!memcmp(t,p,n));
 len=64;memcpy(object+0x88,&len,8);CK(!cv103_str(object,0x80,&t,&n));
 printf("CV103 banner policy: %u assertions PASS\n",checks);return 0;
}
