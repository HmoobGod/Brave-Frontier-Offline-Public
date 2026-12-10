#!/usr/bin/env python3
"""CV68: original mission entry/result and friend refresh; bounded public registry diagnosis."""
import pathlib, subprocess, sys, shutil
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:
    subprocess.run([sys.executable,str(here.parent/'cv67/prepare.py'),str(out)],check=True)
def edit(name,old,new):
    p=out/name;s=p.read_text();assert s.count(old)==1,(name,old,s.count(old));p.write_text(s.replace(old,new))
for f in ('quest_route.h','public_registry.inc'):shutil.copyfile(here/f,out/f)
edit('init_route.c','#include "home_route.h"','#include "home_route.h"\n#include "quest_route.h"')
edit('init_route.c','case CV67_CAMPAIGN:return "5fc8bf2c";default:', 'case CV67_CAMPAIGN:return "5fc8bf2c";case CV68_MISSION_START:return "jE6Sp0q4";case CV68_MISSION_END:return "9TvyNR5H";case CV68_FRIEND:return "2o4axPIC";default:')
edit('init_route.c','kind==CV67_NOTICE?"68pTQAJv":0','kind==CV67_NOTICE?"68pTQAJv":kind==CV68_MISSION_START?"I4vTo3Xw":kind==CV68_MISSION_END?"QNa7hKX9":kind==CV68_FRIEND?"Y2S1IQRa":0')
edit('init_route.c','CV67_NOTICE,CV67_ARENA,CV67_CAMPAIGN};for(unsigned i=0;i<sizeof(kinds)', 'CV67_NOTICE,CV67_ARENA,CV67_CAMPAIGN,CV68_MISSION_START,CV68_MISSION_END,CV68_FRIEND};for(unsigned i=0;i<sizeof(kinds)')
with (out/'init_route.c').open('a') as f:f.write('\n'+(here/'quest_route.inc').read_text())
edit('route.c','#include "home_route.h"','#include "home_route.h"\n#include "quest_route.h"')
edit('route.c','cv67_next(completed_kind,kind,time_seen,maintenance_seen,daily_seen)','cv68_next(completed_kind,kind,time_seen,maintenance_seen,daily_seen)')
edit('route.c','cv67_next(cv63_aux(active_kind)?completed_kind:active_kind,kind,time_seen,maintenance_seen,daily_seen)','cv68_next(cv63_aux(active_kind)?completed_kind:active_kind,kind,time_seen,maintenance_seen,daily_seen)')
edit('route.c','cv67_rejected_group((const void*)b,e-b)','cv68_rejected_group((const void*)b,e-b)')
edit('route.c','cv67_kind_label(kind)','cv68_label(kind)')
edit('route.c','static const char*game_msg(int kind,int phase){','''static const char*game_msg(int kind,int phase){
 if(kind>=CV68_MISSION_START&&kind<=CV68_FRIEND)return phase==0?"PASS quest preparation: original authenticated POST admitted":phase==1?"PASS quest preparation: genuine embedded response published":"PASS quest preparation: original queue drained; gameplay not assumed";''')
for n in ('AndroidManifest.xml','MainActivity.java','WorkerEntry.java','build.sh'):
 p=out/n;s=p.read_text().replace('org.bravefrontier.cv67intro','org.bravefrontier.cv68quest').replace('67001','68001').replace('CV67.1','CV68.1').replace('CV67 — Original intro and Home preparation','CV68 — Original quest preparation').replace('START: CV67 original','START: CV68 original').replace('BF Offline CV67 Intro','BF Offline CV68 Quest').replace('CV67 Independent Intro','CV68 Independent Quest').replace('BF_CV67_Original_Intro_Test.apk','BF_CV68_Original_Quest_Test.apk').replace('original intro and Home preparation candidate','original quest preparation candidate')
 if n=='build.sh':
  a='"$here/home_route.h"';assert s.count(a)==1;s=s.replace(a,a+' "$here/quest_route.h" "$here/public_registry.inc"')
 p.write_text(s)
print('CV68 exact original quest routes and public registry diagnosis; CV67 data unchanged')
