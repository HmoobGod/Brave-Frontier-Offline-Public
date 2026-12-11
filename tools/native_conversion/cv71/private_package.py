#!/usr/bin/env python3
"""Private-only packager. The input shell must be the unsigned aligned CI APK.
This script never signs, uploads, or modifies original APKs; use an approved local signer.
"""
import hashlib,pathlib,zipfile,sys,shutil,os,tempfile
PACKS={'assets/offline-packs/base.zip':(99781680,'c79ddecc011032ae488fe1ba55946692bde8256dfd31a5d12e066f125589a06a'),'assets/offline-packs/dlc.zip':(36802373,'d46f2b8ad1d495b539806e0aaf040c4d4247f03e0c8a032cdb2561b97037adc0')}
def digest(stream):
    h=hashlib.sha256()
    while chunk:=stream.read(1024*1024):h.update(chunk)
    return h.hexdigest()
def pin(path,size,h):
    if path.stat().st_size!=size:raise ValueError('length mismatch: '+path.name)
    with path.open('rb') as f:
        if digest(f)!=h:raise ValueError('SHA mismatch: '+path.name)
def entries(path):
    with zipfile.ZipFile(path) as z:
        names=z.namelist()
        if len(names)!=len(set(names)) or z.testzip() is not None:raise ValueError('invalid APK ZIP')
        return {n:(z.getinfo(n).file_size,z.getinfo(n).header_offset,z.getinfo(n).compress_type,digest(z.open(n))) for n in names}
def package(shell,base,dlc,out,shell_sha):
    shell,base,dlc,out=map(pathlib.Path,(shell,base,dlc,out))
    if out.exists() or out.resolve() in {shell.resolve(),base.resolve(),dlc.resolve()}:raise ValueError('output already exists or overlaps input')
    with shell.open('rb') as f:
        if digest(f)!=shell_sha:raise ValueError('wrong CI shell SHA')
    for path,(size,h) in zip((base,dlc),PACKS.values()):pin(path,size,h)
    before=entries(shell)
    if 'AndroidManifest.xml' not in before or 'classes.dex' not in before or any(n.startswith('assets/offline-packs/') or n.startswith('META-INF/') for n in before):raise ValueError('not expected unsigned shell')
    out.parent.mkdir(parents=True,exist_ok=True)
    fd,name=tempfile.mkstemp(prefix='.cv71-',suffix='.apk',dir=out.parent);os.close(fd);temp=pathlib.Path(name)
    try:
        shutil.copyfile(shell,temp)
        with zipfile.ZipFile(temp,'a',allowZip64=False) as z:
            for key,path in zip(PACKS,(base,dlc)):z.write(path,key,compress_type=zipfile.ZIP_STORED)
        after=entries(temp)
        if set(after)!=set(before)|set(PACKS) or any(after[n]!=v for n,v in before.items()):raise ValueError('shell member changed')
        for n,(size,h) in PACKS.items():
            if after[n][0]!=size or after[n][2]!=zipfile.ZIP_STORED or after[n][3]!=h:raise ValueError('packaged data mismatch')
        os.link(temp,out) # no overwrite
    finally:temp.unlink(missing_ok=True)
    with out.open('rb') as f:print(out.name,out.stat().st_size,digest(f))
if __name__=='__main__':
    if len(sys.argv)!=6:raise SystemExit('private_package.py SHELL BASE DLC OUTPUT EXACT_SHELL_SHA256')
    package(*sys.argv[1:])
