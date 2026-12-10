#!/usr/bin/env python3
"""CV64: exact original account-result and login refresh requests via existing Revived handlers."""
import pathlib, shutil, subprocess, sys
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:
    subprocess.run([sys.executable,str(here.parent/'cv63/prepare.py'),str(out)],check=True)
def edit(name,old,new,count=1):
    p=out/name;s=p.read_text()
    assert s.count(old)==count,(name,old,s.count(old))
    p.write_text(s.replace(old,new))
shutil.copyfile(here/'account_route.h',out/'account_route.h')
a='init_route.c'
edit(a,'#include "tutorial_route.h"','#include "tutorial_route.h"\n#include "account_route.h"')
edit(a,'case CV57_UPDATE:return "T1nCVvx4";default:', 'case CV57_UPDATE:return "T1nCVvx4";case CV64_USER:return "cTZ3W2JG";case CV64_LIGHT:return "ynB7X5P9";case CV64_BADGE:return "nJ3A7qFp";case CV64_CONTROL:return "uYF93Mhc";default:')
edit(a,'kind==CV57_UPDATE?"01YABGWc":0','kind==CV57_UPDATE?"01YABGWc":kind==CV64_USER?"1TU6SdK4":kind==CV64_LIGHT?"caY41fXg":kind==CV64_BADGE?"4ncik5o3":kind==CV64_CONTROL?"zn2k8Zox":0')
edit(a,'CV57_CREATE,CV57_SKIP,CV57_UPDATE};','CV57_CREATE,CV57_SKIP,CV57_UPDATE,CV64_USER,CV64_LIGHT,CV64_BADGE,CV64_CONTROL};')
with (out/a).open('a') as f:f.write('\n'+(here/'account_route.inc').read_text())
a='route.c'
edit(a,'#include "daily_route.h"','#include "daily_route.h"\n#include "account_route.h"')
edit(a,'cv63_next(completed_kind,kind,time_seen,maintenance_seen,daily_seen)','cv64_next(completed_kind,kind,time_seen,maintenance_seen,daily_seen)')
edit(a,'cv63_next(cv63_aux(active_kind)?completed_kind:active_kind,kind,time_seen,maintenance_seen,daily_seen)','cv64_next(cv63_aux(active_kind)?completed_kind:active_kind,kind,time_seen,maintenance_seen,daily_seen)')
edit(a,'static const char*game_msg(int kind,int phase){','''static const char*game_msg(int kind,int phase){
 if(kind==CV64_USER||kind==CV64_LIGHT||kind==CV64_BADGE||kind==CV64_CONTROL)
  return phase==0?"PASS account: original player refresh POST admitted":phase==1?"PASS account: genuine embedded player refresh reply published":"PASS account: original refresh queue drained; native scene not assumed";
''')
# A new original Initialize after onboarding begins another login cycle. Clear only
# the auxiliary one-shot admissions, not the guest, account or saved player state.
edit(a,'active_kind=kind;if(kind==CV58_TIME)','if(kind==CV54_INIT&&completed_kind!=CV53_LOGIN){time_seen=0;maintenance_seen=0;daily_seen=0;}active_kind=kind;if(kind==CV58_TIME)')
for n in ('AndroidManifest.xml','MainActivity.java','WorkerEntry.java','build.sh'):
 p=out/n;s=p.read_text().replace('org.bravefrontier.cv63daily','org.bravefrontier.cv64account').replace('63001','64001').replace('CV63.1','CV64.1').replace('CV63 — Original legacy login list','CV64 — Original account refresh').replace('START: CV63 original','START: CV64 original').replace('BF Offline CV63 Daily','BF Offline CV64 Account').replace('CV63 Independent Daily','CV64 Independent Account').replace('BF_CV63_Original_Daily_Test.apk','BF_CV64_Original_Account_Test.apk').replace('original legacy list candidate','original account refresh candidate')
 if n=='build.sh':
  anchor='"$here/daily_route.h" "$out/assets/source/"'
  assert s.count(anchor)==1
  s=s.replace(anchor,'"$here/daily_route.h" "$here/account_route.h" "$out/assets/source/"')
 p.write_text(s)
print('CV64: original account result/login refresh via real community handlers; no fake state')
