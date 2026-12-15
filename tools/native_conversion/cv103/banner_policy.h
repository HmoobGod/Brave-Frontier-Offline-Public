#ifndef CV103_BANNER_POLICY_H
#define CV103_BANNER_POLICY_H
#include <stddef.h>
#include <stdint.h>
#include <string.h>
/* Only the eleven known missing historical promotions. Neither unknown
 * records nor gameplay banners are omitted. No download result is altered. */
static inline int cv103_eq(const char*s,size_t n,const char*t){return s&&n==strlen(t)&&!memcmp(s,t,n);}
static inline int cv103_banner_omit(const char*id,size_t ni,const char*img,size_t nm,const char*url,size_t nu){
 static const char*const ids[]={"8015","8016","8017","8018","8019","8020","8021","8022","8023","8024","8025"};
 static const char*const names[]={"Anniversary2017_UOCBanner.png","NewYear18_UOC.png","SpringBlossom18_UOCbannerv2.png","BraveSummer18_UOCbanner.png","Anniversary2018_UOCBanner.png","ShionNendoroid_Banner.png","banner_jubilee_web.png","Valentine2019_UOCBanner.png","Spring2019_UOCBanner.png","Summer2019_UOCBanner.png","Autumn2019_UOCBanner.png"};
 if(!url||nu>160||(nu&& (nu<9||memcmp(url,"https://",8)|| (nu>=26&&!memcmp(url+8,"bf-offline.invalid",18)))))return 0;
 for(size_t i=0;i<sizeof(ids)/sizeof(*ids);i++)if(cv103_eq(id,ni,ids[i])&&cv103_eq(img,nm,names[i]))return 1;
 return 0;
}
/* V26's exact libc++ string layout is also used by the existing route code.
 * Only the pinned BannerInfoMst object and the verified parser caller reach this. */
static inline int cv103_str(const void*obj,size_t offset,const char**text,size_t*len){
 const unsigned char*s=(const unsigned char*)obj+offset;size_t n;const char*t;
 if(s[0]&1){size_t cap;memcpy(&cap,s,8);memcpy(&n,s+8,8);memcpy(&t,s+16,8);if(!t||n>160||n>=(cap&~(size_t)1))return 0;}
 else{n=s[0]>>1;t=(const char*)s+1;if(n>22)return 0;}
 *text=t;*len=n;return 1;
}
#endif
