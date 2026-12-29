#!/usr/bin/env python3
"""Regression checks against generated CV121 source, not a simulated battle."""
import pathlib
import sys
import xml.etree.ElementTree as ET

root = pathlib.Path(sys.argv[1])
read = lambda n: (root / n).read_text()
for name in ("cv115_energy.inc", "cv115_policy.h"):
    assert not (root / name).exists(), name
assert "cv115_energy.inc" not in read("cv112_native.inc")
assert "cv115_bind" not in read("route.c")
assert "cv115_energy.inc" not in read("build.sh")
assert "cv115_policy.h" not in read("build.sh")
assert '#include "cv114_autobattle.inc"' in read("cv112_native.inc")
assert "||!cv114_bind(game)" in read("route.c")
assert "||!cv113_bind(game)" in read("route.c")
assert "UPDATE user_info SET energy = 99999, energy_full_ts = 0 WHERE energy < 99999" in read("LocalWorker.java")
assert "265,276" in read("ContentCatalog.java")
manifest = ET.fromstring(read("AndroidManifest.xml"))
ns = "{http://schemas.android.com/apk/res/android}"
assert manifest.attrib["package"] == "org.bravefrontier.offlinenative"
assert manifest.attrib[ns+"versionCode"] == "121001"
assert manifest.attrib[ns+"versionName"] == "CV121"
assert all(e.attrib.get(ns+"name") != "android.permission.INTERNET" for e in manifest if e.tag.startswith("uses-permission"))
print("PASS CV121 generated-source isolation and inherited safeguards")
assert "max_unit_count = 9999" in read("LocalWorker.java")
assert "!cv121_bind()" in read("route.c") and "cv121_repeat.inc" in read("build.sh")
