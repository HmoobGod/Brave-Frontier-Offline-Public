#!/usr/bin/env python3
"""CV99: original post-login account update through existing local handler."""
import pathlib, subprocess, sys
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:
    subprocess.run([sys.executable,str(here.parent/'cv98/prepare.py'),str(out)],check=True)
def edit(n,a,b):
    p=out/n;s=p.read_text()
    if s.count(a)!=1:raise ValueError((n,a,s.count(a)))
    p.write_text(s.replace(a,b))
edit('startup_get.h','int cv58_next(int completed,int requested,int time_seen);','''int cv58_next(int completed,int requested,int time_seen);
enum {CV99_ACCOUNT_UPDATE=56};
#define CV99_UPDATE_PATH "/accounts/game_user/update/"
int cv99_update_url(const char*,size_t);
int cv99_update_reply(const bf_response_v1*);
int cv99_next(int,int,int,int,int,int,int,int);
int cv99_aux(int);''')
p=out/'init_route.c';p.write_text(p.read_text()+'''\n/* Original LoginScene calls GumiLiveManager::sendUserCountry after choosing
 * Home. The pinned server's HandleGameUserUpdate ignores the query and
 * returns JSON status only. Never send identifiers or query bytes to it. */
static int cv99_ascii(unsigned char c){return (c>='a'&&c<='z')||(c>='A'&&c<='Z')||(c>='0'&&c<='9');}
static int cv99_hex(unsigned char c){return (c>='0'&&c<='9')||(c>='A'&&c<='F')||(c>='a'&&c<='f');}
int cv99_update_url(const char*s,size_t n){
 if(!s||!n||n>8192)return 0;
 const char*origins[]={"https://bf-offline.invalid" CV99_UPDATE_PATH,"http://bf-offline.invalid" CV99_UPDATE_PATH};
 size_t i=0;for(unsigned j=0;j<2;j++){size_t z=strlen(origins[j]);if(n>z&&!memcmp(s,origins[j],z)&&s[z]=='?'){i=z+1;break;}}
 if(!i||i==n)return 0;
 unsigned fields=0;while(i<n){size_t start=i;
  while(i<n&&(cv99_ascii(s[i])||s[i]=='_'||s[i]=='-'))i++;
  if(i==start||i-start>64||i==n||s[i++]!='='||++fields>32)return 0;
  while(i<n&&s[i]!='&'){unsigned char c=s[i++];if(c=='%'){if(n-i<2||!cv99_hex(s[i])||!cv99_hex(s[i+1]))return 0;i+=2;}else if(!cv99_ascii(c)&&!(c&&strchr("-_.~+/=",c)))return 0;}
  if(i<n&&++i==n)return 0;
 }return CV99_ACCOUNT_UPDATE;
}
int cv99_update_reply(const bf_response_v1*r){
 static const char body[]="{\\"status\\":\\"successful\\"}";
 return cv53_guest_response(r)&&r->body.size==sizeof(body)-1&&!memcmp(r->body.data,body,sizeof(body)-1);
}
int cv99_next(int completed,int active,int outcome,int t,int m,int d,int seen,int next){
 if(next!=CV99_ACCOUNT_UPDATE)return cv79_next(completed,active,outcome,t,m,d,next);
 int prior=active?active:completed;
 return outcome==CV79_OK&&!seen&&(prior==CV64_LIGHT||prior==CV67_HOME);
}
int cv99_aux(int k){return k==CV99_ACCOUNT_UPDATE||cv63_aux(k);}
''')
edit('route.c','static int active_kind,completed_kind,deferred_kind,title_reported,time_seen,maintenance_seen,daily_seen;','static int active_kind,completed_kind,deferred_kind,title_reported,time_seen,maintenance_seen,daily_seen,account_update_seen;')
edit('route.c',' return cv53_guest_url(t,n);',' int k=cv53_guest_url(t,n);return k?k:cv99_update_url(t,n);')
edit('route.c','static void checked_feature_reply(','''static void checked_account_update_reply(void*unused,const bf_response_v1*r){(void)unused;guest_completion(guest_context,cv99_update_reply(r)?r:0);}
static int32_t account_update_dispatch(const bf_request_v1*ignored,bf_completion_v1 cb,void*ctx){
 (void)ignored;if(active_kind!=CV99_ACCOUNT_UPDATE)return BF_INVALID;
 guest_completion=cb;guest_context=ctx;
 const bf_request_v1 req={{"GET",3},{CV99_UPDATE_PATH,sizeof(CV99_UPDATE_PATH)-1},{0,0},0,0};
 return dispatch(&req,checked_account_update_reply,0);
}
static void checked_feature_reply(''')
edit('route.c','static void deliver(void*r,int status,const unsigned char*bytes,size_t n){','static void deliver(void*r,int status,const unsigned char*bytes,size_t n){')
edit('route.c',' if(!cv79_next(completed_kind,0,reply_outcome,time_seen,maintenance_seen,daily_seen,kind))',' if(!cv99_next(completed_kind,0,reply_outcome,time_seen,maintenance_seen,daily_seen,account_update_seen,kind))')
edit('route.c',' if(!already_retained)retain(r);',' if(kind==CV99_ACCOUNT_UPDATE&&request_guest_kind(r)!=kind)stop("STOP account update: deferred request changed");\n if(!already_retained)retain(r);')
edit('route.c','time_seen=0;maintenance_seen=0;daily_seen=0;}active_kind=kind;','time_seen=0;maintenance_seen=0;daily_seen=0;account_update_seen=0;}active_kind=kind;')
edit('route.c','if(kind==CV63_DAILY)daily_seen=1;mailbox.dispatch=','if(kind==CV63_DAILY)daily_seen=1;if(kind==CV99_ACCOUNT_UPDATE)account_update_seen=1;mailbox.dispatch=')
edit('route.c','kind==CV63_DAILY?daily_dispatch:guest_dispatch;','kind==CV63_DAILY?daily_dispatch:kind==CV99_ACCOUNT_UPDATE?account_update_dispatch:guest_dispatch;')
edit('route.c','cv79_next(completed_kind,cv63_aux(active_kind)?0:active_kind,reply_outcome,time_seen,maintenance_seen,daily_seen,kind)','cv99_next(completed_kind,cv99_aux(active_kind)?0:active_kind,reply_outcome,time_seen,maintenance_seen,daily_seen,account_update_seen,kind)')
edit('route.c','if(!cv63_aux(active_kind)&&reply_outcome==CV79_OK)','if(!cv99_aux(active_kind)&&reply_outcome==CV79_OK)')
edit('route.c','logline(cv63_aux(active_kind)?game_msg(active_kind,2):','logline(cv99_aux(active_kind)?game_msg(active_kind,2):')
# Account update uses the genuine JSON response. No request payload or result is fabricated.
p=out/'route.c';s=p.read_text();needle='static const char*game_msg(int kind,int phase){';assert s.count(needle)==1;s=s.replace(needle,needle+'\n if(kind==CV99_ACCOUNT_UPDATE)return phase==0?"PASS account update: original post-login GET admitted; identifiers withheld":phase==1?"PASS account update: genuine embedded status published":"PASS account update: original response drained";');p.write_text(s)
for n in ('AndroidManifest.xml','WorkerEntry.java','MainActivity.java','build.sh'):
    p=out/n;s=p.read_text()
    for a,b in [('org.bravefrontier.cv98network','org.bravefrontier.cv99update'),('98001','99001'),('CV98','CV99')]:s=s.replace(a,b)
    p.write_text(s)
print('CV99: existing local account-update handler; no external traffic or identity forwarding')
