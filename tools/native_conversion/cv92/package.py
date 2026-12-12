#!/usr/bin/env python3
"""Private CV92 unsigned packaging. Never uploads, signs, or alters source inputs."""
import argparse, hashlib, pathlib, re, struct, zipfile, os, tempfile, shutil
P=pathlib.Path
INDEX_SHA='d0125b1b271d91567652430411f446381b7f05ea190d45ec4e5d23cb4243d502'
INDEX_SIZE=7387099
BASE=(99781680,'c79ddecc011032ae488fe1ba55946692bde8256dfd31a5d12e066f125589a06a')
DLC=(36802373,'d46f2b8ad1d495b539806e0aaf040c4d4247f03e0c8a032cdb2561b97037adc0')
ORIGINAL=(58541414,'017ac0f4c72149925c1fc6bc3ec8440563fc6e4e49c740ad528904d35f4c26ae')
def digest(f):return hashlib.file_digest(f,'sha256').hexdigest()
def pin(p,size,sha):
    if p.stat().st_size!=size:raise ValueError('size mismatch '+p.name)
    with p.open('rb') as f:
        if digest(f)!=sha:raise ValueError('SHA mismatch '+p.name)
def index_packs(p):
    pin(p,INDEX_SIZE,INDEX_SHA);b=p.read_bytes()
    if b[:8]!=b'BFCV72\0\2' or struct.unpack_from('>III',b,8)!=(4873,70780,112):raise ValueError('v2 index header')
    pos=20;packs=[]
    for i in range(112):
        n=struct.unpack_from('>H',b,pos)[0];pos+=2;name=b[pos:pos+n].decode('ascii');pos+=n;size=struct.unpack_from('>Q',b,pos)[0];pos+=8;sha=b[pos:pos+32].hex();pos+=32
        if not re.fullmatch(r'BF1_[A-Za-z0-9_.-]+_part[0-9]{3}\.zip',name) or not 0<size<=160*1024*1024 or packs and name<=packs[-1][0]:raise ValueError('pack pin')
        packs.append((name,size,sha))
    return packs

def plan(base,dlc,index,archives,original):
    rows=[('assets/offline-packs/base.zip',base,*BASE),('assets/offline-packs/dlc.zip',dlc,*DLC),('assets/offline-bulk/bulk-index.bin',index,INDEX_SIZE,INDEX_SHA)]
    rows.extend(('assets/offline-bulk/'+n,archives/n,s,h) for n,s,h in index_packs(index));rows.append(('assets/offline-client/original-v26.apk',original,*ORIGINAL))
    for _,p,s,h in rows:pin(p,s,h)
    return rows

def package(shell,rows,out,shell_sha):
    if out.exists():raise ValueError('output exists')
    pin(shell,shell.stat().st_size,shell_sha)
    if shell.stat().st_size+sum(x[2] for x in rows)+16*1024*1024>=0xfffffffe:raise ValueError('classic ZIP budget')
    with zipfile.ZipFile(shell) as z:
        names=z.namelist()
        if len(names)!=len(set(names)) or z.testzip() or any(n.startswith(('assets/offline-packs/','assets/offline-bulk/','assets/offline-client/','META-INF/')) for n in names):raise ValueError('invalid unsigned shell')
        if not {'AndroidManifest.xml','classes.dex','assets/source/EmbeddedBulkSource.java'}<=set(names):raise ValueError('shell members')
        if INDEX_SHA.encode() not in z.read('assets/source/EmbeddedBulkSource.java') or INDEX_SHA.encode() not in z.read('classes.dex'):raise ValueError('v2 reader pin missing from source or DEX')
        if b'org.bravefrontier.cv92assets' not in z.read('AndroidManifest.xml') and 'org.bravefrontier.cv92assets'.encode('utf-16le') not in z.read('AndroidManifest.xml'):raise ValueError('isolated package required')
        old={i.filename:(i.header_offset,i.CRC,i.file_size,i.compress_type) for i in z.infolist()}
    out.parent.mkdir(parents=True,exist_ok=True);fd,n=tempfile.mkstemp(dir=out.parent,prefix='.cv92-',suffix='.apk');os.close(fd);tmp=P(n);limit=zipfile.ZIP64_LIMIT
    try:
        shutil.copyfile(shell,tmp);zipfile.ZIP64_LIMIT=0xfffffffe
        with zipfile.ZipFile(tmp,'a',allowZip64=False) as z:
            for n,p,_,_ in rows:z.write(p,n,compress_type=zipfile.ZIP_STORED)
        with tmp.open('rb') as f:
            f.seek(-22,2);sig,disk,cd_disk,n1,n2,sz,off,comment=struct.unpack('<4s4H2IH',f.read(22))
            if sig!=b'PK\x05\x06' or disk or cd_disk or n1!=n2 or comment or off+sz!=tmp.stat().st_size-22 or n1==65535 or sz==0xffffffff or off==0xffffffff:raise ValueError('classic EOCD')
        with zipfile.ZipFile(tmp) as z:
            if len(z.infolist())!=n1 or set(z.namelist())!=set(old)|{n for n,_,_,_ in rows} or any(i.extract_version>=45 or i.file_size>=0xffffffff or i.header_offset>=0xffffffff for i in z.infolist()):raise ValueError('package membership or ZIP64')
            for n,v in old.items():
                i=z.getinfo(n)
                if (i.header_offset,i.CRC,i.file_size,i.compress_type)!=v:raise ValueError('shell member changed')
                with z.open(n) as f:digest(f)
            for n,_,s,h in rows:
                i=z.getinfo(n)
                with z.open(i) as f:
                    if i.file_size!=s or i.compress_type!=zipfile.ZIP_STORED or digest(f)!=h:raise ValueError('embedded payload pin')
        os.link(tmp,out)
    finally:zipfile.ZIP64_LIMIT=limit;tmp.unlink(missing_ok=True)
    with out.open('rb') as f:print('Unsigned',out.name,out.stat().st_size,digest(f))

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('base',type=P);a.add_argument('dlc',type=P);a.add_argument('index',type=P);a.add_argument('archives',type=P);a.add_argument('original',type=P);a.add_argument('--shell',type=P);a.add_argument('--shell-sha');a.add_argument('--out',type=P);v=a.parse_args()
    rows=plan(v.base,v.dlc,v.index,v.archives,v.original);print('Verified',len(rows),'payloads',sum(r[2] for r in rows),'bytes')
    if any((v.shell,v.shell_sha,v.out)):
        if not all((v.shell,v.shell_sha,v.out)):a.error('all packaging arguments required')
        package(v.shell,rows,v.out,v.shell_sha)
