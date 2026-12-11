#!/usr/bin/env python3
"""Build a synthetic >2GiB APK from a minimal unsigned shell. No private inputs."""
import pathlib,shutil,sys,zipfile
from large_classic import validate_classic

def append(shell,out,dex):
    shell,out,dex=map(pathlib.Path,(shell,out,dex))
    if out.exists():raise ValueError('refusing overwrite')
    shutil.copyfile(shell,out)
    old=zipfile.ZIP64_LIMIT
    try:
        zipfile.ZIP64_LIMIT=0xfffffffe
        with zipfile.ZipFile(out,'a',allowZip64=False,compression=zipfile.ZIP_STORED) as z:
            z.write(dex,'classes.dex')
            z.writestr('assets/probe/early.bin',b'CV74-EARLY')
            zero=bytes(1024*1024)
            # Total ~2.91 GB, same large-offset class as private CV74. All zero bytes are generated.
            for i in range(14):
                with z.open('assets/probe/padding%02d.bin'%i,'w') as f:
                    for _ in range(198):f.write(zero)
            z.writestr('assets/probe/late.bin',b'CV74-LATE')
        with zipfile.ZipFile(out) as z:
            assert z.getinfo('assets/probe/late.bin').header_offset>2**31
        print(out.stat().st_size,validate_classic(out))
    finally:zipfile.ZIP64_LIMIT=old
if __name__=='__main__':append(*sys.argv[1:])
