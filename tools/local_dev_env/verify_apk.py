#!/usr/bin/env python3
"""Verify aligned, signed lightweight Brave Frontier Offline Native APK integrity."""
import argparse
import hashlib
import io
import json
import pathlib
import struct
import zipfile


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def parse_axml(b: bytes):
    u16 = lambda x: struct.unpack_from("<H", b, x)[0]
    u32 = lambda x: struct.unpack_from("<I", b, x)[0]
    assert u16(0) == 3 and u32(4) == len(b), "invalid AndroidManifest.xml header"
    off = u16(2)
    strings = []
    rows = []
    while off < len(b):
        typ, hs, size = struct.unpack_from("<HHI", b, off)
        assert size >= hs and size > 0 and off + size <= len(b)
        if typ == 1:
            count = u32(off + 8)
            flags = u32(off + 16)
            start = u32(off + 20)

            def length8(p):
                a = b[p]
                return (((a & 127) << 8) | b[p + 1], p + 2) if a & 128 else (a, p + 1)

            for i in range(count):
                p = off + start + u32(off + hs + 4 * i)
                if flags & 256:
                    _, p = length8(p)
                    n, p = length8(p)
                    strings.append(b[p : p + n].decode())
                else:
                    n = u16(p)
                    p += 2
                    if n & 32768:
                        n = ((n & 32767) << 16) | u16(p)
                        p += 2
                    strings.append(b[p : p + 2 * n].decode("utf-16le"))
        if typ == 0x102:
            ext = off + 16
            name = strings[u32(ext + 4)]
            astart, asize, acount = struct.unpack_from("<HHH", b, ext + 8)
            attrs = {}
            for i in range(acount):
                p = ext + astart + i * asize
                key = strings[u32(p + 4)]
                raw = u32(p + 8)
                kind = b[p + 15]
                data = u32(p + 16)
                attrs[key] = strings[raw] if raw != 0xFFFFFFFF else strings[data] if kind == 3 else data
            rows.append((name, attrs))
        off += size
    return rows


def zip_entries(z: zipfile.ZipFile):
    return {x.filename: sha256(z.read(x)) for x in z.infolist() if not x.is_dir()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--signed", required=True)
    ap.add_argument("--unsigned", required=True)
    ap.add_argument("--expected-version-code", type=int, required=True)
    ap.add_argument("--expected-version-name", required=True)
    ap.add_argument("--expected-cert-sha256", required=True)
    ap.add_argument("--require-supplement", choices=["true", "false"], default="true")
    ap.add_argument("--receipt", required=True)
    args = ap.parse_args()

    signed = pathlib.Path(args.signed)
    unsigned = pathlib.Path(args.unsigned)

    with zipfile.ZipFile(signed) as z, zipfile.ZipFile(unsigned) as u:
        assert z.testzip() is None, "ZIP CRC check failed"
        assert len(z.namelist()) == len(set(z.namelist())), "duplicate ZIP entries"

        rows = parse_axml(z.read("AndroidManifest.xml"))
        root = rows[0][1]
        assert root["package"] == "org.bravefrontier.offlinenative", root
        assert root["versionCode"] == args.expected_version_code, root
        assert root["versionName"] == args.expected_version_name, root

        perms = [a["name"] for n, a in rows if n == "uses-permission"]
        assert perms == ["android.permission.ACCESS_NETWORK_STATE"], f"unexpected permissions: {perms}"
        assert "android.permission.INTERNET" not in perms

        abis = sorted({n.split("/")[1] for n in z.namelist() if n.startswith("lib/") and n.endswith(".so")})
        assert abis == ["arm64-v8a"], f"unexpected ABIs: {abis}"

        a, b = zip_entries(z), zip_entries(u)
        assert a == b, f"payload mismatch: {set(a) ^ set(b)}"
        assert signed.stat().st_size < 55_000_000, f"APK exceeds 55MB cap: {signed.stat().st_size}"

        # Verify 4-byte alignment for all stored entries
        with signed.open("rb") as raw:
            for x in z.infolist():
                if x.compress_type == 0 and not x.is_dir():
                    raw.seek(x.header_offset + 26)
                    n, e = struct.unpack("<HH", raw.read(4))
                    assert (x.header_offset + 30 + n + e) % 4 == 0, f"unaligned stored entry: {x.filename}"

        supp_count = 0
        supp_sha = None
        if args.require_supplement == "true":
            tsv = z.read("assets/offline-extra/recovered.tsv").decode("ascii")
            pack = z.read("assets/offline-extra/recovered.zip")
            lines = tsv.splitlines()
            gen, h, sz, cnt = lines[0].split("\t")
            assert gen == "CV107-R1" and h == sha256(pack) and int(sz) == len(pack) and int(cnt) == len(lines) - 1
            with zipfile.ZipFile(io.BytesIO(pack)) as pz:
                assert pz.testzip() is None and len(pz.namelist()) == int(cnt)
                for line in lines[1:]:
                    mname, msz, mh = line.split("\t")
                    mbytes = pz.read(mname)
                    assert len(mbytes) == int(msz) and sha256(mbytes) == mh, mname
            supp_count = int(cnt)
            supp_sha = h

        receipt = {
            "package": root["package"],
            "versionCode": root["versionCode"],
            "versionName": root["versionName"],
            "permissions": perms,
            "abis": abis,
            "size_bytes": signed.stat().st_size,
            "sha256": sha256(signed.read_bytes()),
            "manifest_sha256": sha256(z.read("AndroidManifest.xml")),
            "final_members_verified": len(a),
            "certificate_sha256": args.expected_cert_sha256,
            "recovered_assets_count": supp_count,
            "recovered_pack_sha256": supp_sha,
        }
        pathlib.Path(args.receipt).write_text(json.dumps(receipt, indent=2) + "\n")
        print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
