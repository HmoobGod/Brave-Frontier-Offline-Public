#!/usr/bin/env python3
"""CV121: CV120 with EXP, unit and item totals for auto-repeat."""
import pathlib
import shutil
import subprocess
import sys
here = pathlib.Path(__file__).resolve().parent
out = pathlib.Path(sys.argv[1]).resolve()
sha = sys.argv[2]
subprocess.run([sys.executable, str(here.parent / "cv120/prepare.py"), str(out), sha], check=True)

def edit(name, old, new):
    p = out / name
    s = p.read_text()
    assert s.count(old) == 1, (name, old, s.count(old))
    p.write_text(s.replace(old, new))

for name in ("cv121_policy.h", "cv121_repeat.inc"):
    shutil.copyfile(here / name, out / name)
for name in ("cv120_policy.h", "cv120_repeat.inc"):
    (out / name).unlink()
edit("cv112_native.inc", '#include "cv120_repeat.inc"', '#include "cv121_repeat.inc"')
edit("route.c", "!cv120_bind()", "!cv121_bind()")
edit("build.sh", '"$here/cv120_repeat.inc" "$here/cv120_policy.h"', '"$here/cv121_repeat.inc" "$here/cv121_policy.h"')
for name in ("AndroidManifest.xml", "MainActivity.java", "WorkerEntry.java", "build.sh"):
    p = out / name
    s = p.read_text()
    assert "CV120" in s, name
    p.write_text(s.replace("CV120", "CV121").replace("120001", "121001"))
print("CV121 client generated")
