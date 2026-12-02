/* Independent strict envelope admission, based on the pinned community gme.kdl.
 * No decoding, token substitution, header forwarding, remote traffic or raw logging.
 * The genuine embedded Initialize handler decrypts and authenticates the request. */
#include "init_route.h"
#include "guest_route.h"
#include <string.h>
static int eq(const char*s,size_t n,const char*t){return n==strlen(t)&&!memcmp(s,t,n);}
int cv54_init_url(const char*s,size_t n){
 static const char*const origins[]={"https://bf-offline.invalid","http://bf-offline.invalid"};
 static const char*const paths[]={"/bf/gme/action.php","/bf/gme/actionSymbol/qHNx5D4d.php","/actionSymbol/qHNx5D4d.php"};
 if(!s||n>256)return 0;
 for(unsigned i=0;i<2;i++){size_t m=strlen(origins[i]);if(n>m&&!memcmp(s,origins[i],m))for(unsigned j=0;j<3;j++)if(eq(s+m,n-m,paths[j]))return 1;}return 0;
}
struct cursor{const unsigned char*p,*end;};
static void ws(struct cursor*c){while(c->p<c->end&&(*c->p==' '||*c->p=='\t'||*c->p=='\r'||*c->p=='\n'))c->p++;}
static int take(struct cursor*c,unsigned char v){ws(c);if(c->p==c->end||*c->p!=v)return 0;c->p++;return 1;}
/* Only protocol strings with unescaped ASCII are allowed; no ambiguous JSON keys. */
static int str(struct cursor*c,const char**s,size_t*n){if(!take(c,'"'))return 0;const unsigned char*b=c->p;while(c->p<c->end&&*c->p!='"'){unsigned char v=*c->p++;if(v<32||v>126||v=='\\')return 0;}if(c->p==c->end)return 0;*s=(const char*)b;*n=(size_t)(c->p-b);c->p++;return 1;}
static int key(struct cursor*c,const char**s,size_t*n){return str(c,s,n)&&take(c,':');}
static int b64(const char*s,size_t n){if(!n||n%4)return 0;size_t pad=0;while(pad<2&&s[n-pad-1]=='=')pad++;for(size_t i=0;i<n-pad;i++){unsigned char v=s[i];if(!((v>='A'&&v<='Z')||(v>='a'&&v<='z')||(v>='0'&&v<='9')||v=='+'||v=='/'))return 0;}return ((n/4)*3-pad)%16==0;}
static int header(struct cursor*c,int response){unsigned seen=0;if(!take(c,'{'))return 0;for(unsigned i=0;i<2;i++){const char*k,*v;size_t kn,vn;if(i&&!take(c,','))return 0;if(!key(c,&k,&kn)||!str(c,&v,&vn))return 0;if(eq(k,kn,"Hhgi79M1")&&!(seen&1)&&eq(v,vn,"MfZyu1q9"))seen|=1;else if(eq(k,kn,"aV6cLn3v")&&!(seen&2)){if(response){if(!eq(v,vn,"---"))return 0;}else{if(!vn||vn>10)return 0;for(size_t j=0;j<vn;j++)if(v[j]<'0'||v[j]>'9')return 0;}seen|=2;}else return 0;}return seen==3&&take(c,'}');}
static int body(struct cursor*c){const char*k,*v;size_t kn,vn;return take(c,'{')&&key(c,&k,&kn)&&eq(k,kn,"Kn51uR4Y")&&str(c,&v,&vn)&&b64(v,vn)&&take(c,'}');}
int cv54_envelope(const void*p,size_t n,int response){if(!p||!n||n>(response?CV54_RESP_CAP:CV54_REQ_CAP))return 0;struct cursor c={(const unsigned char*)p,(const unsigned char*)p+n};unsigned seen=0;if(!take(&c,'{'))return 0;for(unsigned i=0;i<2;i++){const char*k;size_t kn;if(i&&!take(&c,','))return 0;if(!key(&c,&k,&kn))return 0;if(eq(k,kn,"F4q6i9xe")&&!(seen&1)&&header(&c,response))seen|=1;else if(eq(k,kn,"a3vSYuq2")&&!(seen&2)&&body(&c))seen|=2;else return 0;}if(seen!=3||!take(&c,'}'))return 0;ws(&c);return c.p==c.end;}
int cv54_reply(const bf_response_v1*r){return r&&r->status==200&&cv54_envelope(r->body.data,r->body.size,1);}
int cv54_next(int a,int b){return cv53_next(a,b)||(a==CV53_LOGIN&&b==CV54_INIT);}
