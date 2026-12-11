#!/usr/bin/env python3
"""CV78: original quest/menu/progression request integration, no new server semantics."""
import pathlib,subprocess,sys
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:subprocess.run([sys.executable,str(here.parent/'cv77/prepare.py'),str(out)],check=True)
def edit(name,a,b):
 p=out/name;s=p.read_text();assert s.count(a)==1,(name,a,s.count(a));p.write_text(s.replace(a,b))
for n in ('gameplay_route.h','gameplay_routes.inc','gameplay_sequence.inc'):(out/n).write_bytes((here/n).read_bytes())
edit('init_route.c','#include "quest_route.h"','#include "quest_route.h"\n#include "gameplay_route.h"')
edit('init_route.c','case CV68_FRIEND:return "2o4axPIC";default:return 0;}}','''case CV68_FRIEND:return "2o4axPIC";
#define CV78_ROUTE(kind,id,leaf,name) case kind:return id;
#include "gameplay_routes.inc"
#undef CV78_ROUTE
 default:return 0;}}''')
edit('init_route.c',' if(!leaf)return 0;\n char p[64];',''' if(!leaf){switch(kind){
#define CV78_ROUTE(k,id,url,name) case k:leaf=url;break;
#include "gameplay_routes.inc"
#undef CV78_ROUTE
 default:return 0;}}
 char p[64];''')
edit('init_route.c','CV68_MISSION_START,CV68_MISSION_END,CV68_FRIEND};for','''CV68_MISSION_START,CV68_MISSION_END,CV68_FRIEND,
#define CV78_ROUTE(kind,id,leaf,name) kind,
#include "gameplay_routes.inc"
#undef CV78_ROUTE
 };for''')
# Keep the older strict rules for every older transition. The new caller's
# gate only extends original request sequencing for the exact added groups.
with (out/'init_route.c').open('a') as f:f.write('\n#include "gameplay_sequence.inc"\n')
edit('route.c','#include "account_route.h"','#include "account_route.h"\n#include "gameplay_route.h"')
p=out/'route.c';s=p.read_text();assert s.count('cv68_next(')==2 and s.count('cv68_label(kind)')==1;s=s.replace('cv68_next(','cv78_next(').replace('cv68_label(kind)','cv78_label(kind)');p.write_text(s)
edit('route.c','static const char*game_msg(int kind,int phase){','''static const char*game_msg(int kind,int phase){
 if(kind>=CV78_AREA&&kind<=CV78_MISSION_RESTART)return phase==0?"PASS gameplay route: original POST admitted; server authentication required":phase==1?"PASS gameplay route: genuine embedded response published":"PASS gameplay route: original response queue drained; game result not assumed";''')
edit('build.sh','"$here/public_registry.inc" "$out/assets/source/"','"$here/public_registry.inc" "$here/gameplay_route.h" "$here/gameplay_routes.inc" "$here/gameplay_sequence.inc" "$out/assets/source/"')
for n in ('AndroidManifest.xml','WorkerEntry.java','MainActivity.java','build.sh'):
 p=out/n;s=p.read_text()
 for a,b in [('org.bravefrontier.cv77raw','org.bravefrontier.cv78gameplay'),('77001','78001'),('CV77','CV78')]:s=s.replace(a,b)
 p.write_text(s)
print('CV78: ten exact original gameplay request groups; no generated action or reward')
