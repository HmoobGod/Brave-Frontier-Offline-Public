"""Fail closed before signing when the accepted CV113 resource supplement is lost."""
import hashlib
import pathlib
import sys
import zipfile

PIN = '0ddb6e4779d50988b0af6628bcf275e85293533558bd040e57028615492aa7e1'
COUNT = 102

def verify(tsv, pack, pin=PIN, count=COUNT):
    rows = pathlib.Path(tsv).read_text(encoding='ascii').splitlines()
    gen, digest, size, entries = rows[0].split('\t')
    data = pathlib.Path(pack).read_bytes()
    if (gen, digest, int(size), int(entries), len(rows)-1) != ('CV107-R1', pin, len(data), count, count):
        raise ValueError('supplement header or accepted pin mismatch')
    if hashlib.sha256(data).hexdigest() != pin:
        raise ValueError('supplement archive digest mismatch')
    with zipfile.ZipFile(pack) as z:
        names = z.namelist()
        if len(names) != count or len(set(names)) != count or z.testzip() is not None:
            raise ValueError('supplement member integrity mismatch')
        seen = set()
        for row in rows[1:]:
            name, n, h = row.split('\t')
            if name in seen:
                raise ValueError('duplicate manifest member')
            seen.add(name)
            blob = z.read(name)
            if len(blob) != int(n) or hashlib.sha256(blob).hexdigest() != h:
                raise ValueError('supplement member digest mismatch')
        if seen != set(names):
            raise ValueError('supplement member set mismatch')

if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('usage: check_supplement.py recovered.tsv recovered.zip')
    verify(*sys.argv[1:])
    print('PASS: accepted resource supplement preserved')
