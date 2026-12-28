#!/usr/bin/env python3
"""Standalone, fail-closed resource lookup harness for the D15 external pack.

It does not load libgame.so or modify an APK. It models only the allowlisted
basename/caller boundary established by the D9/D15 audits.
"""
import argparse, csv, hashlib, json, os

CALLER_SCOPES = {
    "footer": {"GameScene::setFooter(int)", "GameScene::updateFooter()"},
    "shop": {"BundlePurchaseScene::initialize()", "TargetedBundleScene::setMainWindow()",
              "ShopBuyCoinScene::initialize()", "ShopBuyCoinScene::setCoinList()",
              "ShopExtTopScene::setLayoutControl()", "ShopFriendExtScene",
              "ShopHelActionScene::setLayoutControl()", "ShopHelFightScene::setLayoutControl()",
              "ShopItemBoxExtScene"},
}

def load_manifest(path):
    with open(path, newline="", encoding="utf-8") as f:
        return {r["filename"]: r for r in csv.DictReader(f)}

def lookup(manifest, root, caller, basename):
    result = {"caller": caller, "requested": basename, "status": "unresolved"}
    row = manifest.get(basename)
    if not row:
        result["status"] = "not_allowlisted"
        return result
    category = row["category"]
    allowed = CALLER_SCOPES["footer"] if category == "footer" else CALLER_SCOPES["shop"]
    if caller not in allowed:
        # Caller names are evidence labels, not a permission to broaden paths.
        result["status"] = "caller_unmapped"
        return result
    path = os.path.join(root, basename)
    if not os.path.isfile(path):
        result["status"] = "missing"
        return result
    data = open(path, "rb").read()
    result.update(size_bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
    if len(data) != int(row["size_bytes"]):
        result["status"] = "size_mismatch"
    elif result["sha256"] != row["sha256"]:
        result["status"] = "sha256_mismatch"
    else:
        result["status"] = "resolved_exact"
    return result

def main():
    p = argparse.ArgumentParser()
    p.add_argument("manifest")
    p.add_argument("pack_root")
    p.add_argument("--caller", required=True)
    p.add_argument("--name", required=True)
    args = p.parse_args()
    result = lookup(load_manifest(args.manifest), args.pack_root, args.caller, args.name)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["status"] == "resolved_exact" else 2)

if __name__ == "__main__":
    main()
