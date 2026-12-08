/* V25 LoginScene state13 calls the original legacy DailyLoginRewardInfoList
 * POST before existUser. The pinned community handler is read-only and
 * returns its own legacy list. No reward grant, fake callback or remote URL. */
#include "daily_route.h"
int cv63_daily_request(const char*s,size_t n,const void*p,size_t z){
 if(!cv58_get_path(s,n,CV63_DAILY_PATH)||!p||z<8||z>CV63_DAILY_CAP||memcmp(p,"user_id=",8))return 0;
 const unsigned char*b=p;
 /* UserInfo local generated ID is opaque, not logged or substituted. Empty
  * is valid for pre-account login. Reject additional fields and delimiters. */
 for(size_t i=8;i<z;i++){unsigned char c=b[i];if(!((c>='0'&&c<='9')||(c>='a'&&c<='z')||(c>='A'&&c<='Z')||c=='_'||c=='-'||c=='.'||c=='~'))return 0;}
 return CV63_DAILY;
}
int cv63_daily_reply(const bf_response_v1*r){
 /* The existing embedded handler emits a pinned-length base64 JSON array.
  * Only validate framing here; the actual original consumer parses records. */
 if(!r||r->status!=200||!r->body.data||r->body.size!=1356||r->header_count>128||(r->header_count&&!r->headers))return 0;
 const unsigned char*b=r->body.data;size_t n=r->body.size;
 if(memcmp(b,"W3si",4)||memcmp(b+n-4,"XQ==",4))return 0;
 for(size_t i=0;i<n-2;i++){unsigned char c=b[i];if(!((c>='0'&&c<='9')||(c>='a'&&c<='z')||(c>='A'&&c<='Z')||c=='+'||c=='/'))return 0;}
 return 1;
}
int cv63_next(int a,int b,int t,int m,int d){if(b==CV63_DAILY)return a==CV57_FEATURE&&m&&!d;return cv59_next(a,b,t,m);}
int cv63_aux(int k){return k==CV63_DAILY||cv59_aux(k);}
