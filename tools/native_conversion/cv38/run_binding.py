#!/usr/bin/env python3
"""Private network-denied Bionic/QEMU audit; no original functions invoked."""
import argparse,hashlib,importlib.util,json,os,pathlib,subprocess
P=pathlib.Path
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(a):
 kit=a.kit.resolve(strict=True); closure=a.closure.resolve(strict=True); libs=a.libs.resolve(strict=True); audit=a.audit.resolve(strict=True); guard=a.guard.resolve(strict=True); plan=json.loads(a.plan.read_text())
 for root in (kit,closure):
  for line in (root/'SHA256SUMS').read_text().splitlines():
   h,n=line.split('  ',1); f=(root/n).resolve(strict=True)
   if not f.is_relative_to(root) or sha(f)!=h:raise ValueError('runtime pin mismatch')
 game=libs/'libgame.so'
 if sha(game)!=a.game_sha:raise ValueError('input pin mismatch')
 # Re-derive exact slots before every run; never trust an arbitrary address file.
 from prepare_binding import prepare
 import tempfile
 with tempfile.TemporaryDirectory() as t:
  out=P(t)/'plan';prepare(game,a.game_sha,[x['symbol'] for x in plan],out)
  if json.loads((out/'private-plan.json').read_text())!=plan:raise ValueError('private plan mismatch')
 spec=importlib.util.spec_from_file_location('guard',guard);g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g);g.guard_selftest()
 if not 1<=len(plan)<=16:raise ValueError('plan size')
 env={'PATH':'/usr/bin:/bin','HOME':'/tmp','LANG':'C','LC_ALL':'C'}
 library_path=':'.join(map(str,[libs,closure/'lib64',kit/'apex/com.android.runtime/lib64/bionic']))
 cmd=[str(kit/'qemu-aarch64-static'),'-L',str(kit),'-E','ANDROID_ROOT=/system','-E','ANDROID_RUNTIME_ROOT=/apex/com.android.runtime','-E','LD_LIBRARY_PATH='+library_path,str(kit/'apex/com.android.runtime/bin/linker64'),str(audit)]
 receipt=[]
 for mode,marker,expected in [('baseline','ordinary','own'),('early','ordinary','own'),('early','global','marker'),('late','global','own')]:
  marker_file=libs/('libmarker_'+marker+'.so')
  flags=subprocess.check_output(['readelf','-d',str(marker_file)],text=True)
  is_global=any('GLOBAL' in l for l in flags.splitlines() if 'FLAGS_1' in l)
  if is_global!=(marker=='global'):raise ValueError('marker flag mismatch')
  args=[mode,str(marker_file),str(game),expected]+[item[k] for item in plan for k in ('symbol','offset')]
  p=subprocess.run(cmd+args,env=env,preexec_fn=g.drop_and_guard,cwd='/tmp',close_fds=True,stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=60)
  lines=p.stderr.splitlines(); matches=lines.count('MATCH '+expected); ok=p.returncode==0 and matches==len(plan) and 'READ_ONLY_BINDING_AUDIT_PASS' in lines
  result={'mode':mode,'marker_flag':marker,'expected':expected,'exit':p.returncode,'matching_slots':matches,'pass':ok};receipt.append(result);print(result,flush=True)
  if not ok:raise RuntimeError('audit did not match expected target')
 if sha(game)!=a.game_sha:raise ValueError('input changed')
 result={'scope':'read-only original ELF relocation binding under Bionic/QEMU Linux user-mode; no calls to original worker or trap markers; not Android app or gameplay','network_guard':'PASS','original_sha256':a.game_sha,'original_unchanged':True,'audit_sha256':sha(audit),'runtime_sha256s':{'libc++_shared.so':sha(libs/'libc++_shared.so'),'ordinary_marker':sha(libs/'libmarker_ordinary.so'),'global_marker':sha(libs/'libmarker_global.so')},'results':receipt}
 with a.receipt.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ('kit','closure','libs','audit','guard','plan','receipt'):p.add_argument('--'+n,type=P,required=True)
 p.add_argument('--game-sha',required=True);run(p.parse_args())
