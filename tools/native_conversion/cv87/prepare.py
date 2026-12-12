#!/usr/bin/env python3
"""CV87 experimental native SP purchases and Omni+ progression admission."""
import pathlib, subprocess, sys
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:
    subprocess.run([sys.executable,str(here.parent/'cv85/prepare.py'),str(out)],check=True)
def edit(n,a,b):
    p=out/n
    s=p.read_text()
    assert s.count(a)==1,(n,a,s.count(a))
    p.write_text(s.replace(a,b))
for n in ('enhancement_route.h','enhancement_routes.inc'):
    (out/n).write_bytes((here/n).read_bytes())
for n in ('init_route.c','route.c'):
    edit(n,'#include "dbb_route.h"','#include "dbb_route.h"\n#include "enhancement_route.h"')
for n in ('init_route.c','gameplay_sequence.inc'):
    p=out/n
    s=p.read_text()
    assert s.count('#include "dbb_routes.inc"')==(3 if n=='init_route.c' else 1)
    p.write_text(s.replace('#include "dbb_routes.inc"','#include "dbb_routes.inc"\n#include "enhancement_routes.inc"'))
edit('gameplay_sequence.inc','k<=CV81_DBB_BOOST);','k<=CV87_OMNI_BOOST);')
edit('route.c','kind<=CV81_DBB_BOOST','kind<=CV87_OMNI_BOOST')
edit('build.sh','"$here/dbb_routes.inc" "$out/assets/source/"','"$here/dbb_routes.inc" "$here/enhancement_route.h" "$here/enhancement_routes.inc" "$out/assets/source/"')
for n in ('AndroidManifest.xml','WorkerEntry.java','MainActivity.java','build.sh'):
    p=out/n
    s=p.read_text()
    for a,b in [('org.bravefrontier.cv85paths','org.bravefrontier.cv87enhance'),('85001','87001'),('CV85','CV87')]:
        s=s.replace(a,b)
    p.write_text(s)
print('CV87: canonical-only SP and Omni+ admission; native URL compatibility and actual gameplay pending')
