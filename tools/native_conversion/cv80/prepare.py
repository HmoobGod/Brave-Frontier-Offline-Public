#!/usr/bin/env python3
"""CV80: verified original progression and trial preparation routes."""
import pathlib,subprocess,sys
here=pathlib.Path(__file__).resolve().parent;out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:subprocess.run([sys.executable,str(here.parent/'cv79/prepare.py'),str(out)],check=True)
def edit(n,a,b):
 p=out/n;s=p.read_text();assert s.count(a)==1,(n,a,s.count(a));p.write_text(s.replace(a,b))
for n in ('progression_route.h','progression_routes.inc'):(out/n).write_bytes((here/n).read_bytes())
edit('init_route.c','#include "error_route.h"','#include "error_route.h"\n#include "progression_route.h"')
edit('route.c','#include "error_route.h"','#include "error_route.h"\n#include "progression_route.h"')
# Reuse the same exact group/URL/label table expansion for all supported operations.
for n in ('init_route.c','gameplay_sequence.inc'):
 p=out/n;s=p.read_text();assert s.count('#include "gameplay_routes.inc"')==(3 if n=='init_route.c' else 1);p.write_text(s.replace('#include "gameplay_routes.inc"','#include "gameplay_routes.inc"\n#include "progression_routes.inc"'))
edit('gameplay_sequence.inc','return k>=CV78_AREA&&k<=CV78_GACHA_ACTION;','return (k>=CV78_AREA&&k<=CV78_GACHA_ACTION)||(k>=CV80_ITEM_FAVORITE&&k<=CV80_TOWN_FACILITY);')
edit('route.c','if(kind>=CV78_AREA&&kind<=CV78_MISSION_RESTART)','if(kind>=CV78_AREA&&kind<=CV80_TOWN_FACILITY)')
edit('build.sh','"$here/error_envelope.inc" "$out/assets/source/"','"$here/error_envelope.inc" "$here/progression_route.h" "$here/progression_routes.inc" "$out/assets/source/"')
for n in ('AndroidManifest.xml','WorkerEntry.java','MainActivity.java','build.sh'):
 p=out/n;s=p.read_text()
 for a,b in [('org.bravefrontier.cv79errors','org.bravefrontier.cv80progression'),('79001','80001'),('CV79','CV80')]:s=s.replace(a,b)
 p.write_text(s)
print('CV80: eleven verified original progression and trial preparation request groups; no new gameplay semantics')
