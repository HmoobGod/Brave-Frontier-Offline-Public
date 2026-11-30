#!/usr/bin/env python3
"""Private read-only relocation offset extraction; generated offsets stay private."""
import argparse,hashlib,pathlib,subprocess,struct,re
P=pathlib.Path
PINS={'game':'2eab8e305f720ef7e3262d96c179fc02b7718e7d0a1c09b20c0f2c5a05b5b314','server':'20f856501929eb27aa7a5832defaf67dba0919a36a4e1c65a995774e22525d6f'}
def main():
 p=argparse.ArgumentParser();p.add_argument('game',type=P);p.add_argument('server',type=P);p.add_argument('out',type=P);a=p.parse_args();a.out.mkdir(exist_ok=False)
 for k,h in PINS.items():
  f=getattr(a,k);assert hashlib.file_digest(f.open('rb'),'sha256').hexdigest()==h
  ph=subprocess.check_output(['readelf','-lW',str(f)],text=True);ranges=[]
  for line in ph.splitlines():
   x=line.split()
   if x and x[0]=='LOAD' and 'RW' in x: ranges.append((int(x[2],16),int(x[2],16)+int(x[5],16)))
  s=subprocess.check_output(['readelf','-rW',str(f)],text=True);offsets=[]
  for line in s.splitlines():
   x=line.split()
   if len(x)>2 and x[2] in ('R_AARCH64_JUMP_SLOT','R_AARCH64_GLOB_DAT'):
    n=int(x[0],16);assert n%8==0 and any(lo<=n and n+8<=hi for lo,hi in ranges);offsets.append(n)
  assert offsets and len(offsets)==len(set(offsets)) and len(offsets)<100000
  with (a.out/(k+'.bin')).open('xb') as o:o.write(struct.pack('<'+'Q'*len(offsets),*offsets))
  print(k,len(offsets))
if __name__=='__main__':main()
