#!/usr/bin/env python3
"""Verify built Haven Collection Android APK structure, manifest, offline isolation, alignment, and signature."""
import hashlib
import re
import subprocess
import sys
import zipfile
from pathlib import Path


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"Command failed ({r.returncode}): {' '.join(cmd)}\n{r.stdout}\n{r.stderr}")
    return r.stdout


def main():
    if len(sys.argv) != 3:
        print("Usage: verify_android_apk.py <apk_path> <build_tools_dir>", file=sys.stderr)
        sys.exit(2)

    apk = Path(sys.argv[1]).resolve()
    bt = Path(sys.argv[2]).resolve()
    assert apk.is_file(), f"APK not found: {apk}"

    aapt2 = str(bt / "aapt2")
    zipalign = str(bt / "zipalign")
    apksigner = str(bt / "apksigner")

    badging = run([aapt2, "dump", "badging", str(apk)])
    assert "package: name='org.havencollection.app'" in badging, badging
    assert "org.bravefrontier.offlinenative" not in badging, "Must remain distinct from CV117"
    assert "versionCode='1'" in badging, badging
    assert "versionName='1.0.0-haven'" in badging, badging
    assert "uses-permission:" not in badging, f"Unexpected permissions in offline APK:\n{badging}"
    assert "INTERNET" not in badging, f"INTERNET permission forbidden:\n{badging}"

    xmltree = run([aapt2, "dump", "xmltree", str(apk), "--file", "AndroidManifest.xml"])
    assert "uses-permission" not in xmltree, "Manifest must declare zero permissions"
    assert "android:allowBackup" in xmltree, "Manifest must explicitly configure allowBackup"

    required_assets = [
        "assets/haven/index.html",
        "assets/haven/style.css",
        "assets/haven/qol_model.js",
        "assets/haven/model.js",
        "assets/haven/store.js",
        "assets/haven/app.js",
    ]
    with zipfile.ZipFile(apk, "r") as zf:
        names = set(zf.namelist())
        assert "classes.dex" in names, "Missing classes.dex"
        assert "AndroidManifest.xml" in names, "Missing AndroidManifest.xml"
        for asset in required_assets:
            assert asset in names, f"Missing bundled asset: {asset}"
            text = zf.read(asset).decode("utf-8")
            assert not re.search(r"https?://", text), f"External URL found in {asset}"
            assert "haven-portraits" not in text, f"Superseded portrait atlas reference found in {asset}"
        assert "../qol_model.js" not in zf.read("assets/haven/index.html").decode("utf-8"), (
            "index.html script path must be rewritten for local bundle"
        )

    run([zipalign, "-c", "-p", "4", str(apk)])
    sig_out = run([apksigner, "verify", "--verbose", "--print-certs", str(apk)])
    assert "Verifies" in sig_out, sig_out

    sha256 = hashlib.sha256(apk.read_bytes()).hexdigest()
    print(f"Haven Collection Android APK verified PASS")
    print(f"  APK: {apk.name} ({apk.stat().st_size} bytes)")
    print(f"  SHA256: {sha256}")
    print(f"  Package: org.havencollection.app (versionCode=1, versionName=1.0.0-haven)")
    print(f"  Permissions: 0 (offline-only, no INTERNET)")
    print(f"  Assets: {len(required_assets)} local files, 0 external URLs")
    print(f"  Alignment: zipalign -c -p 4 PASS")
    print(f"  Signature: apksigner verify PASS")


if __name__ == "__main__":
    main()
