#!/usr/bin/env python3
"""Rehydrate exact Revived source for the existing CV63 native conversion.

Build-time only. No game network requests, no server startup, no APK or save edits.
Keep checkout and private data outside the public project worktree.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

SERVER = ("https://github.com/joppe2001/bf-private-server.git",
          "f9d0b5a324ecb517e257d8d0c39413840caa851b")
LICENSE_BLOB = "0ad25db4bd1d86c452db3f9602ccdbe172438f52"
DATA = ("https://github.com/joppe2001/bf-private-server-data.git",
        "480a8e4f78e13b1501ca77adc5b50090a8405983")
REFERENCE_ONLY = {
    "decompfrontier/client": "1964d51a53adcf330fc9549c75ada565da72ab76",
    "decompfrontier/offline-diff": "1e2a8f11c280285a051a4e5cf998e118ebd1c9e0",
}
DATA_SHA256 = {
    "archive/ai.json": "8463a998cdb75898cf5551b419e1670785ed0cbd3bb18c9a75a1b622ff426af7",
    "archive/mission.json": "a0c96e14582f7286d511ee4d69a7810857155685877a47f1c457a27f4d9292e0",
    "archive/mission_sources.json": "33e24a92bcada523bf715b17f8e65562d982b888a95763052b1a431dc80b5eac",
    "archive/mission_variants.json": "ef69a80208b9ff284e3c4126fd4e94dc39cd13818b204082f8222b912527b2bff",
    "archive/unit.json": "ef69ed3da134755fe9c12fcdb2b271a7d58572fe9a2abc5a0762e557d83b168a",
}
PROJECT = Path(__file__).resolve().parents[3]

def git(path, *args):
    return subprocess.check_output(
        ["git", "-C", str(path), *args], text=True,
        env={**os.environ, "GIT_TERMINAL_PROMPT": "0"},
        stderr=subprocess.PIPE).strip()

def external(path):
    path = path.resolve()
    if path == PROJECT or PROJECT in path.parents:
        raise ValueError("Use a workspace outside the public project tree")
    return path

def verify_checkout(path, pin):
    if git(path, "rev-parse", "--show-toplevel") != str(path.resolve()):
        raise ValueError("Not the intended repository root")
    if git(path, "rev-parse", "HEAD") != pin[1]:
        raise ValueError("Unexpected upstream revision")
    if git(path, "remote", "get-url", "origin") != pin[0]:
        raise ValueError("Unexpected upstream origin")
    if git(path, "status", "--porcelain", "--untracked-files=all"):
        raise ValueError("Upstream checkout is not clean; keep local patches separate")

def verify_server(path, pin=SERVER, license_blob=LICENSE_BLOB):
    verify_checkout(path, pin)
    if git(path, "rev-parse", "HEAD:LICENSE") != license_blob:
        raise ValueError("Unexpected upstream license blob")
    if git(path, "hash-object", "LICENSE") != license_blob:
        raise ValueError("License working copy mismatch")

def acquire_server(path, pin=SERVER, license_blob=LICENSE_BLOB):
    if path.exists():
        verify_server(path, pin, license_blob)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".revived-", dir=path.parent) as tmp:
        stage = Path(tmp) / "source"
        stage.mkdir()
        git(stage, "init", "-q")
        git(stage, "remote", "add", "origin", pin[0])
        git(stage, "fetch", "--no-tags", "--depth=1", "origin", pin[1])
        git(stage, "checkout", "--detach", pin[1])
        verify_server(stage, pin, license_blob)
        if path.exists():
            raise ValueError("Destination appeared during recovery")
        stage.rename(path)
    verify_server(path, pin, license_blob)

def verify_data(path):
    verify_checkout(path, DATA)
    for name, expected in DATA_SHA256.items():
        with (path / name).open("rb") as f:
            actual = hashlib.file_digest(f, "sha256").hexdigest()
        if actual != expected:
            raise ValueError("Private data hash mismatch: " + name)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("workspace", type=Path)
    p.add_argument("--private-data", type=Path, help="Verify an existing authorized private checkout; never downloads data")
    p.add_argument("--verify-only", action="store_true")
    a = p.parse_args()
    workspace = external(a.workspace)
    source = workspace / "revived-server"
    if source.is_symlink():
        raise ValueError("Refusing source symlink")
    if a.verify_only:
        verify_server(source)
    else:
        acquire_server(source)
    if a.private_data:
        verify_data(external(a.private_data))
    print(json.dumps({"server_commit": SERVER[1], "license_blob": LICENSE_BLOB,
                      "private_data_verified": bool(a.private_data),
                      "data_commit": DATA[1], "references_only": REFERENCE_ONLY,
                      "scope": "source recovery only; not Android gameplay"}, sort_keys=True))

if __name__ == "__main__":
    main()
