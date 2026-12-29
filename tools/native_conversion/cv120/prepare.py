#!/usr/bin/env python3
"""CV120: CV119 plus skipped auto-repeat result screens with Zel/Karma totals."""
import pathlib
import shutil
import subprocess
import sys
here = pathlib.Path(__file__).resolve().parent
out = pathlib.Path(sys.argv[1]).resolve()
sha = sys.argv[2]
subprocess.run([sys.executable, str(here.parent / "cv119/prepare.py"), str(out), sha], check=True)

def edit(name, old, new):
    p = out / name
    s = p.read_text()
    assert s.count(old) == 1, (name, old, s.count(old))
    p.write_text(s.replace(old, new))

for name in ("cv120_policy.h", "cv120_repeat.inc"):
    shutil.copyfile(here / name, out / name)
edit("cv112_native.inc", '#include "cv114_autobattle.inc"\n', '#include "cv114_autobattle.inc"\n#include "cv120_repeat.inc"\n')
edit("route.c", "||!cv114_bind(game))return 13;", "||!cv114_bind(game)||!cv120_bind())return 13;")
edit("build.sh", '"$here/cv114_policy.h"', '"$here/cv114_policy.h" "$here/cv120_repeat.inc" "$here/cv120_policy.h"')
for name in ("AndroidManifest.xml", "MainActivity.java", "WorkerEntry.java", "build.sh"):
    p = out / name
    s = p.read_text()
    assert "CV119" in s, name
    p.write_text(s.replace("CV119", "CV120").replace("119001", "120001"))
print("CV120 client generated")
