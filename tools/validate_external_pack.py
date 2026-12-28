#!/usr/bin/env python3
"""Read-only validator for the D15 external resource pack.

Usage: python validate_external_pack.py BF_D15_recovery_manifest.csv /path/to/pack
It only reads files and prints JSON; it never changes the pack or APK.
"""
import csv, hashlib, json, os, sys

def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: validate_external_pack.py MANIFEST.csv PACK_DIR")
    manifest, root = sys.argv[1:]
    records = list(csv.DictReader(open(manifest, newline="", encoding="utf-8")))
    results = []
    expected = set()
    for r in records:
        name = r["filename"]
        expected.add(name)
        path = os.path.join(root, name)
        item = {"filename": name, "status": "missing"}
        if os.path.isfile(path):
            data = open(path, "rb").read()
            digest = hashlib.sha256(data).hexdigest()
            item.update(size_bytes=len(data), sha256=digest)
            if len(data) != int(r["size_bytes"]):
                item["status"] = "size_mismatch"
            elif digest != r["sha256"]:
                item["status"] = "sha256_mismatch"
            else:
                item["status"] = "ok"
        results.append(item)
    extras = sorted(x for x in os.listdir(root) if os.path.isfile(os.path.join(root, x)) and x not in expected)
    print(json.dumps({"manifest_entries": len(records), "results": results, "unexpected_files": extras, "pass": all(x["status"] == "ok" for x in results) and not extras}, indent=2))

if __name__ == "__main__":
    main()
