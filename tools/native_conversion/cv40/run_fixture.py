#!/usr/bin/env python3
"""Execute the exact pinned private fixture, never an installed game or owner save."""
import argparse, hashlib, importlib.util, json, os, pathlib as P, subprocess, zipfile
p=argparse.ArgumentParser()
for n in ('kit','closure','guard','original-libs','server-libs','probe','pack','root','receipt'):
 p.add_argument('--'+n,type=P.Path,required=True)
p.add_argument('--probe-sha',required=True)
a=p.parse_args()
def sha(f):return hashlib.file_digest(f.open('rb'),'sha256').hexdigest()
def pin(f,h):
 if not f.is_file() or f.is_symlink() or sha(f)!=h:raise ValueError('input pin mismatch '+f.name)
def manifest(root):
 for line in (root/'SHA256SUMS').read_text().splitlines():
  h,n=line.split('  ',1);f=(root/n).resolve(strict=True)
  if not f.is_relative_to(root):raise ValueError('unsafe manifest')
  pin(f,h)
kit=a.kit.resolve(strict=True);closure=a.closure.resolve(strict=True);probe=a.probe.resolve(strict=True);pack=a.pack.resolve(strict=True);root=a.root.resolve();out=a.receipt.resolve()
old=a.original_libs.resolve(strict=True);new=a.server_libs.resolve(strict=True)
if root.exists() or out.exists():raise ValueError('fresh disposable root and receipt required')
manifest(kit);manifest(closure);pin(probe,a.probe_sha);pin(pack,'8ad54dfaf30f4a6f59edbead0771ed13e5ff14d84d3857ce7888a1791039347c')
game='2eab8e305f720ef7e3262d96c179fc02b7718e7d0a1c09b20c0f2c5a05b5b314'
for d in (old,new):pin(d/'libgame.so',game)
pin(old/'libc++_shared.so','ca8a1118abdd5316828fe895543062494b9c0225b8b861534447e708e16bbdde')
pin(new/'libc++_shared.so','0c52cfab2df0d957d8b346a2bdc5ae8d71feca2591924d77e1cd724d5bf74352')
pin(new/'libofflinemod.so','20f856501929eb27aa7a5832defaf67dba0919a36a4e1c65a995774e22525d6f');pin(new/'libbfbridge.so','572ef6335e09b7b64548d8d2afba22daa745fa41a58caa4c8fb7488830db56ab')
spec=importlib.util.spec_from_file_location('guard',a.guard.resolve(strict=True));g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g);g.guard_selftest()
root.mkdir(mode=0o755)
with zipfile.ZipFile(pack) as z:
 entries=z.infolist()
 if z.testzip() is not None or len(entries)!=151 or len({x.filename for x in entries})!=151 or sum(x.file_size for x in entries)!=141875017:raise ValueError('pack coverage')
 for x in entries:
  if x.is_dir() or x.filename.startswith('/') or any(s in ('','.','..') for s in x.filename.split('/')):raise ValueError('unsafe path')
 z.extractall(root)
for n in ('save','scratch'):
 d=root/n;d.mkdir();os.chown(d,65534,65534);os.chmod(d,0o700)
records=[]
for mode,libs,live in [('original_runtime',old,False),('server_runtime',new,False),('real_server_dls',new,True)]:
 cmd=[str(kit/'qemu-aarch64-static'),'-L',str(kit),'-E','ANDROID_ROOT=/system','-E','ANDROID_RUNTIME_ROOT=/apex/com.android.runtime','-E','ANDROID_TZDATA_ROOT=/apex/com.android.tzdata','-E','ANDROID_DATA='+str(root/'scratch'),'-E','LD_LIBRARY_PATH='+':'.join(map(str,[libs,closure/'lib64',kit/'apex/com.android.runtime/lib64/bionic'])),str(kit/'apex/com.android.runtime/bin/linker64'),str(probe),str(libs/'libgame.so'),str(libs/'libc++_shared.so')]
 if live:cmd.extend([str(libs/'libbfbridge.so'),str(root)])
 proc=subprocess.run(cmd,env={'PATH':'/usr/bin:/bin','HOME':str(root/'scratch'),'LANG':'C','LC_ALL':'C','TMPDIR':str(root/'scratch')},preexec_fn=g.drop_and_guard,cwd=root/'scratch',close_fds=True,stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=240)
 lines=(proc.stdout+'\n'+proc.stderr).splitlines();checks=[l for l in lines if l.startswith('PASS ')]
 expected=67 if live else 35
 record={'mode':mode,'exit':proc.returncode,'checks':len(checks),'messages':checks,'pass':proc.returncode==0 and len(checks)==expected and 'CV40_ASYNC_NATIVE_RESPONSE_PASS' in lines}
 records.append(record);print(mode,record['exit'],record['checks'],record['pass'],flush=True)
 if not record['pass']:raise RuntimeError('fixture did not pass; no retry')
for d in (old,new):pin(d/'libgame.so',game)
report={'scope':'isolated disposable exact-V25 ABI fixtures with asynchronous bridge worker and owner-thread native completion; original title, game request generation, scheduler and game callbacks not executed','network_guard':'PASS','original_unchanged':True,'original_sha256':game,'probe_sha256':sha(probe),'pack_sha256':sha(pack),'results':records}
with out.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
