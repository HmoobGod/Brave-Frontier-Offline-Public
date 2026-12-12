#!/usr/bin/env python3
"""Private CV92 assembly using CV91 lossless archives and unchanged V26.
No download, signing, publication, or owner-save access. Unsigned output only.
"""
import argparse, hashlib, importlib.util, json, os, pathlib, struct, tempfile, zipfile
P=pathlib.Path
INDEX=(7387099,'d0125b1b271d91567652430411f446381b7f05ea190d45ec4e5d23cb4243d502')
MANIFEST='336075ee6f95bb160caa45dbeb798fc912e5c489c5ee9669e8f377984f86d10d'
ORIGINAL=(58541414,'017ac0f4c72149925c1fc6bc3ec8440563fc6e4e49c740ad528904d35f4c26ae')
SOURCES={'BulkArchiveCatalog.java':'2d73ef160d51284261967091ed619cb17feea1cdd59dad930b61f3f6c93726bd','EmbeddedBulkSource.java':'32c8a695ab59dfe7a8185eb8c01d8e9581cb0ff00c98c81abfffffbb5f1239c4','OfflineResources.java':'9894f95f918f53599b25fd92e5d97a2e17c7ee9c4c80eb36aad02fee8cc34544'}

def sha(p):
    with P(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def pack_pins(index,manifest):
    index,manifest=P(index),P(manifest)
    if (index.stat().st_size,sha(index))!=INDEX or sha(manifest)!=MANIFEST:raise ValueError('CV91 index/manifest pin')
    m=json.loads(manifest.read_text()); b=index.read_bytes()
    if b[:8]!=b'BFCV72\0\2' or struct.unpack_from('>III',b,8)!=(4873,70780,112):raise ValueError('CV91 index header')
    pos=20; pins=[]
    for _ in range(112):
        n=struct.unpack_from('>H',b,pos)[0];pos+=2;name=b[pos:pos+n].decode('ascii');pos+=n
        size=struct.unpack_from('>Q',b,pos)[0];pos+=8;h=b[pos:pos+32].hex();pos+=32
        pins.append((name,size,h))
    if pins!=[(p['name'],p['size_bytes'],p['sha256']) for p in m['packs']]:raise ValueError('pack manifest/index mismatch')
    if sum(p[1] for p in pins)+INDEX[0]!=2557790630:raise ValueError('CV91 payload size')
    return pins

def shell_check(shell):
    with zipfile.ZipFile(shell) as z:
        for n,h in SOURCES.items():
            if hashlib.sha256(z.read('assets/source/'+n)).hexdigest()!=h:raise ValueError('wrong alias-aware shell source: '+n)
        if any(n.startswith('assets/offline-client/') for n in z.namelist()):raise ValueError('original already embedded')
        start=z.start_dir
    with P(shell).open('rb') as f:
        if start>=16:
            f.seek(start-16)
            if f.read(16)==b'APK Sig Block 42':raise ValueError('signed shell prohibited')

def load(path):
    s=importlib.util.spec_from_file_location(path.stem,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def package(shell,base,dlc,index,manifest,archives,original,out,shell_sha):
    shell,base,dlc,index,manifest,archives,original,out=map(P,(shell,base,dlc,index,manifest,archives,original,out))
    if out.exists():raise ValueError('output exists')
    pins=pack_pins(index,manifest);shell_check(shell)
    here=P(__file__).resolve().parent.parent
    old=load(here/'cv73/private_bulk_package.py');classic=load(here/'cv74/large_classic.py')
    plan=[('assets/offline-packs/base.zip',base,*old.BASE),('assets/offline-packs/dlc.zip',dlc,*old.DLC),('assets/offline-bulk/bulk-index.bin',index,*INDEX)]
    plan.extend(('assets/offline-bulk/'+n,archives/n,s,h) for n,s,h in pins)
    plan.append(('assets/offline-client/original-v26.apk',original,*ORIGINAL))
    old.plan=lambda *_:plan
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.cv92-',dir=out.parent) as t:
        tmp=P(t)/'unsigned.apk';limit=zipfile.ZIP64_LIMIT
        try:
            zipfile.ZIP64_LIMIT=0xfffffffe
            old.package(shell,base,dlc,index,archives,tmp,shell_sha)
        finally:zipfile.ZIP64_LIMIT=limit
        print('Classic EOCD:',classic.validate_classic(tmp))
        os.link(tmp,out)
    print('UNSIGNED PRIVATE CANDIDATE',out.stat().st_size,sha(out))

if __name__=='__main__':
    a=argparse.ArgumentParser()
    for n in ('shell','base','dlc','index','manifest','archives','original','out','shell_sha'):a.add_argument(n)
    package(*vars(a.parse_args()).values())
