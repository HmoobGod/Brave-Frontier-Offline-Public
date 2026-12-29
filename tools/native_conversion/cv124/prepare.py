#!/usr/bin/env python3
"""CV124: Sphere and Town re-ask for account refreshes; do not treat the repeat as an error."""
import pathlib
import subprocess
import sys
here = pathlib.Path(__file__).resolve().parent
out = pathlib.Path(sys.argv[1]).resolve()
subprocess.run([sys.executable, str(here.parent / "cv123/prepare.py"), str(out), sys.argv[2]], check=True)

def edit(name, old, new):
    p = out / name
    s = p.read_text()
    assert s.count(old) == 1, (name, old, s.count(old))
    p.write_text(s.replace(old, new))

# The read-only account refreshes (UserInfo, UpdateInfoLight, BadgeInfo, ControlCenterEnter)
# may follow each other in any order. Allowed at the send gate only, so the inherited
# sequence rules stay unchanged. Replaces CV123's UpdateInfoLight-only exception.
edit("route.c", "static void cv95_sequence_stop(",
     "static int cv124_refresh(int prior,int kind){return prior>=CV64_USER&&prior<=CV64_CONTROL&&kind>=CV64_USER&&kind<=CV64_CONTROL;}\n"
     "static void cv95_sequence_stop(")
edit("route.c", "!(kind==CV64_LIGHT&&completed_kind==CV64_LIGHT)&&", "!cv124_refresh(completed_kind,kind)&&")
edit("route.c", "!(kind==CV64_LIGHT&&(active_kind?active_kind:completed_kind)==CV64_LIGHT)&&",
     "!cv124_refresh(active_kind?active_kind:completed_kind,kind)&&")

for name in ("AndroidManifest.xml", "MainActivity.java", "WorkerEntry.java", "build.sh"):
    p = out / name
    s = p.read_text()
    assert "CV123" in s, name
    p.write_text(s.replace("CV123", "CV124").replace("123001", "124001"))
print("CV124 client generated")
