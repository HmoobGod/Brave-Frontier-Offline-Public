#!/usr/bin/env python3
"""Minimal zipalign + APK Signature Scheme v2/v3 signer (RSA, SHA-256).

Used to assemble Brave Frontier Unbound release APKs on machines without the Android
build-tools. CI cross-checks its output with the official `zipalign -c -p 4` and
`apksigner verify` on a public, throwaway-key build before it is trusted for a release.

  python3 apk_sign.py align  IN.apk OUT.apk
  python3 apk_sign.py sign   IN_ALIGNED.apk OUT.apk --p12 KEY.p12 --pass-env VAR --min-sdk 26

No key material is generated or stored by this tool.
"""
import argparse
import hashlib
import os
import struct
import sys
import zlib

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.serialization import pkcs12

EOCD_SIG = 0x06054B50
CD_SIG = 0x02014B50
LFH_SIG = 0x04034B50
APK_SIG_BLOCK_MAGIC = b"APK Sig Block 42"
V2_BLOCK_ID = 0x7109871A
V3_BLOCK_ID = 0xF05368C0
STRIPPING_PROTECTION_ATTR_ID = 0xBEEFF00D
SIG_RSA_PKCS1_SHA256 = 0x0103
CHUNK = 1024 * 1024


# ---------------------------------------------------------------- zip parsing
def find_eocd(data):
    start = max(0, len(data) - 65557)
    i = data.rfind(struct.pack("<I", EOCD_SIG), start)
    if i < 0:
        raise ValueError("EOCD not found")
    (_, disk, cd_disk, n_disk, n_total, cd_size, cd_off, clen) = struct.unpack_from("<IHHHHIIH", data, i)
    if i + 22 + clen != len(data):
        raise ValueError("Unexpected trailing data after EOCD")
    if disk or cd_disk or n_disk != n_total:
        raise ValueError("Multi-disk zip not supported")
    return i, n_total, cd_size, cd_off


def read_entries(data):
    eocd, n, cd_size, cd_off = find_eocd(data)
    entries, p = [], cd_off
    for _ in range(n):
        f = struct.unpack_from("<IHHHHHHIIIHHHHHII", data, p)
        if f[0] != CD_SIG:
            raise ValueError("Bad central directory entry")
        (_, ver_made, ver_need, flags, method, mtime, mdate, crc, csize, usize,
         nlen, xlen, clen, disk, iattr, eattr, lho) = f
        name = data[p + 46:p + 46 + nlen]
        cextra = data[p + 46 + nlen:p + 46 + nlen + xlen]
        comment = data[p + 46 + nlen + xlen:p + 46 + nlen + xlen + clen]
        if csize == 0xFFFFFFFF or usize == 0xFFFFFFFF or lho == 0xFFFFFFFF:
            raise ValueError("ZIP64 not supported")
        lf = struct.unpack_from("<IHHHHHIIIHH", data, lho)
        if lf[0] != LFH_SIG:
            raise ValueError("Bad local header")
        l_nlen, l_xlen = lf[9], lf[10]
        dstart = lho + 30 + l_nlen + l_xlen
        if flags & 0x08:
            raise ValueError("Data descriptors not supported: " + name.decode())
        entries.append(dict(name=name, ver_made=ver_made, ver_need=ver_need, flags=flags, method=method,
                             mtime=mtime, mdate=mdate, crc=crc, csize=csize, usize=usize, cextra=cextra,
                             comment=comment, iattr=iattr, eattr=eattr,
                             raw=data[dstart:dstart + csize]))
        p += 46 + nlen + xlen + clen
    return entries


