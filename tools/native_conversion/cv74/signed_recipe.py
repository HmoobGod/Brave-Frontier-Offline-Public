#!/usr/bin/env python3
"""Recover an exact signed stored-payload APK without duplicating pinned archive bytes.
The skeleton contains every non-payload byte, including the original APK signature.
Private-only use. Rebuilding never signs or changes original files.
"""
import hashlib,json,os,pathlib,struct,sys,tempfile,zipfile
CHUNK=1024*1024

def copy_exact(src,dst,n,h=None):
    while n:
        b=src.read(min(n,CHUNK))
        if not b:raise ValueError('truncated source')
        dst.write(b)
        if h is not None:h.update(b)
        n-=len(b)

def sha(p):
    h=hashlib.sha256()
    with pathlib.Path(p).open('rb') as f:
        for b in iter(lambda:f.read(CHUNK),b''):h.update(b)
    return h.hexdigest()

def payload_key(name):
    if name=='assets/offline-packs/base.zip':return 'base'
    if name=='assets/offline-packs/dlc.zip':return 'dlc'
    if name=='assets/offline-bulk/bulk-index.bin':return 'index'
    if name.startswith('assets/offline-bulk/'):
        leaf=name.split('/')[-1]
        import re
        if name=='assets/offline-bulk/'+leaf and re.fullmatch(r'BF1_[A-Za-z0-9_.-]+_part[0-9]{3}\.zip',leaf):return leaf
    raise ValueError('unexpected payload name')

def make(apk,verification,out):
    apk,out=map(pathlib.Path,(apk,out));v=json.loads(pathlib.Path(verification).read_text());
    if apk.stat().st_size!=v['bytes'] or sha(apk)!=v['sha256']:raise ValueError('wrong APK')
    out.mkdir(parents=True,exist_ok=False); rows=[]
    with zipfile.ZipFile(apk) as z, apk.open('rb') as f:
        for p in v['payload_metadata']:
            key=payload_key(p['name']);i=z.getinfo(p['name']);f.seek(i.header_offset); hdr=f.read(30)
            if len(hdr)!=30 or hdr[:4]!=b'PK\x03\x04' or i.compress_type!=0 or i.file_size!=p['size'] or i.compress_size!=i.file_size:raise ValueError('payload not stored')
            n,e=struct.unpack_from('<HH',hdr,26);start=i.header_offset+30+n+e
            rows.append({'key':key,'offset':start,'size':i.file_size,'sha256':p['sha256']})
    rows.sort(key=lambda x:x['offset']);pos=0
    if len({r['key'] for r in rows})!=len(rows):raise ValueError('duplicate payload')
    skeleton=out/'skeleton.bin'
    with apk.open('rb') as f,skeleton.open('xb') as g:
        for r in rows:
            if r['offset']<pos or r['offset']+r['size']>v['bytes']:raise ValueError('payload overlap')
            copy_exact(f,g,r['offset']-pos);f.seek(r['size'],1);pos=r['offset']+r['size']
        copy_exact(f,g,v['bytes']-pos)
    layout={'format':1,'apk_size':v['bytes'],'apk_sha256':v['sha256'],'skeleton_size':skeleton.stat().st_size,'skeleton_sha256':sha(skeleton),'payloads':rows}
    (out/'layout.json').write_text(json.dumps(layout,indent=2)+'\n');return layout

def restore(recipe,base,dlc,index,archives,out):
    recipe,archives,out=map(pathlib.Path,(recipe,archives,out));layout=json.loads((recipe/'layout.json').read_text());sk=recipe/'skeleton.bin';rows=layout['payloads'];
    if layout['format']!=1 or sk.stat().st_size!=layout['skeleton_size'] or sha(sk)!=layout['skeleton_sha256'] or out.exists():raise ValueError('recipe or output invalid')
    inputs={'base':pathlib.Path(base),'dlc':pathlib.Path(dlc),'index':pathlib.Path(index)};seen=set();pos=0
    fd,tmp=tempfile.mkstemp(dir=out.parent,prefix='.restore-');os.close(fd);tmp=pathlib.Path(tmp)
    try:
        with sk.open('rb') as f,tmp.open('wb') as g:
            for r in rows:
                k=r['key'];start=r['offset'];size=r['size'];h=r['sha256']
                if k in seen or start<pos or size<=0 or start+size>layout['apk_size']:raise ValueError('recipe range')
                seen.add(k);p=inputs.get(k)
                if p is None:
                    if payload_key('assets/offline-bulk/'+k)!=k:raise ValueError('archive key')
                    p=archives/k
                if p.stat().st_size!=size:raise ValueError('payload length')
                copy_exact(f,g,start-pos);digest=hashlib.sha256()
                with p.open('rb') as src:copy_exact(src,g,size,digest)
                if digest.hexdigest()!=h:raise ValueError('payload SHA mismatch')
                pos=start+size
            copy_exact(f,g,layout['apk_size']-pos)
            if f.read(1):raise ValueError('extra skeleton bytes')
            g.flush();os.fsync(g.fileno())
        if tmp.stat().st_size!=layout['apk_size'] or sha(tmp)!=layout['apk_sha256']:raise ValueError('final APK mismatch')
        os.link(tmp,out)
    finally:tmp.unlink(missing_ok=True)
    return layout['apk_sha256']
if __name__=='__main__':
    if sys.argv[1]=='make' and len(sys.argv)==5:
        x=make(*sys.argv[2:]);print('recipe',x['skeleton_size'],x['skeleton_sha256'],len(x['payloads']))
    elif sys.argv[1]=='restore' and len(sys.argv)==8:print('restored SHA256',restore(*sys.argv[2:]))
    else:raise SystemExit('make APK VERIFICATION RECIPE_DIR | restore RECIPE_DIR BASE DLC INDEX ARCHIVES OUTPUT')
