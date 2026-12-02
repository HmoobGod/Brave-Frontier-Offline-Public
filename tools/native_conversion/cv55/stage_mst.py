#!/usr/bin/env python3
"""Build a private, byte-preserving client MST pack from the pinned owner archive."""
import hashlib,json,re,sys,zipfile,collections
from pathlib import Path
SHA=lambda b:hashlib.sha256(b).hexdigest()
ORIG='69c3d919903039d8e8bdfb3327909b7177ae358d177b59db254980c6233776a9'
BASE='5b307aa3863cc0016d20ae7245dac0661a3938594550f910abfabb86e5b681bb'
LEAF=re.compile(r'Ver[0-9]+_[A-Za-z0-9]+(?:_[0-9]+)?\.dat\Z')
def build(base,original,out):
 assert SHA(base.read_bytes())==BASE and SHA(original.read_bytes())==ORIG
 assert not out.exists()
 with zipfile.ZipFile(base) as b,zipfile.ZipFile(original) as z:
  assert not b.testzip() and not z.testzip()
  assert len(b.namelist())==len(set(b.namelist()))==152
  dat={n.split('/')[-1]:z.read(n) for n in z.namelist() if n.startswith('1-mst/') and n.endswith('.dat')}
  assert len(dat)==147 and all(LEAF.fullmatch(k) and 0<len(v)<=4*1024*1024 for k,v in dat.items())
  rows=json.loads(b.read('mst/version_info_mst.json'))['KeC10fuL']
  decoded=collections.defaultdict(list)
  for n in z.namelist():
   m=re.fullmatch(r'2-mst-decoded/(.+?)(?:_(\d+))?_Ver(\d+)\.json',n)
   if m:decoded[m[1]].append((int(m[2] or 1),int(m[3])))
  exact=[];missing=[];mismatch=[]
  for row in rows:
   name=row['moWQ30GH']; parts=int(row['H6k1LIxC']); ver=int(row['d2RFtP8T']); got=sorted(decoded.get(name,[]))
   if not got:missing.append(name)
   elif got==[(i,ver) for i in range(1,parts+1)]:exact.append(name)
   else:mismatch.append(name)
  assert len(exact)==107 and not mismatch
  catalog=''.join(f'{k}\t{len(v)}\t{SHA(v)}\n' for k,v in sorted(dat.items())).encode('ascii')
  with zipfile.ZipFile(out,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as dst:
   for n in b.namelist():
    v=b.read(n)
    if n.startswith('game_content/mst/'):
     assert n.split('/')[-1] in dat and v==dat[n.split('/')[-1]]
     continue
    dst.writestr(n,v)
   for k,v in sorted(dat.items()):dst.writestr('game_content/mst/'+k,v)
   dst.writestr('system/cv55-mst.tsv',catalog)
  with zipfile.ZipFile(out) as dst:
   assert not dst.testzip() and len(dst.namelist())==len(set(dst.namelist()))==299
   assert all(dst.read(n)==b.read(n) for n in b.namelist())
   assert all(dst.read('game_content/mst/'+k)==v for k,v in dat.items())
   assert dst.read('system/cv55-mst.tsv')==catalog
   result=dict(pack_sha256=SHA(out.read_bytes()),pack_size=out.stat().st_size,unpacked=sum(i.file_size for i in dst.infolist()),members=len(dst.namelist()),mst_files=len(dat),mst_bytes=sum(map(len,dat.values())),catalog_sha256=SHA(catalog),catalog_size=len(catalog),named_version_part_matches=len(exact),named_matching_parts=sum(len(decoded[n]) for n in exact),unmatched_server_rows=missing,unmatched_archive_families=sorted(set(decoded)-set(exact)),version_mismatches=mismatch,base_members_preserved=len(b.namelist()))
 return result
if __name__=='__main__':print(json.dumps(build(*(Path(x) for x in sys.argv[1:])),indent=2))
