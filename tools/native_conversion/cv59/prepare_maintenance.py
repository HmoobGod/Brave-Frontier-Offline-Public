#!/usr/bin/env python3
"""CV59.2: native LoginScene maintenance probe, genuine empty local response."""
import pathlib,subprocess,sys
here=pathlib.Path(__file__).resolve().parent;out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:subprocess.run([sys.executable,str(here/'prepare.py'),str(out)],check=True)
def edit(name,old,new):
 p=out/name;s=p.read_text();assert s.count(old)==1,(name,old,s.count(old));p.write_text(s.replace(old,new))
edit('startup_get.h','int cv58_startup_get(const char*,size_t);','''enum {CV59_MAINTENANCE=11};
int cv59_startup_get(const char*,size_t);
int cv59_maintenance_reply(const bf_response_v1*);
int cv59_next(int completed,int requested,int time_seen,int maintenance_seen);
int cv59_aux(int kind);
const char*cv59_rejection(const char*,size_t);
int cv58_startup_get(const char*,size_t);''')
p=out/'init_route.c';p.write_text(p.read_text()+'''
/* Original LoginScene state 15 calls MaintenanceNoticeInfo; the exact pinned
 * community server returns HTTP 200 with an empty body for no maintenance.
 * Admit that genuine response only for this precise route, never for other GETs. */
int cv59_startup_get(const char*s,size_t n){
 if(cv58_get_path(s,n,"/bf/gme/maintenanceClient.php"))return CV59_MAINTENANCE;
 return cv58_startup_get(s,n);
}
int cv59_maintenance_reply(const bf_response_v1*r){
 return r&&r->status==200&&r->body.size==0&&r->header_count<=128&&(!r->header_count||r->headers);
}
int cv59_aux(int kind){return kind==CV58_TIME||kind==CV59_MAINTENANCE;}
int cv59_next(int a,int b,int time_seen,int maintenance_seen){
 if(b==CV59_MAINTENANCE)return !maintenance_seen&&a==CV57_FEATURE;
 return cv58_next(a,b,time_seen);
}
const char*cv59_rejection(const char*s,size_t n){
 if(s&&n&&n<=8192){const char*origins[]={"https://bf-offline.invalid/bf/gme/maintenanceClient.php","http://bf-offline.invalid/bf/gme/maintenanceClient.php"};
  for(unsigned i=0;i<2;i++){size_t z=strlen(origins[i]);if(n>=z&&!memcmp(s,origins[i],z)&&(n==z||s[z]=='?'))return "STOP route: maintenance GET query or shape mismatch; no fallback";}}
 return cv58_rejection(s,n);
}
''')
edit('route.c','title_reported,time_seen;','title_reported,time_seen,maintenance_seen;')
edit('route.c','return cv58_startup_get(t,n);}','return cv59_startup_get(t,n);}')
edit('route.c','return cv58_rejection(t,n);}','return cv59_rejection(t,n);}')
edit('route.c','static const char*game_msg(int kind,int phase){','''static void checked_maintenance_reply(void*unused,const bf_response_v1*r){(void)unused;guest_completion(guest_context,cv59_maintenance_reply(r)?r:0);}
static int32_t maintenance_dispatch(const bf_request_v1*ignored,bf_completion_v1 cb,void*ctx){(void)ignored;if(active_kind!=CV59_MAINTENANCE)return BF_INVALID;guest_completion=cb;guest_context=ctx;const bf_request_v1 req={{"GET",3},{"/bf/gme/maintenanceClient.php",sizeof("/bf/gme/maintenanceClient.php")-1},{0,0},0,0};return dispatch(&req,checked_maintenance_reply,0);}
static const char*game_msg(int kind,int phase){if(kind==CV59_MAINTENANCE)return phase==0?"PASS startup: original LoginScene maintenance GET admitted":phase==1?"PASS startup: actual embedded empty maintenance response published":"PASS startup: original maintenance response queue drained";''')
edit('route.c','status!=200||!n||n>','status!=200||(active_kind==CV59_MAINTENANCE?n!=0:!n)||n>')
edit('route.c','if(writer((void*)bytes,1,n,(char*)res+p[RESPONSE_DATA])!=n)','if(n&&writer((void*)bytes,1,n,(char*)res+p[RESPONSE_DATA])!=n)')
edit('route.c','!cv58_next(completed_kind,kind,time_seen)','!cv59_next(completed_kind,kind,time_seen,maintenance_seen)')
edit('route.c','if(kind==CV58_TIME)time_seen=1;mailbox.dispatch=','if(kind==CV58_TIME)time_seen=1;if(kind==CV59_MAINTENANCE)maintenance_seen=1;mailbox.dispatch=')
edit('route.c','kind==CV58_TIME?time_dispatch:guest_dispatch','kind==CV58_TIME?time_dispatch:kind==CV59_MAINTENANCE?maintenance_dispatch:guest_dispatch')
edit('route.c','!cv58_next(active_kind==CV58_TIME?completed_kind:active_kind,kind,time_seen)','!cv59_next(cv59_aux(active_kind)?completed_kind:active_kind,kind,time_seen,maintenance_seen)')
edit('route.c','if(active_kind!=CV58_TIME)completed_kind=active_kind;','if(!cv59_aux(active_kind))completed_kind=active_kind;')
edit('route.c','logline(active_kind==CV58_TIME?game_msg(active_kind,2):','logline(cv59_aux(active_kind)?game_msg(active_kind,2):')
edit('AndroidManifest.xml','android:versionCode="59001" android:versionName="CV59.1"','android:versionCode="59002" android:versionName="CV59.2"')
edit('build.sh','Signed CV59 original DLC candidate; native tutorial skip and Home pending.','Signed CV59.2 original DLC and LoginScene maintenance candidate; native tutorial skip and Home pending.')
print('CV59.2: source-backed exact original maintenance GET with scoped genuine empty-body delivery')
