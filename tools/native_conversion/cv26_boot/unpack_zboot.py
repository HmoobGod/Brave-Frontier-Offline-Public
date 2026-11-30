#!/usr/bin/env python3
"""Derive the exact raw ARM64 kernel from the pinned public Ubuntu zboot image.
No changes to kernel instructions or module signature checks.
"""
import argparse
import hashlib
import json
import pathlib
import struct
import subprocess

INPUT_SHA = 'd90fc73284ec528262411c81d4371a7c2543140a0561a166f6b80ff322cc25f3'
OUTPUT_SHA = '02d3f3935c6f91d19e6175d2f5105bb3afd95aadc6e6fb920baeb2a89555e9f6'

def main():
    p = argparse.ArgumentParser()
    p.add_argument('image', type=pathlib.Path)
    p.add_argument('output', type=pathlib.Path)
    a = p.parse_args()
    if a.output.exists():
        raise ValueError('output must be fresh')
    b = a.image.read_bytes()
    if hashlib.sha256(b).hexdigest() != INPUT_SHA:
        raise ValueError('unexpected source image SHA256')
    if not (b[:2] == b'MZ' and b[4:8] == b'zimg' and
            b[24:56].rstrip(b'\0') == b'zstd' and
            b[56:60] == bytes.fromhex('cd238281')):
        raise ValueError('unexpected EFI zboot header')
    off, size = struct.unpack_from('<II', b, 8)
    if not (64 <= off < len(b) and 0 < size <= len(b)-off and
            b[off:off+4] == bytes.fromhex('28b52ffd')):
        raise ValueError('invalid compressed payload')
    raw = subprocess.run(['zstd','-d','-q','--memory=256MB','-c'],
                         input=b[off:off+size], capture_output=True, check=True).stdout
    if not (len(raw) == 72351744 and raw[56:60] == b'ARM\x64' and
            hashlib.sha256(raw).hexdigest() == OUTPUT_SHA):
        raise ValueError('raw kernel mismatch')
    with a.output.open('xb') as f:
        f.write(raw)
    print(json.dumps({'input_sha256':INPUT_SHA,'payload_offset':off,'payload_size':size,
                      'output_bytes':len(raw),'output_sha256':OUTPUT_SHA,
                      'arm64_header':raw[56:60].hex()}, indent=2))

if __name__ == '__main__':
    main()
