#!/usr/bin/env python3
"""CV88: exact V26 SP URL and original present/achievement request routing."""
import pathlib, subprocess, sys
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:
    subprocess.run([sys.executable,str(here.parent/'cv87/prepare.py'),str(out)],check=True)
def edit(n,a,b):
    p=out/n
    s=p.read_text()
    assert s.count(a)==1,(n,a,s.count(a))
    p.write_text(s.replace(a,b))
edit('enhancement_routes.inc','CV78_ROUTE(CV87_SP_GET,"nSQxNOeL","","FeSkillGet")','CV78_ROUTE(CV87_SP_GET,"nSQxNOeL","p23iaZ45","FeSkillGet")')
edit('enhancement_routes.inc',' * Experimental canonical action.php admission only: exact V26 URL getters\n * have not been independently checked. No symbolic URL is guessed.',' * V26 getters independently checked: FeSkillGet symbolic leaf admitted;\n * UnitOmniEvo returns empty, so remains canonical-only.')
for n in ('reward_route.h','reward_routes.inc'):
    (out/n).write_bytes((here/n).read_bytes())
for n in ('init_route.c','route.c'):
    edit(n,'#include "enhancement_route.h"','#include "enhancement_route.h"\n#include "reward_route.h"')
for n in ('init_route.c','gameplay_sequence.inc'):
    p=out/n
    s=p.read_text()
    assert s.count('#include "enhancement_routes.inc"')==(3 if n=='init_route.c' else 1)
    p.write_text(s.replace('#include "enhancement_routes.inc"','#include "enhancement_routes.inc"\n#include "reward_routes.inc"'))
edit('gameplay_sequence.inc','k<=CV87_OMNI_BOOST);','k<=CV88_ACHIEVEMENT_REWARD);')
edit('route.c','kind<=CV87_OMNI_BOOST','kind<=CV88_ACHIEVEMENT_REWARD')
edit('build.sh','"$here/enhancement_routes.inc" "$out/assets/source/"','"$here/enhancement_routes.inc" "$here/reward_route.h" "$here/reward_routes.inc" "$out/assets/source/"')
for n in ('AndroidManifest.xml','WorkerEntry.java','MainActivity.java','build.sh'):
    p=out/n
    s=p.read_text()
    for a,b in [('org.bravefrontier.cv87enhance','org.bravefrontier.cv88rewards'),('87001','88001'),('CV87','CV88')]:
        s=s.replace(a,b)
    p.write_text(s)
print('CV88: exact SP URL and four original manual reward routes; no automatic claim')
