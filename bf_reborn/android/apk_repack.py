#!/usr/bin/env python3
"""Repack a previous Brave Frontier Unbound APK into a new unsigned release.

Keeps the base APK's compiled manifest, resources and classes.dex (the Android shell is
unchanged between M6.1 and M7), replaces the public web game files under
assets/reborn/, merges optional private art from a directory outside git, and patches
the binary AndroidManifest versionCode/versionName in place.

  python3 apk_repack.py BASE.apk OUT_unsigned.apk --web-dir bf_reborn/web \
      [--extra-art-dir DIR] --old-version-name 1.5.1-m6 --version-code 12 --version-name 1.6.0-m7

Old signatures (META-INF/*) are dropped; sign the output with apk_sign.py.
"""
import argparse
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import apk_sign  # noqa: E402

WEB_FILES = ["index.html", "style.css", "catalog.js", "engine.js", "store.js", "app.js"]
ATTR_VERSION_CODE = 0x0101021B
ATTR_VERSION_NAME = 0x0101021C
STORE_EXT = (".png", ".jpg", ".jpeg", ".mp3", ".ogg", ".webp", ".arsc")


def read_string_pool(axml, off):
    typ, hsize, size = struct.unpack_from("<HHI", axml, off)
    assert typ == 0x0001, "expected string pool"
    count, style_count, flags, str_start, style_start = struct.unpack_from("<IIIII", axml, off + 8)
    utf8 = bool(flags & 0x100)
    offsets = struct.unpack_from("<%dI" % count, axml, off + hsize)
    strings = []
    for o in offsets:
        p = off + str_start + o
        if utf8:
            n = axml[p]; p += 2 if n & 0x80 else 1  # utf16 length
            n = axml[p]
            if n & 0x80:
                n = ((n & 0x7F) << 8) | axml[p + 1]; p += 2
            else:
                p += 1
            strings.append((p, n, axml[p:p + n].decode("utf-8"), True))
        else:
            n = struct.unpack_from("<H", axml, p)[0]; p += 2
            if n & 0x8000:
                n = ((n & 0x7FFF) << 16) | struct.unpack_from("<H", axml, p)[0]; p += 2
            strings.append((p, n, axml[p:p + n * 2].decode("utf-16-le"), False))
    return strings, off + size


def patch_manifest(axml, old_name, new_code, new_name):
    axml = bytearray(axml)
    assert struct.unpack_from("<HH", axml, 0)[0] == 0x0003, "not a binary XML"
    strings, p = read_string_pool(axml, 8)
    resmap = []
    code_done = name_done = False
    while p < len(axml):
        typ, hsize, size = struct.unpack_from("<HHI", axml, p)
        if typ == 0x0180:
            resmap = list(struct.unpack_from("<%dI" % ((size - 8) // 4), axml, p + 8))
        elif typ == 0x0102:  # start element
            name_idx = struct.unpack_from("<I", axml, p + 20)[0]
            attr_start, attr_size, attr_count = struct.unpack_from("<HHH", axml, p + 24)
            if strings[name_idx][2] == "manifest":
                for i in range(attr_count):
                    a = p + 16 + attr_start + i * attr_size
                    an = struct.unpack_from("<I", axml, a + 4)[0]
                    rid = resmap[an] if an < len(resmap) else None
                    dtype = axml[a + 15]
                    if rid == ATTR_VERSION_CODE:
                        assert dtype in (0x10, 0x11), "versionCode is not an int"
                        struct.pack_into("<I", axml, a + 16, new_code)
                        code_done = True
                    elif rid == ATTR_VERSION_NAME:
                        sidx = struct.unpack_from("<I", axml, a + 8)[0]
                        sp, n, s, utf8 = strings[sidx]
                        assert s == old_name, "unexpected versionName %r" % s
                        enc = new_name.encode("utf-8" if utf8 else "utf-16-le")
                        assert len(new_name) == len(old_name) and len(enc) == (n if utf8 else n * 2), \
                            "versionName must keep the same length for an in-place patch"
                        axml[sp:sp + len(enc)] = enc
                        name_done = True
        p += size
    assert code_done and name_done, "versionCode/versionName attributes not found"
    return bytes(axml)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("base"); ap.add_argument("out")
    ap.add_argument("--web-dir", required=True)
    ap.add_argument("--extra-art-dir")
    ap.add_argument("--old-version-name", required=True)
    ap.add_argument("--version-code", type=int, required=True)
    ap.add_argument("--version-name", required=True)
    args = ap.parse_args()

    with open(args.base, "rb") as fh:
        entries = apk_sign.read_entries(fh.read())
    by_name = {e["name"].decode(): e for e in entries}
    kept, replaced, added = [], 0, 0
    web = {"assets/reborn/" + f: os.path.join(args.web_dir, f) for f in WEB_FILES}
    extra = {}
    if args.extra_art_dir:
        root = os.path.join(args.extra_art_dir, "content")
        assert os.path.isdir(root), "extra art dir must contain content/"
        for dp, _, fns in os.walk(root):
            for fn in sorted(fns):
                full = os.path.join(dp, fn)
                extra["assets/reborn/content/" + os.path.relpath(full, root).replace(os.sep, "/")] = full

    for e in entries:
        n = e["name"].decode()
        if n.startswith("META-INF/"):
            continue  # old v1 signature material, if any
        if n == "AndroidManifest.xml":
            import zlib
            raw = e["raw"] if e["method"] == 0 else zlib.decompress(e["raw"], -15)
            patched = patch_manifest(raw, args.old_version_name, args.version_code, args.version_name)
            kept.append(apk_sign.make_entry(n, patched, compress=e["method"] == 8))
        elif n in web:
            with open(web[n], "rb") as fh:
                kept.append(apk_sign.make_entry(n, fh.read(), compress=True))
            replaced += 1
        elif n in extra:
            with open(extra.pop(n), "rb") as fh:
                kept.append(apk_sign.make_entry(n, fh.read(), compress=False))
            replaced += 1
        else:
            kept.append(e)
    missing_web = [n for n in web if n not in by_name]
    assert not missing_web, "base APK lacks web files: %s" % missing_web
    for n, full in sorted(extra.items()):
        with open(full, "rb") as fh:
            payload = fh.read()
        kept.append(apk_sign.make_entry(n, payload, compress=not n.lower().endswith(STORE_EXT)))
        added += 1
    data = apk_sign.write_aligned(kept)
    assert not apk_sign.check_aligned(data)
    with open(args.out, "xb") as fh:
        fh.write(data)
    print("Repacked: %d entries, %d replaced, %d new private art files, manifest v%d (%s)"
          % (len(kept), replaced, added, args.version_code, args.version_name))


if __name__ == "__main__":
    main()
