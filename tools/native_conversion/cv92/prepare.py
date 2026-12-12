#!/usr/bin/env python3
"""Build isolated CV92 from CV88 and exact verified CV91 v2 reader."""
import json,pathlib,subprocess,sys
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
manifest={'logical_paths':70780,'index_size':7387099,'index_sha256':'d0125b1b271d91567652430411f446381b7f05ea190d45ec4e5d23cb4243d502'}
if '--existing-v2' not in sys.argv[2:]:
    out.parent.mkdir(parents=True,exist_ok=True)
    if out.exists():raise ValueError('fresh source output required')
    m=out.parent/'cv92-index-pins.json';m.write_text(json.dumps(manifest))
    subprocess.run([sys.executable,str(here.parent/'cv91/prepare.py'),str(out),str(m)],check=True)
for n in ('AndroidManifest.xml','WorkerEntry.java','MainActivity.java','build.sh'):
    p=out/n;s=p.read_text()
    for a,b in [('org.bravefrontier.cv88rewards','org.bravefrontier.cv92assets'),('88001','92001'),('CV88','CV92')]:s=s.replace(a,b)
    p.write_text(s)
assert manifest['index_sha256'] in (out/'EmbeddedBulkSource.java').read_text()
print('CV92: isolated source shell, pinned v2 index, no permission additions')
