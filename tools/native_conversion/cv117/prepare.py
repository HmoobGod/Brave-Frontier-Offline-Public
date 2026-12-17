#!/usr/bin/env python3
"""Generate the unchanged CV116 client with a pinned CV117 server binary."""
import pathlib
import re
import subprocess
import sys
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
sha=sys.argv[2]
assert re.fullmatch("[0-9a-f]{64}",sha)
old="20f856501929eb27aa7a5832defaf67dba0919a36a4e1c65a995774e22525d6f"
assert sha!=old
subprocess.run([sys.executable,str(here.parent/"cv116/prepare.py"),str(out)],check=True)
for name in ("AndroidManifest.xml","MainActivity.java","WorkerEntry.java","build.sh"):
    p=out/name
    s=p.read_text()
    assert "CV116" in s
    s=s.replace("CV116","CV117").replace("116001","117001")
    if name=="build.sh":
        assert s.count(old)==2
        s=s.replace(old,sha)
    p.write_text(s)
print("CV117 client generated with original getter and pinned rebuilt server")
