#!/usr/bin/env python3
"""Build the exact CV91 alias-aware source as an isolated CV92 test package."""
import json,pathlib,subprocess,sys,tempfile
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
with tempfile.TemporaryDirectory() as t:
    m=pathlib.Path(t)/'index-pin.json'
    m.write_text(json.dumps(dict(logical_paths=70780,index_size=7387099,index_sha256='d0125b1b271d91567652430411f446381b7f05ea190d45ec4e5d23cb4243d502')))
    subprocess.run([sys.executable,str(here.parent/'cv91/prepare.py'),str(out),str(m),*sys.argv[2:]],check=True)
for n in ('AndroidManifest.xml','WorkerEntry.java','MainActivity.java','build.sh'):
    p=out/n;s=p.read_text()
    for a,b in [('org.bravefrontier.cv88rewards','org.bravefrontier.cv92assets'),('88001','92001'),('CV88','CV92')]:s=s.replace(a,b)
    p.write_text(s)
print('CV92: isolated alias-aware original client shell; no original assets included')
