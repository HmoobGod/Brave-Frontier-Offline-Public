#!/usr/bin/env python3
"""CV63 exact legacy daily list transport; actual existing server reply only."""
import pathlib, shutil, subprocess, sys
here=pathlib.Path(__file__).resolve().parent; out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]: subprocess.run([sys.executable,str(here.parent/'cv62/prepare.py'),str(out)],check=True)
def edit(name,old,new,count=1):
 p=out/name;s=p.read_text();assert s.count(old)==count,(name,old,s.count(old));p.write_text(s.replace(old,new))
shutil.copyfile(here/'daily_route.h',out/'daily_route.h')
with (out/'init_route.c').open('a') as f:f.write('\n'+(here/'daily_route.inc').read_text())
a='route.c'
edit(a,'#include "startup_get.h"','#include "startup_get.h"\n#include "daily_route.h"')
edit(a,'time_seen,maintenance_seen;','time_seen,maintenance_seen,daily_seen;')
edit(a,'return cv57_game_kind(t,n,(const void*)b,e-b);','int daily=cv63_daily_request(t,n,(const void*)b,e-b);return daily?daily:cv57_game_kind(t,n,(const void*)b,e-b);')
edit(a,'static const char*game_msg(int kind,int phase){','''static void checked_daily_reply(void*unused,const bf_response_v1*r){(void)unused;guest_completion(guest_context,cv63_daily_reply(r)?r:0);}
static int32_t daily_dispatch(const bf_request_v1*ignored,bf_completion_v1 cb,void*ctx){
 (void)ignored;const char*url="https://bf-offline.invalid" CV63_DAILY_PATH;
 if(active_kind!=CV63_DAILY||!cv63_daily_request(url,strlen(url),init_body,init_size))return BF_INVALID;
 guest_completion=cb;guest_context=ctx;
 const bf_header h={{"content-type",12},{"application/x-www-form-urlencoded",33}};
 const bf_request_v1 req={{"POST",4},{CV63_DAILY_PATH,sizeof(CV63_DAILY_PATH)-1},{init_body,init_size},&h,1};
 return dispatch(&req,checked_daily_reply,0);
}
static const char*game_msg(int kind,int phase){if(kind==CV63_DAILY)return phase==0?"PASS startup: original legacy daily list POST admitted":phase==1?"PASS startup: actual embedded legacy daily list response published; no reward grant":"PASS startup: original daily list response queue drained; account creation not assumed";''')
edit(a,'cv59_next(completed_kind,kind,time_seen,maintenance_seen)','cv63_next(completed_kind,kind,time_seen,maintenance_seen,daily_seen)')
edit(a,'if(cv57_game(kind)){if(request_game(r)!=kind)','if(cv57_game(kind)||kind==CV63_DAILY){if(request_game(r)!=kind)')
edit(a,'if(kind==CV59_MAINTENANCE)maintenance_seen=1;mailbox.dispatch=','if(kind==CV59_MAINTENANCE)maintenance_seen=1;if(kind==CV63_DAILY)daily_seen=1;mailbox.dispatch=')
edit(a,'kind==CV59_MAINTENANCE?maintenance_dispatch:guest_dispatch','kind==CV59_MAINTENANCE?maintenance_dispatch:kind==CV63_DAILY?daily_dispatch:guest_dispatch')
edit(a,'if(!cv57_game(kind)){','if(!cv57_game(kind)&&kind!=CV63_DAILY){')
edit(a,'cv59_next(cv59_aux(active_kind)?completed_kind:active_kind,kind,time_seen,maintenance_seen)','cv63_next(cv63_aux(active_kind)?completed_kind:active_kind,kind,time_seen,maintenance_seen,daily_seen)')
edit(a,'cv59_aux(active_kind)','cv63_aux(active_kind)',2)
for n in ('AndroidManifest.xml','MainActivity.java','WorkerEntry.java','build.sh'):
 p=out/n;s=p.read_text().replace('org.bravefrontier.cv62account','org.bravefrontier.cv63daily').replace('62001','63001').replace('CV62.1','CV63.1').replace('CV62 — Original account layout','CV63 — Original legacy login list').replace('START: CV62 original','START: CV63 original').replace('BF Offline CV62 Account','BF Offline CV63 Daily').replace('CV62 Independent Account','CV63 Independent Daily').replace('BF_CV62_Original_Account_Test.apk','BF_CV63_Original_Daily_Test.apk').replace('Signed CV63.1 original account layout candidate; actual native downloads and Home pending.','Signed CV63.1 original legacy list candidate; actual native downloads and Home pending.')
 if n=='build.sh':s=s.replace('"$here/startup_get.h" "$out/assets/source/"','"$here/startup_get.h" "$here/daily_route.h" "$out/assets/source/"')
 p.write_text(s)
print('CV63: exact original legacy list POST via existing embedded server; no reward grant')
