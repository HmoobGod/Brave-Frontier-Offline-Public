#!/usr/bin/env python3
"""CV130: unit stacking on All Units, and a launcher icon. The repository carries only a plain placeholder picture; the owner's
own art replaces res/mipmap-xxxhdpi-v4/ic_art.png during private signing."""
import pathlib
import shutil
import struct
import subprocess
import sys
import zlib
here = pathlib.Path(__file__).resolve().parent
out = pathlib.Path(sys.argv[1]).resolve()
subprocess.run([sys.executable, str(here.parent / "cv129/prepare.py"), str(out), sys.argv[2]], check=True)

def edit(name, old, new):
    p = out / name
    s = p.read_text()
    assert s.count(old) == 1, (name, old, s.count(old))
    p.write_text(s.replace(old, new))

def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

# Placeholder: a gold diamond on dark blue, 432x432.
rows = b"".join(b"\0" + b"".join(bytes((214, 176, 86)) if abs(x - 216) + abs(y - 216) < 110 else bytes((14, 18, 64))
                                 for x in range(432)) for y in range(432))
png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 432, 432, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b""))
(out / "res/mipmap-xxxhdpi").mkdir(parents=True)
(out / "res/mipmap-anydpi-v26").mkdir(parents=True)
(out / "res/mipmap-xxxhdpi/ic_art.png").write_bytes(png)
(out / "res/mipmap-anydpi-v26/ic_launcher.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
    '    <background android:drawable="@mipmap/ic_art"/>\n'
    '    <foreground android:drawable="@android:color/transparent"/>\n'
    '</adaptive-icon>\n')

shutil.copyfile(here / "cv130_stack.inc", out / "cv130_stack.inc")
edit("cv112_native.inc", '#include "cv127_auto.inc"', '#include "cv127_auto.inc"\n#include "cv130_stack.inc"')
edit("route.c", "||!cv127_bind())return 13;", "||!cv127_bind()||!cv130_bind())return 13;")
edit("build.sh", '"$here/cv127_auto.inc"', '"$here/cv127_auto.inc" "$here/cv130_stack.inc"')

edit("AndroidManifest.xml", 'android:label="Brave Frontier Offline"',
     'android:label="Brave Frontier Offline" android:icon="@mipmap/ic_launcher"')
edit("build.sh", '"$bt/aapt2" link -I "$jar" --manifest "$here/AndroidManifest.xml" -o "$out/unsigned.apk"',
     '"$bt/aapt2" compile --dir "$here/res" -o "$out/res.zip"\n'
     '"$bt/aapt2" link -I "$jar" --manifest "$here/AndroidManifest.xml" -o "$out/unsigned.apk" "$out/res.zip"\n'
     'unzip -l "$out/unsigned.apk" | grep -F res/mipmap-xxxhdpi-v4/ic_art.png')

for name in ("AndroidManifest.xml", "MainActivity.java", "WorkerEntry.java", "build.sh"):
    p = out / name
    s = p.read_text()
    assert "CV129" in s, name
    p.write_text(s.replace("CV129", "CV130").replace("129001", "130001"))
print("CV130 client generated")
