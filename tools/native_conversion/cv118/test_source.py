#!/usr/bin/env python3
"""Source checks for CV118: Brave Frontier Offline + CV117 energy refill + 9999 box cap + Box QoL."""
import pathlib
import sys
import xml.etree.ElementTree as ET

src = pathlib.Path(sys.argv[1]).resolve()
ns = "{http://schemas.android.com/apk/res/android}"

manifest = ET.parse(src / "AndroidManifest.xml").getroot()
assert manifest.attrib["package"] == "org.bravefrontier.offlinenative"
assert manifest.attrib[ns + "versionCode"] == "118001"
assert manifest.attrib[ns + "versionName"] == "CV118"
perms = [e.attrib[ns + "name"] for e in manifest.findall("uses-permission")]
assert perms == ["android.permission.ACCESS_NETWORK_STATE"], perms
activities = [e.attrib[ns + "name"] for e in manifest.findall("application/activity")]
assert "org.bravefrontier.cv29activity.BoxQolActivity" in activities, activities

# Preserve CV116/CV117 original native energy getter (no client softlock hook)
assert not (src / "cv115_energy.inc").exists()
assert "cv115_bind" not in (src / "route.c").read_text()

# Verify startup energy + 9999 unit box capacity top-up
lw = (src / "LocalWorker.java").read_text()
assert "UPDATE user_info SET energy = 99999, energy_full_ts = 0 WHERE energy < 99999" in lw
assert "UPDATE user_info SET max_unit_count = 9999 WHERE max_unit_count < 9999" in lw

# Verify Box QoL UI & bridge files present
for fname in ("BoxQolEngine.java", "BoxQolStore.java", "BoxQolActivity.java", "box_qol.html"):
    assert (src / fname).is_file(), fname

print("PASS CV118 source, manifest, permissions, and Box QoL checks")
