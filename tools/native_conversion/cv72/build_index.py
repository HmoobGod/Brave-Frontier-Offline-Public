#!/usr/bin/env python3
"""Build a bounded, exact-name, random-access index from private verified recovery TSVs.
No asset bytes are written to source control. Catalog IDs are append-only.
"""
import csv,hashlib,json,pathlib,re,struct,sys
MAGIC=b'BFCV72\0\1'; BASE=4873; CAP=16*1024*1024
NAME=re.compile(r'BF1_[A-Za-z0-9_.-]+_part[0-9]{3}\.zip\Z')
LEAF=re.compile(r'content/(?:[A-Za-z0-9_.-]+/)*[A-Za-z0-9_.-]+\Z')
def leaf(n):return len(n)<=200 and bool(LEAF.fullmatch(n)) and not ({'.','..'}&set(n.split('/'))) and not n.startswith('content/sgtext/')
def build(manifest,append,preserved,out):
 p=json.loads(pathlib.Path(manifest).read_text())['packs']; assert 0<len(p)<=256
 pins={x['name']:x for x in p};assert len(pins)==len(p)
 names=sorted(pins);idx={n:i for i,n in enumerate(names)};header=bytearray(MAGIC)
 rows=list(csv.DictReader(open(append,encoding='utf-8'),delimiter='\t')); old=list(csv.DictReader(open(preserved,encoding='utf-8'),delimiter='\t'))
 assert len(old)==BASE and all(int(x['content_id'])==i for i,x in enumerate(old));old_names={x['path'] for x in old};assert len(old_names)==BASE
 assert 0<len(rows)<=100000
 header+=struct.pack('>III',BASE,len(rows),len(names))
 for n in names:
  v=pins[n];assert NAME.fullmatch(n) and 0<int(v['size_bytes'])<=160*1024*1024 and re.fullmatch('[0-9a-f]{64}',v['sha256'])
  b=n.encode('ascii');header+=struct.pack('>H',len(b))+b+struct.pack('>Q',int(v['size_bytes']))+bytes.fromhex(v['sha256'])
 body=bytearray();offsets=[];prior=''
 for i,x in enumerate(rows):
  n=x['path'];s=int(x['size']);h=x['sha256'];assert int(x['content_id'])==BASE+i and leaf(n) and n>prior and n not in old_names and 0<s<=CAP and re.fullmatch('[0-9a-f]{64}',h)
  b=n.encode('ascii');offsets.append(len(body));body+=struct.pack('>H',len(b))+b+struct.pack('>HI',idx[x['pack']],s)+bytes.fromhex(h);prior=n
 offsets.append(len(body)); data=header+struct.pack('>'+str(len(offsets))+'I',*offsets)+body
 assert len(data)<=16*1024*1024
 out=pathlib.Path(out);assert not out.exists();out.write_bytes(data)
 print('append count',len(rows),'bytes',len(data),'sha256',hashlib.sha256(data).hexdigest())
if __name__=='__main__':build(*sys.argv[1:])
