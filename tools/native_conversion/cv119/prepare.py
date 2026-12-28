#!/usr/bin/env python3
"""CV119: the CV118.1 client with the rebuilt gem-per-clear server."""
import pathlib
import subprocess
import sys
here = pathlib.Path(__file__).resolve().parent
out = pathlib.Path(sys.argv[1]).resolve()
sha = sys.argv[2]
subprocess.run([sys.executable, str(here.parent / "cv118/prepare.py"), str(out), sha], check=True)
for name in ("AndroidManifest.xml", "MainActivity.java", "WorkerEntry.java", "build.sh"):
    p = out / name
    s = p.read_text()
    assert "CV118.1" in s, name
    p.write_text(s.replace("CV118.1", "CV119").replace("118002", "119001"))
print("CV119 client generated")
