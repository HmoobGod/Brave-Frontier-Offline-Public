#!/usr/bin/env python3
"""Prepare trap-only audit marker for a private, explicitly authorized ELF.
Offsets and symbol names remain in the private test plan. Never distribute marker
or call it. This is not an adapter, and never changes the input ELF.
"""
import argparse, hashlib, json, pathlib, re, struct, subprocess
P=pathlib.Path

def prepare(elf, pin, names, out):
 raw=elf.read_bytes()
 if hashlib.sha256(raw).hexdigest()!=pin:raise ValueError('ELF pin mismatch')
 if raw[:6]!=b'\x7fELF\x02\x01' or struct.unpack_from('<H',raw,18)[0]!=183:raise ValueError('not ARM64 little endian ELF')
 phoff=struct.unpack_from('<Q',raw,32)[0]; entsize,count=struct.unpack_from('<HH',raw,54)
 if entsize!=56 or count>128 or phoff+entsize*count>len(raw):raise ValueError('invalid program headers')
 segments=[]
 for i in range(count):
  typ,flags,off,va,pa,filesz,memsz,align=struct.unpack_from('<IIQQQQQQ',raw,phoff+i*entsize)
  if typ==1 and flags&2 and memsz>=8:segments.append((va,va+memsz))
 reloc=subprocess.check_output(['readelf','-Wr',str(elf)],text=True)
 symbols=subprocess.check_output(['readelf','--dyn-syms','-W',str(elf)],text=True)
 if not 1<=len(names)<=16 or len(set(names))!=len(names):raise ValueError('invalid selection')
 plan=[];asm=['.text']
 for name in names:
  if not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]{0,500}',name):raise ValueError('invalid symbol')
  defs=[l for l in symbols.splitlines() if l.split()[-1:]==[name] and re.search(r'\bFUNC\s+(?:GLOBAL|WEAK)\s+DEFAULT\s+[0-9]+\s',l)]
  hits=[l.split() for l in reloc.splitlines() if l.split()[-3:]==[name,'+','0'] and 'R_AARCH64_JUMP_SLOT' in l]
  if len(defs)!=1 or len(hits)!=1:raise ValueError('symbol/relocation ambiguous')
  off=int(hits[0][0],16)
  if off%8 or not any(lo<=off and off+8<=hi for lo,hi in segments):raise ValueError('slot outside writable load segment')
  plan.append({'symbol':name,'offset':format(off,'x')})
  asm += [f'.global {name}',f'.type {name},%function',f'{name}:',' brk #0',f'.size {name},.-{name}']
 out.mkdir(exist_ok=False)
 (out/'private-plan.json').write_text(json.dumps(plan,indent=2)+'\n')
 (out/'private-marker.S').write_text('\n'.join(asm)+'\n')
 if hashlib.sha256(elf.read_bytes()).hexdigest()!=pin:raise ValueError('input changed')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('elf',type=P);p.add_argument('sha256');p.add_argument('out',type=P);p.add_argument('symbols',nargs='+');a=p.parse_args();prepare(a.elf,a.sha256,a.symbols,a.out)
