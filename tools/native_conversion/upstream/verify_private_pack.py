#!/usr/bin/env python3
"""Verify an existing private staged ZIP, without extracting or uploading it."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import stat
import zipfile

from recover import DATA_SHA256, external

def verify(path, expected, pins=DATA_SHA256):
    if not re.fullmatch(r"[0-9a-f]{64}", expected):
        raise ValueError("Expected a private, independently recorded SHA-256")
    path = external(path)
    with path.open("rb") as f:
        actual = hashlib.file_digest(f, "sha256").hexdigest()
        if actual != expected:
            raise ValueError("Private archive hash mismatch")
        f.seek(0)
        with zipfile.ZipFile(f) as z:
            names = set()
            for item in z.infolist():
                name = item.filename
                parts = PurePosixPath(name).parts
                if (not parts or name.startswith("/") or "\\" in name or
                    ".." in parts or name in names or
                    stat.S_ISLNK(item.external_attr >> 16)):
                    raise ValueError("Unsafe or duplicate archive entry")
                names.add(name)
            if z.testzip() is not None:
                raise ValueError("Private archive CRC failed")
            for name, digest in pins.items():
                with z.open(name) as member:
                    if hashlib.file_digest(member, "sha256").hexdigest() != digest:
                        raise ValueError("Community member hash mismatch: " + name)
            return {"entries": len(names), "community_members_verified": len(pins),
                    "archive_integrity": "PASS", "scope": "private staged data only"}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive", type=Path)
    p.add_argument("--sha256", required=True)
    a = p.parse_args()
    print(json.dumps(verify(a.archive, a.sha256), sort_keys=True))

if __name__ == "__main__":
    main()
