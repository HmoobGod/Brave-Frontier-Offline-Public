#!/usr/bin/env python3
"""Execute read-only loader diagnostics with exact binaries and the prior offline guard."""
import argparse, pathlib as P, sys, subprocess, json
from audit_abi import PINS,sha
p=argparse.ArgumentParser()
for k in ('game','old','new','server','bridge','kit','bundle','guard','probe','work','receipt'):p.add_argument('--'+k,type=P.Path,required=True)
a=p.parse_args();sys.path.insert(0,str(a.guard.resolve().parent));import private_probe as g
for k in PINS:
 if sha(getattr(a,k))!=PINS[k]:raise ValueError('pin mismatch '+k)
kit=a.kit.resolve(strict=True);g.verify(kit,g.BIONIC);g.verify(a.bundle,g.PINS);g.guard_selftest()
import shutil
work=a.work.resolve();work.mkdir(exist_ok=False,parents=True);rpt={}
for mode in ['old','new']:
 folder=work/mode;folder.mkdir();shutil.copyfile(getattr(a,mode),folder/'libc++_shared.so');shutil.copyfile(a.server,folder/'libofflinemod.so');shutil.copyfile(a.bridge,folder/'libbfbridge.so')
 for target in ['server','client']:
  path=folder/'libbfbridge.so' if target=='server' else a.game.resolve()
  args=[str(kit/'qemu-aarch64-static'),'-L',str(kit),'-E','ANDROID_ROOT=/system','-E','ANDROID_RUNTIME_ROOT=/apex/com.android.runtime','-E','LD_LIBRARY_PATH='+str(folder)+':'+str(kit/'apex/com.android.runtime/lib64/bionic'),str(kit/'apex/com.android.runtime/bin/linker64'),str(a.probe.resolve()),str(folder/'libc++_shared.so'),str(path)]
  r=subprocess.run(args,cwd=work,env={'PATH':'/usr/bin:/bin','HOME':'/tmp','LANG':'C'},preexec_fn=g.drop_and_guard,close_fds=True,stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=30)
  lines=r.stdout.strip().splitlines();rpt[mode+'_'+target]={'exit':r.returncode,'runtime_loaded':'runtime loaded' in lines,'target_loaded':'target loaded' in lines,'bridge_abi_1':'bridge ABI 1' in lines,'failure':'missing_symbol' if 'cannot locate symbol' in r.stdout else 'missing_platform_library' if 'not found' in r.stdout else None}
  # Do not save private absolute paths, game data, or complete loader output.
  if 'library "liblog.so" not found' in r.stdout:rpt[mode+'_'+target]['first_missing']='liblog.so'
report={'guard':'PASS','scope':'real ARM64/Bionic dlopen; no client calls or JNI','results':rpt,'probe_sha256':sha(a.probe)}
with a.receipt.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
print(json.dumps(report,indent=2))
