#!/usr/bin/env python3
"""Read-only ELF audit. Report counts only; never export client binary bytes."""
import argparse, hashlib, json, pathlib, subprocess
P=pathlib.Path
PINS={'game':'2eab8e305f720ef7e3262d96c179fc02b7718e7d0a1c09b20c0f2c5a05b5b314','old':'ca8a1118abdd5316828fe895543062494b9c0225b8b861534447e708e16bbdde','new':'0c52cfab2df0d957d8b346a2bdc5ae8d71feca2591924d77e1cd724d5bf74352','server':'20f856501929eb27aa7a5832defaf67dba0919a36a4e1c65a995774e22525d6f','bridge':'572ef6335e09b7b64548d8d2afba22daa745fa41a58caa4c8fb7488830db56ab'}
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def symbols(p):
 exports=set();strong=set();weak=set();versions=set()
 for line in subprocess.check_output(['readelf','--dyn-syms','--wide',str(p)],text=True).splitlines():
  x=line.split()
  if len(x)<8 or not x[0].endswith(':') or x[4] not in ('GLOBAL','WEAK','UNIQUE'):continue
  name=x[7].split('@')[0]
  if '@' in x[7]:versions.add(x[7])
  if x[6]=='UND':(weak if x[4]=='WEAK' else strong).add(name)
  elif x[5] in ('DEFAULT','PROTECTED'):exports.add(name)
 return exports,strong,weak,versions
def inspect(paths):
 for k,p in paths.items():
  if sha(p)!=PINS[k]:raise ValueError('pin mismatch '+k)
 gd,gu,gw,gv=symbols(paths['game']);od,ou,ow,ov=symbols(paths['old']);nd,nu,nw,nv=symbols(paths['new']);sd,su,sw,sv=symbols(paths['server']);bd,bu,bw,bv=symbols(paths['bridge'])
 return {'pins':PINS,'scope':'dynamic symbol names only; no ABI layout, relocation order or device compatibility proof', 'game_old_runtime_imports':len(gu&od),'game_new_runtime_imports':len(gu&nd),'game_old_only_strong':len(gu&od-nd),'game_old_only_weak':len(gw&od-nd),'server_new_only_strong':len(su&nd-od),'server_old_runtime_imports':len(su&od),'server_new_runtime_imports':len(su&nd),'game_exports_matching_server_strong_imports':len(gd&su),'server_exports_matching_game_strong_imports':len(sd&gu),'game_and_server_export_overlap':len(gd&sd),'game_and_new_runtime_export_overlap':len(gd&nd),'game_exports_matching_bridge_strong_imports':len(gd&bu),'versioned_symbol_counts':{k:len(v) for k,v in [('game',gv),('old',ov),('new',nv),('server',sv),('bridge',bv)]}}
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for k in PINS:p.add_argument('--'+k,type=P,required=True)
 p.add_argument('--receipt',type=P,required=True);a=p.parse_args()
 r=inspect({k:getattr(a,k) for k in PINS});print(json.dumps(r,indent=2))
 with a.receipt.open('x') as f:json.dump(r,f,indent=2);f.write('\n')
