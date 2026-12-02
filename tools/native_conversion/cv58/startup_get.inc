/* Native NetworkRequest adds '?' after the requested path even when its
 * dictionary is null/empty. Only the exact two source-verified startup GET
 * paths and an optional EMPTY query are admitted. Never forward raw URLs. */
#include "startup_get.h"
#include <stdint.h>
static int cv58_get_path(const char*s,size_t n,const char*p){
 if(!s||!n||n>256)return 0;
 if(s[n-1]=='?')--n;
 return cv57_path(s,n,p);
}
int cv58_startup_get(const char*s,size_t n){
 if(cv58_get_path(s,n,"/bf/gme/featureCheck.php"))return CV57_FEATURE;
 if(cv58_get_path(s,n,"/bf/gme/action/getServerTime.php"))return CV58_TIME;
 return 0;
}
int cv58_time_reply(const bf_response_v1*r){
 if(!r||r->status!=200||!r->body.data||!r->body.size||r->body.size>10||r->header_count>128||(r->header_count&&!r->headers))return 0;
 const unsigned char*s=(const unsigned char*)r->body.data;uint64_t v=0;
 if(s[0]=='0')return 0;
 for(size_t i=0;i<r->body.size;i++){if(s[i]<'0'||s[i]>'9')return 0;v=v*10+(s[i]-'0');}
 /* Original consumer calls CommonUtils::StrToInt. Keep its signed range. */
 return v>0&&v<=INT32_MAX;
}
int cv58_next(int a,int b,int time_seen){
 if(b==CV58_TIME)return !time_seen&&(a==CV54_INIT||a==CV57_FEATURE||a==CV57_NAME||a==CV57_CREATE||a==CV57_SKIP||a==CV57_UPDATE);
 return cv57_next(a,b);
}
/* Only fixed categories; no raw path, host, token, query, name or device ID. */
const char*cv58_rejection(const char*s,size_t n){
 if(!s||!n||n>8192)return "STOP route: invalid URL representation; no fallback";
 const char*origins[]={"https://bf-offline.invalid/","http://bf-offline.invalid/"};
 size_t off=0;for(unsigned i=0;i<2;i++){size_t z=strlen(origins[i]);if(n>=z&&!memcmp(s,origins[i],z)){off=z;break;}}
 if(!off)return "STOP route: GET origin outside synthetic authority; no fallback";
 const char*p=s+off;size_t len=n-off;
 const char*names[]={"bf/gme/featureCheck.php","bf/gme/action/getServerTime.php"};
 for(unsigned i=0;i<2;i++){size_t z=strlen(names[i]);if(len>=z&&!memcmp(p,names[i],z)&&(len==z||p[z]=='?'))return i?"STOP route: server-time GET query or shape mismatch; no fallback":"STOP route: feature GET query or shape mismatch; no fallback";}
 return "STOP route: unclassified synthetic-origin GET path; no fallback";
}