def write_aligned(entries, align=4):
    """Write entries (raw compressed bytes) so every STORED entry's data starts on `align`."""
    out = bytearray()
    cd = bytearray()
    for e in entries:
        off = len(out)
        extra = b""
        if e["method"] == 0:
            a = 4096 if e["name"].endswith(b".so") else align
            data_start = off + 30 + len(e["name"])
            pad = (-data_start) % a
            if pad:
                # Android zipalign-style padding extra field (ID 0xD935) needs >= 6 bytes
                if pad < 6:
                    pad += a * ((6 - pad + a - 1) // a)
                extra = struct.pack("<HHH", 0xD935, pad - 4, a) + b"\0" * (pad - 6)
        out += struct.pack("<IHHHHHIIIHH", LFH_SIG, e["ver_need"], e["flags"], e["method"], e["mtime"],
                           e["mdate"], e["crc"], e["csize"], e["usize"], len(e["name"]), len(extra))
        out += e["name"] + extra + e["raw"]
        cd += struct.pack("<IHHHHHHIIIHHHHHII", CD_SIG, e["ver_made"], e["ver_need"], e["flags"], e["method"],
                          e["mtime"], e["mdate"], e["crc"], e["csize"], e["usize"], len(e["name"]), 0,
                          len(e["comment"]), 0, e["iattr"], e["eattr"], off)
        cd += e["name"] + e["comment"]
    cd_off = len(out)
    out += cd
    out += struct.pack("<IHHHHIIH", EOCD_SIG, 0, 0, len(entries), len(entries), len(cd), cd_off, 0)
    return bytes(out)


def make_entry(name, payload, compress, mtime=0x0000, mdate=0x2821):
    """New entry from uncompressed bytes (DOS date 2001-01-01 for reproducibility)."""
    crc = zlib.crc32(payload) & 0xFFFFFFFF
    if compress:
        co = zlib.compressobj(9, zlib.DEFLATED, -15)
        raw = co.compress(payload) + co.flush()
        method = 8
    else:
        raw, method = payload, 0
    return dict(name=name.encode(), ver_made=0, ver_need=20 if compress else 10, flags=0x0800 if any(ord(c) > 127 for c in name) else 0,
                method=method, mtime=mtime, mdate=mdate, crc=crc, csize=len(raw), usize=len(payload),
                cextra=b"", comment=b"", iattr=0, eattr=0, raw=raw)


def check_aligned(data, align=4):
    eocd, n, cd_size, cd_off = find_eocd(data)
    p, bad = cd_off, []
    for _ in range(n):
        f = struct.unpack_from("<IHHHHHHIIIHHHHHII", data, p)
        method, nlen, xlen, clen, lho = f[4], f[10], f[11], f[12], f[16]
        name = data[p + 46:p + 46 + nlen]
        lf = struct.unpack_from("<IHHHHHIIIHH", data, lho)
        dstart = lho + 30 + lf[9] + lf[10]
        a = 4096 if name.endswith(b".so") else align
        if method == 0 and dstart % a:
            bad.append(name.decode())
        p += 46 + nlen + xlen + clen
    return bad


# ---------------------------------------------------------------- v2/v3 signing
def lp(b):
    return struct.pack("<I", len(b)) + b


def chunk_digest(sections):
    """APK v2 content digest over 1 MiB chunks of the given byte sections (SHA-256)."""
    digests = []
    for sec in sections:
        for i in range(0, len(sec), CHUNK):
            c = sec[i:i + CHUNK]
            digests.append(hashlib.sha256(b"\xa5" + struct.pack("<I", len(c)) + c).digest())
    top = hashlib.sha256(b"\x5a" + struct.pack("<I", len(digests)) + b"".join(digests)).digest()
    return top


def signer_block(key, cert_der, digest, v3, min_sdk, max_sdk, extra_attrs=b""):
    digests = lp(lp(struct.pack("<I", SIG_RSA_PKCS1_SHA256) + lp(digest)))
    certs = lp(lp(cert_der))
    if v3:
        signed_data = digests + certs + struct.pack("<II", min_sdk, max_sdk) + lp(extra_attrs)
    else:
        signed_data = digests + certs + lp(extra_attrs)
    sig = key.sign(signed_data, padding.PKCS1v15(), hashes.SHA256())
    signatures = lp(lp(struct.pack("<I", SIG_RSA_PKCS1_SHA256) + lp(sig)))
    pub = key.public_key().public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
    if v3:
        signer = lp(signed_data) + struct.pack("<II", min_sdk, max_sdk) + signatures + lp(pub)
    else:
        signer = lp(signed_data) + signatures + lp(pub)
    return lp(lp(signer))


def sign_apk(data, key, cert_der, min_sdk):
    if not isinstance(key, rsa.RSAPrivateKey):
        raise ValueError("Only RSA signing keys are supported")
    eocd_off, n, cd_size, cd_off = find_eocd(data)
    if data[cd_off - 16:cd_off] == APK_SIG_BLOCK_MAGIC:
        raise ValueError("Input already signed; sign the unsigned aligned APK")
    contents = data[:cd_off]
    cd = data[cd_off:cd_off + cd_size]
    eocd = data[eocd_off:]
    # Digest is computed with the EOCD's CD offset pointing at the (future) signing block start = cd_off
    eocd_for_digest = eocd[:16] + struct.pack("<I", cd_off) + eocd[20:]
    digest = chunk_digest([contents, cd, eocd_for_digest])

    strip_attr = lp(struct.pack("<I", STRIPPING_PROTECTION_ATTR_ID) + struct.pack("<I", 3))
    v2 = signer_block(key, cert_der, digest, False, 0, 0, strip_attr)
    v3 = signer_block(key, cert_der, digest, True, max(min_sdk, 28), 0x7FFFFFFF)

    pairs = b""
    for bid, val in ((V2_BLOCK_ID, v2), (V3_BLOCK_ID, v3)):
        pairs += struct.pack("<QI", len(val) + 4, bid) + val
    size = len(pairs) + 8 + 16
    block = struct.pack("<Q", size) + pairs + struct.pack("<Q", size) + APK_SIG_BLOCK_MAGIC
    new_cd_off = cd_off + len(block)
    new_eocd = eocd[:16] + struct.pack("<I", new_cd_off) + eocd[20:]
    return contents + block + cd + new_eocd


def load_p12(path, password):
    with open(path, "rb") as fh:
        key, cert, _ = pkcs12.load_key_and_certificates(fh.read(), password)
    if key is None or cert is None:
        raise ValueError("Keystore has no private key/certificate")
    return key, cert


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("align"); a.add_argument("inp"); a.add_argument("out")
    c = sub.add_parser("check"); c.add_argument("inp")
    s = sub.add_parser("sign"); s.add_argument("inp"); s.add_argument("out")
    s.add_argument("--p12", required=True); s.add_argument("--pass-env", required=True)
    s.add_argument("--min-sdk", type=int, default=26)
    args = ap.parse_args()
    if args.cmd == "align":
        with open(args.inp, "rb") as fh:
            data = fh.read()
        out = write_aligned(read_entries(data))
        assert not check_aligned(out)
        with open(args.out, "xb") as fh:
            fh.write(out)
    elif args.cmd == "check":
        with open(args.inp, "rb") as fh:
            bad = check_aligned(fh.read())
        if bad:
            print("Misaligned:", ", ".join(bad)); sys.exit(1)
        print("Alignment OK")
    else:
        pw = os.environ.get(args.pass_env)
        if pw is None:
            sys.exit("Missing keystore password env " + args.pass_env)
        key, cert = load_p12(args.p12, pw.encode())
        with open(args.inp, "rb") as fh:
            data = fh.read()
        bad = check_aligned(data)
        if bad:
            sys.exit("Input not aligned: " + ", ".join(bad[:5]))
        out = sign_apk(data, key, cert.public_bytes(serialization.Encoding.DER), args.min_sdk)
        with open(args.out, "xb") as fh:
            fh.write(out)
        print("Signed; cert SHA-256:", hashlib.sha256(cert.public_bytes(serialization.Encoding.DER)).hexdigest())


if __name__ == "__main__":
    main()
