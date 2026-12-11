#!/usr/bin/env python3
"""Private local packager. No upload, signing or original-client modification.
Requires the exact CV73 aligned shell, the pinned prior archives, and the CV72 index.
The resulting unsigned package still needs local signing and Android installation validation.
"""
import hashlib, os, pathlib, shutil, struct, sys, tempfile, zipfile, re
BASE=(99781680,'c79ddecc011032ae488fe1ba55946692bde8256dfd31a5d12e066f125589a06a')
DLC=(36802373,'d46f2b8ad1d495b539806e0aaf040c4d4247f03e0c8a032cdb2561b97037adc0')
INDEX=(7105226,'f4ea35cdbc78adb92c1a876aa91f70c5aebef178b0f36f220cd6c791899d6075')
def digest(f):
    h=hashlib.sha256()
    while True:
        b=f.read(1024*1024)
        if not b: return h.hexdigest()
        h.update(b)
def pin(p,size,h):
    if p.stat().st_size!=size:raise ValueError('input size mismatch')
    with p.open('rb') as f:
        if digest(f)!=h:raise ValueError('input SHA mismatch')
def index_packs(p):
    pin(p,*INDEX)
    with p.open('rb') as f:
        if f.read(8)!=b'BFCV72\0\1':raise ValueError('index magic')
        base,added,n=struct.unpack('>III',f.read(12))
        if (base,added,n)!=(4873,70780,131):raise ValueError('index counts')
        prior='';packs=[]
        for _ in range(n):
            l=struct.unpack('>H',f.read(2))[0]
            if not 0<l<=128:raise ValueError('pack name length')
            name=f.read(l).decode('ascii');size=struct.unpack('>Q',f.read(8))[0];h=f.read(32).hex()
            if not re.fullmatch(r'BF1_[A-Za-z0-9_.-]+_part[0-9]{3}\.zip',name) or name<=prior or not 0<size<=160*1024*1024 or len(h)!=64:raise ValueError('pack pin')
            packs.append((name,size,h));prior=name
        offsets=struct.unpack('>'+str(added+1)+'I',f.read(4*(added+1)))
        body=f.read();used=set()
        if offsets[0]!=0 or offsets[-1]!=len(body):raise ValueError('index offset bounds')
        for a,b in zip(offsets,offsets[1:]):
            if not 0<=a<b<=len(body):raise ValueError('index row bounds')
            n=struct.unpack_from('>H',body,a)[0]
            if b-a!=2+n+38:raise ValueError('index row shape')
            i=struct.unpack_from('>H',body,a+2+n)[0]
            if i>=len(packs):raise ValueError('pack index')
            used.add(i)
        return [p for i,p in enumerate(packs) if i in used]
def plan(base,dlc,index,archives):
    result=[('assets/offline-packs/base.zip',base,*BASE),('assets/offline-packs/dlc.zip',dlc,*DLC),('assets/offline-bulk/bulk-index.bin',index,*INDEX)]
    result.extend(('assets/offline-bulk/'+n,archives/n,s,h) for n,s,h in index_packs(index))
    return result
def shards(pins,budget=768*1024*1024):
    if budget<=0 or budget>=zipfile.ZIP64_LIMIT:raise ValueError('shard budget')
    # Core contains base/DLC/index. Pack shards are deterministic and never split an archive.
    core=pins[:3];groups=[core];sizes=[sum(x[2] for x in core)]
    if sizes[0]>budget:raise ValueError('core budget')
    for item in sorted(pins[3:],key=lambda r:(-r[2],r[0])):
        if item[2]>budget:raise ValueError('archive exceeds shard budget')
        i=next((i for i in range(1,len(groups)) if sizes[i]+item[2]<=budget),None)
        if i is None:groups.append([item]);sizes.append(item[2])
        else:groups[i].append(item);sizes[i]+=item[2]
    assert len({x[0] for g in groups for x in g})==len(pins)
    return groups

def package(shell,base,dlc,index,archives,out,shell_sha):
    shell,base,dlc,index,archives,out=map(pathlib.Path,(shell,base,dlc,index,archives,out))
    if out.exists():raise ValueError('output exists')
    pin(shell,shell.stat().st_size,shell_sha)
    pins=plan(base,dlc,index,archives)
    # Classic ZIP structural budget only. This is NOT proof of Android installability.
    if shell.stat().st_size+sum(s for _,_,s,_ in pins)+16*1024*1024>=zipfile.ZIP64_LIMIT:raise ValueError('Python classic ZIP budget exceeded; use separately validated split packaging')
    for _,p,s,h in pins:pin(p,s,h)
    with zipfile.ZipFile(shell) as z:
        names=z.namelist()
        if len(names)!=len(set(names)) or z.testzip() or 'AndroidManifest.xml' not in names or 'classes.dex' not in names or any(n.startswith(('assets/offline-packs/','assets/offline-bulk/','META-INF/')) for n in names):raise ValueError('invalid unsigned shell')
        old={i.filename:(i.header_offset,i.CRC,i.file_size,i.compress_type) for i in z.infolist()}
    out.parent.mkdir(parents=True,exist_ok=True)
    fd,n=tempfile.mkstemp(dir=out.parent,prefix='.cv73-',suffix='.apk');os.close(fd);tmp=pathlib.Path(n)
    try:
        shutil.copyfile(shell,tmp)
        with zipfile.ZipFile(tmp,'a',allowZip64=False) as z:
            for n,p,_,_ in pins:z.write(p,n,compress_type=zipfile.ZIP_STORED)
        with zipfile.ZipFile(tmp) as z:
            names=z.namelist()
            if len(names)!=len(set(names)) or set(names)!=set(old)|{n for n,_,_,_ in pins}:raise ValueError('package membership')
            for n,v in old.items():
                i=z.getinfo(n)
                if (i.header_offset,i.CRC,i.file_size,i.compress_type)!=v:raise ValueError('shell member changed')
                with z.open(n) as f:digest(f) # CRC verification
            for n,_,s,h in pins:
                i=z.getinfo(n)
                with z.open(i) as f:
                    if i.file_size!=s or i.compress_type!=zipfile.ZIP_STORED or digest(f)!=h:raise ValueError('embedded data integrity')
        os.link(tmp,out)
    finally:tmp.unlink(missing_ok=True)
    with out.open('rb') as f:print(out.name,out.stat().st_size,digest(f))
if __name__=='__main__':
    if len(sys.argv)!=8:raise SystemExit('private_bulk_package.py SHELL BASE DLC INDEX ARCHIVE_DIR OUTPUT EXACT_SHELL_SHA')
    package(*sys.argv[1:])
