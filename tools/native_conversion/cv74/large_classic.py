#!/usr/bin/env python3
"""Experimental private monolithic APK packager; no Android install claim.
Classic ZIP uses unsigned 32-bit offsets; Python defaults to a conservative signed limit.
Only widen the writer's threshold locally, never emit ZIP64 records.
"""
import importlib.util, pathlib, struct, sys, zipfile

def validate_classic(path):
    path=pathlib.Path(path)
    with path.open('rb') as f:
        f.seek(-22,2); e=f.read(22)
        sig,disk,cd_disk,n1,n2,sz,off,comment=struct.unpack('<4s4H2IH',e)
        if sig!=b'PK\x05\x06' or disk or cd_disk or n1!=n2 or comment or off+sz!=path.stat().st_size-22 or n1==65535 or sz==0xffffffff or off==0xffffffff: raise ValueError('not a classic single-disk APK')
    with zipfile.ZipFile(path) as z:
        if len(z.infolist())!=n1 or any(i.extract_version>=45 or i.file_size>=0xffffffff or i.header_offset>=0xffffffff for i in z.infolist()):raise ValueError('ZIP64 or unsupported member')
    return off,sz,n1

def package(parent_script,*args):
    spec=importlib.util.spec_from_file_location('cv73_package',parent_script); p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
    old=zipfile.ZIP64_LIMIT
    try:
        zipfile.ZIP64_LIMIT=0xfffffffe
        p.package(*args)
    finally:zipfile.ZIP64_LIMIT=old
    print('Classic EOCD offset, central-directory size, member count:',validate_classic(args[-2]))
if __name__=='__main__':
    if len(sys.argv)!=9:raise SystemExit('large_classic.py CV73_PACKAGER SHELL BASE DLC INDEX ARCHIVES OUTPUT SHELL_SHA')
    package(*sys.argv[1:])
