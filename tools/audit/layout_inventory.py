"""Report literal layout names and APK membership. No extraction or execution."""
import argparse
import csv
import hashlib
import re
import sys
import zipfile
from collections import defaultdict

def inventory(apk, member):
    paths = defaultdict(list)
    for entry in apk.infolist():
        if not entry.is_dir():
            paths[entry.filename.rsplit('/', 1)[-1]].append(entry)
    binary = apk.read(member)
    print("Library SHA-256", hashlib.sha256(binary).hexdigest(), file=sys.stderr)
    names = set(re.findall(rb'\x00(layout_[a-zA-Z0-9_]+\.csv)(?=\x00)', binary))
    for name in sorted(key.decode('ascii') for key in names):
        if not paths[name]:
            yield name, 'no basename match', '', ''
        for item in paths[name]:
            digest = hashlib.sha256(apk.read(item)).hexdigest()
            yield name, 'APK entry', item.filename, digest

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('apk')
    parser.add_argument('--member', default='lib/arm64-v8a/libgame.so')
    args = parser.parse_args()
    writer = csv.writer(sys.stdout)
    writer.writerow(['literal', 'status', 'path', 'sha256'])
    with zipfile.ZipFile(args.apk) as archive:
        writer.writerows(inventory(archive, args.member))
