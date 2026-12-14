#!/usr/bin/env python3
"""CV101: admit the actual owner-observed late server-time GET."""
import pathlib,subprocess,sys
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:
    subprocess.run([sys.executable,str(here.parent/'cv99/prepare.py'),str(out)],check=True)
p=out/'init_route.c';s=p.read_text()
a=' if(next!=CV99_ACCOUNT_UPDATE)return cv79_next(completed,active,outcome,t,m,d,next);'
b=''' /* CV99 owner trace: prior=14 (UpdateInfoLight), next=10 (server time),
  * outcome=1, time=0. Admit this exact late auxiliary request once, only
  * after a successful refresh; keep the original URL/reply checks. */
 if(next==CV58_TIME&&outcome==CV79_OK&&!t&&(active?active:completed)==CV64_LIGHT)return 1;
 if(next!=CV99_ACCOUNT_UPDATE)return cv79_next(completed,active,outcome,t,m,d,next);'''
if s.count(a)!=1:raise ValueError('CV99 sequence pin changed')
p.write_text(s.replace(a,b))
for n in ('AndroidManifest.xml','WorkerEntry.java','MainActivity.java','build.sh'):
    p=out/n;s=p.read_text()
    for a,b in [('org.bravefrontier.cv99update','org.bravefrontier.cv101time'),('99001','101001'),('CV99','CV101')]:s=s.replace(a,b)
    p.write_text(s)
print('CV101: exact late server-time GET; prior protections unchanged')
