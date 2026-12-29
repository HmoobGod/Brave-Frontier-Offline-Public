#!/usr/bin/env python3
"""CV128: Auto EXP also picks the six Crystals; buttons sit higher, clear of the header."""
import pathlib
import subprocess
import sys
here = pathlib.Path(__file__).resolve().parent
out = pathlib.Path(sys.argv[1]).resolve()
subprocess.run([sys.executable, str(here.parent / "cv127/prepare.py"), str(out), sys.argv[2]], check=True)

def edit(name, old, new):
    p = out / name
    s = p.read_text()
    assert s.count(old) == 1, (name, old, s.count(old))
    p.write_text(s.replace(old, new))

edit("cv127_auto.inc", "cv127_ids[3][6]", "cv127_ids[3][12]")
edit("cv127_auto.inc", '"50204", "60134"}, /* EXP gods */',
     '"50204", "60134", /* EXP gods */\n     "10344", "20334", "30324", "40324", "50364", "60334"}, /* Crystals */')
edit("cv127_auto.inc", "i < 6 && cv127_ids[k][i]", "i < 12 && cv127_ids[k][i]")
edit("AutoFusionBar.java", "heightPixels*5/100", "heightPixels/200")

for name in ("AndroidManifest.xml", "MainActivity.java", "WorkerEntry.java", "build.sh"):
    p = out / name
    s = p.read_text()
    assert "CV127" in s, name
    p.write_text(s.replace("CV127", "CV128").replace("127001", "128001"))
print("CV128 client generated")
