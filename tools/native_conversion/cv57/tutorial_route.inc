/* Appended to the existing bounded envelope parser; no new crypto or server simulation. */
#include "tutorial_route.h"
static const char *cv57_id(int kind){switch(kind){case CV54_INIT:return "MfZyu1q9";case CV57_NAME:return "TA4MnZX8";case CV57_CREATE:return "uV6yH5MX";case CV57_SKIP:return "d36DaiJl";case CV57_UPDATE:return "T1nCVvx4";default:return 0;}}
int cv57_game(int kind){return cv57_id(kind)!=0;}
static int cv57_path(const char *s,size_t n,const char *p){const char* origins[]={"https://bf-offline.invalid","http://bf-offline.invalid"};if(!s||n>256)return 0;for(unsigned i=0;i<2;i++){size_t m=strlen(origins[i]);if(n>m&&!memcmp(s,origins[i],m)&&eq(s+m,n-m,p))return 1;}return 0;}
int cv57_feature_url(const char*s,size_t n){return cv57_path(s,n,"/bf/gme/featureCheck.php");}
static int cv57_url(int kind,const char*s,size_t n){
 if(cv57_path(s,n,"/bf/gme/action.php"))return 1;
 const char *leaf=kind==CV54_INIT?"qHNx5D4d":kind==CV57_NAME?"3qrWb9Q6":kind==CV57_CREATE?"7jz4FDpS":kind==CV57_SKIP?"action":kind==CV57_UPDATE?"01YABGWc":0;
 if(!leaf)return 0;
 char p[64];int k=snprintf(p,sizeof(p),"/actionSymbol/%s.php",leaf);if(k<=0||(size_t)k>=sizeof(p))return 0;
 if(cv57_path(s,n,p))return 1;
 k=snprintf(p,sizeof(p),"/bf/gme/actionSymbol/%s.php",leaf);return k>0&&(size_t)k<sizeof(p)&&cv57_path(s,n,p);
}
int cv57_game_kind(const char*s,size_t n,const void*b,size_t z){const int kinds[]={CV54_INIT,CV57_NAME,CV57_CREATE,CV57_SKIP,CV57_UPDATE};for(unsigned i=0;i<sizeof(kinds)/sizeof(*kinds);i++){int k=kinds[i];if(cv57_url(k,s,n)&&cv57_envelope_id(b,z,0,cv57_id(k)))return k;}return 0;}
int cv57_game_reply(int kind,const bf_response_v1*r){const char*id=cv57_id(kind);return id&&r&&r->status==200&&cv57_envelope_id(r->body.data,r->body.size,1,id);}
/* The pinned server serializes a flat feature object containing integers and strings.
 * Accept only a complete flat object with exactly one numeric tutorial_skip=1. */
int cv57_feature_reply(const bf_response_v1*r){
 if(!cv53_guest_response(r))return 0;
 struct cursor c={(const unsigned char*)r->body.data,(const unsigned char*)r->body.data+r->body.size};unsigned count=0,enabled=0;
 if(!take(&c,'{'))return 0;
 do{const char*k,*v;size_t kn,vn;if(!key(&c,&k,&kn))return 0;ws(&c);int skip=eq(k,kn,"tutorial_skip");if(c.p==c.end)return 0;
  if(*c.p=='"'){if(skip||!str(&c,&v,&vn))return 0;}
  else{const unsigned char*b=c.p;if(*c.p=='-')c.p++;if(c.p==c.end||*c.p<'0'||*c.p>'9')return 0;if(*c.p=='0')c.p++;else while(c.p<c.end&&*c.p>='0'&&*c.p<='9')c.p++;if(skip){count++;enabled=(c.p-b==1&&*b=='1');}}
  ws(&c);if(c.p==c.end)return 0;if(*c.p=='}'){c.p++;ws(&c);return c.p==c.end&&count==1&&enabled;}if(*c.p++!=',')return 0;
 }while(1);
}
/* Keep every original DLS/guest transition. New actions are scoped to this
 * isolated new-player startup; no gameplay endpoint or remote fallback. */
int cv57_next(int a,int b){return cv54_next(a,b)||(a==CV54_INIT&&b==CV57_FEATURE)||(a==CV57_FEATURE&&(b==CV57_NAME||b==CV57_CREATE))||(a==CV57_NAME&&(b==CV57_NAME||b==CV57_CREATE))||(a==CV57_CREATE&&(b==CV57_SKIP||b==CV57_UPDATE||b==CV54_INIT))||(a==CV57_SKIP&&(b==CV57_UPDATE||b==CV54_INIT))||(a==CV57_UPDATE&&(b==CV57_UPDATE||b==CV57_SKIP||b==CV54_INIT));}
