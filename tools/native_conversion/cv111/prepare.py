#!/usr/bin/env python3
"""CV111: exact original world, permit and feature-visit routes, no unlock overrides."""
import pathlib, subprocess, sys
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]: subprocess.run([sys.executable,str(here.parent/'cv110/prepare.py'),str(out)],check=True)
def edit(n,a,b):
 p=out/n;s=p.read_text();assert s.count(a)==1,(n,a,s.count(a));p.write_text(s.replace(a,b))
edit('reward_route.h','CV110_BRAVE_INFO,CV110_BRAVE_CLAIM};','CV110_BRAVE_INFO,CV110_BRAVE_CLAIM};\nenum {CV111_WORLD_EVENT=64,CV111_PERMIT_REFRESH,CV111_SCENARIO_INFO,CV111_FEATURE_VISIT};')
p=out/'reward_routes.inc';s=p.read_text();assert 'CV111_WORLD_EVENT' not in s;p.write_text(s+'''\n/* Pinned native getters; server owns all permits and visit persistence. */
CV78_ROUTE(CV111_WORLD_EVENT,"BjAt1D6b","4iqcLm1s","DungeonEventUpdate")
CV78_ROUTE(CV111_PERMIT_REFRESH,"1MJT6L3W","AsTF24Gn","UpdatePermitPlaceInfo")
CV78_ROUTE(CV111_SCENARIO_INFO,"VRfsv4e3","b8VJfSq1","GetScenarioPlayingInfo")
CV78_ROUTE(CV111_FEATURE_VISIT,"983D5Dii","action","UserEnteredFeature")
''')
edit('gameplay_sequence.inc','static int cv78_battle(int k)', 'static int cv111_aux(int k){return k>=CV111_WORLD_EVENT&&k<=CV111_FEATURE_VISIT;}\nstatic int cv78_battle(int k)')
edit('gameplay_sequence.inc',' if(b==CV78_MISSION_CONTINUE)', ' /* These original scene/permit requests do not spend or grant resources.\n  * Admit only in post-account menu context, never during a battle. */\n if(cv111_aux(b))return ready;\n if(b==CV78_MISSION_CONTINUE)')
edit('init_route.c','return k==CV99_ACCOUNT_UPDATE||cv63_aux(k);','return k==CV99_ACCOUNT_UPDATE||cv63_aux(k)||cv111_aux(k);')
edit('route.c','||(kind>=CV110_SELECTOR&&kind<=CV110_BRAVE_CLAIM))return phase==0?', '||(kind>=CV110_SELECTOR&&kind<=CV110_BRAVE_CLAIM)||(kind>=CV111_WORLD_EVENT&&kind<=CV111_FEATURE_VISIT))return phase==0?')
for n in ('AndroidManifest.xml','MainActivity.java','WorkerEntry.java','build.sh'):
 p=out/n;s=p.read_text();assert 'CV110' in s;p.write_text(s.replace('CV110','CV111').replace('110001','111001'))
print('CV111 four original scene/permit routes; prior successful menu context retained')
