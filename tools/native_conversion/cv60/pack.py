#!/usr/bin/env python3
import hashlib, json, pathlib, zipfile, sys, re
H=lambda b:hashlib.sha256(b).hexdigest()
root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);
base=root/'BF_CV59_Private_DLC_Data.zip';manifest=root/'BF1_asset_packs_manifest.json'
assert H(base.read_bytes())=='6cb13e23ae6fde91a32d923c6bcf2b8fde36b0632f83dab0c5201031ebdc9a10'
assert H(manifest.read_bytes())=='5f672e3b4f2e9fac852e5cdc4d6b8db28690e32e2444bddae896109f5507288f'
def put(dst,n,b):
 info=zipfile.ZipInfo(n,(2026,12,2,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;dst.writestr(info,b,compresslevel=6)
entries={x['group']:x for x in json.loads(manifest.read_text())['packs'] if x['group'] in ('home','title','wallpaper','ui','tuto','tutorial_mission','system','header','footer')}
assert len(entries)==9
asset={};new=0
with zipfile.ZipFile(base) as z:
 assert len(z.namelist())==403 and len(set(z.namelist()))==403 and z.testzip() is None
 with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as dst:
  for n in z.namelist():put(dst,n,z.read(n))
  for group,p in sorted(entries.items()):
   f=root/p['name'];assert H(f.read_bytes())==p['sha256']
   with zipfile.ZipFile(f) as a:
    assert len(a.namelist())==p['count'] and a.testzip() is None
    for n in a.namelist():
     assert n.startswith('content/'+group+'/') and re.fullmatch(r'content/(?:[A-Za-z0-9_.-]+/)*[A-Za-z0-9_.-]+',n) and all(k not in ('.','..') for k in n.split('/')) and len(n)<=200
     if group=="wallpaper" and not pathlib.PurePosixPath(n).name.startswith("title_logo"):continue
     b=a.read(n);assert 0<len(b)<=16*1024*1024 and n not in asset
     asset[n]=(len(b),H(b));dest='game_content/'+n
     if dest in z.namelist():assert z.read(dest)==b
     else:put(dst,dest,b);new+=1
  catalog=''.join(f'{n}\t{s}\t{h}\n' for n,(s,h) in sorted(asset.items())).encode('ascii');put(dst,'system/cv60-content.tsv',catalog)
with zipfile.ZipFile(base) as z,zipfile.ZipFile(out) as a:
 assert a.testzip() is None and len(set(a.namelist()))==len(a.namelist())
 assert all(z.read(n)==a.read(n) for n in z.namelist())
 receipt=dict(count=len(a.namelist()),unpacked=sum(i.file_size for i in a.infolist()),size=out.stat().st_size,sha=H(out.read_bytes()),catalog_sha=H(catalog),assets=len(asset),new=new,base_count=403,max_asset=max(s for s,h in asset.values()))
 print(json.dumps(receipt))
