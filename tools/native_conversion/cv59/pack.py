#!/usr/bin/env python3
import hashlib, io, pathlib, re, sys, zipfile
BASE='00ed973e2416e2bf86ebeb88e0be0aefe460302ab3f81d4241902f04a4bfa2ac'
TEXT='4dccce4eeb6a89cc0cf5718badff7af95046c891882e42c05c6eaca81f9d6285'
def sha(b): return hashlib.sha256(b).hexdigest()
def put(z,n,b):
 i=zipfile.ZipInfo(n,(2026,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,b,compresslevel=6)
def pack(base, text, out):
 assert sha(base.read_bytes())==BASE and sha(text.read_bytes())==TEXT
 with zipfile.ZipFile(base) as a, zipfile.ZipFile(text) as s, zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as o:
  assert len(a.namelist())==299 and len(set(a.namelist()))==299 and a.testzip() is None
  assert len(s.namelist())==103 and len(set(s.namelist()))==103 and s.testzip() is None
  rows=[]
  for n in a.namelist(): put(o,n,a.read(n))
  for n in sorted(s.namelist()):
   assert re.fullmatch(r'content/sgtext/sgtext_[A-Za-z0-9_]+_[0-9]+\.zip',n),n
   leaf=n.rsplit('/',1)[1]; b=s.read(n); assert 0<len(b)<=8*1024*1024
   with zipfile.ZipFile(io.BytesIO(b)) as inner:
    assert inner.namelist()==[leaf[:-4]+'.csv'] and inner.testzip() is None,leaf
   dest='game_content/'+n; assert dest not in a.namelist(); put(o,dest,b);rows.append(f'{leaf}\t{len(b)}\t{sha(b)}\n')
  catalog=''.join(rows).encode('ascii');put(o,'system/cv59-sgtext.tsv',catalog)
 with zipfile.ZipFile(out) as o,zipfile.ZipFile(base) as a,zipfile.ZipFile(text) as s:
  assert len(o.namelist())==403 and o.testzip() is None
  assert all(o.read(n)==a.read(n) for n in a.namelist())
  assert all(o.read('game_content/'+n)==s.read(n) for n in s.namelist())
  print('pack',sha(out.read_bytes()),out.stat().st_size,sum(x.file_size for x in o.infolist()),len(o.namelist()),'catalog',sha(catalog))
if __name__=='__main__':pack(*map(pathlib.Path,sys.argv[1:]))
