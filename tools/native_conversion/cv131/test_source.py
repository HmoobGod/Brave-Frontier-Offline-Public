#!/usr/bin/env python3
"""Regression checks against generated CV125 source, not a device run."""
import pathlib
import sys
import xml.etree.ElementTree as ET

root = pathlib.Path(sys.argv[1])
read = lambda n: (root / n).read_text()
for name in ("cv115_energy.inc", "cv115_policy.h"):
    assert not (root / name).exists(), name
assert "cv115_bind" not in read("route.c")
assert '#include "cv114_autobattle.inc"' in read("cv112_native.inc")
assert "||!cv114_bind(game)" in read("route.c") and "||!cv113_bind(game)" in read("route.c")
assert "!cv121_bind()" in read("route.c") and "cv121_repeat.inc" in read("build.sh")
assert "UPDATE user_info SET energy = 99999, energy_full_ts = 0 WHERE energy < 99999" in read("LocalWorker.java")
assert "max_unit_count = 9999" in read("LocalWorker.java")
assert "265,276" in read("ContentCatalog.java")
assert ".withStandIns()" in read("OfflineResourcePolicy.java")
assert "StandIns.assets=" in read("RuntimeSupport.java")
assert '"f49als4D","94lDsgh4","EventTokenInfo"' in read("reward_routes.inc")
routes = (pathlib.Path(__file__).resolve().parent.parent / "cv123/routes.inc").read_text()
assert routes.count("CV78_ROUTE(") == 22 and routes in read("reward_routes.inc")
assert "k>=CV123_CHALLENGE_BASE&&k<=CV123_FRIEND_FAVORITE" in read("gameplay_sequence.inc")
assert "new LauncherScreen(this,\"CV131\"" in read("MainActivity.java")
assert read("route.c").count("!cv124_refresh(") == 2 and "kind==CV64_LIGHT&&" not in read("route.c")
manifest = ET.fromstring(read("AndroidManifest.xml"))
ns = "{http://schemas.android.com/apk/res/android}"
assert manifest.attrib["package"] == "org.bravefrontier.offlinenative"
assert manifest.attrib[ns+"versionCode"] == "131041"
assert manifest.attrib[ns+"versionName"] == "CV131"
assert all(e.attrib.get(ns+"name") != "android.permission.INTERNET" for e in manifest if e.tag.startswith("uses-permission"))
print("PASS CV131 generated-source isolation and inherited safeguards")

assert "||!cv125_bind()" in read("route.c") and "cv125_intro.inc" in read("build.sh")
assert "||!cv126_bind()" in read("route.c") and "cv126_fusion.inc" in read("build.sh")
assert "||!cv127_bind()" in read("route.c") and "cv127_auto.inc" in read("build.sh")
assert "fusionTick" in read("adapter/org/bravefrontier/cv29adapter/ObservedRenderer.java")
ids = read("cv127_auto.inc")
for unit in ("10344", "20334", "30324", "40324", "50364", "60334"):
    assert '"%s"' % unit in ids, unit
assert '"750006"' in ids and "cv127_room" in ids and "cv127_gain(base, selected) >= room" in ids
assert "cv127_sp_ok(base, 0)" in ids and '"750003"' in ids and '"Auto SP"' in read("AutoFusionBar.java")
assert "cv127_low(*u)" in ids and "cv127_rare(mst) > 3" in ids
assert 'android:icon="@mipmap/ic_launcher"' in read("AndroidManifest.xml") and "aapt2\" compile" in read("build.sh")
assert read("res/mipmap-anydpi-v26/ic_launcher.xml").count("@mipmap/ic_art") == 1

assert "||!cv131_bind()" in read("route.c") and "cv131_energy.inc" in read("build.sh")
assert "new Restart()" in read("GameFactory.java") and "b==null)screen" not in read("MainActivity.java")
screen = read("LauncherScreen.java")
assert "DELAY_MS=0" in screen and "crashed()" in screen and "REASON_CRASH_NATIVE" in screen
assert "/.DS_Store" in read("adapter/sg/gumi/util/Cv47LocalDownloadManager.java")
assert "evictCached(a." not in read("RuntimeSupport.java")
assert "overlapping unpublished" not in read("route.c")
assert "cv131_folder_v4_" in read("StandIns.java") and "return folder(label,art)" in read("NameTile.java")
assert "cv131_folder_" in read("StandIns.java") and "COUNT=FIXED+2*15" in read("StandIns.java")
print("PASS CV131 generated-source checks")

renderer = (root / "adapter/org/bravefrontier/cv29adapter/ObservedRenderer.java").read_text()
assert "implements org.bravefrontier.cv29activity.GoList.Check" in renderer and "::" not in renderer and "->" not in renderer
