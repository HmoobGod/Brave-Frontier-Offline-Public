#!/usr/bin/env python3
"""Pack only generated synthetic fixture bytes. No private APK or asset inputs."""
import hashlib, pathlib, re, shutil, struct, sys, zipfile, json

def sha(b): return hashlib.sha256(b).hexdigest()

def child(shell, dex, out):
    shutil.copyfile(shell,out)
    with zipfile.ZipFile(out,'a',allowZip64=False) as z:
        z.write(dex,'classes.dex',compress_type=zipfile.ZIP_STORED)
        z.writestr('assets/cv85-child-marker.txt',b'CV85 synthetic resource')
        # Deliberately not an ELF; extraction only, never loaded.
        z.writestr('lib/arm64-v8a/libfixture.so',b'CV85 synthetic extraction fixture')
        # Stored filler approximates size of original nested client without copying it.
        z.writestr('assets/fixture-padding.bin',bytes(58_000_000),compress_type=zipfile.ZIP_STORED)

def pin(source, dest, nested, cert):
    dest.mkdir(parents=True,exist_ok=True)
    p=nested.read_bytes(); h=sha(p)
    with zipfile.ZipFile(nested) as z: lib=z.read('lib/arm64-v8a/libfixture.so')
    assert re.fullmatch('[0-9a-f]{64}',cert)
    for name in ('EmbeddedOriginal.java','SessionHistory.java','AccountBinding.java','OfflineIdentity.java','PrivatePath.java'):
        shutil.copyfile(source/name,dest/name)
    original=(source/'OriginalProfile.java').read_text()
    assert len(re.findall(r'static final OriginalProfile V26=new OriginalProfile\(.*?\);',original,re.S))==1
    changed=re.sub(r'static final OriginalProfile V26=new OriginalProfile\(.*?\);',f'static final OriginalProfile V26=new OriginalProfile("CV85 synthetic fixture","{h}",{len(p)}L,new String[]{{"libfixture.so"}},new long[]{{{len(lib)}L}},new String[]{{"{sha(lib)}"}});',original,flags=re.S)
    (dest/'OriginalProfile.java').write_text(changed)
    private=(source/'PrivateInputs.java').read_text()
    for a,b in [('d1cb1c24bb5bcff5abfad348cf159a8ef1bdc6ee069ff5f7d9c82f9d2a0f4383',cert),('"sg.gumi.bravefrontier"','"org.bravefrontier.cv85fixture"'),('11014182L','1L')]:
        assert private.count(a)==1;private=private.replace(a,b)
    (dest/'PrivateInputs.java').write_text(private)
    print('Synthetic fixture pins only:',len(p),h,'certificate',cert)

def outer(shell,dex,nested,out):
    shutil.copyfile(shell,out)
    # Python's ZIP64 guard is signed-31-bit, but Android classic ZIP supports
    # unsigned 32-bit sizes/offsets. Set local limit only; never emit ZIP64.
    zipfile.ZIP64_LIMIT=0xffffffff
    with zipfile.ZipFile(out,'a',allowZip64=False) as z:
        z.write(dex,'classes.dex',compress_type=zipfile.ZIP_STORED)
        with z.open('assets/synthetic-padding.bin','w',force_zip64=False) as entry:
            block=bytes(4*1024*1024); remaining=2_911_000_000
            while remaining:
                n=min(remaining,len(block));entry.write(block[:n]);remaining-=n
        z.write(nested,'assets/offline-client/original-v26.apk',compress_type=zipfile.ZIP_STORED)
    with zipfile.ZipFile(out) as z,open(out,'rb') as f:
        i=z.getinfo('assets/offline-client/original-v26.apk');f.seek(i.header_offset);header=f.read(30);nl,el=struct.unpack_from('<HH',header,26);offset=i.header_offset+30+nl+el
        assert offset>2**31 and out.stat().st_size<2**32 and not i.extra and i.compress_type==0
        print(json.dumps({'synthetic_outer_bytes':out.stat().st_size,'nested_offset':offset,'nested_bytes':i.file_size}))

mode=sys.argv[1]
if mode=='child':child(*map(pathlib.Path,sys.argv[2:]))
elif mode=='pin':pin(*map(pathlib.Path,sys.argv[2:5]),sys.argv[5])
elif mode=='outer':outer(*map(pathlib.Path,sys.argv[2:]))
else:raise SystemExit('unknown mode')
