#!/usr/bin/env python3
"""Guarded exact ARM64 server notice response; no original game or owner saves."""
import argparse,hashlib,importlib.util,json,os,pathlib as P,subprocess,zipfile
p=argparse.ArgumentParser()
for n in ('kit','guard','server','probe','pack','root','receipt'):p.add_argument('--'+n,type=P.Path,required=True)
a=p.parse_args()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
kit,guard,server,probe,pack=(x.resolve(strict=True) for x in (a.kit,a.guard,a.server,a.probe,a.pack));root=a.root.resolve();receipt=a.receipt.resolve()
assert not root.exists() and not receipt.exists()
spec=importlib.util.spec_from_file_location('guard',guard);g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
g.verify(server,{k:v for k,v in g.PINS.items() if k.endswith('.so')});g.verify(kit,g.BIONIC)
for line in (kit/'SHA256SUMS').read_text().splitlines():
 h,n=line.split('  ',1);f=(kit/n).resolve(strict=True);assert f.is_relative_to(kit) and sha(f)==h
assert sha(pack)=='5b307aa3863cc0016d20ae7245dac0661a3938594550f910abfabb86e5b681bb'
g.guard_selftest();root.mkdir(mode=0o755)
with zipfile.ZipFile(pack) as z:
 entries=z.infolist();assert z.testzip() is None and len(entries)==152 and len({x.filename for x in entries})==152 and sum(x.file_size for x in entries)==141875222
 for x in entries:assert not x.is_dir() and not x.filename.startswith('/') and '\\' not in x.filename and all(s not in ('','.','..') for s in x.filename.split('/'))
 z.extractall(root)
for n in ('save','scratch'):
 d=root/n;d.mkdir();os.chown(d,65534,65534);os.chmod(d,0o700)
scratch=root/'scratch'
cmd=[str(kit/'qemu-aarch64-static'),'-L',str(kit),'-E','ANDROID_ROOT=/system','-E','ANDROID_RUNTIME_ROOT=/apex/com.android.runtime','-E','ANDROID_TZDATA_ROOT=/apex/com.android.tzdata','-E','ANDROID_DATA='+str(scratch),'-E','LD_LIBRARY_PATH='+str(server)+':'+str(kit/'apex/com.android.runtime/lib64/bionic'),str(kit/'apex/com.android.runtime/bin/linker64'),str(probe),str(server/'libbfbridge.so'),str(root)]
proc=subprocess.run(cmd,env={'PATH':'/usr/bin:/bin','HOME':str(scratch),'LANG':'C','LC_ALL':'C','TMPDIR':str(scratch)},preexec_fn=g.drop_and_guard,cwd=scratch,close_fds=True,stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=150)
lines=(proc.stdout+'\n'+proc.stderr).splitlines();checks=[l for l in lines if l.startswith('PASS ')]
f=scratch/'terms.html';result={'scope':'Actual local ARM64 server via CV15 guarded QEMU user-mode; not original game or Android WebView runtime','exit':proc.returncode,'network_guard':'PASS','probe_sha256':sha(probe),'pack_sha256':sha(pack),'checks':checks,'bytes':f.stat().st_size if f.is_file() else 0,'sha256':sha(f) if f.is_file() else None}
assert result['exit']==0 and len(checks)==8 and result['bytes']==322 and result['sha256']=='dbbcdcbcec6be5e28b744460e5e8b90b37c943b42b597e0a9864dada64fe2c0f',result
with receipt.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
print(json.dumps(result,indent=2))
