#!/usr/bin/env python3
"""Extend the already verified CV74 synthetic large APK method with a nested ZIP."""
import io,sys,zipfile,hashlib,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'cv74'))
from synthetic_large import append
from large_classic import validate_classic
shell,out,dex=sys.argv[1:];append(shell,out,dex)
b=io.BytesIO()
with zipfile.ZipFile(b,'w') as z:
 z.writestr('content/test/stored.bin',b'CV76-STORED',compress_type=zipfile.ZIP_STORED)
 z.writestr('content/test/deflated.bin',b'G'*200000,compress_type=zipfile.ZIP_DEFLATED)
data=b.getvalue();old=zipfile.ZIP64_LIMIT
try:
 zipfile.ZIP64_LIMIT=0xfffffffe
 with zipfile.ZipFile(out,'a',allowZip64=False,compression=zipfile.ZIP_STORED) as z:
  z.writestr('assets/probe/late.zip',data);z.writestr('assets/probe/pin.txt',hashlib.sha256(data).hexdigest())
 with zipfile.ZipFile(out) as z:assert z.getinfo('assets/probe/late.zip').header_offset>2**31
 print('Nested synthetic archive:',validate_classic(out))
finally:zipfile.ZIP64_LIMIT=old
