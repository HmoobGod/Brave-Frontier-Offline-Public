#!/usr/bin/env python3
"""Collect only redistributable platform library candidates from an extracted public image.
No game inputs; reject vendor/ODM and missing dependency paths. Do not emulate GPU calls.
"""
import argparse, collections, hashlib, json, os, pathlib, re, shutil, subprocess
P=pathlib.Path
BASE={'libc.so','libm.so','libdl.so'}
START=['liblog.so','libz.so','libGLESv2.so']

def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def elf_dynamic(p):
 s=subprocess.check_output(['readelf','-W','-h','-d',str(p)],text=True)
 if not re.search(r'Machine:\s+AArch64',s):raise ValueError('wrong ABI '+str(p))
 return re.findall(r'\(NEEDED\).*?\[([^\]]+)\]',s)
def collect(root,apex,out):
 root=root.resolve(strict=True);apex=apex.resolve(strict=True);out.mkdir(parents=True,exist_ok=False)
 dirs=[root/'system/lib64',root/'system_ext/lib64',root/'product/lib64']+[p/'lib64' for p in sorted(apex.iterdir()) if p.is_dir()]+[apex/'com.android.runtime/lib64/bionic']
 records={};missing=[];q=collections.deque(START);seen=set(BASE)
 while q:
  name=q.popleft()
  if name in seen:continue
  seen.add(name)
  if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.+@-]*\.so',name):raise ValueError('unexpected dependency '+name)
  found=None
  for d in dirs:
   p=d/name
   if not p.is_file():continue
   resolved=p.resolve(strict=True)
   if not (resolved.is_relative_to(root) or resolved.is_relative_to(apex)):raise ValueError('outside root '+name)
   if resolved.is_relative_to(root) and any(x in ('vendor','odm','oem') for x in resolved.relative_to(root).parts):raise ValueError('excluded binary '+name)
   found=resolved;break
  if found is None:missing.append(name);continue
  deps=elf_dynamic(found);shutil.copyfile(found,out/name)
  records[name]={'sha256':sha(out/name),'bytes':(out/name).stat().st_size,'source':('image/'+str(found.relative_to(root))) if found.is_relative_to(root) else 'apex/'+str(found.relative_to(apex)),'needed':deps}
  q.extend(deps)
 (out/'CLOSURE.json').write_text(json.dumps({'start':START,'base_existing':sorted(BASE),'libraries':records,'missing':missing,'scope':'AArch64 platform candidates only; no Android full OS, GPU, or client runtime proof'},indent=2)+'\n')
 print('libraries',len(records),'missing',missing)
 return not missing
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('image',type=P);p.add_argument('apex',type=P);p.add_argument('output',type=P);a=p.parse_args();raise SystemExit(0 if collect(a.image,a.apex,a.output) else 1)
