#!/usr/bin/env python3
"""CV116 isolation candidate: restore native energy getter, retain CV115 startup reserve."""
import pathlib
import subprocess
import sys

here = pathlib.Path(__file__).resolve().parent
out = pathlib.Path(sys.argv[1]).resolve()

def edit(name, old, new):
    p = out / name
    s = p.read_text()
    if s.count(old) != 1:
        raise ValueError(f"{name}: expected exactly one {old!r}")
    p.write_text(s.replace(old, new))

if "--existing" not in sys.argv[2:]:
    subprocess.run([sys.executable, str(here.parent / "cv115/prepare.py"), str(out)], check=True)

edit("cv112_native.inc", '#include "cv115_energy.inc"\n', "")
edit("route.c", "||!cv115_bind(game)", "")
edit("build.sh", ' "$here/cv115_energy.inc" "$here/cv115_policy.h"', "")
for name in ("cv115_energy.inc", "cv115_policy.h"):
    (out / name).unlink()
for name in ("AndroidManifest.xml", "MainActivity.java", "WorkerEntry.java", "build.sh"):
    p = out / name
    s = p.read_text()
    if "CV115" not in s:
        raise ValueError(name)
    p.write_text(s.replace("CV115", "CV116").replace("115001", "116001"))
if "UPDATE user_info SET energy = 99999, energy_full_ts = 0 WHERE energy < 99999" not in (out / "LocalWorker.java").read_text():
    raise ValueError("CV115 controlled reserve missing")
print("CV116: original native energy getter restored; startup reserve retained for isolation")
