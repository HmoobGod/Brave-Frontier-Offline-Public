#!/usr/bin/env python3
"""CV118: Brave Frontier Offline Native + CV117 Infinite Energy + 9999 Box Cap + In-App Box QoL (Stack/Search/Fuse)."""
import pathlib
import shutil
import subprocess
import sys

CV117_SERVER_SHA = "e227dff04f81e425669d952f39000a4a7aa4cc6f02554eb012be74ff7f6007d5"

here = pathlib.Path(__file__).resolve().parent
out = pathlib.Path(sys.argv[1]).resolve()
sha = sys.argv[2] if len(sys.argv) > 2 else CV117_SERVER_SHA

subprocess.run([sys.executable, str(here.parent / "cv117/prepare.py"), str(out), sha], check=True)


def edit(name, old, new):
    p = out / name
    s = p.read_text()
    assert s.count(old) == 1, (name, old, s.count(old))
    p.write_text(s.replace(old, new))


# 1. Copy CV118 Box QoL Java classes and offline HTML UI asset
for fname in ("BoxQolEngine.java", "BoxQolStore.java", "BoxQolActivity.java", "box_qol.html"):
    shutil.copyfile(here / fname, out / fname)

# 2. Expand Unit Box capacity to 9999 alongside CV115/CV117 energy reserve on startup
edit(
    "LocalWorker.java",
    'sql.execSQL("UPDATE user_info SET energy = 99999, energy_full_ts = 0 WHERE energy < 99999");',
    'sql.execSQL("UPDATE user_info SET energy = 99999, energy_full_ts = 0 WHERE energy < 99999");\n'
    '                    sql.execSQL("UPDATE user_info SET max_unit_count = 9999 WHERE max_unit_count < 9999");',
)

# 3. Register non-exported BoxQolActivity in AndroidManifest.xml (zero new permissions)
edit(
    "AndroidManifest.xml",
    '        <activity android:name="org.bravefrontier.cv29activity.WorkerEntry" android:exported="false" android:process=":engine" android:screenOrientation="portrait" android:configChanges="orientation|screenSize|keyboardHidden"/>',
    '        <activity android:name="org.bravefrontier.cv29activity.WorkerEntry" android:exported="false" android:process=":engine" android:screenOrientation="portrait" android:configChanges="orientation|screenSize|keyboardHidden"/>\n'
    '        <activity android:name="org.bravefrontier.cv29activity.BoxQolActivity" android:exported="false" android:windowSoftInputMode="adjustResize" android:configChanges="orientation|screenSize|keyboardHidden"/>',
)

# 4. Add "Box QoL (Stack / Search / Fuse)" button to MainActivity.java
edit(
    "MainActivity.java",
    '    private Button importButton,runButton,engineButton,sceneButton,crashButton;',
    '    private Button importButton,runButton,engineButton,boxQolButton,sceneButton,crashButton;',
)
edit(
    "MainActivity.java",
    '        engineButton=new Button(this);engineButton.setText("Play original client");layout.addView(engineButton);',
    '        engineButton=new Button(this);engineButton.setText("Play original client");layout.addView(engineButton);\n'
    '        boxQolButton=new Button(this);boxQolButton.setText("Box QoL (Stack / Search / Fuse)");layout.addView(boxQolButton);\n'
    '        boxQolButton.setOnClickListener(v->{\n'
    '            if(busy||play.occupied())return;\n'
    '            try{PrivateInputs.requireOffline(this);startActivity(new Intent(this,BoxQolActivity.class));}\n'
    '            catch(Exception e){status.setText(PrivateInputs.error(e));}\n'
    '        });',
)
edit(
    "MainActivity.java",
    '        engineButton.setEnabled(!busy&&!play.occupied()&&embedded);',
    '        engineButton.setEnabled(!busy&&!play.occupied()&&embedded);\n'
    '        java.io.File qolDb=new java.io.File(LocalData.root(this),"save/gme.sqlite");\n'
    '        boxQolButton.setEnabled(!busy&&!play.occupied()&&qolDb.isFile());',
)

# 5. Package box_qol.html into APK assets and include it in source archive
edit(
    "build.sh",
    'cp "$here"/{*.java,AndroidManifest.xml,build.sh,marker.c} "$out/assets/source/"',
    'cp "$here/box_qol.html" "$out/assets/box_qol.html"\ncp "$here"/{*.java,AndroidManifest.xml,build.sh,marker.c,box_qol.html} "$out/assets/source/"',
)

# 6. Bump version to CV118.1 / 118002 (preserving package org.bravefrontier.offlinenative and permissions)
for name in ("AndroidManifest.xml", "MainActivity.java", "WorkerEntry.java", "build.sh"):
    p = out / name
    s = p.read_text()
    assert "CV117" in s, name
    s = s.replace("CV117", "CV118.1").replace("117001", "118002")
    p.write_text(s)

print("CV118.1 generated: Brave Frontier Offline + CV117 energy refill + 9999 box cap + Box QoL (LocalData.root save/gme.sqlite)")
