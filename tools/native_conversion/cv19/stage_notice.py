#!/usr/bin/env python3
"""Stage only the pinned legacy NoticeInfo fixture in a disposable copy."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.parse import quote

PIN = '39d434f2a85d3117e88e39bba422116707fc2ec3'
HTML = ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'">'
        '<title>Brave Frontier Offline</title></head><body><h2>Brave Frontier Offline</h2>'
        '<p>No offline news right now.</p></body></html><!--')
URL = 'data:text/html;charset=utf-8,' + quote(HTML, safe='')

def stage(source: Path, destination: Path) -> str:
    raw = source.read_bytes()
    git = hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
    if git != PIN:
        raise ValueError('unexpected legacy notice fixture; refusing to modify')
    old = json.loads(raw)
    if set(old) != {'xJNom6i0', 'jsRoN50z'} or old['xJNom6i0'] != '3876':
        raise ValueError('unexpected NoticeInfo schema')
    # No announcement is pending. Use the existing upstream no-news semantics.
    data = (json.dumps({'xJNom6i0': '0', 'jsRoN50z': URL}, indent=2)+'\n').encode()
    with destination.open('xb') as handle:
        handle.write(data)
    return hashlib.sha256(data).hexdigest()

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    print(stage(args.source, args.destination))
