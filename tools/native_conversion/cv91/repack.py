#!/usr/bin/env python3
"""Lossless private bulk storage transformation, preserving every logical ID."""
import argparse, collections, hashlib, json, pathlib, re, struct, zipfile, copy
P=pathlib.Path
H=lambda b:hashlib.sha256(b).digest()
CAP=160*1024*1024
BASE=4873

def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').digest()

def load(p,expected):
    b=p.read_bytes()
    if H(b).hex()!=expected or b[:8]!=b'BFCV72\0\1':raise ValueError('original index pin')
    base,n,np=struct.unpack_from('>III',b,8);pos=20;packs=[]
    if base!=BASE or not 0<n<=100000 or not 0<np<=256:raise ValueError('counts')
    for _ in range(np):
        l=struct.unpack_from('>H',b,pos)[0];pos+=2;name=b[pos:pos+l].decode('ascii');pos+=l
        size=struct.unpack_from('>Q',b,pos)[0];pos+=8;sha=b[pos:pos+32];pos+=32
        if not re.fullmatch(r'BF1_[A-Za-z0-9_.-]+_part[0-9]{3}\.zip',name) or not 0<size<=CAP or (packs and name<=packs[-1][0]):raise ValueError('pack')
        packs.append((name,size,sha))
    offsets=struct.unpack_from('>'+str(n+1)+'I',b,pos);body=pos+4*(n+1);rows=[]
    if offsets[0]!=0 or body+offsets[-1]!=len(b):raise ValueError('offsets')
    for a,z in zip(offsets,offsets[1:]):
        if not 0<=a<z<=offsets[-1]:raise ValueError('row offset')
        x=b[body+a:body+z];l=struct.unpack_from('>H',x)[0];name=x[2:2+l].decode('ascii');i,size=struct.unpack_from('>HI',x,2+l);sha=x[8+l:]
        if len(x)!=2+l+38 or not 0<=i<np or not 0<size<=16*1024*1024 or not re.fullmatch(r'content/(?:[A-Za-z0-9_.-]+/)*[A-Za-z0-9_.-]+',name) or len(name)>200 or {'.','..'}&set(name.split('/')) or name.startswith('content/sgtext/') or (rows and name<=rows[-1][0]):raise ValueError('row')
        rows.append((name,i,size,sha))
    return packs,rows

def put_raw(out, src, info):
    if info.flag_bits!=0 or info.compress_type!=zipfile.ZIP_DEFLATED:raise ValueError('unsupported source ZIP flags/method')
    src.seek(info.header_offset);head=src.read(30)
    if len(head)!=30 or head[:4]!=b'PK\x03\x04':raise ValueError('local header')
    nl,xl=struct.unpack_from('<HH',head,26);name=src.read(nl);src.read(xl)
    if name!=info.filename.encode('ascii'):raise ValueError('local name')
    if struct.unpack_from('<HH',head,6)!=(0,8) or struct.unpack_from('<III',head,14)!=(info.CRC,info.compress_size,info.file_size):raise ValueError('local pin')
    raw=src.read(info.compress_size)
    if len(raw)!=info.compress_size:raise ValueError('truncated raw member')
    q=copy.copy(info);q.extra=b'';q.comment=b'';q.header_offset=out.fp.tell();out.fp.write(q.FileHeader(False));out.fp.write(raw)
    out.filelist.append(q);out.NameToInfo[q.filename]=q;out.start_dir=out.fp.tell();out._didModify=True

def repack(index,expected,source,out):
    packs,rows=load(index,expected);used=sorted({r[1] for r in rows});meta={};groups=collections.defaultdict(list)
    for i in used:
        name,size,sha=packs[i];p=source/name
        if p.stat().st_size!=size or digest(p)!=sha:raise ValueError('source pack pin '+name)
        with zipfile.ZipFile(p) as z:
            if len(z.namelist())!=len(set(z.namelist())):raise ValueError('duplicate source member')
            meta[i]={x.filename:x for x in z.infolist()}
    for j,(name,i,size,sha) in enumerate(rows):
        m=meta[i][name]
        if m.file_size!=size:raise ValueError('source size')
        groups[(size,sha)].append(j)
    canonical=[0]*len(rows);keep=collections.defaultdict(list)
    for slots in groups.values():
        best=min(slots,key=lambda j:(meta[rows[j][1]][rows[j][0]].compress_size,j));keep[rows[best][1]].append(best)
        for j in slots:canonical[j]=best
    out.mkdir(parents=True,exist_ok=True);newpacks=[];newid={}
    for i,slots in sorted(keep.items()):
        name=packs[i][0];dest=out/name;newid[i]=len(newpacks)
        def verify():
            with zipfile.ZipFile(dest) as z:
                if z.namelist()!=[rows[j][0] for j in sorted(slots)]:raise ValueError('output count/order')
                for j in slots:
                    n,_,size,sha=rows[j];data=z.read(n)
                    if len(data)!=size or H(data)!=sha:raise ValueError('output member pin')
        if dest.exists():
            try:verify()
            except (OSError,ValueError,zipfile.BadZipFile,KeyError):raise ValueError('existing output invalid; move aside before retry: '+name)
        else:
            tmp=dest.with_suffix('.tmp')
            if tmp.exists():raise ValueError('temporary output exists')
            with (source/name).open('rb') as f,zipfile.ZipFile(tmp,'w',allowZip64=False) as z:
                for j in sorted(slots):put_raw(z,f,meta[i][rows[j][0]])
            tmp.rename(dest);verify()
        size=dest.stat().st_size
        if not 0<size<=CAP:raise ValueError('output pack size')
        newpacks.append((name,size,digest(dest)))
    head=bytearray(b'BFCV72\0\2'+struct.pack('>III',BASE,len(rows),len(newpacks)))
    body=bytearray();offsets=[]
    for n,s,h in newpacks:
        b=n.encode('ascii');head+=struct.pack('>H',len(b))+b+struct.pack('>Q',s)+h
    for j,(n,i,s,h) in enumerate(rows):
        k=canonical[j];cn,ci,cs,ch=rows[k]
        if (s,h)!=(cs,ch) or canonical[k]!=k:raise ValueError('alias integrity')
        b=n.encode('ascii');offsets.append(len(body));body+=struct.pack('>H',len(b))+b+struct.pack('>HI',newid[ci],s)+h+struct.pack('>I',k)
    offsets.append(len(body));data=head+struct.pack('>'+str(len(offsets))+'I',*offsets)+body
    if len(data)>16*1024*1024:raise ValueError('index too large')
    (out/'bulk-index.bin').write_bytes(data)
    oldsize=sum(packs[i][1] for i in used)+index.stat().st_size;newsize=sum(s for _,s,_ in newpacks)+len(data)
    result=dict(original_index_sha256=expected,index_sha256=H(data).hex(),index_size=len(data),logical_paths=len(rows),unique_payloads=len(groups),original_bytes=oldsize,new_bytes=newsize,savings_bytes=oldsize-newsize,packs=[dict(name=n,size_bytes=s,sha256=h.hex()) for n,s,h in newpacks])
    (out/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='packs'}));return result

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('index',type=P);a.add_argument('expected');a.add_argument('source',type=P);a.add_argument('out',type=P);v=a.parse_args();repack(v.index,v.expected,v.source,v.out)
