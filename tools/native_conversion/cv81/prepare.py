#!/usr/bin/env python3
"""CV81: original DBB bond/unbond and bond enhancement via canonical GME dispatch."""
import pathlib,subprocess,sys
here=pathlib.Path(__file__).resolve().parent;out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:subprocess.run([sys.executable,str(here.parent/'cv80/prepare.py'),str(out)],check=True)
def edit(n,a,b):
 p=out/n;s=p.read_text();assert s.count(a)==1,(n,a,s.count(a));p.write_text(s.replace(a,b))
for n in ('dbb_route.h','dbb_routes.inc'):(out/n).write_bytes((here/n).read_bytes())
for n in ('init_route.c','route.c'):edit(n,'#include "progression_route.h"','#include "progression_route.h"\n#include "dbb_route.h"')
for n in ('init_route.c','gameplay_sequence.inc'):
 p=out/n;s=p.read_text();assert s.count('#include "progression_routes.inc"')==(3 if n=='init_route.c' else 1);p.write_text(s.replace('#include "progression_routes.inc"','#include "progression_routes.inc"\n#include "dbb_routes.inc"'))
# Canonical path already accepted above. Empty URL getters never admit /actionSymbol/.php.
edit('init_route.c',' char p[64];int k=snprintf',' if(!*leaf)return 0;\n char p[64];int k=snprintf')
edit('gameplay_sequence.inc','k<=CV80_TOWN_FACILITY);','k<=CV81_DBB_BOOST);')
edit('route.c','kind<=CV80_TOWN_FACILITY','kind<=CV81_DBB_BOOST')
edit('build.sh','"$here/progression_routes.inc" "$out/assets/source/"','"$here/progression_routes.inc" "$here/dbb_route.h" "$here/dbb_routes.inc" "$out/assets/source/"')
for n in ('AndroidManifest.xml','WorkerEntry.java','MainActivity.java','build.sh'):
 p=out/n;s=p.read_text()
 for a,b in [('org.bravefrontier.cv80progression','org.bravefrontier.cv81dbb'),('80001','81001'),('CV80','CV81')]:s=s.replace(a,b)
 p.write_text(s)
print('CV81: original DBB bond/unbond and boost, canonical action.php only; existing server owns all gameplay')
